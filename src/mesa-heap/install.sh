#!/bin/sh
# Run on the phone, as root. Restart the phone afterwards.
set -e
cd "$(dirname "$0")"
install -m 755 vegas-mesa-heap /usr/local/sbin/
install -D -m 644 vegas-mesa-heap.hook /etc/pacman.d/hooks/vegas-mesa-heap.hook
install -m 644 phone-mesa-heap.path phone-mesa-heap.service /etc/systemd/system/
systemctl daemon-reload
systemctl enable -q --now phone-mesa-heap.path
vegas-mesa-heap system
vegas-mesa-heap flatpak
grep -q FLATPAK_GL_DRIVERS /etc/environment || echo "FLATPAK_GL_DRIVERS=host:default" >> /etc/environment
echo "Restart the phone to use it everywhere."
