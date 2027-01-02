# Licences

- **MIT** ([`LICENSE`](LICENSE)): the original apps, scripts and tools in `src/`, `scripts/`, `initramfs/` and `kernel/`.
- **Upstream patches** (`src/swaync-vegas-drag.patch`, `src/tuxosk-*.patch`, `panfrost-work/` scripts that patch labwc, wlroots, Mesa and the kernel) apply to other projects and carry those projects' licences, not MIT: swaync, tuxosk, labwc, wlroots, Mesa and the Linux kernel.
- **GPL-2.0** ([`LICENSES/GPL-2.0.txt`](LICENSES/GPL-2.0.txt)): files marked GPL-2.0 by their `SPDX` headers: `src/sleep/btif-delay/`, `panfrost-work/mtk-headers/` and `panfrost-work/wlr-mesa/labwc-touch-movemode.c` (GPL-2.0-only).
- Mesa (MIT) is not included; `src/mesa-heap` changes the copy installed on the phone.
- **GPL-2.0-or-later**: `src/modemmanager/ccci-plugin.patch`, a patch for ModemManager.
- Files with their own `SPDX-License-Identifier` header use that licence.
- **GPL-3.0-or-later** ([`LICENSES/GPL-3.0.txt`](LICENSES/GPL-3.0.txt)): `src/task-manager/icon.svg`, the unchanged app icon of [Resources](https://github.com/nokyan/resources) by nokyan and contributors.

- **Apache-2.0** ([`LICENSES/Apache-2.0.txt`](LICENSES/Apache-2.0.txt)): the icons in `src/phone/icons/`, `src/settings/icons/`, `src/screenshot/icons/` and `src/task-manager/icons/`, Google's Material Symbols.
- **Adapted from [moto-pad-2026-arch-linux](https://github.com/Mattcabrices/moto-pad-2026-arch-linux)** by Matt Cabrices (MIT, [`LICENSES/MIT-moto-pad.txt`](LICENSES/MIT-moto-pad.txt)): `phone/usr/local/bin/fake-logd.py`, `firefox-gpu`, `hybris-run` and `phone/etc/xdg/labwc/`, plus the parts of `src/` that build on that project.
