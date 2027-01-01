# eSIM manager

Settings › Network & internet › Mobile network › SIMs › Manage eSIMs: list, turn on and off, rename, remove and add profiles on the built-in eSIM.
`vegas-esim-ctl` does the work and reaches the chip through the phone service (`src/phone/vegas-phoned`).

It needs [lpac](https://github.com/estkme-group/lpac) installed in `/opt/vegas-esim` (not included). This
eSIM uses the `MEP_A1` mode: lpac's enable command has to name the eSIM port (tag `82` with value `01`,
added in `euicc/es10c.c`), and the APDU segment size is limited to 255.

Tested on one phone on Linux 7.4: list, turn on, turn off, remove, and add with a QR code. The Save
button in Rename was fixed on 2026-12-31 and has only been tried with simulated input since. The camera
has no autofocus on 7.4, so hold the phone about half a metre from the code and use the zoom buttons. Calls, texts and data use the SIM card in the tray, not the eSIM.
