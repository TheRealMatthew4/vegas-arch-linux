# add the badge next to the clock (run on the phone)
import shutil
p = "/etc/vegas-phone/waybar-top.jsonc"
s = open(p).read()
if "custom/phonebadge" not in s:
    shutil.copy2(p, p + ".bak-20261225-badge")
    s = s.replace('"modules-left": ["clock"]', '"modules-left": ["clock", "custom/phonebadge"]')
    s = s.replace('"custom/cell": {', '''"custom/phonebadge": {
    "exec": "/usr/local/bin/vegas-phone-bar",
    "return-type": "json",
    "interval": 3,
    "on-click": "/usr/local/bin/vegas-phone-bar open"
  },
  "custom/cell": {''')
    open(p, "w").write(s)
    p = "/etc/vegas-phone/waybar.css"
    shutil.copy2(p, p + ".bak-20261225-badge")
    open(p, "a").write("\n#custom-phonebadge.new { padding: 2px 10px; margin: 4px 2px; border-radius: 12px; background: rgba(47,129,247,0.35); color: #fff; }\n")
