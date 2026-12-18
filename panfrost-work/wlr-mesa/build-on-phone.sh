#!/bin/sh
# Builds into /root/wlr-mesa and installs to /usr/local/pad-mesa. /usr/local/pad is not touched.
set -e
cd /root/wlr-mesa
rm -rf wlroots-0.20.2 && tar xzf wlroots-0.20.2.tar.gz
python3 -I apply-pad.py wlroots-0.20.2
cd wlroots-0.20.2
meson setup build --prefix=/usr/local/pad-mesa --buildtype=release -Dbackends=drm,libinput,x11 -Drenderers=gles2 \
  -Dallocators=gbm -Dexamples=false -Dxwayland=enabled -Dcolor-management=disabled -Dlibliftoff=disabled -Dsession=enabled
nice ninja -C build
ninja -C build install
