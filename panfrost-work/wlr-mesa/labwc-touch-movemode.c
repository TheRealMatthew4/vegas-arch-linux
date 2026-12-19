#include <string.h>
// SPDX-License-Identifier: GPL-2.0-only
#include "input/touch.h"
#include <wayland-util.h>
#include <wlr/types/wlr_layer_shell_v1.h>
#include <wlr/types/wlr_cursor.h>
#include <wlr/types/wlr_scene.h>
#include <wlr/types/wlr_seat.h>
#include <wlr/types/wlr_touch.h>
#include <linux/input-event-codes.h>
#include "action.h"
#include "common/macros.h"
#include "common/mem.h"
#include "common/scene-helpers.h"
#include "config/mousebind.h"
#include "config/rcxml.h"
#include "config/touch.h"
#include "idle.h"
#include "labwc.h"
#include "ssd.h"
#include "view.h"

/* Holds layout -> surface offsets to report motion events in relative coords */
struct touch_point {
	int32_t touch_id;
	double x_offset;
	double y_offset;
	struct wlr_surface *surface;
	struct wl_list link; /* seat.touch_points */
};

static struct wlr_surface *
touch_get_coords(struct seat *seat, struct wlr_touch *touch, double x, double y,
		double *x_offset, double *y_offset)
{
	/*
	 * Do not return a surface when mouse emulation is enforced. Not
	 * having a surface will trigger the fallback to cursor move/button
	 * emulation in the touch signal handlers.
	 */
	struct touch_config_entry *config_entry =
		touch_find_config_for_device(touch->base.name);
	if (config_entry && config_entry->force_mouse_emulation) {
		return NULL;
	}

	/*
	 * Do not return a surface when a labwc menu is still open.
	 * The idea is: when a client supports touch, but a labwc root or
	 * client menu is open, use mouse emulation for the first touch
	 * interaction. Mouse emulation for this first touch then runs through
	 * the normal cursor logic which closes the menu. All touch interaction
	 * after that do use the touch protocol because the menu is now closed.
	 * This matches normal pointer/mouse behavior where the first click on
	 * a surface closes a root/client menu.
	 */
	if (server.input_mode == LAB_INPUT_STATE_MENU) {
		return NULL;
	}

	/* Convert coordinates: first [0, 1] => layout, then layout => surface */
	double lx, ly;
	wlr_cursor_absolute_to_layout_coords(seat->cursor, &touch->base,
		x, y, &lx, &ly);

	double sx, sy;
	struct wlr_scene_node *node =
		wlr_scene_node_at(&server.scene->tree.node, lx, ly, &sx, &sy);

	*x_offset = lx - sx;
	*y_offset = ly - sy;

	/* Find the surface and return it if it accepts touch events */
	struct wlr_surface *surface = lab_wlr_surface_from_node(node);

	if (surface && !wlr_surface_accepts_touch(surface, seat->wlr_seat)) {
		surface = NULL;
	}
	return surface;
}


/* ---- vegas move mode ---- */
#include <stdio.h>
#include <unistd.h>
#include <stdlib.h>
#include <time.h>
#include <math.h>
#include "output.h"
#define MM_EDGE 26
#define MM_MINW 140
#define MM_MINH 120
static bool mm_on;
static struct {
	bool active, moved, was_max;
	int32_t id;
	struct view *view;
	int ex_l, ex_r, ex_t, ex_b;
	double sx, sy;
	struct wlr_box start;
	double lx, ly;
	bool pinch, pend;
	struct wlr_box pg;
	uint32_t last_cfg;
	int32_t id2;
	double p1x, p1y, p2x, p2y, d0;
	uint32_t t_down;
} mm;
static struct { uint32_t t; struct view *view; } mm_last;
static void mm_flag(void)
{
	const char *d = getenv("XDG_RUNTIME_DIR");
	if (!d) return;
	char path[256];
	snprintf(path, sizeof(path), "%s/vegas-move-mode", d);
	if (mm_on) { FILE *f = fopen(path, "w"); if (f) { fputs("1\n", f); fclose(f); } }
	else unlink(path);
}
static void mm_ov_all(void);
static bool mm_wob_step(void);
static void mm_prev_hide(void);
static int32_t mm_sw[10];
static int mm_nsw;
static struct wlr_scene_rect *mm_black;
static bool mm_swallowed(int32_t id, bool remove)
{
	for (int i = 0; i < mm_nsw; i++) {
		if (mm_sw[i] == id) {
			if (remove) mm_sw[i] = mm_sw[--mm_nsw];
			return true;
		}
	}
	return false;
}
static int mm_timer_cb(void *d);
static struct wl_event_source *mm_timer;
void move_mode_toggle(void);
void move_mode_toggle(void)
{
	mm_on = !mm_on;
	mm.active = false;
	mm_flag();
	mm_nsw = 0;
	mm_prev_hide();
	{ /* show the plain wallpaper: hide the home-screen layer (icons and swipe catchers) while the mode is on */
		struct output *out;
		wl_list_for_each(out, &server.outputs, link) {
			if (out->layer_tree[1]) wlr_scene_node_set_enabled(&out->layer_tree[1]->node, !mm_on);
		}
	}
	mm_ov_all();
	if (mm_on) {
		if (!mm_timer) mm_timer = wl_event_loop_add_timer(server.wl_event_loop, mm_timer_cb, NULL);
		wl_event_source_timer_update(mm_timer, 16);
	}
}
static void mm_unmax(struct view *v)
{
	if (v->maximized != VIEW_AXIS_NONE) view_maximize(v, VIEW_AXIS_NONE);
}

