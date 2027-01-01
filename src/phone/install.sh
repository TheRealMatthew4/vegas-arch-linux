#!/bin/sh
# Run on the phone, as root, from this folder. Data and in-call sound also need three files captured from
# your own phone's Android system (see README.md); without them everything else still installs.
set -e
install -d /usr/local/lib/vegas-phone
install -d -m 700 /etc/vegas-phone/private
for f in sph-on.hex frames-volte.txt at-volte.txt; do
    [ ! -f "/root/$f" ] || install -m 600 "/root/$f" /etc/vegas-phone/private/
done
install -m 644 modem-up.sh lockcall.py at.py /usr/local/lib/vegas-phone/
install -m 755 vegas-lock /usr/local/bin/
install -m 755 vegas-mipc /usr/local/sbin/
pkill -x aplay || true
install -m 755 vegas-phoned /usr/local/sbin/
install -m 755 vegas-phone-bar /usr/local/bin/
python3 -I bar.py
install -m 755 vegas-phonectl /usr/local/bin/
python3 -I qs.py
install -m 644 mms.py modemat.py cbs.py sims.py alertview.py /usr/local/lib/vegas-phone/
# only used with the standard modem setup (vegas-modem-setup standard)
install -D -m 644 modemmanager.conf /etc/systemd/system/ModemManager.service.d/vegas.conf
install -D -m 644 sysusers.conf /etc/sysusers.d/vegas-radio.conf
systemd-sysusers vegas-radio.conf
install -D -m 644 50-vegas-modem.rules /etc/polkit-1/rules.d/50-vegas-modem.rules
install -m 755 vegas-modem-setup /usr/local/sbin/
install -d /usr/local/share/vegas-messages/icons
install -m 644 icons/*.svg /usr/local/share/vegas-messages/icons/
# text call: the engine and models are fetched separately by textcall-setup.sh, run on a PC
install -D -m 644 textcall-engine.py /usr/local/lib/vegas-textcall/engine.py
install -m 755 vegas-dialer vegas-messages vegas-alert /usr/local/bin/
install -m 644 org.vegas.Phone.desktop org.vegas.Messages.desktop /usr/share/applications/
install -m 644 phone-calls.service /etc/systemd/system/
python3 - <<'PY'
import json, shutil
p = "/home/alarm/.config/vegas-drawer/folders.json"
d = json.load(open(p))
tools = next(f for f in d if f["name"] == "Tools")
new = [n for n in ("org.vegas.Phone.desktop", "org.vegas.Messages.desktop") if n not in tools["apps"]]
if new:
    shutil.copy2(p, p + ".bak-20261225-phone")
    tools["apps"][0:0] = new
    with open(p, "w") as f:
        json.dump(d, f, indent=1)
PY
systemctl daemon-reload
systemctl enable -q phone-calls.service
systemctl restart phone-calls.service
sync
