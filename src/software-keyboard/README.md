# On-screen keyboard in GNOME Software

GNOME Software lets you type on any page to search. For that its hidden search box keeps listening, so the on-screen keyboard opens on every page. `no-key-capture.c` is preloaded into Software only and switches that off; the keyboard still opens when you tap search.

Build on the phone or with an aarch64 cross compiler:

    cc -O2 -shared -fPIC -o no-key-capture.so no-key-capture.c

Copy the result to `/usr/local/lib/vegas-software/`. `phone/etc/systemd/user/gnome-software.service.d/keyboard.conf` and the `org.gnome.Software.desktop` in `phone/usr/local/share/applications` load it. Then run `systemctl --user daemon-reload` and `systemctl --user restart gnome-software`.
