# Phone, texts and cellular

The dialer, the messaging app and the service behind them, for the Moto G Power 2026 running Linux 7.4
([mt6835-linux-7.4](https://github.com/TheRealMatthew4/mt6835-linux-7.4), which has the modem drivers).

| File | What it is |
|---|---|
| `vegas-phoned` | Service: calls, call audio, SMS and MMS, mobile data, airplane mode. Apps talk to it on `/run/vegas-phone.sock` |
| `vegas-dialer`, `vegas-messages` | The Phone and Messages apps (GTK4) |
| `lockcall.py`, `vegas-lock` | Calls on the lock screen |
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

## Licence

MIT, except the icons in `icons/`, which are Google's Material Symbols under the Apache License 2.0
([`LICENSES/Apache-2.0.txt`](../../LICENSES/Apache-2.0.txt)).
