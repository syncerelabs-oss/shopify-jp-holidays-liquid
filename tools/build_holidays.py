#!/usr/bin/env python3
"""Convert Cabinet Office Japan syukujitsu.csv into compact JSON for Shopify OS 2.0.

Source: https://www8.cao.go.jp/chosei/shukujitsu/syukujitsu.csv (Shift-JIS / CP932).
Usage:
  python3 tools/build_holidays.py --input research/syukujitsu.csv --out pack/assets/jp-holidays.json
  python3 tools/build_holidays.py --fetch --out pack/assets/jp-holidays.json
"""
import argparse
import csv
import hashlib
import io
import json
import os
import urllib.request
from collections import Counter
from datetime import datetime, timezone

CAO_URL = "https://www8.cao.go.jp/chosei/shukujitsu/syukujitsu.csv"


def read_csv_bytes(path: str | None, fetch: bool) -> bytes:
    if fetch:
        req = urllib.request.Request(CAO_URL, headers={"User-Agent": "syncerelabs-jp-cart-pack/1.0"})
        with urllib.request.urlopen(req, timeout=15) as resp:
            return resp.read()
    if not path or not os.path.exists(path):
        raise FileNotFoundError(f"Holiday CSV not found: {path}")
    with open(path, "rb") as f:
        return f.read()


def decode_cao_bytes(raw: bytes) -> tuple[str, str]:
    for enc in ("cp932", "utf-8-sig", "utf-8"):
        try:
            text = raw.decode(enc)
            if "国民の祝日" in text or "元日" in text:
                return text, enc
        except UnicodeDecodeError:
            continue
    raise ValueError("Could not decode Cabinet Office CSV as cp932 or utf-8")


def normalize_date(raw_date: str) -> str:
    parts = raw_date.strip().replace("-", "/").split("/")
    if len(parts) != 3:
        raise ValueError(f"Unexpected date format: {raw_date!r}")
    y, m, d = int(parts[0]), int(parts[1]), int(parts[2])
    return f"{y:04d}-{m:02d}-{d:02d}"


def parse_holidays(text: str, from_year: int, to_year: int | None) -> dict[str, str]:
    reader = csv.reader(io.StringIO(text))
    header = next(reader, None)
    if not header or len(header) < 2:
        raise ValueError("Missing CSV header")
    holidays: dict[str, str] = {}
    for row in reader:
        if len(row) < 2 or not row[0].strip():
            continue
        iso = normalize_date(row[0])
        year = int(iso[:4])
        if year < from_year:
            continue
        if to_year is not None and year > to_year:
            continue
        holidays[iso] = row[1].strip()
    return dict(sorted(holidays.items()))


def main() -> int:
    p = argparse.ArgumentParser(description="Build jp-holidays.json from Cabinet Office syukujitsu.csv")
    p.add_argument("--input", default="research/syukujitsu.csv", help="Local CSV path")
    p.add_argument("--fetch", action="store_true", help="Download latest CSV from cao.go.jp")
    p.add_argument("--out", default="pack/assets/jp-holidays.json", help="Output JSON path")
    p.add_argument("--from-year", type=int, default=2026, help="First year to include")
    p.add_argument("--to-year", type=int, default=None, help="Optional last year to include")
    args = p.parse_args()

    raw = read_csv_bytes(args.input, args.fetch)
    text, enc = decode_cao_bytes(raw)
    holidays = parse_holidays(text, args.from_year, args.to_year)
    if not holidays:
        raise ValueError(f"No holidays parsed for from_year={args.from_year}")

    counts = dict(sorted(Counter(k[:4] for k in holidays).items()))
    payload = {
        "source": CAO_URL,
        "source_encoding": enc,
        "source_sha256": hashlib.sha256(raw).hexdigest(),
        "generated_at_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "counts_by_year": counts,
        "dates": list(holidays.keys()),
        "names": holidays,
    }
    os.makedirs(os.path.dirname(args.out) or ".", exist_ok=True)
    with open(args.out, "w", encoding="utf-8") as f:
        json.dump(payload, f, ensure_ascii=False, separators=(",", ":"))

    print(f"OK enc={enc} total={len(holidays)} counts={counts} sha256={payload['source_sha256'][:12]} out={args.out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
