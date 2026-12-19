#!/usr/bin/env python3
# Second part of move mode: orange outline on every window while the mode is on, plus a pin button
# (top-right) that toggles always-on-top. Run after apply-movemode-labwc.py.
import sys
p = sys.argv[1] + "/src/input/touch.c"
s = open(p).read()
code = r'''
/* ---- move mode overlay: outline + pin ---- */
#include "common/scene-helpers.h"
#define MM_PIN_SZ 38
#define MM_PIN_PAD 6
struct mm_ov { struct view *view; struct wlr_scene_tree *tree; struct wl_listener destroy; bool used; };
static struct mm_ov mm_ovs[48];
static struct wl_event_source *mm_timer;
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
static void mm_rect(struct wlr_scene_tree *t, int x, int y, int w, int h, const float c[4])
{
	struct wlr_scene_rect *r = lab_wlr_scene_rect_create(t, w, h, c);
	wlr_scene_node_set_position(&r->node, x, y);
}
static void mm_ov_draw(struct view *v)
{
	struct mm_ov *o = mm_ov_get(v);
	if (!o) return;
	mm_ov_clear(o);
	if (!mm_on || !v->mapped || !v->scene_tree || v->fullscreen) return;
	static const float orange[4] = {0.95f, 0.64f, 0.23f, 1.0f};
	static const float dark[4] = {0.10f, 0.12f, 0.16f, 0.92f};
	static const float white[4] = {1, 1, 1, 1};
	static const float ink[4] = {0.11f, 0.08f, 0.0f, 1.0f};
	int w = v->current.width, h = v->current.height, b = 3;
	o->tree = wlr_scene_tree_create(v->scene_tree);
	struct wlr_scene_tree *t = o->tree;
	mm_rect(t, 0, 0, w, b, orange); mm_rect(t, 0, h - b, w, b, orange);
	mm_rect(t, 0, 0, b, h, orange); mm_rect(t, w - b, 0, b, h, orange);
	bool pinned = v->layer == VIEW_LAYER_ALWAYS_ON_TOP;
	int px = w - MM_PIN_SZ - MM_PIN_PAD, py = MM_PIN_PAD;
	mm_rect(t, px, py, MM_PIN_SZ, MM_PIN_SZ, pinned ? orange : dark);
	const float *g = pinned ? ink : white;
	int cx = px + MM_PIN_SZ / 2;
	mm_rect(t, cx - 8, py + 7, 16, 5, g);   /* head */
	mm_rect(t, cx - 5, py + 12, 10, 10, g); /* body */
	mm_rect(t, cx - 10, py + 21, 20, 3, g); /* base plate */
	mm_rect(t, cx - 1, py + 24, 3, 8, g);   /* needle */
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
	if (mm_on) {
		mm_ov_all();
		wl_event_source_timer_update(mm_timer, 200);
	}
	return 0;
}
static bool mm_pin_hit(struct view *v, double lx, double ly)
{
	double rx = lx - v->current.x, ry = ly - v->current.y;
	int px = v->current.width - MM_PIN_SZ - MM_PIN_PAD;
	return rx >= px - 6 && rx <= px + MM_PIN_SZ + 6 && ry >= 0 && ry <= MM_PIN_PAD + MM_PIN_SZ + 6;
}
'''
a = "/* returns true when the touch was taken by move mode */"
assert s.count(a) == 1
s = s.replace(a, code + a)
# toggle: draw/clear and start timer
a = "\tmm.active = false;\n\tmm_flag();\n}"
assert s.count(a) == 1
s = s.replace(a, "\tmm.active = false;\n\tmm_flag();\n\tmm_ov_all();\n\tif (mm_on) {\n\t\tif (!mm_timer) mm_timer = wl_event_loop_add_timer(server.wl_event_loop, mm_timer_cb, NULL);\n\t\twl_event_source_timer_update(mm_timer, 200);\n\t}\n}")
# pin hit in mm_down, right after focus
a = "\tdesktop_focus_view(v, true);\n\tmm.active = true;"
assert s.count(a) == 1
s = s.replace(a, "\tdesktop_focus_view(v, true);\n\tif (mm_pin_hit(v, lx, ly)) {\n\t\tview_toggle_always_on_top(v);\n\t\tmm_ov_draw(v);\n\t\treturn true;\n\t}\n\tmm.active = true;")
# redraw after a move/resize
a = "\tview_move_resize(v, g);\n\treturn true;"
assert s.count(a) == 1
s = s.replace(a, "\tview_move_resize(v, g);\n\tmm_ov_draw(v);\n\treturn true;")
a = "\t\t\tview_toggle_maximize(v, VIEW_AXIS_BOTH);\n"
assert s.count(a) == 1
s = s.replace(a, a + "\t\t\tmm_ov_draw(v);\n")
# the new helpers use server.views: needs prototype-order; ensure labwc.h included (it is)
s = s.replace("void move_mode_toggle(void)", "void move_mode_toggle(void);\nvoid move_mode_toggle(void)", 1)
open(p, "w").write(s)
print("overlay patched")
