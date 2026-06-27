import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from merch import data, markdown, pricing


def test_synthetic_shape():
    p = data.generate_synthetic(n=500, seed=1)
    assert len(p) == 500
    assert all(x["full_price"] > 0 and x["sale_price"] <= x["full_price"] for x in p)


def test_brand_positioning_ordered_and_laddered():
    p = data.generate_synthetic(n=4000, seed=2)
    rows = pricing.brand_positioning(p, min_n=20)
    assert rows and rows[0]["median"] >= rows[-1]["median"]      # sorted desc
    for r in rows:
        assert r["entry"] <= r["median"] <= r["ceiling"]


def test_price_tiers_sum_to_one():
    p = data.generate_synthetic(n=2000, seed=3)
    tiers = pricing.price_tiers(p)
    assert abs(sum(c["share"] for c in tiers.values()) - 1.0) < 1e-6


def test_markdown_discipline_ranks_low_sale_first():
    p = data.generate_synthetic(n=4000, seed=4)
    rows = markdown.markdown_by_brand(p, min_n=20)
    assert rows[0]["pct_on_sale"] <= rows[-1]["pct_on_sale"]
    # Hermès is configured to almost never discount → should beat Off-White
    by = {r["brand"]: r["pct_on_sale"] for r in rows}
    if "Hermès" in by and "Off-White" in by:
        assert by["Hermès"] < by["Off-White"]


def test_discount_derived_when_missing(tmp_path):
    p = tmp_path / "x.csv"
    p.write_text(
        "brand,category,name,price,sale_price\n"
        "Gucci,bags,Bag,1000,700\n"          # 30% off, discount column absent
        "Prada,shoes,Shoe,800,800\n",        # full price
        encoding="utf-8",
    )
    prods = data.load_csv(str(p), schema="generic")
    g = next(x for x in prods if x["brand"] == "Gucci")
    assert abs(g["discount_pct"] - 30.0) < 0.1


def test_ssense_pipe_parsing(tmp_path):
    p = tmp_path / "s.csv"
    p.write_text(
        "creation-date|sub-category|brand|name|sku|description|origin|composition|full-price|sale-price|discount-percent|remaining-sizes|image\n"
        "2020-01-01|bags|Gucci|GG Bag|123|desc|Italy|leather|1200|1200|0|S|img\n"
        "2020-01-02|shoes|Off-White|Sneaker|456|desc|Italy|leather|500|300|40|42|img\n",
        encoding="utf-8",
    )
    prods = data.load_csv(str(p), schema="ssense")
    assert len(prods) == 2
    off = next(x for x in prods if x["brand"] == "Off-White")
    assert off["discount_pct"] == 40.0 and off["origin"] == "Italy"
