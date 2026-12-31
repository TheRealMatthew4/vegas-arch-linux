# Screenshots

Power and volume down together, or Screenshot in the hold-power menu. The screen flashes, and the picture shrinks into a corner with buttons to share, edit, copy or delete it. The editor crops, and adds text, pen and highlighter; saving makes a new picture. Pictures go to `~/Pictures/Screenshots`.

`vegas-screend` sees the buttons. It holds volume down back for 0.16 seconds to know which of the two is meant. `vegas-osd` (from [`../volume-popup`](../volume-popup)) shows the picture through `shot.py`; without it, the picture is only saved. `vegas-copy` keeps the picture on the clipboard. Sharing goes to Messages, and to your own computers if Tailscale lets the phone's user send files.

**Status:** new. Tested mostly with made-up button presses and touches. Not tried yet: turned sideways, on the lock screen, in desktop mode, and sending to other computers. The installer has not been run on a phone.

`./install.sh` as root on the phone, from a folder of the whole repository. Needs `grim`, `gtk4-layer-shell`, PyGObject and `python-cairo`.
