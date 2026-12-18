"""weatherdata: everything the weather app knows that is not GTK: where the data comes from
(Open-Meteo, no account or key), what the weather codes mean, units, and the saved places.
Temperatures and speeds are kept metric and converted only when shown."""
import json
import os
import urllib.parse
import urllib.request
from datetime import datetime

FORECAST = "https://api.open-meteo.com/v1/forecast"
GEOCODE = "https://geocoding-api.open-meteo.com/v1/search"
HEADERS = {"User-Agent": "vegas-weather/1.0"}

# WMO weather code -> (words, icon, colour class)
CODES = {
    0: ("Clear", "clear", "sun"), 1: ("Mostly clear", "few-clouds", "sun"),
    2: ("Partly cloudy", "few-clouds", "cloud"), 3: ("Overcast", "overcast", "cloud"),
    45: ("Fog", "fog", "fog"), 48: ("Freezing fog", "fog", "fog"),
    51: ("Light drizzle", "showers-scattered", "rain"), 53: ("Drizzle", "showers-scattered", "rain"),
    55: ("Heavy drizzle", "showers-scattered", "rain"),
    56: ("Freezing drizzle", "showers-scattered", "snow"), 57: ("Freezing drizzle", "showers-scattered", "snow"),
    61: ("Light rain", "showers", "rain"), 63: ("Rain", "showers", "rain"), 65: ("Heavy rain", "showers", "rain"),
    66: ("Freezing rain", "showers", "snow"), 67: ("Freezing rain", "showers", "snow"),
    71: ("Light snow", "snow", "snow"), 73: ("Snow", "snow", "snow"), 75: ("Heavy snow", "snow", "snow"),
    77: ("Snow grains", "snow", "snow"),
    80: ("Light showers", "showers", "rain"), 81: ("Showers", "showers", "rain"),
    82: ("Violent showers", "showers", "rain"),
    85: ("Snow showers", "snow", "snow"), 86: ("Heavy snow showers", "snow", "snow"),
    95: ("Thunderstorm", "storm", "storm"), 96: ("Thunderstorm, hail", "storm", "storm"),
    99: ("Severe thunderstorm", "storm", "storm"),
}
COMPASS = ["N", "NNE", "NE", "ENE", "E", "ESE", "SE", "SSE", "S", "SSW", "SW", "WSW", "W", "WNW", "NW", "NNW"]


def condition(code, is_day=True):
    """(words, icon name, colour class) for a weather code."""
    words, icon, cls = CODES.get(code, ("Unknown", "severe-alert", "cloud"))
    if not is_day and icon in ("clear", "few-clouds"):
        icon += "-night"
        cls = "night"
    return words, f"weather-{icon}-symbolic", cls


def compass(deg):
    return COMPASS[int((deg % 360) / 22.5 + 0.5) % 16]


class Units:
    def __init__(self, imperial):
        self.imperial = imperial

    def temp(self, c):
        return f"{round(c * 9 / 5 + 32 if self.imperial else c)}°"

    def wind(self, kmh):
        return f"{round(kmh * 0.621371)} mph" if self.imperial else f"{round(kmh)} km/h"

    def pressure(self, hpa):
        return f"{hpa * 0.02953:.2f} inHg" if self.imperial else f"{round(hpa)} hPa"

    def length(self, mm):
        return f"{mm / 25.4:.2f} in" if self.imperial else f"{mm:.1f} mm"

    def symbol(self):
        return "°F" if self.imperial else "°C"


def clock(iso):
    """'2026-12-15T07:12' -> '7:12 AM'"""
    return datetime.strptime(iso, "%Y-%m-%dT%H:%M").strftime("%-I:%M %p")


def hour_label(iso):
    return datetime.strptime(iso, "%Y-%m-%dT%H:%M").strftime("%-I %p")


def day_label(iso, first=False):
    return "Today" if first else datetime.strptime(iso, "%Y-%m-%d").strftime("%a")


# ---- fetching -------------------------------------------------------------------------
def _get(url, params=None, timeout=12):
    query = "?" + urllib.parse.urlencode(params) if params else ""
    req = urllib.request.Request(url + query, headers=HEADERS)
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return json.load(resp)


def fetch_forecast(lat, lon):
    return _get(FORECAST, {
        "latitude": f"{lat:.4f}", "longitude": f"{lon:.4f}", "timezone": "auto", "forecast_days": 7,
        "current": "temperature_2m,apparent_temperature,relative_humidity_2m,is_day,weather_code,"
                   "wind_speed_10m,wind_direction_10m,surface_pressure,precipitation",
        "hourly": "temperature_2m,weather_code,precipitation_probability,is_day",
        "daily": "weather_code,temperature_2m_max,temperature_2m_min,sunrise,sunset,uv_index_max,"
                 "precipitation_probability_max",
    })