/* ---- move mode overlay: outline + pin ---- */
#include "common/scene-helpers.h"
#define MM_PIN_SZ 38
#define MM_PIN_PAD 6
struct mm_ov { struct view *view; struct wlr_scene_tree *tree; struct wl_listener destroy; bool used;
	int w, h; bool pinned; struct wlr_scene_rect *r[24]; };
static struct mm_ov mm_ovs[48];
static void mm_ov_destroy(struct wl_listener *l, void *d);
static void mm_ov_destroy(struct wl_listener *l, void *d)
{
	struct mm_ov *o = wl_container_of(l, o, destroy);
	wl_list_remove(&o->destroy.link);
	o->used = false; o->tree = NULL; o->view = NULL;
}
static struct mm_ov *mm_ov_get(struct view *v)
{
	struct mm_ov *free_o = NULL;
	for (int i = 0; i < 48; i++) {
		if (mm_ovs[i].used && mm_ovs[i].view == v) return &mm_ovs[i];
		if (!mm_ovs[i].used && !free_o) free_o = &mm_ovs[i];
	}
	if (!free_o) return NULL;
	free_o->used = true; free_o->view = v; free_o->tree = NULL;
	free_o->destroy.notify = mm_ov_destroy;
	wl_signal_add(&v->events.destroy, &free_o->destroy);
	return free_o;
}
static void mm_ov_clear(struct mm_ov *o)
{
	if (o->tree) { wlr_scene_node_destroy(&o->tree->node); o->tree = NULL; }
}
static struct wlr_scene_rect *mm_mk(struct wlr_scene_tree *t, const float c[4])
{
	return lab_wlr_scene_rect_create(t, 1, 1, c);
}
static void mm_set(struct wlr_scene_rect *r, int x, int y, int w, int h, const float c[4])
{
	wlr_scene_node_set_position(&r->node, x, y);
	wlr_scene_rect_set_size(r, w, h);
	wlr_scene_rect_set_color(r, c);
}
static void mm_ov_draw(struct view *v)
{
	struct mm_ov *o = mm_ov_get(v);
	if (!o) return;
	if (!mm_on || !v->mapped || !v->scene_tree || v->fullscreen) { mm_ov_clear(o); return; }
	static const float orange[4] = {0.95f, 0.64f, 0.23f, 1.0f};
	static const float dark[4] = {0.10f, 0.12f, 0.16f, 0.92f};
	static const float white[4] = {1, 1, 1, 1};
	static const float ink[4] = {0.11f, 0.08f, 0.0f, 1.0f};
	int w = v->current.width, h = v->current.height, b = 3;
	bool pinned = v->layer == VIEW_LAYER_ALWAYS_ON_TOP;
	if (o->tree && o->w == w && o->h == h && o->pinned == pinned) return; /* nothing changed */
	if (!o->tree) {
		o->tree = wlr_scene_tree_create(v->scene_tree);
		for (int i = 0; i < 24; i++) o->r[i] = mm_mk(o->tree, orange);
	}
	o->w = w; o->h = h; o->pinned = pinned;
	(void)b; /* no gold outline any more: only the pin button is drawn */
	for (int k = 0; k < 4; k++) wlr_scene_node_set_enabled(&o->r[k]->node, false);
	int px = w - MM_PIN_SZ - MM_PIN_PAD, py = MM_PIN_PAD, cx = px + MM_PIN_SZ / 2;
	const float *g = pinned ? ink : white;
	mm_set(o->r[4], px, py, MM_PIN_SZ, MM_PIN_SZ, pinned ? orange : dark);
	mm_set(o->r[5], cx - 8, py + 7, 16, 5, g);
	mm_set(o->r[6], cx - 5, py + 12, 10, 10, g);
	mm_set(o->r[7], cx - 10, py + 21, 20, 3, g);
	mm_set(o->r[8], cx - 1, py + 24, 3, 8, g);
	{ /* close button, left of the pin: dark square with a drawn X */
		int xx = px - MM_PIN_SZ - 8;
		mm_set(o->r[9], xx, py, MM_PIN_SZ, MM_PIN_SZ, dark);
		for (int k = 0; k < 7; k++) {
			mm_set(o->r[10 + k], xx + 8 + 3 * k, py + 8 + 3 * k, 3, 3, white);
			mm_set(o->r[17 + k], xx + 8 + 3 * k, py + 26 - 3 * k, 3, 3, white);
		}
	}
}
static void mm_ov_all(void)
{
	struct view *v;
	wl_list_for_each(v, &server.views, link) {
		mm_ov_draw(v);
	}
}
static int mm_timer_cb(void *d)
{
	static int tick;
	bool any = mm_wob_step();
	if (mm_on && ++tick % 12 == 0) mm_ov_all();
	if (mm_on || any) wl_event_source_timer_update(mm_timer, 16);
	return 0;
}
static bool mm_close_hit(struct view *v, double lx, double ly)
{
	double rx = lx - v->current.x, ry = ly - v->current.y;
	int xx = v->current.width - MM_PIN_SZ - MM_PIN_PAD - MM_PIN_SZ - 8;
	return rx >= xx - 6 && rx <= xx + MM_PIN_SZ + 6 && ry >= 0 && ry <= MM_PIN_PAD + MM_PIN_SZ + 6;
}
static bool mm_pin_hit(struct view *v, double lx, double ly)
{
	double rx = lx - v->current.x, ry = ly - v->current.y;
	int px = v->current.width - MM_PIN_SZ - MM_PIN_PAD;
	return rx >= px - 6 && rx <= px + MM_PIN_SZ + 6 && ry >= 0 && ry <= MM_PIN_PAD + MM_PIN_SZ + 6;
}

