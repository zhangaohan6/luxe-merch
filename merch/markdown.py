"""Markdown / discount-discipline analysis.

In luxury, *not* discounting is a desirability signal: heritage houses hold full price,
while weaker-demand or contemporary labels mark down. This module quantifies that
discipline per brand and per category.
"""
from __future__ import annotations

from collections import defaultdict


def _summ(prods: list[dict]) -> dict:
    n = len(prods)
    on_sale = [p for p in prods if p["discount_pct"] > 0]
    avg_disc_when_on = (sum(p["discount_pct"] for p in on_sale) / len(on_sale)) if on_sale else 0.0
    return {
        "skus": n,
        "pct_on_sale": round(len(on_sale) / n, 4) if n else 0.0,
        "avg_discount_on_sale": round(avg_disc_when_on, 1),
        "blended_discount": round(sum(p["discount_pct"] for p in prods) / n, 2) if n else 0.0,
    }


def markdown_by_brand(products: list[dict], min_n: int = 20) -> list[dict]:
    by = defaultdict(list)
    for p in products:
        by[p["brand"]].append(p)
    rows = [{"brand": b, **_summ(ps)} for b, ps in by.items() if len(ps) >= min_n]
    # most disciplined first (lowest share on sale)
    return sorted(rows, key=lambda r: r["pct_on_sale"])


def markdown_by_category(products: list[dict], min_n: int = 30) -> list[dict]:
    by = defaultdict(list)
    for p in products:
        if p["category"]:
            by[p["category"]].append(p)
    rows = [{"category": c, **_summ(ps)} for c, ps in by.items() if len(ps) >= min_n]
    return sorted(rows, key=lambda r: r["pct_on_sale"])


def discipline_extremes(products: list[dict], min_n: int = 40, k: int = 5) -> dict:
    rows = markdown_by_brand(products, min_n=min_n)
    return {"most_disciplined": rows[:k], "most_promotional": rows[-k:][::-1]}
