#!/usr/bin/env python3
"""luxe-merch CLI — luxury assortment & price-architecture analytics.

    python3 analyze_merch.py                          # synthetic demo
    python3 analyze_merch.py --real data/ssense.csv --schema ssense
"""
import argparse
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from merch import data, report


def main():
    ap = argparse.ArgumentParser(description="Luxury assortment & price analytics")
    ap.add_argument("--real", metavar="CSV", help="real luxury product CSV")
    ap.add_argument("--schema", default="ssense", choices=["ssense", "generic"])
    ap.add_argument("--out", default="out/merch_brief.md")
    args = ap.parse_args()

    if args.real:
        products = data.load_csv(args.real, schema=args.schema)
        src = f"{args.real} ({args.schema}, {len(products):,} products)"
    else:
        products = data.generate_synthetic()
        src = f"synthetic demo ({len(products):,} products)"
    if not products:
        print("No products loaded.", file=sys.stderr)
        sys.exit(1)

    md = report.build(products)
    print(f"Source: {src}\n")
    print(md)
    os.makedirs(os.path.dirname(args.out), exist_ok=True)
    with open(args.out, "w", encoding="utf-8") as f:
        f.write(f"<!-- source: {src} -->\n\n" + md)
    print(f"\n[written to {args.out}]")


if __name__ == "__main__":
    main()
