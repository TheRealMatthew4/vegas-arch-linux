#!/bin/sh
sleep 2
wlr-randr --output DSI-1 --scale 2
until [ -e /tmp/pf/go-hdos ]; do sleep 1; done
export MESA_GL_VERSION_OVERRIDE=4.3 MESA_GLSL_VERSION_OVERRIDE=430
export GALLIUM_HUD=fps GALLIUM_HUD_PERIOD=1 GALLIUM_HUD_DUMP_DIR=/tmp/pf/fps
if [ -e /tmp/pf/usevk ]; then export MESA_LOADER_DRIVER_OVERRIDE=zink VK_DRIVER_FILES=/usr/local/panvk/share/vulkan/icd.d/panfrost_icd.aarch64.json; fi
[ -s /tmp/pf/vkdebug ] && export PANVK_DEBUG=$(cat /tmp/pf/vkdebug)
exec sh /home/alarm/HDOS-Beta/run-beta.sh >/tmp/pf/hdos.log 2>&1
