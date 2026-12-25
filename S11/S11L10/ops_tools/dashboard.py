"""Team dashboard (Streamlit) reading the same backend API.

API_BASE_URL=http://127.0.0.1:8000 streamlit run ops_tools/dashboard.py
"""
import os

import httpx
import pandas as pd
import streamlit as st

API = os.getenv("API_BASE_URL", "http://127.0.0.1:8000")
st.set_page_config(page_title="PaddyMaddy assistant dashboard", layout="wide")
st.title("Assistant and tickets")

try:
    df = pd.DataFrame(httpx.get(f"{API}/api/tickets", timeout=5).json())
except httpx.HTTPError:
    st.error(f"The backend at {API} is not reachable. Start it with: uvicorn backend.main:app --port 8000")
    st.stop()

open_ = df[df.status != "resolved"]
a, b, c = st.columns(3)
a.metric("Open tickets", len(open_))
b.metric("Raised by the assistant", int(df.title.str.startswith("Assistant could not answer").sum()))
c.metric("Unassigned", int(open_.assignee.isna().sum()))
st.dataframe(open_[["number", "title", "priority", "queue", "status", "assignee"]], hide_index=True)
