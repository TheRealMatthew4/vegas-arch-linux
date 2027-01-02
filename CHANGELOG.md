# Change log

## 2027-01-02 (Task Manager icon, window buttons)
- **Task Manager has an icon in the app drawer.** An old icon index in `/usr/local/share/icons/hicolor` hid it; `install.sh` now removes that index. The icon is the one of the app Resources (GPL-3.0-or-later, see `NOTICE.md`).
- **Fixed: Task Manager and Settings showed minimize, maximize and close buttons in phone mode**, where the phone's own bar closes apps. Desktop mode keeps them.

## 2026-12-31 (low battery)
- **New: the phone switches itself off cleanly at 3 %** (`src/battery-guard`), with warnings at 15 and 5 %. Before this it was sent to sleep at 2 % and would have run until it cut out. `vegas-sleep` now checks the battery during sleep. Tested with pretend readings only; a real run down to 3 % is still to do.

## 2026-12-31 (SIM settings)
- **New in Settings > Mobile network:** roaming, a name for the SIM, data usage by day with a warning, a limit and a billing day, and the access point (APN). For the SIM in the tray only. See `src/phone/README.md` for what was tested.
- The phone service needs the new `sims.py`; `src/phone/install.sh` installs it.
- **eSIM: adding a profile with a QR code works on Linux 7.4.** The scanner has zoom buttons, because the camera cannot focus up close. Calls, texts and data still cannot use an eSIM.
- Fixed: Save in the eSIM's Rename box could be lost when the keyboard closed.

## 2026-12-31 (what still needs work)
- The README links to a list of what is broken, unproven or missing. Task Manager and screenshots now say what was tested.

## 2026-12-31 (battery, Task Manager, screenshots)
- **Less battery use in the background.** With the screen on and Task Manager open, the processor went from about 5.3 % busy to 1.3 % on one phone; some of the first number was probably touch use during the measurement.
  - **The camera could stay on after its app was killed** (about 0.6 W, once for 3 hours). It now switches itself off when nothing uses it. Take `vegas/camera/vegas-cam-up` from `mt6835-linux-7.4` too.
  - Auto-rotate reads the motion sensor 3 times a second instead of 30, and not at all with the screen off or rotation locked.
  - The top bar runs its small scripts only when something has changed. After changing its settings, restart the bar: a signal does not reload them.
  - The HDOS camera helper sleeps until the game opens. Not tried in the game since this change.
  - The calls service, touch boost and heat warning do less. The heat warning looks every 10 seconds, and every 3 above 65 degrees.
- **Sleep starts after 1 minute with the screen off**, not 2. `VEGAS_SLEEP_DELAY` changes it.
- **Tailscale is paused while the phone sleeps.** Over mobile data its servers woke the phone every few seconds. In a test of 160 seconds it woke once instead of five times. **You cannot reach a sleeping phone through Tailscale any more**; delete the two lines in `vegas-sleep` if you need that.
- **The refresh rate chosen in Settings now works on Linux 7.4** and is set again at each start. It needs the kernel of the same date.
- **Fixed: the PIN pad for apps did not start** after a restart and tried again every 2 seconds for ever.
- **New: Task Manager** (`src/task-manager`), with live graphs and what each app uses.
- **New: screenshots like on Android** (`src/screenshot`): power and volume down, or the hold-power menu, with an editor. Volume down now reacts 0.16 seconds later. Not tried much with real buttons yet.
- **Messages: move a finger to the right to go back.** The page follows the finger.
- **Picture messages with mobile data switched off:** the phone connects briefly for the message, and nothing else may use that connection. The connection to the carrier's server works; no real picture message has been sent this way yet.
- Fixed: the Fingerprint sensor app showed no picture after a restart of the phone.
- Quick Settings no longer has a Sleep button.

