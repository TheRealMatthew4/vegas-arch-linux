#!/bin/bash
# aw.sh tap X Y | swipe X1 Y1 X2 Y2 [ms] | key N | shot NAME | text STR
D=/tmp/claude-1000/s/873827402382/scratchpad
case "$1" in
  tap) timeout 20 sudo -n waydroid shell -- input tap $2 $3 >/dev/null 2>&1;;
  swipe) timeout 20 sudo -n waydroid shell -- input swipe $2 $3 $4 $5 ${6:-300} >/dev/null 2>&1;;
  key) timeout 20 sudo -n waydroid shell -- input keyevent $2 >/dev/null 2>&1;;
  text) timeout 20 sudo -n waydroid shell -- input text "$2" >/dev/null 2>&1;;
  shot) timeout 30 sudo -n waydroid shell -- screencap -p > $D/$2.png 2>/dev/null;;
esac
