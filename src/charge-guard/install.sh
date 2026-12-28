#!/bin/sh
# SPDX-License-Identifier: MIT
# Run on the phone, as root, from this folder. Needs the mt6835-linux-7.4 kernel from 2026-12-28 (4.5 V) or later.
set -e
install -m 755 vegas-charge-guard vegas-charge-limit /usr/local/sbin/
install -m 644 vegas-charge-guard.service /etc/systemd/system/
# lets the Settings switch change the limit; "alarm" is the phone's user
echo 'alarm ALL=(root) NOPASSWD: /usr/local/sbin/vegas-charge-limit' > /etc/sudoers.d/vegas-charge-limit
chmod 440 /etc/sudoers.d/vegas-charge-limit
systemctl daemon-reload
systemctl enable vegas-charge-guard
systemctl restart vegas-charge-guard
