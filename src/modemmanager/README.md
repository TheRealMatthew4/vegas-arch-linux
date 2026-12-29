# ModemManager on this phone (optional, off by default)

`ccci-plugin.patch` adds a plugin for the modem built into MediaTek phone chips to ModemManager 1.24.2. With it, standard Linux programs can use the modem. The phone's own apps do not need it.

**Status, one phone and one carrier:** finding the modem, reading the 4G/5G setting, mobile data (IPv6 only) and switching both ways work. Calls in both directions work with [DroidDialer](https://github.com/TheRealMatthew4/DroidDialer), including keypad tones and hanging up from either side. Texts have not been tested by hand.

## Install
1. Build and install `wwan.ko` and `ccci_wwan.ko` from [`vegas/modem/wwan`](https://github.com/TheRealMatthew4/mt6835-linux-7.4/tree/vegas-7.4/vegas/modem/wwan).
2. In the ModemManager 1.24.2 source: `patch -p1 < ccci-plugin.patch`, then

       meson setup build -Dauto_features=disabled -Dplugin_ccci=enabled -Dintrospection=false -Dtests=false
       ninja -C build src/plugins/libmm-plugin-ccci.so

   Copy `libmm-plugin-ccci.so` to `/usr/lib/ModemManager/` on the phone. The installed ModemManager must be the same version.
3. Run `src/phone/install.sh`, then `vegas-modem-setup standard`. `vegas-modem-setup own` goes back.

While it is on, the phone's own service shares the modem with ModemManager.

## Known limits
- The list of calls is read every 2 seconds, because the modem does not announce changes here. A call shows up to 2 seconds late.
- The phone's own service still sets up the call sound, and its Phone app rings as well.
- Emergency alerts do not work in this mode.
- Our service deletes texts from the modem after reading them, so other text apps may miss some.
- Delivery reports do not reach the Messages app.
- The operator shows as a number, and the 4G/5G setting shown can be out of date.

The patch is GPL-2.0-or-later, like ModemManager.
