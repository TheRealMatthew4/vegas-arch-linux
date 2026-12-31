# Arch Linux for the Motorola Moto G Power 2026, on Linux 7.4 (`XT2617V` / `vegas`)

**The current software here is for Linux 7.4.** The kernel is in
[`mt6835-linux-7.4`](https://github.com/TheRealMatthew4/mt6835-linux-7.4); this repository holds the system scripts,
services and phone apps that run on it. The first version of this project ran on Linux 5.15, and its instructions are
kept [further down](#earlier-bring-up-on-linux-515-history) as history.

**Not finished, and tried on one phone only.** What is broken, unproven or missing: [still to work on](https://github.com/TheRealMatthew4/mt6835-mainline#still-to-work-on).

## Phone software on Linux 7.4

[`src/phone/`](src/phone/) has the Phone and Messages apps and the cellular service (calls, texts, mobile data).
[`phone/`](phone/) has the system scripts, services and desktop settings.

## Task Manager

What is running, what it uses, and live graphs: [`src/task-manager`](src/task-manager).

## Screenshots

Power and volume down, then share, edit, copy or delete: [`src/screenshot`](src/screenshot).

## USB drives

Plug a USB drive into the USB-C port and it shows up in Files, with an eject button. Set up with [`src/usb-host`](src/usb-host); it needs the 7.4 kernel from 2026-12-28 or later, because the one from the day before could crash. Tried with one drive on one phone.

With a USB-C hub that has a power delivery input, the phone charges while a drive and a keyboard are in use (tried with one hub, normal charging speed). Once, after swapping a drive for the charger, the phone did not charge; the likely cause is fixed in the kernel from 2026-12-29, and [`src/port-check`](src/port-check) restarts the port if it still happens. If you use `src/fast-charge`, take the version from 2026-12-29 or later: the older one made drives disconnect every few seconds.

## Settings

An app in the style of Android's, with search: [`src/settings`](src/settings).

## PIN

One PIN for the lock screen and `sudo`, and a PIN pad with a fingerprint button when a program wants to change the system: [`src/phone-pin`](src/phone-pin). The lock screen needs it.

## Fingerprint reader

The sensor in the power button unlocks the lock screen, with the PIN as backup: [`src/fingerprint`](src/fingerprint). You supply FPC's program from the phone's own Android. Tried on one phone: it knew the right finger and refused others in a small test.

## Closing a stuck app

Hold both volume buttons for 2 seconds to close the app in front, or the one that has locked up the phone: [`src/force-close`](src/force-close).

## Graphics memory

[`src/mesa-heap`](src/mesa-heap) raises a fixed limit in the Mali graphics driver that made very detailed 3D scenes fail and the phone crawl.

## FM radio

The Radio app plays FM through headphones, the speaker or Bluetooth, with wired headphones as the antenna: [`src/radio`](src/radio).

## Calls, texts and mobile data

[`modem-setup/SETUP.md`](modem-setup/SETUP.md) sets these up with files taken from your own phone, step by step,
for a person or an AI assistant. No Motorola or MediaTek files are included. Tested on one phone and one carrier.

## Earlier bring-up on Linux 5.15 (history)

Non-destructive Arch Linux ARM bring-up for the **Motorola Moto G Power 2026** (`MT6835` Dimensity 6300, `Mali-G57 MC2`, `1080x2388` 120 Hz DSI display), modeled on `Mattcabrices/moto-pad-2026-arch-linux` and adapted for **RAM-only `fastboot boot` + microSD dual-boot** so internal Android storage (`userdata`, `boot_a`, `vendor_boot_a`, `lk_a`) stays 100% untouched.

## Verified Offline Build Results

- **Kernel:** `5.15.189-archvegas-g9c82b71884fd` (exact stock AOSP GKI commit `9c82b71884fdada085e6a396b7a527e1f1cdf0fc`, compiled with exact stock AOSP Clang `r450784e` `14.0.7` and `pahole v1.23`)
- **Offline KMI Verification (`scripts/check-kmi.py`):**
  - `376` unique stock `vegas` modules (`202` in `vendor_boot_a` + `197` in `vendor_dlkm_a`)
  - `20,504` symbol references checked against `15,452` kernel exports
  - **`0` CRC mismatches, `0` unresolved symbols**
  - **`struct module` (`this_module`) size:** `960` bytes (exact match to all `376` stock modules)
- **Built artifacts (`out/`):**
  - `out/boot-archvegas.img` — Android boot image header v4 (`Image.gz` + embedded non-destructive `/archinit`), for **RAM-only `fastboot boot`**
  - `out/archvegas-sdcard.img` — `ext4` (`LABEL=archvegas`) Arch Linux ARM rootfs pre-loaded with all `399` stock `vegas` `.ko` modules, `hci_vhci.ko`, `17 MB` stock `vegas` firmware, USB-C Ethernet (`10.55.0.1` + DHCP), and SSH key login (`out/archvegas_ed25519`)

## Safety Guarantees

- **NEVER flash `lk`, `logo`, `preloader`, `seccfg`, `frp`, `nvram`, `nvdata`, `persist`, or `md1img`.**
- **DO NOT flash `boot_a` or `vendor_boot_a` during bring-up** — use RAM-only `fastboot boot out/boot-archvegas.img`.
- **`initramfs/archinit` NEVER mounts internal UFS (`userdata`).** It scans only microSD (`mmcblk*`) partitions for `/etc/archvegas-release`.
- A normal reboot always returns cleanly to your untouched Android install.

## Stage 1: Safe RAM-Only Kernel & Hardware Bring-Up Test (No microSD needed)

1. Boot `ZL8328G8VM` into Fastboot (`adb reboot bootloader`).
2. Boot our kernel in RAM only (writes nothing to flash):
   ```bash
   fastboot boot $HOME/vegas-arch-linux/out/boot-archvegas.img
   ```
3. Within ~15–20 seconds, `/archinit` loads all first-stage stock `vegas` modules and brings up a USB-C NCM network adapter (`10.55.0.1`, handing Fedora `10.55.0.10` via DHCP).
4. Connect to the live debug shell:
   ```bash
   telnet 10.55.0.1
   ```
5. Verify `uname -r`, `lsmod`, `cat /tmp/archinit.log`, `cat /tmp/insmod.log`, `ls /dev/dri`, `ls /dev/input`, and `ls /dev/mmcblk*`.
6. Reboot (`reboot`) to return straight to normal Android.

## Stage 2: Full Non-Destructive Dual-Boot Arch Linux ARM on microSD

1. Write `out/archvegas-sdcard.img` to a partition on a microSD card (e.g., `/dev/sdX1`, GPT/MBR partition 1, `ext4` labeled `archvegas`) and insert it into the Moto G Power 2026 microSD slot.
2. Run `fastboot boot $HOME/vegas-arch-linux/out/boot-archvegas.img`.
3. `/archinit` finds `/etc/archvegas-release` on `/dev/mmcblk1p1`, switches root into Arch Linux `systemd`, loads all second-stage display/touch/GPU/Wi-Fi/BT/audio modules, and brings up SSH at `10.55.0.1`:
   ```bash
   ssh -i $HOME/vegas-arch-linux/out/archvegas_ed25519 root@10.55.0.1
   ```

## Parallel Mainline Track (`$HOME/mt6835-mainline/`)

- Compiled & zero-warning validated DTB: `$HOME/mt6835-mainline/build/mt6835-motorola-vegas.dtb`
- Source DTS: `dts/mediatek/mt6835.dtsi` + `dts/mediatek/mt6835-motorola-vegas.dts`
- GPL reference drivers for upstream porting: `gpl-reference/` (`clk-mt6835*.c`, `pinctrl-mt6835.c`, `mt6835-clk.h`, `mt6835-pinfunc.h`)

## License

MIT for the original code, with upstream patches and GPL-marked files keeping their own licences. See [`LICENSE`](LICENSE) and [`NOTICE.md`](NOTICE.md).