## 2026-12-31 (Apps in Settings)
- **New Apps page in Settings:** all installed apps, which ones are running, and a page for each with Open, Uninstall and Force stop. Flatpak apps also show their storage, a button to clear the cache, a switch for internet access and which files they can reach.
- **Default apps:** choose what opens links, photos, videos, music, folders, PDFs, calendar files and maps.
- The search in Settings finds apps too.
- Uninstalling a Flatpak or a system package asks on the PIN pad (`src/phone-pin`). Not tried yet: approving an uninstall on the pad itself. Refusing it was tested, and removes nothing.

## 2026-12-30 (new Settings, one PIN, volume pop-up)
- **New Settings app** in the style of Android 17 (`src/settings`): a home page with search, a page for each topic, and large switches and sliders. Every earlier setting is still there. Wi-Fi names containing a colon now work, and scrolling over a slider no longer moves it.
- **One PIN for the lock screen and `sudo`** (`src/phone-pin`), checked by a root service that programs cannot reset. **The lock screen and the fingerprint service now need it:** install `src/phone-pin` before or together with the new `vegas-lock`, or the phone stays locked.
- **A PIN pad with a fingerprint button** appears when a program uses `sudo` or installs software. Not tried yet with a real finger on the button.
- **Volume pop-up** (`src/volume-popup`): the volume buttons now show the level on the screen.
- **Fixed: the app switcher sometimes said "No open apps" while apps were open.** A new window had taken over the number of a closed one.
- **Fixed: recordings through the phone camera could end early or jump.** A program first got the last picture of the previous use, with its old time. Apply the new `src/phone-camera/v4l2loopback-idle-camera.patch` and build the module again.
- **Fixed: Android made the memory card's root folder its own at every start**, and Linux services then complained or did not start properly. `phone-root-owner.service` gives it back to root at boot.
- Fixed: the lens button service crashed when root signed in over SSH, and the HDOS window helper held up every shutdown by 3 seconds.
- Automatic network mode has now moved from weak 5G to 4G by itself.
- The phone could lock up when the screen was touched while the graphics chip was waking up. That fix is in the kernel, `mt6835-linux-7.4`.

## 2026-12-29 (switching to 4G)
- **Fixed: the phone often could not switch from 5G to 4G**, so it stayed on slow 5G. It now asks the modem for 4G the way Android does. After a restart, the old request found no network in three out of three tries, and the new one worked in three out of three. This affects both "4G only" and Automatic in Settings, Network.
- On one weak 5G signal, 57 to 80 % of large packets got no reply; on 4G in the same place 1 to 9 %. Android on the same weak 5G was about as bad (46 to 64 %).
- Voice service signs in on 4G. Not tried yet: a real call after this change, and Automatic making the switch by itself. The optional ModemManager setup still uses the old request.

