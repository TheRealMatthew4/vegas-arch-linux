#!/bin/sh
set -e
cd "$(dirname "$0")"
install -m755 vegas-port-check /usr/local/sbin/
install -m644 phone-port-check.service /etc/systemd/system/
systemctl daemon-reload
systemctl enable phone-port-check
systemctl restart phone-port-check
