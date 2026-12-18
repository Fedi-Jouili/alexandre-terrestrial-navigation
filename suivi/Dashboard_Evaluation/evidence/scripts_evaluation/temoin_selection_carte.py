import json
import plotly.graph_objects as go
import streamlit as st
st.title("Témoin sélection carte")
fig = go.Figure(go.Scattermap(lon=[30, 45, 60], lat=[35, 36, 30], mode="markers", marker=dict(size=20), customdata=["A1", "B2", "C3"], name="pts"))
fig.update_layout(map=dict(style="white-bg", center=dict(lon=45, lat=33), zoom=2.5), height=500, clickmode="event+select", margin=dict(l=0, r=0, t=0, b=0))
ev = st.plotly_chart(fig, on_select="rerun", selection_mode=("points",), key="m", theme=None)
st.markdown("SELECTION=" + json.dumps(ev.get("selection") if ev else None, default=str))
fig2 = go.Figure(go.Scatter(x=[1, 2, 3], y=[1, 2, 1], mode="markers", marker=dict(size=20), customdata=["X1", "Y2", "Z3"]))
fig2.update_layout(height=300, clickmode="event+select")
ev2 = st.plotly_chart(fig2, on_select="rerun", selection_mode=("points",), key="c", theme=None)
st.markdown("SELECTION2=" + json.dumps(ev2.get("selection") if ev2 else None, default=str))
