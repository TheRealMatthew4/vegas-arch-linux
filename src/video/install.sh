#!/bin/sh
# SPDX-License-Identifier: MIT
# Copyright (c) 2026 TheRealMatthew4
# Run on the phone, from this folder:  ./install.sh <folder with the built .ko files>
set -e
[ -d "$1" ] || { echo "usage: $0 <module folder>"; exit 1; }
k=$(uname -r)
mkdir -p /usr/lib/modules/$k/extra
for f in "$1"/*.ko; do install -m644 "$f" /usr/lib/modules/$k/extra/; done
install -m755 vegas-video /usr/local/sbin/
install -m644 video-decoder.service /etc/systemd/system/
install -m644 vegas-video.conf /etc/modprobe.d/
depmod $k
systemctl daemon-reload
systemctl enable video-decoder.service
cp -n /usr/local/bin/firefox-gpu /root/firefox-gpu.before-video || true
cp -n /usr/lib/firefox/archpad.cfg /root/archpad.cfg.before-video || true
grep -q vegas-ffmpeg /usr/local/bin/firefox-gpu || sed -i '/^FF=\/usr\/lib\/firefox\/firefox-hybris/i\
# Hardware video decoding: a libavcodec that hands Firefox the decoder'"'"'s frames directly\
if [ -e /usr/local/lib/vegas-ffmpeg/libavcodec.so.63 ]; then\
  export LD_LIBRARY_PATH=/usr/local/lib/vegas-ffmpeg${LD_LIBRARY_PATH:+:$LD_LIBRARY_PATH} VEGAS_V4L2=1\
fi' /usr/local/bin/firefox-gpu
grep -q VEGAS_V4L2 /usr/lib/firefox/archpad.cfg || cat >> /usr/lib/firefox/archpad.cfg <<'P'
// Hardware video decoding (set by firefox-gpu)
if (getenv("VEGAS_V4L2") == "1") {
  defaultPref("media.hardware-video-decoding.enabled", true);
  defaultPref("media.hardware-video-decoding.force-enabled", true);
  defaultPref("media.ffmpeg.v4l2.enabled", true);
  // only H.264 and HEVC are decoded in hardware here, so make sites such as YouTube send H.264
  defaultPref("media.mediasource.webm.enabled", false);
  defaultPref("media.av1.enabled", false);
  defaultPref("media.mediasource.vp9.enabled", false);
}
P
bash -n /usr/local/bin/firefox-gpu
sync
echo installed
