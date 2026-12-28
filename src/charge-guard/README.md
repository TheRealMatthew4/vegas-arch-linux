# Charge guard and the 80% limit

`vegas-charge-guard` sets the charging voltage and current from the battery temperature, the way the stock software does, and keeps the limit chosen with `vegas-charge-limit` (the "Stop Charging at 80%" switch in Settings).

- **Limit off (default):** charges to 4.5 V, the stock voltage of this 4.5 V battery, and stops when the current falls to about 0.27 A.
- **Limit on:** stops at 80% and starts again at 77%. "Charge to 100% This Time" lasts until you unplug.

Run `install.sh` on the phone as root. Only for the Moto G Power 2026 with its original battery type: 4.5 V is too much for other batteries.

Checked on one phone: a full charge that stopped by itself, and holding, resuming and the one-time full charge by command. Not yet seen: a real charge stopping at 80%.
