# add the Mobile Data button to Quick Settings (run on the phone)
import json, shutil
p = "/etc/xdg/swaync/config.json"
d = json.load(open(p))
acts = d["widget-config"]["buttons-grid"]["actions"]
if not any("vegas-phonectl" in a.get("command", "") for a in acts):
    shutil.copy2(p, p + ".bak-20261225-data")
    acts.insert(1, {"label": "\U000f04a2  Mobile Data", "type": "toggle", "active": False,
                    "command": "/usr/local/bin/vegas-phonectl data-toggle",
                    "update-command": "/usr/local/bin/vegas-phonectl data-is-on"})
    with open(p, "w") as f:
        json.dump(d, f, indent=2, ensure_ascii=False)
if not any("airplane-toggle" in a.get("command", "") for a in acts):
    shutil.copy2(p, p + ".bak-20261225-airplane")
    acts.insert(2, {"label": "\U000f001d  Airplane", "type": "toggle", "active": False,
                    "command": "/usr/local/bin/vegas-phonectl airplane-toggle",
                    "update-command": "/usr/local/bin/vegas-phonectl airplane-is-on"})
    with open(p, "w") as f:
        json.dump(d, f, indent=2, ensure_ascii=False)
