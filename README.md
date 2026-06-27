# Luxe Merch — Luxury Assortment & Price-Architecture Analytics

A Python tool that turns a **luxury product catalogue** into a **buying / merchandising
brief**: how the assortment is spread across price tiers, where each brand sits on the price
ladder (entry / median / ceiling), **which houses hold full price vs mark down** (a
desirability signal), and how categories and country-of-origin are priced. This is the
analysis a luxury **merchandising / buying / pricing-strategy** team runs — made reproducible.

Third project in a CS-meets-luxury portfolio, alongside
[`luxe-pulse`](https://github.com/zhangaohan6/luxe-pulse) (brand social/review NLP) and
[`luxe-clientele`](https://github.com/zhangaohan6/luxe-clientele) (RFM / CLV clienteling) —
together they cover **product, voice and client**, the three data surfaces of a maison.

## What it computes

- **Price tiers** — how the assortment spreads across luxury price bands.
- **Brand price positioning** — SKU breadth + price ladder (entry / median / ceiling) per brand.
- **Markdown discipline** — % of SKUs on sale and average discount per brand; in luxury,
  *holding full price* is a demand/desirability signal, heavy markdown is a soft-demand one.
- **Category price ladder** — entry/median/ceiling by product category.
- **Origin premium** — median price by country of make (the "Made in Italy / France" effect).

## Quick start

```bash
pip install pandas
python3 analyze_merch.py                                  # synthetic demo
python3 analyze_merch.py --real data/ssense.csv --schema ssense
streamlit run app.py                                      # interactive dashboard
```

`--schema generic` expects `brand,category,price[,sale_price,discount_pct,origin]`; the
loader derives discount from price vs sale-price when a discount column is absent.

## Validation on real data — 28,992 SSENSE products

Validated on a real **SSENSE** catalogue snapshot (a high-end / luxury e-commerce retailer) —
**28,992 products across 438 brands** (pipe-delimited export, full-price + sale-price +
discount + origin):

- **The assortment skews to accessible luxury** — 46% of SKUs sit in the **$250–750** band
  and only **0.3% above $5k**; the entry/ceiling ladder makes the price architecture explicit.
- **Markdown discipline separates the houses**: **Moncler / Moncler Genius hold full price
  (0% on sale)** — a clear desirability signal — while several contemporary labels run
  **~100% of SKUs on sale at 47–60% off**, a soft-demand tell a buyer should act on.
- **Category ladder**: outerwear leads — **fur/shearling (~$3.1k median), leather jackets
  (~$2.6k), trench coats (~$2.4k)** — vs sub-$500 medians for soft accessories.

> A seeded **synthetic luxury catalogue** ships too (heritage houses priced high & rarely
> discounted, contemporary labels cheaper & promotional), so `python3 analyze_merch.py` runs
> with zero setup and the tests are deterministic. The 14 MB source CSV is **not** committed
> (`data/` is git-ignored).

## Layout
```
merch/
  data.py        # synthetic catalogue + real loaders (SSENSE pipe / generic)
  pricing.py     # brand positioning, category ladder, origin premium, price tiers
  markdown.py    # markdown / discount-discipline analysis
  report.py      # markdown buying brief
analyze_merch.py # CLI (--real, --schema)
app.py           # Streamlit dashboard
tests/           # 6 unit tests (positioning, tiers, discipline, discount derivation, parsing)
```

## Tests
```bash
python3 -m pytest -q
```

*Author: Aohan Zhang · MIT License*
