#!/bin/sh
# Run on the phone, as root.
set -e
cd "$(dirname "$0")"
install -d /usr/local/share/vegas-settings/icons
install -m 644 icons/*.svg /usr/local/share/vegas-settings/icons/
install -m 755 vegas-settings /usr/local/bin/
install -m 644 ../../phone/usr/local/share/applications/vegas-settings.desktop /usr/local/share/applications/