/* ---- snapping: drop a moved window near a screen edge/corner ---- */
#define MM_SNAP 30
static struct wlr_scene_rect *mm_prev;
static void mm_prev_hide(void)
{
	if (mm_prev) { wlr_scene_node_destroy(&mm_prev->node); mm_prev = NULL; }
}
/* returns edge mask (0 = no snap, 0xFF = maximize) and fills box with the target area */
static int mm_snap_for(struct view *v, double lx, double ly, struct wlr_box *box)
{
	struct wlr_box ua = output_usable_area_in_layout_coords(v->output);
	bool l = lx < ua.x + MM_SNAP, r = lx > ua.x + ua.width - MM_SNAP;
	bool t = ly < ua.y + MM_SNAP, b = ly > ua.y + ua.height - MM_SNAP;
	*box = ua;
	int e = 0;
	if (l) { e |= LAB_EDGE_LEFT; box->width = ua.width / 2; }
	if (r) { e |= LAB_EDGE_RIGHT; box->x = ua.x + ua.width / 2; box->width = ua.width / 2; }
	if (t) { e |= LAB_EDGE_TOP; box->height = ua.height / 2; }
	if (b) { e |= LAB_EDGE_BOTTOM; box->y = ua.y + ua.height / 2; box->height = ua.height / 2; }
	return e;
}
static void mm_prev_show(struct view *v, double lx, double ly)
{
	struct wlr_box box;
	int e = mm_snap_for(v, lx, ly, &box);
	if (!e) { mm_prev_hide(); return; }
	static const float c[4] = {0.30f, 0.19f, 0.06f, 0.35f};
	if (!mm_prev) mm_prev = lab_wlr_scene_rect_create(server.workspace_tree, 1, 1, c);
	wlr_scene_node_set_position(&mm_prev->node, box.x, box.y);
	wlr_scene_rect_set_size(mm_prev, box.width, box.height);
	wlr_scene_node_raise_to_top(&mm_prev->node);
}

