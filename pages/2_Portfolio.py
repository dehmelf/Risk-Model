# Portfolio Overview Page
import streamlit as st
import httpx
import pandas as pd
import plotly.express as px

API_BASE = "http://localhost:8000/api"

st.set_page_config(page_title="Portfolio Overview", layout="wide")

st.title("📁 Portfolio Overview")

# Fetch holdings
holdings = []
with st.spinner("Loading holdings …"):
    resp = httpx.get(f"{API_BASE}/portfolio/holdings")
    holdings = resp.json()

df_hold = pd.DataFrame(holdings)

col1, col2 = st.columns([2,1])

with col1:
    st.dataframe(df_hold, use_container_width=True)

with col2:
    fig = px.pie(df_hold, values="market_value", names="ticker", title="Weights by MV")
    st.plotly_chart(fig, use_container_width=True)

