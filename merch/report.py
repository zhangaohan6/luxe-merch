"""Markdown buying/merchandising brief from the pricing + markdown analysis."""
from __future__ import annotations

from . import markdown, pricing


def build(products: list[dict], top_n: int = 12) -> str:
    n = len(products)
    pos = pricing.brand_positioning(products)
    cats = pricing.category_architecture(products)
    tiers = pricing.price_tiers(products)
    origin = pricing.origin_premium(products)
    disc = markdown.discipline_extremes(products)

    L = [f"# Luxury Assortment & Price Brief — {n:,} products\n"]

    L.append("## Price tiers (assortment spread)")
    for label, cell in tiers.items():
        L.append(f"- **{label}** — {cell['share']*100:.1f}%  ({cell['n']:,})")

    L.append("\n## Brand price positioning (top by median)")
    L.append("| Brand | SKUs | Entry | Median | Ceiling |")
    L.append("|---|--:|--:|--:|--:|")
    for r in pos[:top_n]:
        L.append(f"| {r['brand']} | {r['skus']:,} | ${r['entry']:,.0f} | "
                 f"${r['median']:,.0f} | ${r['ceiling']:,.0f} |")

    L.append("\n## Markdown discipline (luxury = holds full price)")
    L.append("**Most disciplined** (rarely on sale):")
    for r in disc["most_disciplined"]:
        tail = ("full price held" if r["pct_on_sale"] == 0
                else f"avg {r['avg_discount_on_sale']:.0f}% off when discounted")
        L.append(f"- **{r['brand']}** — {r['pct_on_sale']*100:.1f}% on sale ({tail})")
    L.append("\n**Most promotional** (heavy markdown → softer demand signal):")
    for r in disc["most_promotional"]:
        L.append(f"- **{r['brand']}** — {r['pct_on_sale']*100:.1f}% on sale "
                 f"(avg {r['avg_discount_on_sale']:.0f}% off)")

    if cats:
        L.append("\n## Category price ladder")
        L.append("| Category | SKUs | Entry | Median | Ceiling |")
        L.append("|---|--:|--:|--:|--:|")
        for r in cats[:top_n]:
            L.append(f"| {r['category']} | {r['skus']:,} | ${r['entry']:,.0f} | "
                     f"${r['median']:,.0f} | ${r['ceiling']:,.0f} |")

    if origin:
        L.append("\n## Origin premium (median price by country of make)")
        for r in origin[:8]:
            L.append(f"- **{r['origin']}** — ${r['median']:,.0f} median  ({r['skus']:,} SKUs)")

    return "\n".join(L) + "\n"
