#!/usr/bin/python3
# SPDX-License-Identifier: MIT
# Copyright (c) 2026 TheRealMatthew4
"""Builds stations.tsv.gz from the FCC's public FM Query: licensed stations in the US and near its borders.

Run on a computer now and then: ./fetch-stations.py [FOLDER with FM.txt FL.txt FX.txt already fetched]
"""
import gzip
import os
import sys
import urllib.request

URL = "https://transition.fcc.gov/fcc-bin/fmq?state=&serv={}&vac=&freq=0.0&fre2=107.9&list=4"
rows = set()
for service in ("FM", "FL", "FX"):                          # full power, low power, translators
    if len(sys.argv) > 1:
        text = open(os.path.join(sys.argv[1], service + ".txt"), errors="replace").read()
    else:
        text = urllib.request.urlopen(URL.format(service), timeout=120).read().decode("latin-1")
    for line in text.splitlines():
        f = [x.strip() for x in line.split("|")]
        if len(f) < 28 or f[9] != "LIC" or f[1] in ("", "-", "NEW"):
            continue
        try:
            freq = round(float(f[2].split()[0]) * 10)
            power = max(float(p.split()[0]) if p.split()[0] not in ("-", "") else 0 for p in (f[14], f[15]))
            lat = (float(f[20]) + float(f[21]) / 60 + float(f[22]) / 3600) * (1 if f[19] == "N" else -1)
            lon = (float(f[24]) + float(f[25]) / 60 + float(f[26]) / 3600) * (-1 if f[23] == "W" else 1)
        except (ValueError, IndexError):
            continue
        rows.add((freq, f[1], service, f"{power:g}", f"{lat:.3f}", f"{lon:.3f}", f[10], f[11], f[27]))
assert len(rows) > 15000, f"only {len(rows)} stations: did the FCC change its format?"
here = os.path.join(os.path.dirname(os.path.abspath(__file__)), "stations.tsv.gz")
with open(here, "wb") as raw, gzip.GzipFile("", "wb", 9, raw, 0) as out:
    out.write("".join("\t".join(map(str, r)) + "\n" for r in sorted(rows)).encode())
print(len(rows), "stations,", os.path.getsize(here), "bytes")
