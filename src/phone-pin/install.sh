#!/bin/bash
# One PIN for the lock screen, the fingerprint reader and sudo, and a PIN pad for sudo and installing software.
# Run as root on the phone, from a folder of the whole repository. Keep a second root login open until you have tried it.
# ./install.sh undo      puts the old files back (the user's password stays the new PIN)
# ROOT=dir installs into dir instead, without setting a PIN or starting anything (for a trial).
set -euo pipefail
cd "$(dirname "$0")"
R=${ROOT:-} B=${ROOT:-}/root/before-phone-pin P=${ROOT:-}/etc/pam.d
FP=/usr/local/lib/vegas-fingerprint/fpd.py RULES=/etc/polkit-1/rules.d/50-vegas-software.rules
OLD="/usr/local/bin/vegas-lock $FP /etc/pam.d/sudo /etc/pam.d/polkit-1 /etc/pam.d/su /etc/pam.d/su-l /etc/pam.d/chsh /etc/pam.d/chfn
     /etc/security/faillock.conf $RULES /etc/sudoers.d/60-vegas-power /home/alarm/.config/vegas-lock.json"
NEW="/usr/local/sbin/phone-pin /usr/local/sbin/phone-approve /usr/local/bin/phone-polkit-agent /etc/systemd/system/phone-pin.service
     /etc/systemd/system/phone-approve.service /etc/systemd/user/phone-polkit-agent.service /etc/pacman.d/hooks/90-phone-chkpwd.hook
     /etc/tmpfiles.d/phone-chkpwd.conf"
u() { runuser -u alarm -- env XDG_RUNTIME_DIR="/run/user/$(id -u alarm)" systemctl --user "$@"; }
[ -n "$R" ] || [ "$(id -u)" = 0 ] || { echo "Run this as root." >&2; exit 1; }

if [ "${1:-}" = undo ]; then
	[ -e "$B/done" ] || { echo "Nothing to undo." >&2; exit 1; }
	if [ -z "$R" ]; then
		systemctl disable -q --now phone-approve phone-pin || true
		systemctl --global disable phone-polkit-agent 2>/dev/null || true
		u stop phone-polkit-agent || true
	fi
	for f in $OLD; do if [ -e "$B$f" ]; then cp -p "$B$f" "$R$f"; else rm -f "$R$f"; fi; done
	for f in $NEW; do rm -f "$R$f"; done
	chmod "$(cat "$B/chkpwd-mode")" "$R/usr/bin/unix_chkpwd"
	mv "$B" "$B.undone-$(date +%s)"
	[ -n "$R" ] && exit 0
	systemctl daemon-reload
	systemctl try-restart phone-fingerprint || true
	u restart vegas-lock || true
	echo "The old files are back. Your user's password is still the PIN; change it with: passwd alarm"
	exit 0
fi

if [ -z "$R" ]; then
	id alarm >/dev/null
	if command -v sshd >/dev/null && sshd -T 2>/dev/null | grep -qix "passwordauthentication yes"; then
		echo "SSH accepts passwords. The password becomes a short PIN, which anyone on your network could guess." >&2
		echo "Set up an SSH key, put 'PasswordAuthentication no' in /etc/ssh/sshd_config.d/, reload sshd and start again." >&2
		exit 1
	fi
	read -rsp "New PIN, 4 to 12 digits: " pin </dev/tty; echo
	read -rsp "Once more: " again </dev/tty; echo
	[ "$pin" = "$again" ] || { echo "The two PINs differ. Nothing was changed." >&2; exit 1; }
	[[ $pin =~ ^[0-9]{4,12}$ ]] || { echo "Use 4 to 12 digits. Nothing was changed." >&2; exit 1; }
fi

if [ ! -e "$B/done" ]; then
	install -d -m700 "$B"
	for f in $OLD; do [ -e "$R$f" ] && install -D -m600 /dev/null "$B$f" && cp -p "$R$f" "$B$f"; done
	stat -c %a "$R/usr/bin/unix_chkpwd" > "$B/chkpwd-mode"
	touch "$B/done"
fi
install -d "$R"/usr/local/{bin,sbin} "$R"/etc/systemd/{system,user} "$R/etc/pacman.d/hooks" "$R/etc/tmpfiles.d"
install -m755 phone-pin phone-approve "$R/usr/local/sbin/"
install -m755 phone-polkit-agent ../vegas-lock "$R/usr/local/bin/"
[ -e "$R$FP" ] && install -m644 ../fingerprint/fpd.py "$R$FP"
install -m644 phone-pin.service phone-approve.service "$R/etc/systemd/system/"
install -m644 phone-polkit-agent.service "$R/etc/systemd/user/"
install -m440 60-vegas-power "$R/etc/sudoers.d/"
install -m644 50-vegas-software.rules "$R$RULES"

# wrong tries are counted where the user's programs cannot reset them, and they cannot guess through unix_chkpwd
install -m644 90-phone-chkpwd.hook "$R/etc/pacman.d/hooks/"
install -m644 phone-chkpwd.conf "$R/etc/tmpfiles.d/"
chmod 0755 "$R/usr/bin/unix_chkpwd"
install -d -m700 "$R/var/lib/phone-faillock"
grep -q '^dir' "$R/etc/security/faillock.conf" || echo 'dir = /var/lib/phone-faillock' >> "$R/etc/security/faillock.conf"
for f in su su-l chsh chfn; do
	sed -i -E 's/^auth(\s+)required(\s+)pam_unix.so.*/auth\1include\2system-auth/' "$P/$f"
done
[ -n "$R" ] || { printf 'alarm:%s\n' "$pin" | chpasswd; pin=; again=; }
rm -f "$R/home/alarm/.config/vegas-lock.json"
install -m644 polkit-1.pam "$P/polkit-1"
grep -q phone-approve "$P/sudo" ||
	sed -i '0,/^auth/s##auth\t\tsufficient\tpam_exec.so quiet seteuid /usr/local/sbin/phone-approve\nauth#' "$P/sudo"
[ -n "$R" ] && { echo "Installed into $R"; exit 0; }

systemctl daemon-reload
systemctl enable -q phone-pin phone-approve
systemctl restart phone-pin phone-approve
systemctl try-restart phone-fingerprint || true
systemctl --global enable phone-polkit-agent 2>/dev/null
u daemon-reload; u restart phone-polkit-agent vegas-lock || true
systemctl is-active phone-pin phone-approve
echo "Done. Before closing this window, lock the phone and open it with the PIN, and try sudo. Undo: $PWD/install.sh undo"
