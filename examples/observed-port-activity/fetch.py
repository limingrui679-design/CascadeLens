"""Rebuild the weekly PortWatch aggregates from the public IMF ArcGIS feature service."""

import argparse
import csv
import hashlib
import io
import json
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor
from datetime import date, timedelta
from functools import partial
from pathlib import Path
from urllib.parse import urlencode

import requests
from replay import PORTS

HERE = Path(__file__).resolve().parent
ENDPOINT = (
    "https://services9.arcgis.com/weJ1QsnbMYJlCHdG/arcgis/rest/services/"
    "Daily_Ports_Data/FeatureServer/0/query"
)


def fetch_port(year, port):
    args = dict(
        where=f"year={year} AND month<=6 AND portid='{port}'",
        outFields="year,month,day,portid,portcalls",
        returnGeometry="false",
        orderByFields="year,month,day",
        resultRecordCount=300,
        f="json",
    )
    url = ENDPOINT + "?" + urlencode(args)
    for attempt in range(3):
        try:
            response = requests.get(url, timeout=30)
            response.raise_for_status()
            payload = response.json()
            break
        except requests.RequestException:
            if attempt == 2:
                raise
    if "error" in payload or payload.get("exceededTransferLimit"):
        raise ValueError("Incomplete upstream response")
    return url, payload["features"]


def rebuild():
    weekly = []
    receipts = []
    for year in range(2019, 2025):
        with ThreadPoolExecutor(max_workers=4) as pool:
            pages = list(pool.map(partial(fetch_port, year), sorted(PORTS)))
        anchor = date(year, 3, 26)
        seen = {}
        weeks = defaultdict(list)
        for feature in (feature for _, rows in pages for feature in rows):
            row = feature["attributes"]
            day = date(row["year"], row["month"], row["day"])
            offset = (day - anchor).days
            if -56 <= offset < 84:
                key = (row["portid"], day.isoformat())
                n = row["portcalls"]
                if key in seen or not isinstance(n, (int, float)) or n < 0 or int(n) != n:
                    raise ValueError("Invalid port day")
                seen[key] = int(n)
                weeks[row["portid"], offset // 7].append(int(n))
        if len(seen) != len(PORTS) * 140 or len(weeks) != len(PORTS) * 20:
            raise ValueError(f"Incomplete calendar for {year}")
        daily = "".join(f"{p},{d},{n}\n" for (p, d), n in sorted(seen.items())).encode()
        receipts.append(
            dict(
                year=year,
                urls=[url for url, _ in pages],
                contributing_port_days=len(seen),
                ordered_daily_sha256=hashlib.sha256(daily).hexdigest(),
            )
        )
        for (p, k), numbers in sorted(weeks.items()):
            if len(numbers) != 7 or p not in PORTS:
                raise ValueError(f"Unexpected port or missing day at {year}, {p}, {k}")
            weekly.append(
                dict(
                    anchor_year=year,
                    port=PORTS[p],
                    portid=p,
                    week=k,
                    start=(anchor + timedelta(days=k * 7)).isoformat(),
                    calls=sum(numbers),
                )
            )
    stream = io.StringIO()
    w = csv.DictWriter(stream, list(weekly[0]), lineterminator="\n")
    w.writeheader()
    w.writerows(weekly)
    return stream.getvalue(), json.dumps(receipts, indent=2) + "\n"


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--write", action="store_true")
    write = p.parse_args().write
    for name, text in zip(("weeks.csv", "sources.json"), rebuild(), strict=True):
        file = HERE / name
        if write:
            file.write_text(text)
        elif file.read_text() != text:
            raise SystemExit(f"Upstream vintage differs: {name}")
