# Close an app with the volume buttons

Hold volume up and volume down together for 2 seconds, with the screen on. It works even when an app has locked up the screen and touch, because it reads the buttons itself and does not use the graphics chip.

1. An app that uses 60% or more of the graphics chip is closed.
2. Otherwise the app in front is asked to close, and forced if it does not react.
3. If the desktop does not answer at all, the app using the most graphics, processor or graphics memory is closed.

One long buzz: closed. Two short: nothing to close. Three short: it did not work.

A hog or a frozen app is closed without saving. A demanding game can count as a hog. The desktop's own programs, the lock screen, the keyboard and the Phone app are on a list that is never closed (`KEEP` in `phone-force-close.py`); add your own desktop programs there.

**Limits:** a frozen web app that shares its program with other windows, such as one from Chromium, may not be matched and then stays open.

**Tested on one phone:** closing an app with the real buttons, and closing a frozen program and a graphics hog with test programs. Not tested yet: a real lock-up.

`install.sh` installs it. `phone-force-close.py --dry-run --now` shows what it would close.
