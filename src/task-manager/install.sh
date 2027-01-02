#!/bin/sh
# Run on the phone, as root, from a folder of the whole repository. "install.sh undo" takes it away again.
set -e
cd "$(dirname "$0")"
app=/usr/local/share/applications/org.vegas.Tasks.desktop
icon=/usr/local/share/icons/hicolor/scalable/apps/org.vegas.Tasks.svg
if [ "$1" = undo ]; then
	systemctl disable --now phone-tasks.socket
	systemctl stop phone-tasks.service
	rm -rf /usr/local/share/vegas-tasks /usr/local/lib/phone-tasks /usr/local/bin/vegas-tasks $app $icon \
		/etc/systemd/system/phone-tasks.socket /etc/systemd/system/phone-tasks.service
	systemctl daemon-reload
	exit
fi
install -d /usr/local/share/vegas-tasks/icons
install -m 644 probe.py /usr/local/share/vegas-tasks/
install -m 644 icons/* /usr/local/share/vegas-tasks/icons/
install -m 755 vegas-tasks ../vegas-gpu /usr/local/bin/
install -D -m 644 icon.svg $icon
# an old index here hides every icon that is newer than it
rm -f /usr/local/share/icons/hicolor/icon-theme.cache
install -D -m 644 org.vegas.Tasks.desktop $app
install -D -m 755 phone-tasks-gpu.py /usr/local/lib/phone-tasks/phone-tasks-gpu.py
install -m 644 phone-tasks.socket phone-tasks.service /etc/systemd/system/
systemctl daemon-reload
systemctl enable --now phone-tasks.socket
