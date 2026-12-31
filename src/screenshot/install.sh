#!/bin/sh
# Run on the phone, as root, from a folder of the whole repository. Then restart the phone.
set -e
cd "$(dirname "$0")"
install -d /usr/local/lib/vegas-shot /usr/local/share/vegas-shot/icons /usr/local/lib/vegas-power
install -m 644 shot.py /usr/local/lib/vegas-shot/
install -m 644 icons/*.svg /usr/local/share/vegas-shot/icons/
install -m 755 vegas-shot-edit vegas-copy vegas-screenshot ../phone/vegas-messages ../vegas-gpu /usr/local/bin/
install -m 755 ../vegas-screend /usr/local/sbin/
install -m 644 ../vegas-powermenu.py /usr/local/lib/vegas-power/powermenu.py
sh ../volume-popup/install.sh
