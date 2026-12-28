# 30 W fast charging

`vegas-pump` drives the phone's SC8541 charge pump with chargers that offer USB PD PPS (adjustable voltage). The service `phone-fast-charge` starts it by itself and hands back to normal charging when that is just as fast.

**Experimental. It puts up to 5.8 A into a lithium battery.** Use it only on a Moto G Power 2026 (MT6835) with a healthy original battery, stay with the phone, and stop with `systemctl disable --now phone-fast-charge` if anything looks odd.

- **Speed** follows the limits in the stock software: 5.8 A, then 5.2 A above 4.31 V and 4 A above 4.44 V.
- **Starts** with the battery at 15 to 44 °C and below 4.35 V (roughly under 80%).
- **Stops** at 4.49 V, when the battery reaches 45 °C (it starts again at 39 °C, both as stock), or when the pump chip reaches 80 °C (our own limit). It no longer slows down below 45 °C.
- **If the program dies,** the chip's own watchdog stops the pump after about 5 seconds (tested).
- It draws more than 3 A from the charger only if the charger offers that, which it should do only with a cable made for 5 A. With a 3 A charger the battery gets 5 A at most.
- With the 80% limit on, it stops there.

Tried on one phone with one 5 A charger. One automatic charge was watched from 44% to 87% in 32 minutes, including two restarts of the service to raise the limits: up to 5.8 A into the battery (about 24 W, an estimated 28 W at the charger), battery at most 38 °C, pump at most 55 °C, then back to normal charging by itself. The stops for heat and for the 80% limit have only been simulated (`test_auto.py`, `test_pump.py`). Other chargers, a charge from nearly empty, charging while asleep and heavy use while charging are untested.

Use `mt6377-battery.ko` from `mt6835-linux-7.4` of 2026-12-28 (battery status) or later, or the phone may say "Full" while it is still fast charging.

Needs the `mt6835-linux-7.4` kernel from 2026-12-28 (4.5 V) or later, `fusb302`, and [`../charge-guard`](../charge-guard). Run both `install.sh` scripts as root. `vegas-pump check` reads the charger and the chip without changing anything.