/* ---- wobbly windows: the window is drawn as horizontal strips that swing on a chain of springs ---- */
#include <wlr/types/wlr_xdg_shell.h>
#include <wlr/types/wlr_compositor.h>
#define WN 20
struct mm_wob {
	struct view *view; bool used; bool init, on;
	struct wl_listener destroy;
	float ox[WN], vx[WN];
	float oy[WN + 1], vy[WN + 1];
	int px, py, py0;
	struct wlr_scene_tree *tree;
	struct wlr_scene_buffer *sb[WN];
};
static struct mm_wob mm_wobs[48];
static void mm_wob_destroy(struct wl_listener *l, void *d)
{
	struct mm_wob *w = wl_container_of(l, w, destroy);
	wl_list_remove(&w->destroy.link);
	memset(w, 0, sizeof(*w));
}
static struct mm_wob *mm_wob_get(struct view *v)
{
	struct mm_wob *f = NULL;
	for (int i = 0; i < 48; i++) {
		if (mm_wobs[i].used && mm_wobs[i].view == v) return &mm_wobs[i];
		if (!mm_wobs[i].used && !f) f = &mm_wobs[i];
	}
	if (!f) return NULL;
	memset(f, 0, sizeof(*f));
	f->used = true; f->view = v;
	f->destroy.notify = mm_wob_destroy;
	wl_signal_add(&v->events.destroy, &f->destroy);
	return f;
}
static void mm_wob_off(struct mm_wob *w)
{
	if (w->tree) { wlr_scene_node_destroy(&w->tree->node); w->tree = NULL; }
	if (w->on && w->view->content_tree) wlr_scene_node_set_enabled(&w->view->content_tree->node, true);
	w->on = false;
}
static void mm_wob_render(struct mm_wob *w)
{
	struct view *v = w->view;
	struct wlr_surface *surf = v->surface;
	if (!surf || !surf->buffer || !v->content_tree) return;
	int sw = surf->current.width, sh = surf->current.height;
	int bw = surf->current.buffer_width, bh = surf->current.buffer_height;
	if (sw <= 0 || sh <= 0 || bw <= 0 || bh <= 0) return;
	int ox = v->content_tree->node.x, oy = v->content_tree->node.y;
	struct wlr_xdg_surface *xs = wlr_xdg_surface_try_from_wlr_surface(surf);
	if (xs) { ox -= xs->geometry.x; oy -= xs->geometry.y; }
	if (!w->tree) {
		w->tree = wlr_scene_tree_create(v->scene_tree);
		for (int i = 0; i < WN; i++) w->sb[i] = wlr_scene_buffer_create(w->tree, &surf->buffer->base);
		wlr_scene_node_lower_to_bottom(&w->tree->node);
	}
	wlr_scene_node_set_enabled(&v->content_tree->node, false);
	w->on = true;
	for (int i = 0; i < WN; i++) {
		int y0 = i * sh / WN, y1 = (i + 1) * sh / WN;
		int by0 = i * bh / WN, by1 = (i + 1) * bh / WN;
		struct wlr_fbox src = { 0, by0, bw, by1 - by0 };
		wlr_scene_buffer_set_buffer(w->sb[i], &surf->buffer->base);
		wlr_scene_buffer_set_source_box(w->sb[i], &src);
		int ty0 = y0 + (int)lroundf(w->oy[i]), ty1 = y1 + (int)lroundf(w->oy[i + 1]);
		if (ty1 <= ty0) ty1 = ty0 + 1;
		wlr_scene_buffer_set_dest_size(w->sb[i], sw, ty1 - ty0);
		wlr_scene_node_set_position(&w->sb[i]->node, ox + (int)lroundf(w->ox[i]), oy + ty0);
	}
}
/* one animation step for every window; returns true while anything is still swinging */
static bool mm_wob_step(void)
{
	bool any = false;
	if (access("/etc/vegas-phone/no-wobble", F_OK) == 0) return false; /* kill switch while the effect is being debugged */
	struct view *v;
	wl_list_for_each(v, &server.views, link) {
		if (!v->mapped || !v->scene_tree) continue;
		struct mm_wob *w = mm_wob_get(v);
		if (!w) continue;
		if (!w->init) { w->px = v->current.x; w->py = v->current.y; w->py0 = v->current.y; w->init = true; }
		double dx = mm_on ? (v->current.x - w->px) : 0;
		w->px = v->current.x; w->py = v->current.y;
		if (dx > 120) dx = 120;
		if (dx < -120) dx = -120;
		for (int i = 0; i < WN; i++) w->ox[i] -= dx * 0.6 * (0.15 + 0.85 * i / (WN - 1));
		float mx = 0, mv = 0;
		for (int i = 0; i < WN; i++) {
			float prev = i ? w->ox[i - 1] : 0, next = i < WN - 1 ? w->ox[i + 1] : w->ox[i];
			float a = -0.06f * w->ox[i] + 0.08f * (prev - w->ox[i]) + 0.08f * (next - w->ox[i]);
			w->vx[i] = (w->vx[i] + a) * 0.85f;
			w->ox[i] += w->vx[i];
			if (w->ox[i] > 28) { w->ox[i] = 28; w->vx[i] = 0; }
			if (w->ox[i] < -28) { w->ox[i] = -28; w->vx[i] = 0; }
			if (fabsf(w->ox[i]) > mx) mx = fabsf(w->ox[i]);
			if (fabsf(w->vx[i]) > mv) mv = fabsf(w->vx[i]);
		}
		double dy = mm_on ? (v->current.y - w->py0) : 0;
		w->py0 = v->current.y;
		if (dy > 120) dy = 120;
		if (dy < -120) dy = -120;
		for (int i = 1; i <= WN; i++) w->oy[i] -= dy * 0.5 * ((float)i / WN);
		for (int i = 1; i <= WN; i++) {
			float prev = w->oy[i - 1], next = i < WN ? w->oy[i + 1] : w->oy[i];
			float a = -0.06f * w->oy[i] + 0.08f * (prev - w->oy[i]) + 0.08f * (next - w->oy[i]);
			w->vy[i] = (w->vy[i] + a) * 0.85f;
			w->oy[i] += w->vy[i];
			if (w->oy[i] > 22) { w->oy[i] = 22; w->vy[i] = 0; }
			if (w->oy[i] < -22) { w->oy[i] = -22; w->vy[i] = 0; }
			if (fabsf(w->oy[i]) > mx) mx = fabsf(w->oy[i]);
			if (fabsf(w->vy[i]) > mv) mv = fabsf(w->vy[i]);
		}
		if (mx > 0.4f || mv > 0.08f) { mm_wob_render(w); any = true; }
		else if (w->on || w->tree) {
			for (int i = 0; i < WN; i++) w->ox[i] = w->vx[i] = 0;
			for (int i = 0; i <= WN; i++) w->oy[i] = w->vy[i] = 0;
			mm_wob_off(w);
		}
	}
	return any;
}
/* returns true when the touch was taken by move mode */
static bool mm_down(struct seat *seat, struct wlr_touch_down_event *ev)
{
	if (!mm_on) return false;
	double lx, ly, xo, yo;
	wlr_cursor_absolute_to_layout_coords(seat->cursor, &ev->touch->base, ev->x, ev->y, &lx, &ly);
	if (mm.active) {
		if (mm.pinch) { if (mm_nsw < 10) mm_sw[mm_nsw++] = ev->touch_id; return true; }
		struct view *pv = mm.view;
		mm.pinch = true; mm.moved = true; mm.id2 = ev->touch_id;
		mm.p1x = mm.lx ? mm.lx : mm.sx; mm.p1y = mm.ly ? mm.ly : mm.sy;
		mm.p2x = lx; mm.p2y = ly;
		mm.d0 = hypot(mm.p2x - mm.p1x, mm.p2y - mm.p1y);
		if (mm.d0 < 40) mm.d0 = 40;
		if (pv->maximized != VIEW_AXIS_NONE) {
			mm_unmax(pv);
			mm.start = pv->natural_geometry;
		} else {
			mm.start = pv->current;
		}
		mm.ex_l = mm.ex_r = mm.ex_t = mm.ex_b = 0;
		mm_prev_hide();
		return true;
	}
	struct wlr_surface *surf = touch_get_coords(seat, ev->touch, ev->x, ev->y, &xo, &yo);
	struct view *v = surf ? view_from_wlr_surface(surf) : NULL;
	if (!v) {
		struct wlr_layer_surface_v1 *ls = surf ? wlr_layer_surface_v1_try_from_wlr_surface(surf) : NULL;
		if (ls && ls->namespace && !strcmp(ls->namespace, "waybar")) return false;
		if (mm_nsw < 10) mm_sw[mm_nsw++] = ev->touch_id;
		return true; /* home screen, edge-swipe catchers, quick menu: ignored in move mode */
	}
	view_move_to_front(v); /* raise only: focusing would pop up the on-screen keyboard */
	if (mm_close_hit(v, lx, ly)) {
		view_close(v);
		return true;
	}
	if (mm_pin_hit(v, lx, ly)) {
		view_toggle_always_on_top(v);
		mm_ov_draw(v);
		return true;
	}
	mm.active = true; mm.moved = false; mm.pinch = false; mm.pend = false; mm.last_cfg = 0; mm.lx = 0; mm.ly = 0; mm.id = ev->touch_id; mm.view = v;
	mm.sx = lx; mm.sy = ly; mm.start = v->current; mm.t_down = ev->time_msec;
	mm.was_max = v->maximized != VIEW_AXIS_NONE;
	double rx = lx - v->current.x, ry = ly - v->current.y;
	bool e = !mm.was_max && !v->fullscreen;
	mm.ex_l = e && rx < MM_EDGE; mm.ex_r = e && rx > v->current.width - MM_EDGE;
	mm.ex_t = e && ry < MM_EDGE; mm.ex_b = e && ry > v->current.height - MM_EDGE;
	return true;
}
static bool mm_motion(struct seat *seat, struct wlr_touch_motion_event *ev)
{
	if (mm_swallowed(ev->touch_id, false)) return true;
	if (mm.active && mm.pinch && (ev->touch_id == mm.id || ev->touch_id == mm.id2)) {
		double px, py;
		wlr_cursor_absolute_to_layout_coords(seat->cursor, &ev->touch->base, ev->x, ev->y, &px, &py);
		if (ev->touch_id == mm.id) { mm.p1x = px; mm.p1y = py; } else { mm.p2x = px; mm.p2y = py; }
		double d = hypot(mm.p2x - mm.p1x, mm.p2y - mm.p1y), k = d / mm.d0;
		struct view *pv = mm.view;
		struct wlr_box ua = output_usable_area_in_layout_coords(pv->output);
		double cx = mm.start.x + mm.start.width / 2.0, cy = mm.start.y + mm.start.height / 2.0;
		double nw = mm.start.width * k, nh = mm.start.height * k;
		if (nw < MM_MINW) { nh = nh * MM_MINW / nw; nw = MM_MINW; }
		if (nh < MM_MINH) { nw = nw * MM_MINH / nh; nh = MM_MINH; }
		if (nw > ua.width) { nh = nh * ua.width / nw; nw = ua.width; }
		if (nh > ua.height) { nw = nw * ua.height / nh; nh = ua.height; }
		struct wlr_box g = { .x = cx - nw / 2, .y = cy - nh / 2, .width = nw, .height = nh };
		if (g.x < ua.x) g.x = ua.x;
		if (g.y < ua.y) g.y = ua.y;
		if (g.x + g.width > ua.x + ua.width) g.x = ua.x + ua.width - g.width;
		if (g.y + g.height > ua.y + ua.height) g.y = ua.y + ua.height - g.height;
		mm.pg = g; mm.pend = true;
		if (ev->time_msec - mm.last_cfg >= 50) {
			mm.last_cfg = ev->time_msec; mm.pend = false;
			view_move_resize(pv, g);
			mm_ov_draw(pv);
		}
		return true;
	}
	if (!mm.active || ev->touch_id != mm.id) return false;
	double lx, ly;
	wlr_cursor_absolute_to_layout_coords(seat->cursor, &ev->touch->base, ev->x, ev->y, &lx, &ly);
	double dx = lx - mm.sx, dy = ly - mm.sy;
	mm.lx = lx; mm.ly = ly;
	struct view *v = mm.view;
	if (!mm.moved && dx * dx + dy * dy < 36) return true;
	struct wlr_box ua = output_usable_area_in_layout_coords(v->output);
	if (!mm.moved) {
		mm.moved = true;
		if (mm.was_max) {
			mm_unmax(v);
			struct wlr_box g = v->natural_geometry;
			mm.start.width = g.width; mm.start.height = g.height;
			mm.start.x = lx - g.width / 2; mm.start.y = ly - 20;
			mm.sx = lx; mm.sy = ly; dx = dy = 0;
		}
	}
	struct wlr_box g = mm.start;
	if (!(mm.ex_l || mm.ex_r || mm.ex_t || mm.ex_b)) {
		g.x += dx; g.y += dy;
		if (g.x < ua.x - g.width + 90) g.x = ua.x - g.width + 90;
		if (g.x > ua.x + ua.width - 90) g.x = ua.x + ua.width - 90;
		if (g.y < ua.y) g.y = ua.y;
		if (g.y > ua.y + ua.height - 60) g.y = ua.y + ua.height - 60;
	} else {
		int x1 = g.x, y1 = g.y, x2 = g.x + g.width, y2 = g.y + g.height;
		if (mm.ex_l) { x1 += dx; if (x1 > x2 - MM_MINW) x1 = x2 - MM_MINW; if (x1 < ua.x) x1 = ua.x; }
		if (mm.ex_r) { x2 += dx; if (x2 < x1 + MM_MINW) x2 = x1 + MM_MINW; if (x2 > ua.x + ua.width) x2 = ua.x + ua.width; }
		if (mm.ex_t) { y1 += dy; if (y1 > y2 - MM_MINH) y1 = y2 - MM_MINH; if (y1 < ua.y) y1 = ua.y; }
		if (mm.ex_b) { y2 += dy; if (y2 < y1 + MM_MINH) y2 = y1 + MM_MINH; if (y2 > ua.y + ua.height) y2 = ua.y + ua.height; }
		g.x = x1; g.y = y1; g.width = x2 - x1; g.height = y2 - y1;
	}
	if (mm.ex_l || mm.ex_r || mm.ex_t || mm.ex_b) {
		mm.pg = g; mm.pend = true;
		if (ev->time_msec - mm.last_cfg >= 40) {
			mm.last_cfg = ev->time_msec; mm.pend = false;
			view_move_resize(v, g);
			mm_ov_draw(v);
		}
	} else {
		view_move(v, g.x, g.y);
		mm_prev_show(v, lx, ly);
	}
	return true;
}
static bool mm_up(struct wlr_touch_up_event *ev)
{
	if (mm_swallowed(ev->touch_id, true)) return true;
	if (mm.active && mm.pinch && (ev->touch_id == mm.id || ev->touch_id == mm.id2)) {
		if (mm.pend) { view_move_resize(mm.view, mm.pg); mm_ov_draw(mm.view); mm.pend = false; }
		int32_t other = ev->touch_id == mm.id ? mm.id2 : mm.id;
		if (mm_nsw < 10) mm_sw[mm_nsw++] = other; /* ignore the finger still down */
		mm.active = false; mm.pinch = false;
		return true;
	}
	if (!mm.active || ev->touch_id != mm.id) return false;
	struct view *v = mm.view;
	if (mm.pend) { view_move_resize(v, mm.pg); mm_ov_draw(v); mm.pend = false; }
	mm.active = false;
	mm_prev_hide();
	if (mm.moved && !(mm.ex_l || mm.ex_r || mm.ex_t || mm.ex_b)) {
		struct wlr_box sb;
		int e = mm_snap_for(v, mm.lx, mm.ly, &sb);
		if (e == 0xFF) view_maximize(v, VIEW_AXIS_BOTH);
		else if (e) view_snap_to_edge(v, (enum lab_edge)e, false, false);
		mm_ov_draw(v);
	}
	if (!mm.moved && ev->time_msec - mm.t_down < 350) {
		if (mm_last.view == v && ev->time_msec - mm_last.t < 380) {
			view_toggle_maximize(v, VIEW_AXIS_BOTH);
			mm_ov_draw(v);
			mm_last.view = NULL;
		} else {
			mm_last.view = v; mm_last.t = ev->time_msec;
		}
	}
	return true;
}

