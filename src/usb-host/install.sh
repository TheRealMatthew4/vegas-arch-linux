#!/bin/sh
# SPDX-License-Identifier: MIT
# Run on the phone, as root, from this folder. Needs the kernel with xhci-mtk built as a module;
# pass the path of xhci-mtk-hcd.ko from that build.
set -e
ko=${1:?usage: ./install.sh path/to/xhci-mtk-hcd.ko}
install -D -m 644 "$ko" /usr/lib/modules/"$(uname -r)"/extra/xhci-mtk-hcd.ko
install -m 644 vegas-usb.conf /etc/modprobe.d/vegas-usb.conf
depmod
install -m 755 vegas-usb-host vegas-usb-mount /usr/local/sbin/
install -m 644 90-vegas-usb.rules /etc/udev/rules.d/90-vegas-usb.rules
udevadm control --reload
