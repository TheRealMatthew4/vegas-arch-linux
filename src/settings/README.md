# Settings

The phone's settings in the style of Android 17: a home page with search, a page for each topic, cards, large switches and sliders, and choices that slide up from the bottom. GTK 4 and libadwaita, one Python file.

`./install.sh` as root on the phone. `vegas-settings wifi` opens a page directly (`network`, `wifi`, `mobile`, `bluetooth`, `apps`, `defaults`, `sound`, `mic`, `speakers`, `display`, `battery`, `storage`, `security`, `alerts`, `system`, `about`).

It drives this project's own tools (`vegas-refresh`, `vegas-charge-limit`, `vegas-gpu-turbo`, `vegas-phoned` and others) together with NetworkManager, BlueZ and PipeWire. The PIN row needs [`../phone-pin`](../phone-pin).

**Tested on one phone:** every page, search, going back, brightness, auto-rotate, volume, mute and sideways use, on a hidden screen with simulated touches. Not tried yet in this version: joining a new Wi-Fi network, pairing a Bluetooth device, and the mobile data, PIN, fingerprint and restart buttons.

## Apps

Lists every app with a launcher. Uninstalling depends on the kind: Flatpaks through `flatpak`, system packages through `pkexec pacman -R`, both with approval from polkit; for web apps and launchers in your home folder the launcher goes to the trash, and for an AppImage its file too. Packages that other parts of the phone use are listed in `NEEDED` and cannot be removed here; neither can programs without a package. A stopped app gets two seconds to end by itself.

To add another kind of app, put a Python file at `/usr/local/lib/vegas-settings/extra.py` with `kind(info)`, `describe(id)` and `uninstall(id)`. It is optional.

**Tested on one phone** with three throwaway apps: force stop, uninstall, and a refused approval. For the uninstall test a stand-in gave the approval.

The icons are Google's Material Symbols (Apache 2.0); `thumb-on.svg` and `thumb-off.svg` are drawn from them.
