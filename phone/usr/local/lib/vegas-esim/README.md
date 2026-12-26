# eSIM manager

Settings › Network › eSIMs: list, turn on and off, rename, remove and add profiles on the built-in eSIM.
`vegas-esim-ctl` does the work and reaches the chip through the phone service (`src/phone/vegas-phoned`).

It needs [lpac](https://github.com/estkme-group/lpac) installed in `/opt/vegas-esim` (not included). This
eSIM uses the `MEP_A1` mode: lpac's enable command has to name the eSIM port (tag `82` with value `01`,
added in `euicc/es10c.c`), and the APDU segment size is limited to 255.

Tested on one phone on Linux 7.4: list, rename, turn on, turn off and remove. Adding a profile has not
been tested on 7.4. Calls, texts and data use the SIM card in the tray, not the eSIM.
