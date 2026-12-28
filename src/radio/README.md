# Radio

FM radio for the phone. Needs the 7.4 kernel and FM driver from
[mt6835-linux-7.4](https://github.com/TheRealMatthew4/mt6835-linux-7.4/tree/vegas-7.4/vegas/fm). No AM: the chip cannot receive it.

- Plug in **wired headphones: their cable is the antenna**. The sound can go to them, to the speaker or to Bluetooth headphones.
- Previous and next station, 0.2 MHz steps, scan, favorites, song and station text.
- Stereo when the signal allows, with a switch for mono, which hisses less on weak stations.
- Stops when its output is disconnected and never moves to the speaker by itself. Pauses for calls.
- **Station info** (call letters, city, transmitter, owner) comes from the FCC's public list, kept on the phone
  (`stations.tsv.gz`; `fetch-stations.py` makes a new one). Nothing is looked up online. If a station does not send its call
  letters, the strongest one listed near you is shown, which can be wrong.
- The distance is measured from the GPS position, asked for when the app opens and when you scan. Without one it uses the city
  chosen in Weather. A position rounded to about half a mile is kept in `~/.config/vegas-radio.json` and used for 6 hours.
- Set up for the Americas: 87.9-107.9 MHz, 75 µs de-emphasis.

Tried on one phone: scan, tuning, text, wired headphones and one pair of Bluetooth earbuds. Not tested: pausing for a call.

## Install

    install -m755 vegas-radio /usr/local/bin/
    install -Dm644 org.vegas.Radio.desktop /usr/local/share/applications/org.vegas.Radio.desktop
    install -m644 org.vegas.Radio.svg /usr/share/icons/hicolor/scalable/apps/
    install -Dm644 stations.tsv.gz /usr/local/share/vegas-radio/stations.tsv.gz
    install -m644 60-fm-radio.rules /etc/udev/rules.d/          # /dev/fm for the audio group
    install -m644 60-vegas-radio.conf /etc/geoclue/conf.d/      # may ask for the position
    install -m644 phone-fm.service /etc/systemd/system/         # loads the driver
    udevadm control --reload; systemctl enable --now phone-fm

`test_radio.py OUTPUT_NAME` runs the radio without its window; add output names after it to switch between them at volume 0.
