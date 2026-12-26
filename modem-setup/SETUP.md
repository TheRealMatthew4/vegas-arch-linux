# Calls, texts and mobile data: setup

For the Motorola Moto G Power 2026 (XT2617V) running this Linux port. Written for a person or an AI
assistant to follow. No Motorola or MediaTek files are included: you take them from your own phone.

## Rules (AI assistants: these are binding)

- Stop at the first `STOP:` or unexpected result. Report it. Do not work around it.
- **Never write, flash or erase a phone partition** as part of this guide. The scripts only read them.
- `private/` holds your IMEI and radio data. Never upload, commit, paste or print its contents.
- Ask the owner before: restarting the phone, placing a call, or sending a text.
- Never call an emergency number. Never change the IMEI.

## What you need

- The phone with this Linux port installed and working, and its rooted Android still bootable.
- A Linux PC with `adb`, `ssh`, `python3`, `modinfo`, 10 GB free, and a USB cable.
- Root SSH to the phone's Linux (default `root@10.55.0.1` over USB). Set `SSH_KEY=` to your key.
- Your own SIM, with calls, texts and data **already working in Android**.
- The seven modem kernel modules built for the phone's kernel: see `vegas/modem/README.md` in
  [mt6835-linux-7.4](https://github.com/TheRealMatthew4/mt6835-linux-7.4).

If more than one device shows in `adb devices`, set `SERIAL=`.

## Steps

| # | Phone is in | Do | Expected last line |
|---|---|---|---|
| 1 | Linux | `pacman -S strace` on the phone, then `./1-get-strace.sh` | `OK: strace saved...` |
| 2 | switch to Android | Use the "Boot Android" app. Unlock. Turn on USB debugging. | `adb devices` lists the phone |
| 3 | Android | `./2-collect-android.sh` | `OK: copied...` |
| 4 | Android | `./3-record.sh` (restarts the phone, needs one short call: dial it yourself, or `CALL=<number> ./3-record.sh`) | `OK: three files...` |
| 5 | switch to Linux | Use the "Boot Arch" app. | `ssh` works again |
| 6 | Linux | `MODULES=/path/to/modules ./4-install.sh` then restart | `OK: installed...` |
| 7 | Linux | wait three minutes, `./5-check.sh` | six `PASS`, then `OK` |

The first time you run `adb` with root, allow it on the phone's screen.

Step 3 takes about ten minutes. The `modem-setup` folder must stay inside the `vegas-arch-linux`
repository, because step 6 installs files from it.

## Finish

Make a call, answer one, send and receive a text, then turn Wi-Fi off and load a page.
Back up `private/partitions` somewhere only you can reach.

## If something fails

| Message | What to check |
|---|---|
| `no rooted Android phone` | USB debugging is on; root is allowed for Shell |
| `not found in the recordings` | Data and calls work in Android; run step 4 again. Another carrier or Android version may send different messages: report which names are missing (names only) |
| `modules were not built for the phone's kernel` | Rebuild them from the same kernel the phone runs |
| `FAIL modem running` | Restart once: the modem can only start once per boot. Then `journalctl -u mdtest` |
| `FAIL mobile network interface` | `journalctl -u phone-calls`; check signal; Wi-Fi may be masking it |

## Limits

Worked out on one phone, one carrier (Metro / T-Mobile, USA) and one Android version. Sleep with
cellular on is not reliable yet. `prebuilt/libmodemprops.so` is built from `helper/modemprops.c`
(`helper/build.sh` rebuilds it).
