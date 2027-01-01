#!/bin/sh
# SPDX-License-Identifier: MIT
# Run on the phone, as root, from this folder.
set -e
install -m 755 vegas-battery-guard /usr/local/sbin/
install -m 755 ../sleep/vegas-sleep /usr/local/sbin/
install -m 644 phone-battery-guard.service /etc/systemd/system/
install -D -m 644 upower-50-vegas.conf /etc/UPower/UPower.conf.d/50-vegas.conf
systemctl daemon-reload
systemctl enable phone-battery-guard
systemctl restart phone-battery-guard
systemctl try-restart upower