static void
handle_touch_motion(struct wl_listener *listener, void *data)
{
	struct seat *seat = wl_container_of(listener, seat, touch_motion);
	struct wlr_touch_motion_event *event = data;

	idle_manager_notify_activity(seat->wlr_seat);
	if (mm_motion(seat, event)) {
		return;
	}

	int touch_point_count = wl_list_length(&seat->touch_points);

	/* Find existing touch point to determine initial offsets to subtract */
	struct touch_point *touch_point;
	wl_list_for_each(touch_point, &seat->touch_points, link) {
		if (touch_point->touch_id == event->touch_id) {
			if (touch_point->surface) {
				/* Convert coordinates: first [0, 1] => layout */
				double lx, ly;
				wlr_cursor_absolute_to_layout_coords(seat->cursor,
					&event->touch->base, event->x, event->y, &lx, &ly);

				/* Apply offsets to get surface coords before reporting event */
				double sx = lx - touch_point->x_offset;
				double sy = ly - touch_point->y_offset;

				if (touch_point_count == 1) {
					wlr_cursor_warp_absolute(seat->cursor, &event->touch->base,
						event->x, event->y);
				}
				wlr_seat_touch_notify_motion(seat->wlr_seat, event->time_msec,
					event->touch_id, sx, sy);
			} else {
				if (touch_point_count == 1) {
					cursor_emulate_move_absolute(seat, &event->touch->base,
						event->x, event->y, event->time_msec);
				}
			}
			return;
		}
	}
}

