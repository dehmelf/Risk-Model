# Streamlit Home Page
import streamlit as st
import httpx
from datetime import datetime

API_BASE = "http://localhost:8000/api"

st.set_page_config(page_title="Risk Model Dashboard", layout="wide")

st.title("📊 Portfolio Risk Management")

st.markdown(
    """This Streamlit app surfaces portfolio analytics powered by the underlying **FastAPI** service. 
    Use the sidebar to navigate between risk pages."""
)

# Quick system health check
st.subheader("System Health")
with st.spinner("Checking API /health …"):
    try:
        resp = httpx.get("http://localhost:8000/health", timeout=3)
        data = resp.json()
        st.success(f"✅ API healthy — {data['timestamp']}")
    except Exception as exc:
        st.error(f"API unreachable: {exc}")

