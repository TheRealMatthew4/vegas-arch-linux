# Settings

The phone's settings in the style of Android 17: a home page with search, a page for each topic, cards, large switches and sliders, and choices that slide up from the bottom. GTK 4 and libadwaita, one Python file.

`./install.sh` as root on the phone. `vegas-settings wifi` opens a page directly (`network`, `wifi`, `mobile`, `bluetooth`, `sound`, `mic`, `speakers`, `display`, `battery`, `storage`, `security`, `alerts`, `system`, `about`).

It drives this project's own tools (`vegas-refresh`, `vegas-charge-limit`, `vegas-gpu-turbo`, `vegas-phoned` and others) together with NetworkManager, BlueZ and PipeWire. The PIN row needs [`../phone-pin`](../phone-pin).

**Tested on one phone:** every page, search, going back, brightness, auto-rotate, volume, mute and sideways use, on a hidden screen with simulated touches. Not tried yet in this version: joining a new Wi-Fi network, pairing a Bluetooth device, and the mobile data, PIN, fingerprint and restart buttons.

The icons are Google's Material Symbols (Apache 2.0); `thumb-on.svg` and `thumb-off.svg` are drawn from them.
