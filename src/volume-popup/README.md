# Volume pop-up

Shows a speaker and 16 bars near the top of the screen when you press the volume buttons. Touches go through it.

`vegas-volume up|down|mute` is what the buttons call (see `phone/etc/xdg/labwc/rc.xml`); `vegas-osd` changes the volume and draws. If it is not running, the buttons still work, without the picture. `./install.sh` as root on the phone; `vegas-ui-mode` starts it with the desktop. Needs `gtk4-layer-shell`, PyGObject, `python-cairo` and `wpctl`.
