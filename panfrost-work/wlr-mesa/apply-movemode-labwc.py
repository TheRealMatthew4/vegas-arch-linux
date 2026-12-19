#!/usr/bin/env python3
# labwc 0.20.3: "move mode". While on, touches that land on a window never reach the client:
# drag inside = move, drag near an edge/corner = resize, double-tap = maximize/restore.
# Toggled by the new ToggleMoveMode action. State is mirrored to $XDG_RUNTIME_DIR/vegas-move-mode.
import sys
root = sys.argv[1]
# ---- touch.c ----
p = root + "/src/input/touch.c"
s = open(p).read()
helpers = r'''
/* ---- vegas move mode ---- */
#include <stdio.h>
#include <unistd.h>
#include <stdlib.h>
#include <time.h>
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
void move_mode_toggle(void)
{
	mm_on = !mm_on;
	mm.active = false;
	mm_flag();
}
static void mm_unmax(struct view *v)
{
	if (v->maximized != VIEW_AXIS_NONE) view_maximize(v, VIEW_AXIS_NONE);
}
/* returns true when the touch was taken by move mode */
static bool mm_down(struct seat *seat, struct wlr_touch_down_event *ev)
{
	if (!mm_on || mm.active) return false;
	double lx, ly, xo, yo;
	wlr_cursor_absolute_to_layout_coords(seat->cursor, &ev->touch->base, ev->x, ev->y, &lx, &ly);
	struct wlr_surface *surf = touch_get_coords(seat, ev->touch, ev->x, ev->y, &xo, &yo);
	if (!surf) return false;
	struct view *v = view_from_wlr_surface(surf);
	if (!v) return false;
	desktop_focus_view(v, true);
	mm.active = true; mm.moved = false; mm.id = ev->touch_id; mm.view = v;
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
	if (!mm.active || ev->touch_id != mm.id) return false;
	double lx, ly;
	wlr_cursor_absolute_to_layout_coords(seat->cursor, &ev->touch->base, ev->x, ev->y, &lx, &ly);
	double dx = lx - mm.sx, dy = ly - mm.sy;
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
	view_move_resize(v, g);
	return true;
}
static bool mm_up(struct wlr_touch_up_event *ev)
{
	if (!mm.active || ev->touch_id != mm.id) return false;
	struct view *v = mm.view;
	mm.active = false;
	if (!mm.moved && ev->time_msec - mm.t_down < 350) {
		if (mm_last.view == v && ev->time_msec - mm_last.t < 380) {
			view_toggle_maximize(v, VIEW_AXIS_BOTH);
			mm_last.view = NULL;
		} else {
			mm_last.view = v; mm_last.t = ev->time_msec;
		}
	}
	return true;
}
'''
anchor = "static void\nhandle_touch_motion("
assert s.count(anchor) == 1
s = s.replace(anchor, helpers + "\n" + anchor)
a = "\tidle_manager_notify_activity(seat->wlr_seat);\n\n\tint touch_point_count = wl_list_length(&seat->touch_points);\n\n\t/* Find existing"
assert s.count(a) == 1
s = s.replace(a, "\tidle_manager_notify_activity(seat->wlr_seat);\n\tif (mm_motion(seat, event)) {\n\t\treturn;\n\t}\n\n\tint touch_point_count = wl_list_length(&seat->touch_points);\n\n\t/* Find existing")
a = "\tidle_manager_notify_activity(seat->wlr_seat);\n\n\t/* Compute layout => surface offset"
assert s.count(a) == 1
s = s.replace(a, "\tidle_manager_notify_activity(seat->wlr_seat);\n\tif (mm_down(seat, event)) {\n\t\treturn;\n\t}\n\n\t/* Compute layout => surface offset")
a = "\tidle_manager_notify_activity(seat->wlr_seat);\n\n\t/* Remove the touch point"
assert s.count(a) == 1
s = s.replace(a, "\tidle_manager_notify_activity(seat->wlr_seat);\n\tif (mm_up(event)) {\n\t\treturn;\n\t}\n\n\t/* Remove the touch point")
open(p, "w").write(s)
# ---- action.c ----
p = root + "/src/action.c"
s = open(p).read()
a = '\tX(TOGGLE_ALWAYS_ON_TOP, "ToggleAlwaysOnTop") \\\n'
assert s.count(a) == 1
s = s.replace(a, a + '\tX(TOGGLE_MOVE_MODE, "ToggleMoveMode") \\\n')
a = "\tcase ACTION_TYPE_TOGGLE_ALWAYS_ON_TOP:\n\t\tif (view) {"
assert s.count(a) == 1
s = s.replace(a, "\tcase ACTION_TYPE_TOGGLE_MOVE_MODE:\n\t\tmove_mode_toggle();\n\t\tbreak;\n" + a)
s = s.replace('#include "action.h"\n', '#include "action.h"\nextern void move_mode_toggle(void);\n', 1)
open(p, "w").write(s)
print("patched")
