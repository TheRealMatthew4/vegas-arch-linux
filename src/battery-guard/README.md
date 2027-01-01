# Low battery

`vegas-battery-guard` warns at 15 and 5 %, and switches the phone off cleanly at 3 %: a notice, half a minute to plug in a charger, then a normal power off. It also acts when the voltage stays under 3.3 V, and waits until 1 % during a call. Without it UPower put the phone to sleep at 2 %, so it would have run on until it cut out.

- `vegas-sleep` (in [`../sleep`](../sleep)) looks at the battery each time the modem wakes the phone, and at least every hour, or every 15 minutes at 20 % and below. It wakes the phone fully only when there is something to do.
- `upower-50-vegas.conf` is the second line: power off at 1 %.
- The service is called `phone-…` because the 7.4 start-up image blocks `vegas-*` services it does not know.

Run `install.sh` on the phone as root. `test_guard.py` runs on a PC.

**Tested on one phone with pretend battery readings:** waking from real sleep at 15 %, the warning, stopping the countdown with a (pretend) charger, the clean power off, and starting again from fully off, once. **Not tested:** a real battery running down to 3 %, and charging it from nearly empty.
