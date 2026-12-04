
import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import joblib
import requests

st.set_page_config(
    page_title="RiskWise AI",
    page_icon="📦",
    layout="wide"
)

# Load project files
@st.cache_resource
def load_model():
    return joblib.load("riskwise_model.pkl")

@st.cache_data
def load_data():
    return pd.read_csv("riskwise_data.csv")

model = load_model()
df = load_data()
columns = joblib.load("model_columns.pkl")

# Theme
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

html, body, [class*="css"] {
    font-family: 'Inter', sans-serif;
}

.stApp {
    background: #080F1D;
    color: #EAF2FF;
}

[data-testid="stSidebar"] {
    background: #0D192B;
    border-right: 1px solid #20334D;
}

[data-testid="stSidebar"] * {
    color: #EAF2FF;
}

.hero {
    background: linear-gradient(120deg,#102747,#123D66,#087E9B);
    padding: 32px;
    border-radius: 18px;
    border: 1px solid #28577C;
    margin-bottom: 25px;
}

.hero h1 {
    font-size: 38px;
    font-weight: 800;
    margin: 0;
    color: white;
}

.hero p {
    color: #BBD9F4;
    margin-bottom: 0;
}

.metric-card {
    background: #111F33;
    border: 1px solid #243C59;
    border-radius: 15px;
    padding: 20px;
    min-height: 115px;
}

.metric-label {
    color: #9DB3CC;
    font-size: 13px;
}

.metric-value {
    color: #F1F7FF;
    font-size: 29px;
    font-weight: 800;
    margin-top: 8px;
}

.section-title {
    font-size: 21px;
    font-weight: 700;
    color: #F1F7FF;
    margin-top: 20px;
}

.small-note {
    color: #8FA8C3;
    font-size: 12px;
}

div[data-testid="stButton"] button {
    background: linear-gradient(90deg,#087ECA,#00A6C7);
    color: white;
    border: none;
    border-radius: 9px;
    font-weight: 700;
    width: 100%;
    padding: 12px;
}

div[data-testid="stButton"] button:hover {
    background: #08A9D0;
    color: white;
    border: none;
}

</style>
""", unsafe_allow_html=True)

# Main statistics
total = len(df)
delayed = int(df["Supply_Risk_Flag"].sum())
ontime = total - delayed
delay_rate = delayed / total * 100

# Sidebar
with st.sidebar:
    st.markdown("# 📦 RiskWise AI")
    st.caption("SUPPLY CHAIN INTELLIGENCE")
    st.markdown("---")

    page = st.radio(
        "MAIN MENU",
        [
            "Overview",
            "Disruption Analysis",
            "Supplier Intelligence",
            "Delay Analytics",
            "AI Risk Checker"
        ]
    )

    st.markdown("---")
    st.caption("MODEL STATUS")
    st.markdown("🟡 Experimental")
    st.caption("Random Forest | 5-fold accuracy: 49.7%")
    st.markdown("---")
    st.caption("RiskWise AI • 2026")

# Hero
st.markdown("""
<div class="hero">
    <h1>RiskWise AI</h1>
    <p>Intelligent Supply Chain Risk Monitoring & Analytics</p>
    <p>Monitor delivery performance, analyse disruptions
    and explore experimental AI risk estimates.</p>
</div>
""", unsafe_allow_html=True)

def metric(label, value):
    st.markdown(f"""
    <div class="metric-card">
        <div class="metric-label">{label}</div>
        <div class="metric-value">{value}</div>
    </div>
    """, unsafe_allow_html=True)

# Overview
if page == "Overview":

    st.markdown("### Supply Chain Overview")

    c1, c2, c3, c4 = st.columns(4)

    with c1:
        metric("TOTAL ORDERS", f"{total:,}")
    with c2:
        metric("DELAYED ORDERS", f"{delayed:,}")
    with c3:
        metric("ON-TIME ORDERS", f"{ontime:,}")
    with c4:
        metric("DELAY RATE", f"{delay_rate:.1f}%")

    st.markdown('<div class="section-title">Delivery Performance</div>',
                unsafe_allow_html=True)

    left, right = st.columns(2)

    with left:
        fig = px.pie(
            names=["Delayed", "On-time"],
            values=[delayed, ontime],
            hole=0.65,
            color_discrete_sequence=["#00B8D9", "#315B91"]
        )
        fig.update_layout(
            template="plotly_dark",
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            title="Delivery Status",
            font_color="#EAF2FF"
        )
        st.plotly_chart(fig, use_container_width=True)

    with right:
        disruption = (
            df["Disruption_Type"]
            .dropna()
            .value_counts()
            .reset_index()
        )
        disruption.columns = ["Disruption", "Orders"]

        fig = px.bar(
            disruption,
            x="Disruption",
            y="Orders",
            color="Disruption",
            text="Orders",
            color_discrete_sequence=px.colors.sequential.Teal
        )
        fig.update_layout(
            template="plotly_dark",
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            title="Disruption Overview",
            showlegend=False
        )
        st.plotly_chart(fig, use_container_width=True)

# Disruptions
elif page == "Disruption Analysis":

    st.markdown("### Disruption Intelligence")

    disruption = (
        df["Disruption_Type"]
        .dropna()
        .value_counts()
        .reset_index()
    )
    disruption.columns = ["Disruption", "Orders"]

    fig = px.bar(
        disruption,
        x="Disruption",
        y="Orders",
        color="Disruption",
        text="Orders",
        color_discrete_sequence=px.colors.sequential.Teal
    )
    fig.update_layout(
        template="plotly_dark",
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        showlegend=False,
        title="Orders by Disruption Type"
    )
    st.plotly_chart(fig, use_container_width=True)

    st.dataframe(disruption, use_container_width=True)

# Suppliers
elif page == "Supplier Intelligence":

    st.markdown("### Supplier Performance")

    supplier = df.groupby("Supplier_ID").agg(
        Orders=("Order_ID", "count"),
        Delayed=("Supply_Risk_Flag", "sum"),
        Reliability=("Supplier_Reliability_Score", "mean")
    ).reset_index()

    supplier["Delay Rate (%)"] = (
        supplier["Delayed"] / supplier["Orders"] * 100
    )

    fig = px.bar(
        supplier,
        x="Supplier_ID",
        y="Delay Rate (%)",
        color="Reliability",
        hover_data=["Orders", "Delayed"],
        color_continuous_scale="Teal"
    )

    fig.update_layout(
        template="plotly_dark",
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        title="Supplier-wise Delay Rate"
    )

    st.plotly_chart(fig, use_container_width=True)
    st.dataframe(supplier, use_container_width=True)

# Delay Analytics
elif page == "Delay Analytics":

    st.markdown("### Delivery Delay Analytics")

    delay_data = (
        df["Delay_Days"]
        .value_counts()
        .sort_index()
        .reset_index()
    )
    delay_data.columns = ["Delay Days", "Orders"]

    average = df["Delay_Days"].mean()

    c1, c2 = st.columns(2)

    with c1:
        metric("AVERAGE DELAY", f"{average:.2f} days")
    with c2:
        metric("MAXIMUM DELAY", f"{df['Delay_Days'].max()} days")

    fig = px.bar(
        delay_data,
        x="Delay Days",
        y="Orders",
        text="Orders",
        color="Orders",
        color_continuous_scale="Teal"
    )

    fig.update_layout(
        template="plotly_dark",
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        title="Delivery Delay Distribution"
    )

    st.plotly_chart(fig, use_container_width=True)

# AI Risk Checker

elif page == "AI Risk Checker":

    import requests

    st.header("AI Supply Risk Checker")

    st.warning("Experimental model. Predictions are not validated for real-world decisions.")

    values = {}

    with st.form("risk_form"):

        for col in columns:

            if col.startswith(("Product_Category_", "Shipping_Mode_")):
                values[col] = st.selectbox(
                    col,
                    [False, True]
                )
            else:
                default = (
                    float(df[col].median())
                    if col in df.columns else 0.0
                )

                values[col] = st.number_input(
                    col,
                    value=default
                )

        submitted = st.form_submit_button(
            "ANALYSE SUPPLY RISK"
        )

    if submitted:

        input_data = {
            col: values[col]
            for col in columns
        }

        try:
            response = requests.post(
                "https://ai-supply-chain-risk-predictor.onrender.com/predict",
                json={"features": input_data}
            )

            if response.status_code == 200:

                result = response.json()

                st.metric(
                    "Risk Probability",
                    str(result["risk_probability"]) + "%"
                )

                st.subheader(
                    "Prediction: " + result["risk_status"]
                )

            else:
                st.error(response.text)

        except requests.exceptions.ConnectionError:
            st.error("Backend is not running. Start FastAPI first.")
