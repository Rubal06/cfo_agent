# ui/app.py
import sys
import os
import streamlit as st
import requests
import pandas as pd
import plotly.express as px

# ------------------------------
# Page config
# ------------------------------
st.set_page_config(page_title="CFO Agent Dashboard", layout="wide")

# ------------------------------
# Sidebar: Navigation + Login
# ------------------------------
st.sidebar.title("CFO Agent Dashboard")
st.sidebar.write("Navigation")

page = st.sidebar.radio("Go to", ["Home", "Upload Report", "Profile"])

# Login form
with st.sidebar.expander("Login"):
    username = st.text_input("Username")
    password = st.text_input("Password", type="password")
    login_btn = st.button("Login")
    if login_btn:
        if username == "admin" and password == "1234":
            st.success("Logged in!")
        else:
            st.error("Invalid credentials")

st.sidebar.write("Welcome, Admin!")

# ------------------------------
# Page Header
# ------------------------------
col1, col2, col3 = st.columns([1,6,1])
with col2:
    st.markdown("<h1 style='text-align:center'>CFO Agent Dashboard</h1>", unsafe_allow_html=True)

# ------------------------------
# Add parent directory to find agents & tools
# ------------------------------
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
from agents.cfo_agent import analyze_excel, analyze_pdf

# ------------------------------
# Home Page
# ------------------------------
if page == "Home":
    st.title("Welcome to CFO Agent Dashboard")
    st.write("This is your home page. You can view metrics, alerts, and charts here.")

# ------------------------------
# Upload Report Page
# ------------------------------
elif page == "Upload Report":
    st.subheader("Upload Excel or PDF Report")
    uploaded_file = st.file_uploader("Choose a file", type=["xlsx", "pdf"])

    if uploaded_file:
        save_path = os.path.join("data", uploaded_file.name)
        os.makedirs("data", exist_ok=True)
        with open(save_path, "wb") as f:
            f.write(uploaded_file.getbuffer())
        st.success(f"File saved as {save_path}")

        # ---------- Excel ----------
        if uploaded_file.name.endswith(".xlsx"):
            try:
                api_url = "http://127.0.0.1:8000/analyze_excel"
                response = requests.post(api_url, json={"file_path": save_path})
                if response.status_code == 200:
                    result = response.json()
                    metrics = result["metrics"]
                    alerts = result["alerts"]

                    # ---------------- KPIs ----------------
                    st.subheader("Key Metrics")
                    col1, col2, col3 = st.columns(3)
                    col1.metric("Revenue", f"${metrics.get('Revenue',0):,.2f}")
                    col2.metric("Expenses", f"${metrics.get('Expenses',0):,.2f}")
                    col3.metric("Profit", f"${metrics.get('Profit',0):,.2f}")

                    # ---------------- Alerts ----------------
                    if alerts:
                        st.subheader("Alerts")
                        for alert in alerts:
                            st.warning(alert)

                    # ---------------- Charts ----------------
                    df_chart = pd.DataFrame([{"Category": k, "Revenue": v} for k, v in metrics.get("RevenueByCategory", {}).items()])
                    if not df_chart.empty:
                        st.subheader("Revenue by Category")
                        fig_bar = px.bar(df_chart, x="Category", y="Revenue", color="Revenue", text="Revenue")
                        fig_bar.update_traces(texttemplate="$%{text:,.2f}", textposition="outside")
                        st.plotly_chart(fig_bar, use_container_width=True)

                        fig_pie = px.pie(df_chart, names="Category", values="Revenue", title="Revenue Distribution")
                        st.plotly_chart(fig_pie, use_container_width=True)
                    else:
                        st.subheader("Revenue vs Expenses")
                        fig = px.bar(
                            x=["Revenue","Expenses"],
                            y=[metrics.get("Revenue",0), metrics.get("Expenses",0)],
                            text=[metrics.get("Revenue",0), metrics.get("Expenses",0)],
                            title="Revenue vs Expenses"
                        )
                        fig.update_traces(texttemplate="$%{text:,.2f}", textposition="outside", marker_color=['green','red'])
                        st.plotly_chart(fig, use_container_width=True)

                else:
                    st.error("Backend error: failed to get metrics")
            except requests.exceptions.RequestException as e:
                st.error(f"Connection error: {e}")

        # ---------- PDF ----------
        elif uploaded_file.name.endswith(".pdf"):
            pdf_result = analyze_pdf(save_path)
            metrics = pdf_result["metrics"]
            alerts = pdf_result["alerts"]
            ai_summary = pdf_result["ai_summary"]

            # ---------------- KPIs ----------------
            st.subheader("Key Metrics")
            col1, col2, col3 = st.columns(3)
            col1.metric("Revenue", f"${metrics['Revenue']:,.2f}")
            col2.metric("Expenses", f"${metrics['Expenses']:,.2f}")
            col3.metric("Profit", f"${metrics['Profit']:,.2f}")

            # ---------------- Alerts ----------------
            if alerts:
                st.subheader("Alerts")
                for alert in alerts:
                    st.warning(alert)

            # ---------------- Charts ----------------
            df_chart = pd.DataFrame([{"Category": k, "Revenue": v} for k,v in metrics.get("RevenueByCategory", {}).items()])
            if not df_chart.empty:
                st.subheader("Revenue by Category")
                fig_bar = px.bar(df_chart, x="Category", y="Revenue", color="Revenue", text="Revenue")
                fig_bar.update_traces(texttemplate="$%{text:,.2f}", textposition="outside")
                st.plotly_chart(fig_bar, use_container_width=True)

                fig_pie = px.pie(df_chart, names="Category", values="Revenue", title="Revenue Distribution")
                st.plotly_chart(fig_pie, use_container_width=True)
            else:
                st.subheader("Revenue vs Expenses")
                fig = px.bar(
                    x=["Revenue","Expenses"],
                    y=[metrics.get("Revenue",0), metrics.get("Expenses",0)],
                    text=[metrics.get("Revenue",0), metrics.get("Expenses",0)],
                    title="Revenue vs Expenses"
                )
                fig.update_traces(texttemplate="$%{text:,.2f}", textposition="outside", marker_color=['green','red'])
                st.plotly_chart(fig, use_container_width=True)

            # ---------------- PDF Text & AI Summary ----------------
            with st.expander("PDF Text Preview"):
                st.text(pdf_result["text_preview"][:2000])

            with st.expander("AI Summary (Hugging Face)"):
                st.write(ai_summary)

# ------------------------------
# Profile Page
# ------------------------------
elif page == "Profile":
    st.subheader("User Profile")
    st.write(f"Username: {username}")
    st.write("Role: Admin")