static void
handle_touch_frame(struct wl_listener *listener, void *data)
{
	struct seat *seat = wl_container_of(listener, seat, touch_frame);

	wlr_seat_touch_notify_frame(seat->wlr_seat);
}

static void
handle_touch_down(struct wl_listener *listener, void *data)
{
	struct seat *seat = wl_container_of(listener, seat, touch_down);
	struct wlr_touch_down_event *event = data;

	idle_manager_notify_activity(seat->wlr_seat);
	if (mm_down(seat, event)) {
		return;
	}

	/* Compute layout => surface offset and save for this touch point */
	struct touch_point *touch_point = znew(*touch_point);
	double x_offset = 0.0, y_offset = 0.0;
	touch_point->surface = touch_get_coords(seat, event->touch,
			event->x, event->y, &x_offset, &y_offset);
	touch_point->touch_id = event->touch_id;
	touch_point->x_offset = x_offset;
	touch_point->y_offset = y_offset;

	wl_list_insert(&seat->touch_points, &touch_point->link);
	int touch_point_count = wl_list_length(&seat->touch_points);

	/* hide the cursor when starting touch input */
	cursor_set_visible(seat, /* visible */ false);

	if (touch_point->surface) {
		struct wlr_layer_surface_v1 *osk =
			wlr_layer_surface_v1_try_from_wlr_surface(touch_point->surface);
		if (!(osk && osk->namespace && !strcmp(osk->namespace, "osk"))) {
			seat_pointer_end_grab(seat, touch_point->surface);
		}
		/* Clear focus to not interfere with touch input */
		wlr_seat_pointer_notify_clear_focus(seat->wlr_seat);

		/* Convert coordinates: first [0, 1] => layout */
		double lx, ly;
		wlr_cursor_absolute_to_layout_coords(seat->cursor,
			&event->touch->base, event->x, event->y, &lx, &ly);

		/* Apply offsets to get surface coords before reporting event */
		double sx = lx - x_offset;
		double sy = ly - y_offset;

		struct view *view = view_from_wlr_surface(touch_point->surface);
		struct mousebind *mousebind;
		wl_list_for_each(mousebind, &rc.mousebinds, link) {
			if (mousebind->mouse_event == MOUSE_ACTION_PRESS
					&& mousebind->button == BTN_LEFT
					&& mousebind->context == LAB_NODE_CLIENT) {
				actions_run(view, &mousebind->actions, NULL);
			}
		}

		if (touch_point_count == 1) {
			wlr_cursor_warp_absolute(seat->cursor, &event->touch->base,
				event->x, event->y);
		}
		wlr_seat_touch_notify_down(seat->wlr_seat, touch_point->surface,
			event->time_msec, event->touch_id, sx, sy);
	} else {
		if (touch_point_count == 1) {
			cursor_emulate_move_absolute(seat, &event->touch->base,
				event->x, event->y, event->time_msec);
		}
		cursor_emulate_button(seat, BTN_LEFT, WL_POINTER_BUTTON_STATE_PRESSED,
			event->time_msec);
	}
}

