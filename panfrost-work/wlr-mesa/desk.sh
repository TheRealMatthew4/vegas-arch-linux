#!/bin/sh
unset HYBRIS_LD_LIBRARY_PATH EGL_PLATFORM WLR_RENDERER LD_PRELOAD
export LD_LIBRARY_PATH=/usr/local/pad-mesa/lib WLR_BACKENDS=pad,libinput PAD_TRANSFORM=0 PAD_DUMP=/tmp/pf/dump.ppm
export WLR_NO_HARDWARE_CURSORS=1 WLR_SCENE_DISABLE_DIRECT_SCANOUT=1 XDG_SESSION_TYPE=wayland
exec /usr/bin/labwc -d -C /tmp/pf/labwc -s "sh /tmp/pf/start.sh"
