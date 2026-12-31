#!/bin/sh
# Run on the phone, as root. Then sign in again, or run as the phone's user:
#   systemctl --user daemon-reload; systemctl --user restart vegas-osd; labwc --reconfigure
set -e
cd "$(dirname "$0")"
install -m 755 vegas-osd vegas-volume /usr/local/bin/
install -m 644 vegas-osd.service /etc/systemd/user/
