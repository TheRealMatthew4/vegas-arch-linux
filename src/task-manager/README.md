# Task Manager

Shows processor, memory, graphics, battery, network and storage live with a graph of the last minute, and the running apps with what each uses. Tap an app for details or to close it. It also says when the camera is on. The system's own programs are listed on a page of their own and cannot be closed there.

`probe.py` reads everything from `/proc` and `/sys`. Graphics use per app needs a counter in the Panfrost driver that costs a little power, so `phone-tasks.service` switches it on only while the app is open. `python3 probe.py` prints one reading as text.

**Status:** new, used on one phone. Closing an app was tested with a made-up app only. This installer has not been run on a phone.

`./install.sh` as root on the phone, `./install.sh undo` to remove it. Needs GTK 4, libadwaita and PyGObject.
