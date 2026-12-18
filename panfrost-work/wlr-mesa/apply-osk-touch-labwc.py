#!/usr/bin/env python3
# labwc 0.20.3: a touch on the on-screen keyboard (squeekboard, layer namespace "osk") must not end the
# xdg_popup grab, or tapping a key closes the popover holding the text field. Pair with apply-osk-touch.py (wlroots).
import sys
p = sys.argv[1] + "/src/input/touch.c"
s = open(p).read()
old = "\t\tseat_pointer_end_grab(seat, touch_point->surface);\n\t\t/* Clear focus to not interfere with touch input */"
new = ("\t\tstruct wlr_layer_surface_v1 *osk =\n\t\t\twlr_layer_surface_v1_try_from_wlr_surface(touch_point->surface);\n"
       "\t\tif (!(osk && osk->namespace && !strcmp(osk->namespace, \"osk\"))) {\n"
       "\t\t\tseat_pointer_end_grab(seat, touch_point->surface);\n\t\t}\n"
       "\t\t/* Clear focus to not interfere with touch input */")
assert s.count(old) == 1
s = s.replace(old, new)
inc = "#include <wlr/types/wlr_layer_shell_v1.h>\n"
if inc not in s:
    i = s.index("#include <wlr/")
    s = s[:i] + inc + s[i:]
if "#include <string.h>" not in s:
    s = "#include <string.h>\n" + s
open(p, "w").write(s)
