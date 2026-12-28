#!/bin/sh
# SPDX-License-Identifier: MIT
# Run on the phone, as root, from this folder. Needs the 7.4 kernel from 2026-12-28 or later.
set -e
install -m 755 vegas-usb-mount /usr/local/sbin/
install -m 644 90-vegas-usb.rules /etc/udev/rules.d/90-vegas-usb.rules
# from the first version, which loaded the host driver itself
rm -f /usr/local/sbin/vegas-usb-host /etc/modprobe.d/vegas-usb.conf /usr/lib/modules/*/extra/xhci-mtk-hcd.ko
udevadm control --reload
