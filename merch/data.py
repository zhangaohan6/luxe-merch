"""Data layer: a synthetic luxury catalogue + real-CSV adapters.

A product is a plain dict:
    {brand, category, name, full_price, sale_price, discount_pct, origin}

Real loader targets the **SSENSE** product export (pipe-delimited), a real high-end /
luxury e-commerce catalogue with full-price, sale-price and discount — ideal for price
architecture and markdown-discipline analysis.
"""
from __future__ import annotations

import csv
import random

# brand → (tier_median_price, breadth_weight, markdown_propensity 0..1)
_SYNTH_BRANDS = {
    "Hermès":          (2600, 4, 0.02),
    "Chanel":          (2200, 5, 0.05),
    "Louis Vuitton":   (1900, 8, 0.04),
    "Dior":            (1700, 7, 0.08),
    "Gucci":           (1200, 9, 0.18),
    "Prada":           (1100, 7, 0.15),
    "Balenciaga":      (950,  6, 0.25),
    "Saint Laurent":   (1300, 6, 0.12),
    "Bottega Veneta":  (1800, 5, 0.06),
    "Off-White":       (650,  6, 0.40),
    "Acne Studios":    (520,  6, 0.35),
    "Maison Margiela": (700,  5, 0.30),
}
_SYNTH_CATS = ["bags", "shoes", "ready-to-wear", "knitwear", "accessories", "jewelry"]
_ORIGINS = ["Italy", "France", "Spain", "United States", "United Kingdom", "Portugal"]


def generate_synthetic(n: int = 6000, seed: int = 9) -> list[dict]:
    rng = random.Random(seed)
    brands = list(_SYNTH_BRANDS)
    weights = [_SYNTH_BRANDS[b][1] for b in brands]
    out: list[dict] = []
    for _ in range(n):
        brand = rng.choices(brands, weights=weights, k=1)[0]
        med, _, markdown_p = _SYNTH_BRANDS[brand]
        cat = rng.choice(_SYNTH_CATS)
        cat_mult = {"bags": 1.6, "jewelry": 1.8, "shoes": 0.9, "ready-to-wear": 1.1,
                    "knitwear": 0.7, "accessories": 0.4}[cat]
        full = max(80, rng.lognormvariate(0, 0.45) * med * cat_mult)
        on_sale = rng.random() < markdown_p
        disc = rng.choice([20, 30, 40, 50, 60]) if on_sale else 0
        sale = round(full * (1 - disc / 100), 2)
        origin = rng.choice(_ORIGINS)
        out.append({
            "brand": brand, "category": cat, "name": f"{brand} {cat} item",
            "full_price": round(full, 2), "sale_price": sale,
            "discount_pct": disc, "origin": origin,
        })
    return out


# --------------------------------------------------------------- real adapters
def _f(x, default=0.0):
    try:
        return float(str(x).replace("$", "").replace(",", "").strip())
    except (TypeError, ValueError):
        return default


def load_csv(path: str, schema: str = "ssense") -> list[dict]:
    delim = "|" if schema == "ssense" else ","
    out: list[dict] = []
    with open(path, newline="", encoding="utf-8", errors="ignore") as f:
        reader = csv.DictReader(f, delimiter=delim)
        cols = {c.lower().strip(): c for c in (reader.fieldnames or [])}

        def pick(*names):
            for n in names:
                if n in cols:
                    return cols[n]
            return None

        c_brand = pick("brand", "brand_name")
        c_cat = pick("sub-category", "category", "department name", "product_category")
        c_name = pick("name", "title", "product_name")
        c_full = pick("full-price", "full_price", "price", "original_price", "retail_price")
        c_sale = pick("sale-price", "sale_price", "final_price", "discounted_price")
        c_disc = pick("discount-percent", "discount_pct", "discount")
        c_origin = pick("origin", "country", "made_in")

        for r in reader:
            full = _f(r.get(c_full)) if c_full else 0.0
            if full <= 0:
                continue
            sale = _f(r.get(c_sale)) if c_sale else full
            if sale <= 0:
                sale = full
            disc = _f(r.get(c_disc)) if c_disc else 0.0
            if not disc and full > 0:
                disc = round(max(0.0, (full - sale) / full * 100), 1)
            out.append({
                "brand": (r.get(c_brand, "") or "Unknown").strip() if c_brand else "Unknown",
                "category": (r.get(c_cat, "") or "").strip() if c_cat else "",
                "name": (r.get(c_name, "") or "").strip() if c_name else "",
                "full_price": round(full, 2),
                "sale_price": round(sale, 2),
                "discount_pct": round(disc, 1),
                "origin": (r.get(c_origin, "") or "").strip() if c_origin else "",
            })
    return out
