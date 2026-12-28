# 30 W fast charging

`vegas-pump` drives the phone's SC8541 charge pump with chargers that offer USB PD PPS (adjustable voltage). The service `phone-fast-charge` starts it by itself and hands back to normal charging when that is just as fast.

**Experimental. It puts up to 5 A into a lithium battery.** Use it only on a Moto G Power 2026 (MT6835) with a healthy original battery, stay with the phone, and stop with `systemctl disable --now phone-fast-charge` if anything looks odd.

- **Starts** with the battery at 15 to 37 °C and below 4.35 V (roughly under 80%).
- **Slows down** to 4 A above 4.44 V or 38 °C, and to 3 A from 41 °C. **Stops** at 4.49 V, at 43 °C, or when the pump chip reaches 80 °C.
- **If the program dies,** the chip's own watchdog stops the pump after about 5 seconds (tested).
- It asks a charger for 3 A at most, which every USB-C cable carries.
- With the 80% limit on, it stops there.

Tried on one phone with one charger, in runs started by hand: about 4.9 A into the battery (about 28 W at the charger), battery at 34 °C, pump at 50 °C. The automatic service has passed a simulation (`test_auto.py`) but has not yet been watched through a real charge. Other chargers, charging while asleep and heavy use while charging are untested.

Needs the `mt6835-linux-7.4` kernel from 2026-12-28 (4.5 V) or later, `fusb302`, and [`../charge-guard`](../charge-guard). Run both `install.sh` scripts as root. `vegas-pump check` reads the charger and the chip without changing anything.
