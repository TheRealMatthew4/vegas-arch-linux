import sys; sys.path.insert(0, "."); import weatherdata as w
raw = {"current": {"time": "2026-12-15T18:45", "temperature_2m": 22.4, "apparent_temperature": 23.1,
        "relative_humidity_2m": 61, "is_day": 0, "weather_code": 2, "wind_speed_10m": 14.0,
        "wind_direction_10m": 200, "surface_pressure": 1015.2, "precipitation": 0.0},
       "hourly": {"time": [f"2026-12-15T{h:02d}:00" for h in range(24)] + [f"2026-12-16T{h:02d}:00" for h in range(24)],
                  "temperature_2m": list(range(48)), "weather_code": [0] * 48, "is_day": [1] * 48,
                  "precipitation_probability": [None] + [10] * 47},
       "daily": {"time": ["2026-12-15", "2026-12-16"], "weather_code": [3, 95], "temperature_2m_max": [25, 20],
                 "temperature_2m_min": [15, 10], "sunrise": ["2026-12-15T07:12", "2026-12-16T07:13"],
                 "sunset": ["2026-12-15T17:34", "2026-12-16T17:34"], "uv_index_max": [5.5, None],
                 "precipitation_probability_max": [20, 80]}}
m = w.build(raw)
assert m["hours"][0]["time"] == "2026-12-15T18:00" and len(m["hours"]) == 24, m["hours"][0]
assert m["hours"][-1]["time"] == "2026-12-16T17:00"
assert m["days"][1]["uv"] == 0 and m["days"][0]["pop"] == 20
u, m_ = w.Units(True), w.Units(False)
assert u.temp(0) == "32°" and u.temp(100) == "212°" and m_.temp(21.6) == "22°" and u.temp(-17.8) == "0°"
assert u.wind(100) == "62 mph" and m_.wind(14) == "14 km/h"
assert u.pressure(1013.25) == "29.92 inHg" and m_.pressure(1013.25) == "1013 hPa"
assert w.clock("2026-12-15T07:05") == "7:05 AM" and w.clock("2026-12-15T17:34") == "5:34 PM"
assert w.hour_label("2026-12-15T00:00") == "12 AM" and w.day_label("2026-12-16") == "Wed" and w.day_label("x", True) == "Today"
assert w.compass(0) == "N" and w.compass(200) == "SSW" and w.compass(359) == "N" and w.compass(90) == "E"
assert w.condition(0, True)[1] == "weather-clear-symbolic" and w.condition(0, False)[1] == "weather-clear-night-symbolic"
assert w.condition(63)[0] == "Rain" and w.condition(999)[0] == "Unknown" and w.condition(95)[2] == "storm"
p = w.place_from_nominatim({"lat": "51.5010", "lon": "-0.1417", "display_name": "SW1A 1AA, City of Westminster, London",
     "address": {"postcode": "SW1A 1AA", "city": "London", "state": "England", "country_code": "gb"}})
assert p == {"name": "London", "region": "SW1A 1AA · England, GB", "lat": 51.501, "lon": -0.1417}, p
p = w.place_from_nominatim({"lat": "1", "lon": "2", "name": "Smalltown", "display_name": "Smalltown, X", "address": {"country_code": "us"}})
assert p["name"] == "Smalltown" and p["region"] == "US"
assert w._near([{"lat": 28.0, "lon": -82.3}], {"lat": 28.05, "lon": -82.35}) and not w._near([{"lat": 28.0, "lon": -82.3}], {"lat": 40, "lon": -74})
assert w.search_places("   ") == []
print("weatherdata: all checks passed")
