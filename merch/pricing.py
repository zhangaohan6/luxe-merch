"""Price architecture: brand positioning, category price ladder, origin premium."""
from __future__ import annotations

from collections import defaultdict


def _median(xs: list[float]) -> float:
    if not xs:
        return 0.0
    s = sorted(xs)
    n = len(s)
    return s[n // 2] if n % 2 else (s[n // 2 - 1] + s[n // 2]) / 2


def _pct(xs: list[float], p: float) -> float:
    if not xs:
        return 0.0
    s = sorted(xs)
    i = max(0, min(len(s) - 1, int(round(p / 100 * (len(s) - 1)))))
    return s[i]


def brand_positioning(products: list[dict], min_n: int = 20) -> list[dict]:
    """Per brand: SKU breadth + price ladder (entry / median / ceiling)."""
    by = defaultdict(list)
    for p in products:
        by[p["brand"]].append(p["full_price"])
    rows = []
    for brand, prices in by.items():
        if len(prices) < min_n:
            continue
        rows.append({
            "brand": brand, "skus": len(prices),
            "entry": round(_pct(prices, 10), 0),
            "median": round(_median(prices), 0),
            "ceiling": round(_pct(prices, 90), 0),
        })
    return sorted(rows, key=lambda r: r["median"], reverse=True)


def category_architecture(products: list[dict], min_n: int = 30) -> list[dict]:
    by = defaultdict(list)
    for p in products:
        if p["category"]:
            by[p["category"]].append(p["full_price"])
    rows = []
    for cat, prices in by.items():
        if len(prices) < min_n:
            continue
        rows.append({"category": cat, "skus": len(prices),
                     "entry": round(_pct(prices, 10), 0),
                     "median": round(_median(prices), 0),
                     "ceiling": round(_pct(prices, 90), 0)})
    return sorted(rows, key=lambda r: r["median"], reverse=True)


def origin_premium(products: list[dict], min_n: int = 50) -> list[dict]:
    """Median price by country of origin — the 'Made in Italy / France' premium."""
    by = defaultdict(list)
    for p in products:
        if p.get("origin"):
            by[p["origin"]].append(p["full_price"])
    rows = [{"origin": o, "skus": len(ps), "median": round(_median(ps), 0)}
            for o, ps in by.items() if len(ps) >= min_n]
    return sorted(rows, key=lambda r: r["median"], reverse=True)


def price_tiers(products: list[dict]) -> dict:
    """Distribution of the assortment across luxury price bands."""
    bands = [("<$250", 0, 250), ("$250–750", 250, 750), ("$750–2k", 750, 2000),
             ("$2k–5k", 2000, 5000), ("$5k+", 5000, float("inf"))]
    counts = {label: 0 for label, _, _ in bands}
    for p in products:
        v = p["full_price"]
        for label, lo, hi in bands:
            if lo <= v < hi:
                counts[label] += 1
                break
    total = sum(counts.values()) or 1
    return {label: {"n": c, "share": round(c / total, 4)} for label, c in counts.items()}
