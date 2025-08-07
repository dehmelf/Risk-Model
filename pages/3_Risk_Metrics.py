# Risk Metrics Page
import streamlit as st
import httpx
import pandas as pd

API_BASE = "http://localhost:8000/api"

st.set_page_config(page_title="Risk Metrics", layout="wide")

st.title("⚖️ Risk Metrics")

st.sidebar.header("Inputs")
holdings_json = st.sidebar.text_area("Holdings JSON", """
[
{"ticker":"AAPL","shares":100,"last_price":190.5,"market_value":19050},
{"ticker":"MSFT","shares":50,"last_price":330.0,"market_value":16500},
{"ticker":"GOOGL","shares":20,"last_price":132.0,"market_value":2640}
]""")
prices_json = st.sidebar.text_area("Prices JSON", "{}")

if st.sidebar.button("Run Risk"):
    payload = {
        "holdings": pd.read_json(holdings_json).to_dict(orient="records"),
        "prices": {},  # Expect user to fill or API fetch later
    }
    with st.spinner("Calculating …"):
        resp = httpx.post(f"{API_BASE}/risk/portfolio", json=payload)
    data = resp.json()
    st.json(data)