## 2026-12-29 (calls through ModemManager)
- **Calls now work in both directions through the optional ModemManager setup**, so standard phone apps can be used. Tried with [DroidDialer](https://github.com/TheRealMatthew4/DroidDialer): four outgoing calls and three incoming ones, one of them ringing for 15 seconds.
- What was wrong: ModemManager did not know this modem's label for 4G calls and ignored them, stumbled over messages of the modem while dialling, ended a ringing call after 10 seconds, and did not notice the other side hanging up.
- The setup is still off by default, and the phone's own Phone app does not need it.

## 2026-12-29 (one sound button in calls)
- **One button now chooses where a call is heard**, in the Phone app and on the lock screen: earpiece, speaker, Bluetooth and, when plugged in, wired headphones. It shows the place in use. Before, there was no clear way back to the earpiece.
- **Calls over Bluetooth headphones work**: confirmed in a real call, with the earlier Bluetooth button. The new button is tested without a phone call only.

## 2026-12-29 (emergency alerts)
- **Emergency alerts** (severe weather, AMBER alerts and others): shown full screen, also over the lock screen, with the alert tone and vibration. Settings, Network, Emergency alerts chooses "With sound", "Silent" or "Off" for each kind, shows an example and lists the alerts received.
- **No real alert has arrived yet**, so do not rely on this alone. Tested with made-up messages inside the phone. The tone was checked by ear. Alerts while the phone sleeps and the modem passing on a real alert are untried. State and local test channels are not listened to, alerts are shown without comparing the phone's position with the warned area, and with the optional ModemManager setup alerts do not work.

## 2026-12-29 (charger after a USB device)
- **The phone not charging after swapping a USB drive for the charger:** a cause was found and fixed in the kernel (`mt6835-linux-7.4`, 2026-12-29). It was seen once. The cause comes from the code and matching log times; two swaps with the fix went fine, but the charger did not send the early reset that triggers the fault.
- **New backup check** (`src/port-check`): if the phone keeps feeding power into the USB-C port by mistake, it saves the logs and restarts the port after about 30 seconds.

## 2026-12-29 (USB drives after fast charging)
- **USB drives no longer disconnect every 5 seconds after the phone has fast charged.** The charge pump's safety timer was left on, and that chip also passes power to USB devices. The timer now only runs while fast charging. Checked with a drive after a real fast charge.
- **Charging while using USB devices works** through a USB-C hub with a power delivery input: a drive and a keyboard worked while the phone charged with 2.8 A. Tried with one hub, at normal charging speed; 30 W fast charging did not start through it.
- **Known problem:** once, right after swapping a USB drive for the charger, the phone kept acting as the power source and did not charge. It did not happen on a second try, and the cause is not known yet. After such a swap, check that the phone says it is charging; if not, unplug the charger for 10 seconds and plug it in again.

## 2026-12-29 (graphics memory)
- **Fixed: programs with very detailed 3D scenes failed on every frame** and slowed the whole phone to a crawl. Mesa's driver for this Mali chip allows 128 MB for geometry; `src/mesa-heap` raises it to 512 MB, for the phone's own programs and Flatpak apps, and does so again after updates. FurMark's normal OpenGL test now draws completely (4 to 8 fps); its "knot" test still fails. Ordinary apps use no more memory than before.

## 2026-12-29 (closing a stuck app)
- **Hold both volume buttons for 2 seconds to close an app** (`src/force-close`), even when it has locked up the screen. It closes the app that hogs the graphics chip, or else the app in front. Closing with the real buttons works; a real lock-up has not been tried yet.

## 2026-12-29 (network mode, keypad tones, Bluetooth calls, ModemManager)
- **Network mode in Settings:** Automatic, 5G preferred or 4G only. Automatic uses 4G where 5G is slow. If 4G alone is refused, 5G is allowed again after 40 seconds; this fallback has only been tried in a simulation.
- **Keypad tones:** you now hear them when pressing buttons in a call. Not tried in a real call yet.
- **Calls on Bluetooth headphones:** a Bluetooth button on the call screen and the lock screen. Needs the new `vegas_btstp` from `mt6835-linux-7.4`. Not tried in a real call yet.
- **Optional ModemManager support** (`src/modemmanager`), off by default, so standard Linux programs can use the modem. Calls and texts through it still need testing.

## 2026-12-29 (fingerprint reader: other fingers)
- Tested with real fingers: 5 touches with other fingers were refused, scoring 144 at most where 220 is needed. The right finger scored 243 or more in 13 recognised touches. Still a small test on one phone.

## 2026-12-29 (fingerprint reader)
- **The fingerprint reader works** (`src/fingerprint`): add up to 5 fingers in Settings and unlock by touching the power button while the lock screen is lit. The PIN still works, and is needed after a restart, after 5 wrong touches, and to add or remove a finger.
- After "Teach more", the last 6 touches with the right finger were all recognised, in about 0.8 seconds each. Not tested yet: other people's fingers. Do not rely on it for protection until then.
- FPC's own program is needed and not included; copy it from the phone's own Android. It runs as a normal root service, not in the protected part of the processor that Android uses.
- New "Fingerprint sensor" app shows a live picture from the sensor.
- Sleep: `/run/vegas-nosleep` now also keeps the phone awake when it is set during one of the short wake-ups for the modem.

## 2026-12-28 (Bluetooth headphones)
- Sound now moves to Bluetooth headphones when they connect, even if another output was chosen before (`phone/etc/pipewire/pipewire-pulse.conf.d`). Radio follows along too.

## 2026-12-28 (Radio and calls)
- Fixed: Radio kept playing during a phone call. The phone service now marks calls in `/run/vegas-in-call`, and Radio pauses from the first ring until the call ends.
- Radio no longer shows close, maximize and minimize buttons; close it from the app switcher.

## 2026-12-28 (Radio in stereo)
- Radio shows whether a station plays in stereo and has a stereo/mono switch. Needs the newer FM driver patch from `mt6835-linux-7.4`.

## 2026-12-28 (FM radio, Auto-Brightness)
- **New Radio app** (`src/radio`): FM with scan, favorites, song titles and station info, through wired headphones, the speaker or Bluetooth. Wired headphones must be plugged in as the antenna. Needs the FM driver and kernel from `mt6835-linux-7.4`. No AM.
- **Auto-Brightness stays off after a restart** when you switch it off in Settings. Before, it came back on.
- The 80% charging switch says what it is for. Switching it on at 95% stopped a normal charge on the phone; a charge stopping at 80% by itself has not been watched yet.
- Confirmed on the phone: camera video quality, the mirrored front preview, recording with Quick Settings open, quick swipes, and zoom, hide and delete in Photos.

## 2026-12-28 (fast charging at the stock limits)
- **Fast charging now uses the stock software's limits** (`src/fast-charge`): up to 5.8 A into the battery instead of 5 A, 5.2 A above 4.31 V, 4 A above 4.44 V, and full speed until the battery reaches 45 °C. Before, it slowed down from 38 °C. The input cut-offs were raised to match and stay below stock.
- **The automatic start works.** One real charge was watched from 44% to 87% in 32 minutes: battery at most 38 °C, pump chip at most 55 °C, then back to normal charging by itself. Still experimental; the heat stop and the 80% stop have only been simulated.
- The phone could say "Full" while still fast charging. The fix is in `mt6835-linux-7.4` (`mt6377-battery.ko`).

## 2026-12-28 (Phone Screen and Software confirmed)
- Phone Screen on the PC and the keyboard fix for Software are confirmed working on the real phone. The Phone Screen page no longer says it is untested.

## 2026-12-28 (Phone Screen freeze when turning, keyboard in Software)
- Phone Screen: turning the phone could freeze the picture, because the video encoders share a small address window and it was full. The neatvnc patch now uses fewer buffers and closes the old encoder before opening the new one. Tested on an invisible full-size screen at 60 frames per second, upright and sideways both ways. Rebuild `libneatvnc` to get it.
- Software: the on-screen keyboard no longer opens on every page, only when you tap search (`src/software-keyboard`). The older workaround was skipped because Software is started through D-Bus.

## 2026-12-28 (Phone Screen: smooth screen sharing to a PC)
- New `src/phone-screen`: shows the phone's screen on a PC through the phone's GPU and video encoder. About 34 full screens per second with a 3D game running, where stock `wayvnc` managed less than one. A patch for neatvnc 1.0.3 and a PC launcher that works over USB or wirelessly through SSH.
- Not tested yet: mouse and keyboard control in this version, turning the phone while sharing, and portrait.

## 2026-12-28 (camera quality and sync, faster and fuller charging)
- **Recordings had sound and picture out of step** (the picture came late). Fixed, and confirmed on a 10 minute recording. Recordings also keep all 30 frames per second instead of about 15, at 8 Mbit/s.
- **Camera app:** recording no longer stops when something like Quick Settings covers the app (tested with a stand-in panel); the timer moved to the bottom, away from the camera hole; the front camera's preview is mirrored, saved photos and videos are not.
- **Swiping between pictures:** quick swipes in the Camera viewer were lost; fixed. In Photos the next picture now slides in beside the current one.
- **Charging to 4.5 V** (`src/charge-guard`), the stock voltage of this battery. Before, it stopped at 4.34 V, short of full. Needs the `mt6835-linux-7.4` kernel of the same day.
- **80% limit:** a switch in Settings, off by default, with "Charge to 100% This Time". Tested by command; a real charge stopping at 80% has not been watched yet.
- **30 W fast charging** (`src/fast-charge`), experimental: automatic with USB PD PPS chargers. Runs started by hand reached about 28 W with one charger; the automatic start has only been simulated so far. Read its README before installing.

## 2026-12-28 (videos play inside Camera and Photos)
- **Camera and Photos** play videos in their own viewer instead of opening a separate player: tap to pause, drag the bar to skip, swipe for the next one. Sound and touch checked on the phone.
- Both use `phone/usr/local/lib/vegas-media/videoarea.py`, a small GTK 4 widget that needs libmpv (part of the `mpv` package). Copy it to `/usr/local/lib/vegas-media/`; without it, videos still open in the default video player.

## 2026-12-28 (camera after a restart)
- The on-demand camera starts by itself after a restart (checked several times). If browsers hang for about 30 seconds before opening the camera, update the video codec modules from `mt6835-linux-7.4`; that fault is fixed there. No files here changed except the README.

## 2026-12-28 (camera in every app)
- **The cameras work like a normal webcam** (`src/phone-camera`): "Phone camera" is always listed, and the sensor runs only while a program is watching. Checked with Chromium and Firefox. It needs the v4l2loopback patch in that folder. Flatpak programs and starting after a reboot have not been tried.
- **Floating lens button** while a program uses the camera: tap for Front, Main or Wide, drag to move it.
- **Quick Settings:** the camera button is gone, as it is no longer needed.
- **Camera app:** the viewer behind the thumbnail now shows videos too, with a play button. Before, a recorded video looked as if it had not been saved.

## 2026-12-28 (GPU by default, power menu fixed)
- **Power menu fixed:** holding power failed with an error since the Android button was removed on 2026-12-26.
- **GPU by default:** Camera, PC Touchpad, Software, the charging screen and the power-off and restart prompts no longer force drawing on the processor. That setting was left over from the 5.15 graphics driver. The app drawer, app switcher and lock screen still fall back to processor drawing after a crash.
- **Flatpak apps** already draw on the GPU (checked in five apps). They can now be handed files from outside their sandbox; this needs the `mt6835-linux-7.4` kernel of the same day, which adds FUSE.

## 2026-12-28 (USB drive crash fixed)
- **USB drives no longer crash or freeze the phone.** The fix is in the `mt6835-linux-7.4` kernel of the same day; update the kernel first.
- `src/usb-host`: the kernel now starts host mode by itself, so the loader script and its rule are gone and `install.sh` takes no arguments. It removes the old files.

## 2026-12-27 (USB drives)
- **USB host** (`src/usb-host`): loads the host driver when something is plugged into the USB-C port and mounts drives for Files. Needs the Linux 7.4 kernel with USB host support from `mt6835-linux-7.4`, published the same day; run `install.sh` with the `xhci-mtk-hcd.ko` from that build. Tried with one FAT drive on one phone.

## 2026-12-27 (text call controls, USB drives in Files)
- **Text call from the start:** a Text call button under the keypad and on a contact's page; it begins when the other side answers. On an incoming call it sits between Decline and Answer. Tried on live calls.
- **Text call screen:** ending the call is a small button in the top corner, and a keypad sends numbers for phone menus (also on the lock screen). The reply box no longer hides behind the keyboard.
- **Files:** drives under `/run/media` have an eject button and a "Safe to remove" message shown after the data is written; the list updates when a drive comes or goes. USB host mode itself is not published yet.

## 2026-12-27 (text calling, double tap to wake)
- **Text call** in the Phone app: the other person's words appear as they talk, and what you type is spoken to them, all on the phone. A second, stronger model rewrites each sentence with punctuation at a pause. Tried on live calls; it still gets some words wrong. The change that splits very long speech at a gap has been tried with recordings only. Set up with `src/phone/textcall-setup.sh`; see `src/phone/README.md`.
- **Double tap to wake** (`src/vegas-screend`): turns the screen on while the phone is awake with the screen off. It does not work once the phone is asleep. Tested with simulated taps.

## 2026-12-27 (remote mouse after rotating)
- **Screen sharing:** the mouse from a viewer now lands where you point after the phone's screen rotates. Before, it was a quarter turn off. Patch for labwc 0.20.3: `panfrost-work/wlr-mesa/apply-vptr-rotate-labwc.py`. Checked upright, both sideways positions and upside down, with a viewer connected while rotating.

## 2026-12-27 (sleep with cellular on, Linux 7.4)
- **The phone stays asleep:** after a wake that was only the modem saving its settings, the sleep service goes back to sleep. It stays up for a call, a picture message download, a screen press or an alarm.
- **Texts** are picked up straight after a wake.
- **Mobile data no longer wakes the phone** with the 7.4 modem driver from the same day. A text and a call each woke it in a test. In 10 minutes on the cable it was asleep for 424 seconds; battery drain is not measured.
- **README:** says at the top that the current software is for Linux 7.4.

## 2026-12-26 (alarms and sleep)
- **Alarms after a restart:** Clocks quits on its own when no window is open, so the sleep service now opens it and lights the screen a minute before each alarm. Seen ringing after sleep with the speaker muted; not yet checked by ear.
- **Switched-off alarms** no longer count as set, so they do not wake the phone. Snoozed alarms use the snoozed time.
- **Wi-Fi** is turned back on if the phone restarted during sleep.
- **Known:** a mobile data packet can wake the phone from sleep.

## 2026-12-26 (video recording)
- **Video recording** in the Camera app: a video button next to the shutter, saving MP4 with microphone sound to `~/Videos/Camera`. About 14 frames a second at 768x1024. Needs the 7.4 kernel with the encoder. Tested in a dark scene only; front and wide cameras and long recordings are not tried.
- **Video loader** (`src/video/`) also loads the hardware encoder.

## 2026-12-26 (video, charging, Photos)
- **Hardware video decoding** (`src/video/`): loader service, FFmpeg patch and Firefox settings. H.264 only in Firefox.
- **Photos app** (`src/gallery/`): a touch gallery. Its touch gestures are not yet tested.
- **9 V charging:** the charge guard caps input to what a USB PD charger offers. Needs the 7.4 kernel from the same day.
- **Calls and texts:** missed calls and messages are notifications now, not a number in the top bar.
- **Modem** that fails to start: the phone restarts once by itself to try again.
- **Tailscale** has a service that starts it on 7.4.
- **Android** is picked from the start-up menu; the Boot Android entries are gone.

## 2026-12-26
- **Sleep with cellular on:** fixes for a crash going to sleep; the phone restarts itself after a kernel panic and does not sleep while the modem is starting. Tested with short sleeps only.
- **eSIM manager** works on Linux 7.4, with a new screen. Adding a profile is not yet tested on 7.4.
- **Modem setup kit** (`modem-setup/`): set up calls, texts and data from your own phone's files. Tested on one phone and one carrier.

## 2026-12-25
- Phone and Messages apps, cellular service (calls, SMS, MMS, mobile data) and the current phone software.

## 2026-12-23
- Licence files and notices.

## 2026-12-19
- Files app for touch.
- Experimental Move Windows mode in labwc (since parked).

## 2026-12-18
- Charging screen, charge guard, audio settings page, drawer fixes.
- Quick Settings: multi-state and split buttons, and a crash fix in the patched swaync.

## 2026-12-17
- First publication: build scripts, sessions, apps and GPU work from the Linux 5.15 era.
