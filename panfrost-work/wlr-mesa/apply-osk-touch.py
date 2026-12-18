#!/usr/bin/env python3
# A touch on the on-screen keyboard (squeekboard, a layer surface of another client) must not end an
# xdg_popup grab: tapping a key would close the popover that holds the text field being typed into,
# and the keyboard would hide. Run after apply-pad.py on a pristine wlroots 0.20.2 tree.
import sys
p = sys.argv[1] + "/types/xdg_shell/wlr_xdg_popup.c"
s = open(p).read()
inc = '#include "types/wlr_xdg_shell.h"\n'
old = ("\tif (wl_resource_get_client(point->surface->resource) != popup_grab->client) {\n"
       "\t\txdg_popup_grab_end(grab->data);\n\t\treturn 0;\n\t}\n\n\treturn wlr_seat_touch_send_down(")
new = ("\tif (wl_resource_get_client(point->surface->resource) != popup_grab->client) {\n"
       "\t\tstruct wlr_layer_surface_v1 *osk = wlr_layer_surface_v1_try_from_wlr_surface(point->surface);\n"
       "\t\tif (osk != NULL && osk->namespace != NULL && (strcasecmp(osk->namespace, \"squeekboard\") == 0 ||\n"
       "\t\t\t\tstrcasecmp(osk->namespace, \"osk\") == 0)) {\n"
       "\t\t\treturn wlr_seat_touch_send_down(grab->seat, point->surface, time,\n"
       "\t\t\t\tpoint->touch_id, point->sx, point->sy);\n\t\t}\n"
       "\t\txdg_popup_grab_end(grab->data);\n\t\treturn 0;\n\t}\n\n\treturn wlr_seat_touch_send_down(")
assert s.count(old) == 1 and s.count(inc) == 1
s = s.replace(old, new).replace(inc, '#include <strings.h>\n#include <wlr/types/wlr_layer_shell_v1.h>\n' + inc)
open(p, "w").write(s)
