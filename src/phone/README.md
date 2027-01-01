# Phone, texts and cellular

The dialer, the messaging app and the service behind them, for the Moto G Power 2026 running Linux 7.4
([mt6835-linux-7.4](https://github.com/TheRealMatthew4/mt6835-linux-7.4), which has the modem drivers).

| File | What it is |
|---|---|
| `vegas-phoned` | Service: calls, call audio, SMS and MMS, mobile data, airplane mode. Apps talk to it on `/run/vegas-phone.sock` |
| `vegas-dialer`, `vegas-messages` | The Phone and Messages apps (GTK4) |
| `lockcall.py`, `vegas-lock` | Calls on the lock screen |
| `vegas-modem-setup`, `modemat.py`, `modemmanager.conf`, `sysusers.conf`, `50-vegas-modem.rules` | Optional: share the modem with ModemManager ([`src/modemmanager`](../modemmanager)) |
| `modem-up.sh`, `at.py`, `vegas-mipc` | Bring the modem up; send AT commands and MIPC frames |
| `vegas-phone-bar`, `vegas-phonectl`, `bar.py`, `qs.py` | Top-bar badge, Quick Settings buttons |

## Not included: files that come from Android

Mobile data and the sound in calls replay messages that the phone's own Android system sends to the modem.
Those were recorded from one phone and are **not** published. The service looks for them in
`/etc/vegas-phone/private/`:

| File | Format |
|---|---|
| `at-volte.txt` | AT commands sent once after the modem starts, one per line |
| `frames-volte.txt` | `NAME hexframe` per line: MIPC requests, including `DATA_SET_DATA_ALLOW_REQ`, `DATA_ACT_CALL_REQ` and any `PRE<n>` set-up requests |
| `sph-on.hex` | Two hex strings written to `/dev/ccci_aud` to switch speech on |

You make your own from your own rooted phone: [`modem-setup/`](../../modem-setup/SETUP.md) records them
and sets everything up. Tested on one phone and one carrier.

## Network mode

Settings > Network > Cellular has **Automatic** (5G, or 4G where 5G is slow), **5G preferred** and **4G only**. If the network refuses 4G alone, 5G is allowed again after 40 seconds and 4G is retried later.

For 4G the service asks the modem for "no 5G, prefer 4G" (`AT+ERAT=6,4`), as Android does on this phone. This also permits 3G and 2G. The strict "4G only" (`AT+ERAT=3`), used until 2026-12-29, found no network in three out of three tries after a restart; the new request worked in three out of three. **Not tried yet:** a real call after the change, and Automatic moving to 4G by itself with it.

## Data usage, roaming and access point

`sims.py` counts mobile data per day and holds the access point (APN); `vegas-phoned` connects with it, and Settings > Mobile network shows it. Usage is counted from the network interface, so the carrier's number can differ. The limit switches mobile data off once per billing period; switched on again by hand, it stays on. An APN password is kept in `/var/lib/vegas-phone/settings.json`, in a folder only root can open, and is never sent back to Settings.

**Tested on one phone with one carrier:** an own APN entry, a wrong one (no data), reset, the limit, and the roaming switch at home. Not tested: real roaming, an APN with user name and password that works, the warning notice, and picture messages with another APN (their server is not changed by it). `test_sims.py` runs on a PC.

## Where the call is heard

One button on the call screen, and on the lock screen's call screen, shows where the call is heard. Each tap goes to the next place: earpiece, speaker, Bluetooth (with a headset connected) and headphones (when plugged in). Plugging headphones in moves the call to them. Bluetooth needs the `vegas_btstp` driver from 2026-12-29 or later.

Moving a call to Bluetooth headphones worked in a real call. **The single button is newer and has not been tried in a real call yet**; its logic is tested with `python3 test_output.py`, on a PC.

## Keypad tones

Pressing keypad buttons in a call plays the tones to you as well. This has not been confirmed in a real call yet.

## Licence

MIT, except the icons in `icons/`, which are Google's Material Symbols under the Apache License 2.0
([`LICENSES/Apache-2.0.txt`](../../LICENSES/Apache-2.0.txt)).

## Text call

Read what the other person says, live, and type replies that are spoken to them. Tap **Text call** on an incoming
call or during one, or start one from the keypad or a contact. Everything runs on the phone and the conversation is not saved. You do not hear the call while
text calling. On the lock screen you can read and use the ready-made replies; typing needs the phone unlocked. The greeting tells the other person
that text calling is in use.

Run `install.sh` on the phone, then `textcall-setup.sh` on a PC to download the engine
([sherpa-onnx](https://github.com/k2-fsa/sherpa-onnx)) and the models: a streaming Zipformer for the live words,
NVIDIA Parakeet TDT 0.6b v2 to rewrite each sentence at a pause, and the Piper `en_US-lessac-medium` voice. Licences:
sherpa-onnx is Apache-2.0, espeak-ng (the voice's pronunciation data) GPL-3.0 or later, Parakeet CC-BY-4.0, and the
Zipformer's source repository is tagged Apache-2.0. **The lessac voice is trained on the Blizzard 2013 Lessac data,
whose licence allows research use only**, so do not use it in anything commercial or pass it on. English only. It uses about 800 MB of memory or more during a call.

## Emergency alerts

`cbs.py` decodes the alerts the modem passes on, `vegas-phoned` decides what to do with them, and `alertview.py` draws them, in `vegas-alert` over the desktop and in `vegas-lock` over the lock screen. Each kind can be with sound, silent or off (Settings, Network, Emergency alerts). `vegas-phonectl alert-example` shows a pretend alert without a sound. When the phone is muted only national alerts sound.

**No real alert has been received with this yet, so do not rely on it alone.** Tested with made-up messages: `python3 cbs.py` and `python3 test_alerts.py`, on a PC. The attention tone is the real one; play it only for real alerts.
