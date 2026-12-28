#!/bin/sh
# SPDX-License-Identifier: MIT
# Run on the phone, as root, from this folder, after ../charge-guard/install.sh. Read README.md first.
set -e
install -m 755 vegas-pump /usr/local/sbin/
install -m 644 phone-fast-charge.service /etc/systemd/system/
systemctl daemon-reload
systemctl enable --now phone-fast-charge
