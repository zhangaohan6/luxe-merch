"""Streamlit dashboard for luxe-merch.

Run:  streamlit run app.py     (needs: pip install streamlit pandas)
"""
import os
import sys

import pandas as pd
import streamlit as st

sys.path.insert(0, os.path.dirname(__file__))

from merch import data, markdown, pricing

st.set_page_config(page_title="Luxe Merch", page_icon="🏷️", layout="wide")
st.title("🏷️ Luxe Merch — Luxury Assortment & Price Architecture")
st.caption("Price positioning · markdown discipline · category ladder — luxury merchandising analytics")

with st.sidebar:
    st.header("Data")
    up = st.file_uploader("Luxury product CSV (optional)", type="csv")
    schema = st.selectbox("CSV schema", ["ssense", "generic"])

if up is not None:
    os.makedirs("out", exist_ok=True)
    tmp = os.path.join("out", "_up.csv")
    with open(tmp, "wb") as f:
        f.write(up.getvalue())
    products = data.load_csv(tmp, schema=schema)
    st.sidebar.success(f"{len(products):,} products")
else:
    products = data.generate_synthetic()

df = pd.DataFrame(products)
tiers = pricing.price_tiers(products)

c1, c2, c3 = st.columns(3)
c1.metric("Products", f"{len(products):,}")
c2.metric("Brands", df["brand"].nunique())
c3.metric("Median full price", f"${df['full_price'].median():,.0f}")

t1, t2, t3, t4 = st.tabs(["Price tiers", "Brand positioning", "Markdown discipline", "Category ladder"])

with t1:
    tdf = pd.DataFrame([{"band": k, "share": v["share"], "n": v["n"]} for k, v in tiers.items()])
    st.bar_chart(tdf.set_index("band")["share"])
    st.dataframe(tdf, use_container_width=True)

with t2:
    pos = pd.DataFrame(pricing.brand_positioning(products))
    st.dataframe(pos.head(25), use_container_width=True)

with t3:
    md = pd.DataFrame(markdown.markdown_by_brand(products, min_n=20))
    st.write("**Most disciplined (rarely on sale)**")
    st.dataframe(md.head(12), use_container_width=True)
    st.write("**Most promotional**")
    st.dataframe(md.tail(12).iloc[::-1], use_container_width=True)

with t4:
    cats = pd.DataFrame(pricing.category_architecture(products))
    if not cats.empty:
        st.dataframe(cats.head(25), use_container_width=True)
