    # Off-mode charging: the bootloader booted us because a charger was plugged in while
    # the phone was off (kernel reports its boot mode 8 or 9). Show the charging screen
    # first; unplugging powers off. Any other exit continues to the normal desktop.
    BM=$(cat /sys/kernel/vegas_bootmode 2>/dev/null)
    if { [ "$BM" = 8 ] || [ "$BM" = 9 ]; } && [ ! -e "$XDG_RUNTIME_DIR/vegas-charger-done" ]; then
      touch "$XDG_RUNTIME_DIR/vegas-charger-done"
      echo "$(date) boot mode $BM: charging screen" >> "$LOG"
      labwc -C /usr/local/share/vegas-charger/labwc -s /usr/local/bin/vegas-charger-run > ~/.vegas-charger.log 2>&1
      echo "$(date) charging screen ended, starting the desktop" >> "$LOG"
    fi
