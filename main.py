#!/usr/bin/env python3
"""BTC Tomorrow: sharpest price call wins.

Writes one committed BTC price call for tomorrow to entry.txt.
Tries a fresh live price from CoinGecko; falls back to the anchored
spot price recorded at build time when offline.
"""
import json
import os
import tempfile
import urllib.request

ANCHOR_USD = 46824  # CoinGecko BTC spot, 2026-12-08 08:35 WIB
LIVE_URL = "https://api.coingecko.com/api/v3/simple/price?ids=bitcoin&vs_currencies=usd"


def live_price():
    try:
        with urllib.request.urlopen(LIVE_URL, timeout=10) as resp:
            return float(json.load(resp)["bitcoin"]["usd"])
    except Exception:
        return None


def output_dir():
    for var in ("MAKEFUN_OUTPUT_DIR", "OUTPUT_DIR"):
        value = os.environ.get(var)
        if value:
            return value
    return tempfile.gettempdir() or os.getcwd()


def main():
    price = live_price() or ANCHOR_USD
    target = round(price * 1.047 / 100) * 100
    floor = round(price * 0.972 / 100) * 100
    entry = (
        f"BTC reclaims ${target:,} tomorrow as net spot-ETF inflows in today's "
        f"US session keep absorbing supply after the dip to ${price:,.0f}. "
        f"Call is dead on a daily close below ${floor:,}."
    )
    out_dir = output_dir()
    os.makedirs(out_dir, exist_ok=True)
    out = os.path.join(out_dir, "entry.txt")
    with open(out, "w", encoding="utf-8") as fh:
        fh.write(entry + "\n")
    print(f"wrote {out} ({len(entry)} chars)")


if __name__ == "__main__":
    main()
