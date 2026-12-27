#!/bin/bash
# bring the modem to "ready for calls": start it (once per boot), radio on, voice sign-in
cd /etc/vegas-phone/private || exit 2
a() { python3 /usr/local/lib/vegas-phone/at.py /dev/ttyC0 "$@"; }
# the kernel log line scrolls away after a while, so leave our own mark (gone at restart)
if [ ! -e /run/vegas-modem-booted ] && ! systemctl is-active -q mdtest; then
  # started in the first seconds after boot, the modem fails its first handshake and stays dead until a restart
  while [ $(cut -d. -f1 /proc/uptime) -lt 70 ]; do sleep 2; done
  /usr/local/sbin/vegas-android-mount >/dev/null 2>&1
  echo 1 > /sys/module/mt6835_lpm/parameters/modem_requests
  systemctl reset-failed mdtest 2>/dev/null
  systemd-run -q --unit=mdtest /usr/local/sbin/vegas-modem-start619
  for i in $(seq 1 30); do sleep 3; dmesg | grep -qE "md_state change from 3 to 4|MD_BOOT_HS._FAIL" && break; done
  if ! dmesg | grep -q "md_state change from 3 to 4"; then
    # a modem that fails its first handshake stays dead until a restart: restart once, never twice running
    if [ ! -e /var/lib/vegas-phone/modem-restarted ]; then
      date > /var/lib/vegas-phone/modem-restarted; sync
      echo "modem did not start, restarting the phone once" | logger -t modem-up
      systemctl reboot
    fi
    exit 7
  fi
  rm -f /var/lib/vegas-phone/modem-restarted
  sleep 8
fi
: > /run/vegas-modem-booted
a AT+CMEE=2 >/dev/null
while IFS= read -r c; do [ -n "$c" ] && a "$c" >/dev/null; done < at-volte.txt
a AT+EIMSCFG=1,0,0,0,1,1 AT+CEVDP=3 AT+CAVIMS=1 AT+CNMI=2,1,0,0,0 >/dev/null
pre=$(grep -oE "^PRE[0-9]+" frames-volte.txt | tr '\n' ' ')
python3 /usr/local/sbin/vegas-mipc frames-volte.txt $pre >/dev/null 2>&1
note() { echo "$(date +%T) $*" >> /run/vegas-modem-up.log; }
# with the radio off the modem still answers with its last registration, so ask about the radio first
registered() {
  for i in $(seq 1 $1); do a AT+CFUN? | grep -q "CFUN: 1" && a AT+C5GREG? AT+CEREG? | grep -qE "REG: [0-9],[15]" && return 0; sleep 5; done
  return 1
}
# 5G, with 4G as the network's choice where there is no 5G. A cold 4G-only search often finds nothing here.
# A radio that is already registered is left alone, so restarting the service does not drop the network.
a AT+ERAT? | grep -q "ERAT: [0-9]*,[0-9]*,22," || a AT+EFUN=0 >/dev/null
if ! registered 1; then
  for try in 1 2; do
    note "search $try"; a AT+EFUN=0 >/dev/null; sleep 3
    a AT+ERAT=22,32 AT+EFUN=3 >/dev/null
    registered 24 && break
  done
  registered 1 || { a AT+EFUN=0 >/dev/null; note "no network"; echo "no network"; exit 10; }
fi
note "registered"
timeout 150 python3 /usr/local/sbin/vegas-mipc frames-volte.txt DATA_SET_DATA_ALLOW_REQ DATA_ACT_CALL_REQ >/dev/null 2>&1
for i in $(seq 1 20); do a AT+CIREG? | grep -qE "CIREG: 2,1" && exit 0; sleep 3; done
# data and texts do not need the sign-in, so do not turn everything off over it
note "no voice sign-in"; echo "no voice sign-in"; exit 0