NOMINATIM = "https://nominatim.openstreetmap.org/search"
ZIP = "https://api.zippopotam.us/us/"


def _near(places, p):
    return any(abs(q["lat"] - p["lat"]) < 0.15 and abs(q["lon"] - p["lon"]) < 0.15 for q in places)


def place_from_nominatim(r):
    """One OpenStreetMap hit -> a place with a short name and a region line."""
    addr = r.get("address", {})
    name = next((addr[k] for k in ("city", "town", "village", "hamlet", "suburb", "municipality",
                                    "city_district", "county") if addr.get(k)), None)
    name = name or r.get("name") or r.get("display_name", "").split(",")[0]
    region = ", ".join(p for p in (addr.get("state") or addr.get("region"),
                                   (addr.get("country_code") or "").upper()) if p)
    if addr.get("postcode") and addr["postcode"] not in name:
        region = f"{addr['postcode']} · {region}" if region else addr["postcode"]
    return {"name": name, "region": region, "lat": float(r["lat"]), "lon": float(r["lon"])}


def search_places(text, deep=False):
    """Places matching what was typed: a city, a town, "City, ST", a zip or postcode.
    Quick searches (as you type) use Open-Meteo, plus an exact lookup for 5-digit US zips.
    deep=True (Enter pressed) also asks OpenStreetMap, which finds any address or postcode in
    the world but must not be queried on every keystroke."""
    text = text.strip()
    if not text:
        return []
    out = []
    if len(text) == 5 and text.isdigit():
        try:
            z = _get(ZIP + text)["places"][0]
            out.append({"name": z["place name"], "region": f"{text} · {z['state']}, US",
                        "lat": float(z["latitude"]), "lon": float(z["longitude"])})
        except Exception:
            pass        # not a US zip: the other searches may still know it
        if out:
            return out  # an exact zip: the name searches would only add noise
    data = _get(GEOCODE, {"name": text, "count": 8, "language": "en", "format": "json"})
    for r in data.get("results", []):
        place = {"name": r["name"],
                 "region": ", ".join(p for p in (r.get("admin1"), r.get("country_code")) if p),
                 "lat": r["latitude"], "lon": r["longitude"]}
        if not _near(out, place):
            out.append(place)
    if deep or not out:
        for r in _get(NOMINATIM, {"q": text, "format": "jsonv2", "limit": 6, "addressdetails": 1}):
            place = place_from_nominatim(r)
            if not _near(out, place):
                out.append(place)
    return out


def build(raw):
    """Raw Open-Meteo answer -> what the screen needs."""
    cur = raw["current"]
    now = cur["time"]
    hourly = raw["hourly"]
    start = 0
    for i, t in enumerate(hourly["time"]):
        if t[:13] >= now[:13]:
            start = i
            break
    hours = []
    for i in range(start, min(start + 24, len(hourly["time"]))):
        hours.append({"time": hourly["time"][i], "temp": hourly["temperature_2m"][i],
                      "code": hourly["weather_code"][i], "day": bool(hourly["is_day"][i]),
                      "pop": hourly["precipitation_probability"][i] or 0})
    d = raw["daily"]
    days = [{"date": d["time"][i], "code": d["weather_code"][i], "hi": d["temperature_2m_max"][i],
             "lo": d["temperature_2m_min"][i], "sunrise": d["sunrise"][i], "sunset": d["sunset"][i],
             "uv": d["uv_index_max"][i] or 0, "pop": d["precipitation_probability_max"][i] or 0}
            for i in range(len(d["time"]))]
    return {"now": cur, "hours": hours, "days": days}


# ---- saved places and the cache ---------------------------------------------------------
CONFIG = os.path.expanduser("~/.config/vegas-weather/places.json")
CACHE = os.path.expanduser("~/.cache/vegas-weather")


def load_config():
    try:
        with open(CONFIG) as f:
            cfg = json.load(f)
    except (OSError, ValueError):
        cfg = {}
    cfg.setdefault("places", [])
    cfg.setdefault("selected", 0)
    cfg.setdefault("imperial", True)
    cfg["selected"] = min(cfg["selected"], max(0, len(cfg["places"]) - 1))
    return cfg


def save_config(cfg):
    os.makedirs(os.path.dirname(CONFIG), exist_ok=True)
    with open(CONFIG + ".tmp", "w") as f:
        json.dump(cfg, f, indent=1)
    os.replace(CONFIG + ".tmp", CONFIG)


def cache_path(place):
    return os.path.join(CACHE, f"{place['lat']:.3f}_{place['lon']:.3f}.json")


def load_cache(place):
    try:
        with open(cache_path(place)) as f:
            return json.load(f)
    except (OSError, ValueError):
        return None


def save_cache(place, raw, fetched):
    os.makedirs(CACHE, exist_ok=True)
    with open(cache_path(place), "w") as f:
        json.dump({"fetched": fetched, "raw": raw}, f)
