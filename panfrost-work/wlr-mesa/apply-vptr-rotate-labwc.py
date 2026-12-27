#!/usr/bin/env python3
# Keep a remote (virtual) mouse on its screen when that screen rotates. labwc maps pointers to outputs again
# from their output name, which a virtual pointer did not have, so with wayvnc the mouse landed a quarter turn
# off after rotating. labwc 0.20.3: apply-vptr-rotate-labwc.py <labwc source dir>
import sys
p = sys.argv[1] + "/src/seat.c"
s = open(p).read()
old = """	if (event->suggested_output) {
		wlr_cursor_map_input_to_output(seat->cursor, device,
			event->suggested_output);
	}
"""
new = """	if (event->suggested_output) {
		/*
		 * Keep the name: outputs are mapped again from it when the layout changes (rotation).
		 * Without it the pointer lost its output and no longer followed the screen's rotation.
		 */
		free(pointer->pointer.output_name);
		pointer->pointer.output_name = xstrdup(event->suggested_output->name);
		map_pointer_to_output(seat, device);
	}
"""
assert s.count(old) == 1, "seat.c does not look as expected"
open(p, "w").write(s.replace(old, new))
