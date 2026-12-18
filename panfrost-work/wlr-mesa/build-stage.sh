#!/bin/sh
# Builds a second copy and stages it; does not touch /usr/local/pad-mesa (a desktop may be using it).
set -e
cd /root/wlr-mesa
rm -rf w2 stage && mkdir w2 && tar xzf wlroots-0.20.2.tar.gz -C w2
python3 -I apply-pad.py w2/wlroots-0.20.2
cd w2/wlroots-0.20.2
meson setup build --prefix=/usr/local/pad-mesa --buildtype=release -Dbackends=drm,libinput,x11 -Drenderers=gles2 \
  -Dallocators=gbm -Dexamples=false -Dxwayland=enabled -Dcolor-management=disabled -Dlibliftoff=disabled -Dsession=enabled
nice ninja -C build
DESTDIR=/root/wlr-mesa/stage ninja -C build install
