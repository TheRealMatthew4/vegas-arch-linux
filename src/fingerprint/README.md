# Fingerprint reader

The sensor in the power button (FPC, hardware ID `0x2c21`, 32 × 100 pixels) working on mainline Linux: add fingers in Settings and unlock the lock screen with them. The PIN always keeps working.

**Status:** works on one phone with one finger added. After "Teach more", 13 touches were recognised (scores 243 to 551, mostly in under a second), and 5 touches with other fingers were refused (144 at most; 220 is needed). That is a small test and says little about rare mistakes, so keep a good PIN and treat this as a convenience.

## Parts
| File | What it does |
|---|---|
| `fpsrv.c` | Talks to the sensor by switching the SPI pins directly through `/dev/mem` |
| `fpcore.py` | Runs FPC's own sensor and matching program in a small emulator (unicorn) |
| `fpd.py`, `phone-fingerprint.service` | The service: stores fingers, answers the lock screen and Settings |
| `vegas-fingerprint` | The screen in Settings: add, teach more, try, remove |
| `../vegas-lock` | The lock screen, which listens for a finger while it is lit |
| `vegas-fingerview`, `livegrab.py`, `phone-fplive.*` | "Fingerprint sensor" app: a live picture from the sensor. Uses none of FPC's code |

## Install
FPC's program is not included. Copy it from the same phone's own Android (root needed there):

    /vendor/app/mcRegistry/04010000000000000000000000000000.tlbin

Linux cannot read the internal storage on this phone, so copy it while Android is running. Then, as root on the phone:

    ./install.sh 04010000000000000000000000000000.tlbin

The installer accepts only the exact version it knows. It needs `gcc` and an internet connection, and puts the `unicorn` emulator (from PyPI) in its own folder. Also install [`../phone-pin`](../phone-pin), which checks the PIN, with the new `vegas-lock`, and [`../settings`](../settings).

## How it decides
- FPC's program must report a match, and the score must be at least 220 of 1000. FPC's own limit appears to be about 190. In a small test, mirrored prints reached 162 at most and the right finger scored 192 to 365.
- After 5 wrong touches, and after a restart, only the PIN works. Adding or removing a finger needs the PIN.
- "Teach more" adds another 20 touches to a finger, up to twice. The sensor sees only a small strip, so this helps a lot.

## What to know about safety
- Android runs this in a protected part of the processor. Here it is a normal root service: anyone with root on the phone can read the stored fingers.
- Stored fingers are in `/var/lib/vegas-fingerprint`, readable only by root and not encrypted. The service never saves pictures. The live viewer keeps only the current one, in memory.
