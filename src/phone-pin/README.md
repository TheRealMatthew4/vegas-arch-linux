# One PIN, and a PIN pad for sudo

**One PIN** opens the lock screen and answers `sudo`. It is the password of the phone's user (`alarm`), checked by a small root service, so programs can neither read it nor reset the count of wrong tries.

**A PIN pad with a fingerprint button** comes up when a program on the phone's screen uses `sudo`, or when software is installed or removed. It shows what is being asked for. Tap the thumbprint to use your finger instead ([`../fingerprint`](../fingerprint)); without the reader the button stays hidden.

## Parts
| File | What it does |
|---|---|
| `phone-pin` | Root service that checks and changes the PIN. After 5 wrong tries it waits 30 seconds, after 10 five minutes, after 20 fifteen |
| `phone-approve` | Shows the pad; called by PAM for `sudo` and polkit |
| `phone-polkit-agent` | Passes polkit's requests on to the pad |
| `50-vegas-software.rules` | Installing and removing software asks; updates from the sources already set up do not. Replaces an older file with this name |
| `60-vegas-power` | Lets the phone's own power menu restart, and Files eject a drive, without the PIN |
| `../vegas-lock` | The lock screen. **From 2026-12-30 on it needs `phone-pin`** and stays locked without it |

## Install
As root on the phone, from a copy of the whole repository, with a second root login open in case something goes wrong:

    ./install.sh

It asks for the new PIN, keeps the old files in `/root/before-phone-pin`, and `./install.sh undo` puts them back. It needs `gtk4-layer-shell`, `polkit` and PyGObject.

## What to know about safety
- **A short PIN is a weak password.** The installer refuses while SSH accepts passwords; use a key. Keep root's password locked, or a good one.
- `sudo` asks only if your sudo rules say so: remove `NOPASSWD` from the rule for the `wheel` group once the PIN works.
- `unix_chkpwd` loses its special rights, so programs cannot guess the PIN through it. A program that checks passwords as a normal user, such as another screen locker, then stops working.
- Over SSH, and while the screen is off or locked, `sudo` asks in the terminal as usual.

**Tested on one phone:** PIN, wrong tries, `sudo` and installing software, with the pad answered by test programs. This installer was tried in a separate folder only. Not tested yet: the thumbprint button with a real finger.
