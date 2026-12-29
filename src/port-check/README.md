# USB-C port check

`vegas-port-check` runs in the background (`phone-port-check`). If the phone feeds power into the USB-C port for about 30 seconds although a charger is connected, or although nothing is, it saves the logs in `/var/log/phone-port` and restarts the port, which does the same as unplugging and plugging in again.

It is a backup. The one known cause is fixed in the `mt6835-linux-7.4` kernel. The restart itself works on the phone; noticing the fault has only been tested with a pretend phone (`test.py`).

Run `install.sh` as root. `vegas-port-check reset` restarts the port by hand and briefly disconnects everything on it.