static void
handle_touch_up(struct wl_listener *listener, void *data)
{
	struct seat *seat = wl_container_of(listener, seat, touch_up);
	struct wlr_touch_up_event *event = data;

	idle_manager_notify_activity(seat->wlr_seat);
	if (mm_up(event)) {
		return;
	}

	/* Remove the touch point from the seat */
	struct touch_point *touch_point, *tmp;
	wl_list_for_each_safe(touch_point, tmp, &seat->touch_points, link) {
		if (touch_point->touch_id == event->touch_id) {
			if (touch_point->surface) {
				wlr_seat_touch_notify_up(seat->wlr_seat, event->time_msec,
					event->touch_id);
			} else {
				cursor_emulate_button(seat, BTN_LEFT,
					WL_POINTER_BUTTON_STATE_RELEASED, event->time_msec);
				ssd_update_hovered_button(NULL);
			}
			wl_list_remove(&touch_point->link);
			zfree(touch_point);
			break;
		}
	}
}

void
touch_init(struct seat *seat)
{
	CONNECT_SIGNAL(seat->cursor, seat, touch_down);
	CONNECT_SIGNAL(seat->cursor, seat, touch_up);
	CONNECT_SIGNAL(seat->cursor, seat, touch_motion);
	CONNECT_SIGNAL(seat->cursor, seat, touch_frame);
}

void
touch_finish(struct seat *seat)
{
	wl_list_remove(&seat->touch_down.link);
	wl_list_remove(&seat->touch_up.link);
	wl_list_remove(&seat->touch_motion.link);
	wl_list_remove(&seat->touch_frame.link);
}
