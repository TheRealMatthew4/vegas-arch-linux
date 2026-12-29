#!/bin/sh
# Run on the phone, as root, from this folder. Uses vegas-vibrate and the app switcher's wlwin.py (src/switcher).
set -e
install -d /usr/local/lib/vegas-force-close
install -m 755 phone-force-close.py /usr/local/lib/vegas-force-close/
install -m 644 front.py /usr/local/lib/vegas-force-close/
install -m 644 phone-force-close.service /etc/systemd/system/
systemctl daemon-reload
systemctl enable -q phone-force-close
systemctl restart phone-force-close
