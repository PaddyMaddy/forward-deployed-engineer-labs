"""Streamlit operator dashboard: filters, KPIs, a chart, an editable assignment table and a CSV download.

streamlit run streamlit_app.py    ->  http://localhost:8501
"""
from __future__ import annotations

import streamlit as st

from triage import load_tickets

st.set_page_config(page_title="PaddyMaddy queue dashboard", layout="wide")


@st.cache_data
def tickets():
    return load_tickets()


df = tickets()
st.title("PaddyMaddy queue dashboard")

with st.sidebar:
    st.header("Filters")
    queues = st.multiselect("Queue", sorted(df.queue.unique()), default=sorted(df.queue.unique()))
    prios = st.multiselect("Priority", [1, 2, 3, 4], default=[1, 2, 3, 4], format_func=lambda p: f"P{p}")
    open_only = st.toggle("Open tickets only", value=True)

view = df[df.queue.isin(queues) & df.priority.isin(prios)]
if open_only:
    view = view[view.status != "resolved"]

c1, c2, c3, c4 = st.columns(4)
c1.metric("Tickets", len(view))
c2.metric("Critical (P1)", int((view.priority == 1).sum()))
c3.metric("Unassigned", int((view.assignee == "").sum()))
c4.metric("Older than 24 h", int((view.age_hours > 24).sum()))

st.subheader("Tickets per queue")
st.bar_chart(view.groupby("queue").size().rename("tickets"))

st.subheader("Assign tickets")
edited = st.data_editor(
    view[["number", "title", "priority", "queue", "status", "assignee", "age_hours"]],
    column_config={"assignee": st.column_config.SelectboxColumn("Assignee", options=["", "Paddy", "Maddy"]),
                   "age_hours": st.column_config.NumberColumn("Age (h)", format="%.1f")},
    disabled=["number", "title", "priority", "queue", "status", "age_hours"], hide_index=True, key="editor")
changes = edited[edited.assignee != view.set_index("number").loc[edited.number, "assignee"].values]
if st.button("Save assignments", type="primary", disabled=changes.empty):
    st.session_state["saved"] = changes[["number", "assignee"]].to_dict("records")   # here you would PATCH the tickets API
if "saved" in st.session_state:
    st.success(f"Saved {len(st.session_state['saved'])} assignment(s): " + ", ".join(f"{r['number']} -> {r['assignee'] or 'nobody'}" for r in st.session_state["saved"]))

st.download_button("Download CSV", view.to_csv(index=False), file_name="tickets.csv", mime="text/csv")
