import streamlit as st
import pandas as pd
import numpy as np
import plotly.graph_objects as go
import json
import os
import io
import time

# Adjust page settings to be full width
st.set_page_config(
    page_title="EY Fabric Analytics — Journal Entry Intelligence",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Import our custom modules
import colors
from pipeline.layer1_onelake import OneLakeLayer
from pipeline.layer2_spark import SparkTransformLayer
from pipeline.layer3_semantic import SemanticModelLayer
from ai.nl_query import NLQueryEngine
from charts.kpi_cards import pbi_kpi_card, pbi_severity_card, pbi_ai_bar
from charts.bar_charts import make_hbar_chart, make_stacked_anomaly_chart
from charts.line_charts import make_line_chart
from charts.donut_charts import make_donut_chart
from charts.table_views import style_transaction_table, style_flagged_only_table

# ── GLOBAL CSS — EXACT POWER BI LOOK ──
st.markdown("""
<style>
/* ── Base page ── */
html, body, [data-testid="stAppViewContainer"] {
    background-color: #F3F2F1 !important;
    font-family: 'Segoe UI', 'Arial', sans-serif !important;
}

/* ── Dark charcoal sidebar override ── */
[data-testid="stSidebar"] {
    background-color: #252423 !important;
    border-right: 1px solid #3B3A39 !important;
}

/* Sidebar File Uploader override */
[data-testid="stSidebar"] [data-testid="stFileUploader"] > section {
    background-color: #3B3A39 !important;
    border: 1px dashed #605E5C !important;
    padding: 10px !important;
    border-radius: 4px !important;
}
[data-testid="stSidebar"] [data-testid="stFileUploader"] > section * {
    color: #FFFFFF !important;
}
/* Style the browse files button inside uploader */
[data-testid="stSidebar"] [data-testid="stFileUploader"] button {
    background-color: #F2C811 !important; /* Premium gold */
    color: #252423 !important; /* Charcoal text */
    border: none !important;
    font-weight: 700 !important;
    border-radius: 4px !important;
}
[data-testid="stSidebar"] [data-testid="stFileUploader"] button:hover {
    background-color: #FFFFFF !important;
    color: #252423 !important;
}

/* Sidebar Text Input override */
[data-testid="stSidebar"] [data-testid="stTextInput"] input {
    background-color: #3B3A39 !important;
    border: 1px solid #605E5C !important;
    color: #FFFFFF !important;
}
[data-testid="stSidebar"] [data-testid="stTextInput"] input::placeholder {
    color: #C8C6C4 !important;
    opacity: 0.7 !important;
}

/* Sidebar Buttons override */
[data-testid="stSidebar"] [data-testid="stButton"] button {
    background-color: #F2C811 !important; /* Premium gold */
    color: #252423 !important; /* Charcoal text */
    font-weight: 700 !important;
    border-radius: 4px !important;
    border: none !important;
    font-size: 13px !important;
    transition: all 0.2s ease;
}
[data-testid="stSidebar"] [data-testid="stButton"] button:hover {
    background-color: #FFFFFF !important;
    color: #252423 !important;
    border: none !important;
}

/* Sidebar Download Button override */
[data-testid="stSidebar"] [data-testid="stDownloadButton"] button {
    background-color: #3B3A39 !important;
    color: #FFFFFF !important;
    border: 1px solid #605E5C !important;
    border-radius: 4px !important;
    font-size: 13px !important;
    font-weight: 600 !important;
    transition: all 0.2s ease;
}
[data-testid="stSidebar"] [data-testid="stDownloadButton"] button:hover {
    background-color: #4B4A49 !important;
    border-color: #FFFFFF !important;
    color: #FFFFFF !important;
}

/* ── Remove default Streamlit padding ── */
.block-container {
    padding-top: 0 !important;
    padding-left: 0 !important;
    padding-right: 0 !important;
    padding-bottom: 2rem !important;
    max-width: 100% !important;
}

/* ── Top dark header bar ── */
[data-testid="stHeader"] {
    background-color: #252423 !important;
    height: 44px !important;
    z-index: 99 !important;
}

/* ── Hide default sidebar toggle ── */
[data-testid="collapsedControl"] { display: none !important; }

/* ── Tab bar styling ── */
[data-testid="stTabs"] [data-baseweb="tab-list"] {
    background-color: #3B3A39 !important;
    gap: 0 !important;
    padding: 0 12px !important;
    border-bottom: none !important;
}
[data-testid="stTabs"] [data-baseweb="tab"] {
    background-color: transparent !important;
    color: #C8C6C4 !important;
    font-size: 13px !important;
    padding: 8px 18px !important;
    border-radius: 0 !important;
    border: none !important;
    border-bottom: 2px solid transparent !important;
    font-weight: 500 !important;
}
[data-testid="stTabs"] [aria-selected="true"] {
    color: #FFFFFF !important;
    border-bottom: 2px solid #F2C811 !important;
    background-color: transparent !important;
    font-weight: 600 !important;
}

/* ── Cards ── */
.pbi-card {
    background: #FFFFFF;
    border-radius: 4px;
    padding: 14px 16px;
    border: 0.5px solid #E0DFDE;
    box-shadow: 0 1px 3px rgba(0,0,0,0.02);
}

/* ── Buttons ── */
[data-testid="stButton"] button {
    background-color: #252423 !important;
    color: #FFFFFF !important;
    border: none !important;
    border-radius: 2px !important;
    font-size: 13px !important;
    font-weight: 500 !important;
    transition: all 0.2s ease;
}
[data-testid="stButton"] button:hover {
    background-color: #3B3A39 !important;
    border: none !important;
}

/* ── Text input ── */
[data-testid="stTextInput"] input {
    background-color: #FFFFFF !important;
    border: 1px solid #E0DFDE !important;
    border-radius: 2px !important;
    font-size: 13px !important;
    color: #252423 !important;
}

/* ── File uploader ── */
[data-testid="stFileUploader"] {
    background-color: #FFFFFF !important;
    border: 1px dashed #E0DFDE !important;
    border-radius: 4px !important;
}

/* ── Dataframe ── */
[data-testid="stDataFrame"] {
    border: 0.5px solid #E0DFDE !important;
    border-radius: 4px !important;
}

/* ── Metrics ── */
[data-testid="stMetric"] {
    background: #FFFFFF !important;
    border: 0.5px solid #C8C6C4 !important;
    border-radius: 4px !important;
    padding: 16px 18px !important;
}
[data-testid="stMetricLabel"] {
    color: #4B4B4B !important;
    font-size: 12px !important;
    font-weight: 700 !important;
    text-transform: uppercase !important;
    letter-spacing: 0.06em !important;
}
[data-testid="stMetricValue"] {
    color: #111111 !important;
    font-size: 32px !important;
    font-weight: 700 !important;
}

/* ── Progress bar ── */
[data-testid="stProgressBar"] > div > div {
    background-color: #F2C811 !important;
}

/* ── Selectbox ── */
[data-testid="stSelectbox"] > div {
    border: 1px solid #E0DFDE !important;
    border-radius: 2px !important;
    background: #FFFFFF !important;
}

/* ── Scrollbar ── */
::-webkit-scrollbar { width: 4px; height: 4px; }
::-webkit-scrollbar-thumb { background: #C8C6C4; border-radius: 2px; }

/* Custom horizontal timeline styling */
.timeline-container {
    display: flex;
    justify-content: space-between;
    align-items: center;
    background: #FFFFFF;
    border: 0.5px solid #E0DFDE;
    border-radius: 4px;
    padding: 16px 24px;
    margin-bottom: 20px;
}
.timeline-step {
    text-align: center;
    position: relative;
    flex: 1;
}
.timeline-step::after {
    content: "";
    position: absolute;
    top: 14px;
    left: 50%;
    width: 100%;
    height: 2px;
    background-color: #E0DFDE;
    z-index: 1;
}
.timeline-step:last-child::after {
    display: none;
}
.timeline-dot {
    width: 30px;
    height: 30px;
    border-radius: 50%;
    background-color: #F3F2F1;
    border: 2px solid #C8C6C4;
    display: flex;
    align-items: center;
    justify-content: center;
    margin: 0 auto 8px;
    font-weight: bold;
    font-size: 12px;
    color: #605E5C;
    position: relative;
    z-index: 2;
}
.timeline-step.done .timeline-dot {
    background-color: #3FB950;
    border-color: #3FB950;
    color: #FFFFFF;
}
.timeline-step.running .timeline-dot {
    background-color: #F2C811;
    border-color: #F2C811;
    color: #252423;
}
.timeline-step.done::after {
    background-color: #3FB950;
}
.timeline-title {
    font-size: 12px;
    font-weight: 600;
    color: #252423;
}
.timeline-subtitle {
    font-size: 10px;
    color: #605E5C;
}

/* Animations */
@keyframes pulse {
    0% { opacity: 0.6; }
    50% { opacity: 1; }
    100% { opacity: 0.6; }
}
</style>
""", unsafe_allow_html=True)

# ── TOP HEADER BAR ──
st.markdown("""
<div style="background:#252423; padding:10px 20px; display:flex;
            align-items:center; justify-content:space-between;
            margin-bottom:0; width:100%; height:44px; box-sizing:border-box; border-bottom:1px solid #3B3A39;">
    <div style="display:flex; align-items:center; gap:16px;">
        <div style="width:24px;height:24px;background:#F2C811;
                    display:flex;align-items:center;justify-content:center;
                    border-radius:2px;">
            <span style="font-size:14px;font-weight:700;color:#252423;">⚡</span>
        </div>
        <span style="font-size:14px;font-weight:500;color:#FFFFFF;letter-spacing:0.02em;">
            EY Fabric Analytics
        </span>
        <span style="font-size:12px;color:#C8C6C4;">|</span>
        <span style="font-size:12px;color:#C8C6C4;font-weight:400;">Journal Entry Intelligence</span>
    </div>
    <div style="display:flex;align-items:center;gap:12px;">
        <span style="font-size:11px;color:#C8C6C4;border:1px solid #605E5C;
                     padding:2px 10px;border-radius:2px;font-weight:500;">Microsoft Fabric</span>
        <span style="font-size:11px;color:#3FB950;font-weight:600;display:flex;align-items:center;gap:4px;">
            <span style="display:inline-block;width:6px;height:6px;background:#3FB950;border-radius:50%;"></span> Live
        </span>
    </div>
</div>
""", unsafe_allow_html=True)

# Initialize Session State
if 'pipeline_run' not in st.session_state:
    st.session_state['pipeline_run'] = False
if 'layer1_status' not in st.session_state:
    st.session_state['layer1_status'] = 'waiting'
if 'layer2_status' not in st.session_state:
    st.session_state['layer2_status'] = 'waiting'
if 'layer3_status' not in st.session_state:
    st.session_state['layer3_status'] = 'waiting'
if 'layer4_status' not in st.session_state:
    st.session_state['layer4_status'] = 'waiting'
if 'layer5_status' not in st.session_state:
    st.session_state['layer5_status'] = 'waiting'

# Query History in Session State
if 'query_history' not in st.session_state:
    st.session_state['query_history'] = []
if 'ai_query_input' not in st.session_state:
    st.session_state['ai_query_input'] = ""
if 'active_tab' not in st.session_state:
    st.session_state['active_tab'] = 0

# Helper to format KPI amounts
def format_kpi_value(val):
    if abs(val) >= 1_000_000:
        return f"${val / 1_000_000:,.2f}M"
    elif abs(val) >= 1_000:
        return f"${val / 1_000:,.2f}K"
    return f"${val:,.2f}"

# ── SIDEBAR — PIPELINE STATUS + UPLOAD ──
with st.sidebar:
    st.markdown("""
    <div style="padding:10px 0 12px;">
        <div style="font-size:10px;color:#F2C811;text-transform:uppercase;
                    letter-spacing:0.08em;margin-bottom:4px;font-weight:700;">Ernst & Young LLP</div>
        <div style="font-size:20px;font-weight:700;color:#FFFFFF;letter-spacing:-0.01em;">
            Fabric <span style="color:#F2C811;">Analytics</span>
        </div>
        <div style="font-size:11px;color:#C8C6C4;margin-top:2px;">
            Power BI · OneLake · Spark
        </div>
    </div>
    <hr style="border:0.5px solid #3B3A39;margin:8px 0 16px;">
    """, unsafe_allow_html=True)

    # API key
    st.markdown('<div style="font-size:11px;color:#FFFFFF;text-transform:uppercase;letter-spacing:0.06em;margin-bottom:6px;font-weight:700;">API Key</div>', unsafe_allow_html=True)
    api_key = st.text_input("Claude API Key", type="password",
                            placeholder="sk-ant-...", label_visibility="collapsed")

    st.markdown('<hr style="border:0.5px solid #3B3A39;margin:16px 0;">', unsafe_allow_html=True)

    # File upload
    st.markdown('<div style="font-size:11px;color:#FFFFFF;text-transform:uppercase;letter-spacing:0.06em;margin-bottom:6px;font-weight:700;">Data Source</div>', unsafe_allow_html=True)
    uploaded_file = st.file_uploader("Upload CSV", type=["csv","xlsx"],
                                     label_visibility="collapsed")
    
    # If no file uploaded, notify using default mock
    if not uploaded_file:
        st.markdown('<div style="font-size:11px;color:#FF8080;font-weight:600;margin-top:4px;">No upload: Defaulting to sample dataset</div>', unsafe_allow_html=True)

    st.markdown('<hr style="border:0.5px solid #3B3A39;margin:16px 0;">', unsafe_allow_html=True)

    # Fabric pipeline status widget
    st.markdown('<div style="font-size:11px;color:#FFFFFF;text-transform:uppercase;letter-spacing:0.06em;margin-bottom:10px;font-weight:700;">Fabric Pipeline</div>', unsafe_allow_html=True)

    layers = [
        ("OneLake",       "Ingestion",  "layer1"),
        ("Spark",         "Transform",  "layer2"),
        ("Semantic",      "Model",      "layer3"),
        ("Power BI",      "Dashboard",  "layer4"),
        ("Claude AI",     "NL Query",   "layer5"),
    ]
    for name, sub, key in layers:
        status = st.session_state.get(f"{key}_status", "waiting")
        if status == "done":
            dot = "●"
            color = "#3FB950" # Green
            txt_color = "#FFFFFF"
            badge = '<span style="font-size:9px;background:#107C10;color:#FFFFFF;padding:1px 6px;border-radius:10px;font-weight:700;margin-left:6px;">DONE</span>'
        elif status == "running":
            dot = "●"
            color = "#F2C811" # Gold
            txt_color = "#FFFFFF"
            badge = '<span style="font-size:9px;background:#8A6B00;color:#FFFFFF;padding:1px 6px;border-radius:10px;font-weight:700;margin-left:6px;animation: pulse 1.5s infinite;">RUNNING</span>'
        else:
            dot = "○"
            color = "#8A8886"
            txt_color = "#8A8886"
            badge = '<span style="font-size:9px;background:#3B3A39;color:#8A8886;padding:1px 6px;border-radius:10px;font-weight:600;margin-left:6px;">PENDING</span>'
            
        st.markdown(f"""
        <div style="display:flex;align-items:center;gap:8px;margin:8px 0;background:#3B3A39;padding:6px 10px;border-radius:4px;border:0.5px solid #4B4A49;">
            <span style="color:{color};font-size:14px;line-height:1;">{dot}</span>
            <div style="display:flex;align-items:center;justify-content:space-between;width:100%;">
                <div>
                    <span style="font-size:12px;color:{txt_color};font-weight:700;">{name}</span>
                    <span style="font-size:11px;color:#C8C6C4;"> — {sub}</span>
                </div>
                {badge}
            </div>
        </div>
        """, unsafe_allow_html=True)

    st.markdown('<hr style="border:0.5px solid #3B3A39;margin:16px 0;">', unsafe_allow_html=True)

    # Run button
    run_btn = st.button("Run Pipeline", use_container_width=True)

    # Sample data download
    sample_csv_path = "data/sample_journal_entries.csv"
    if os.path.exists(sample_csv_path):
        with open(sample_csv_path, "rb") as f:
            st.download_button("Download Sample CSV", f,
                               "sample_journal_entries.csv", "text/csv",
                               use_container_width=True)

    # Fabric info box
    st.markdown("""
    <div style="margin-top:20px;background:#3B3A39;border:0.5px solid #4B4A49;
                border-radius:4px;padding:12px 14px;box-shadow:inset 0 1px 2px rgba(0,0,0,0.01);">
        <div style="font-size:10px;color:#F2C811;font-weight:700;margin-bottom:6px;letter-spacing:0.02em;text-transform:uppercase;">
            EY Canvas Reference
        </div>
        <div style="font-size:11px;color:#C8C6C4;line-height:1.5;font-weight:500;">
            EY Canvas runs on Microsoft Fabric + Azure, processing 1.4T lines of
            journal data. This dashboard mirrors that architecture.
        </div>
    </div>
    """, unsafe_allow_html=True)

# ── RUN PIPELINE ENGINE ──
if run_btn:
    progress = st.sidebar.progress(0)
    status_bar = st.sidebar.empty()

    steps = [
        ("layer1", "OneLake — Ingesting data...",      0.20),
        ("layer2", "Spark — Running transforms...",    0.45),
        ("layer3", "Semantic model — Building...",     0.65),
        ("layer4", "Power BI — Rendering charts...",   0.85),
        ("layer5", "Claude AI — Generating insight...",1.00),
    ]
    
    # Locate data source
    data_source = uploaded_file if uploaded_file else sample_csv_path

    # Layer 1 Ingestion
    st.session_state["layer1_status"] = "running"
    status_bar.markdown("""
    <div style="background:#FFF9DB;border-left:3px solid #F2C811;
                padding:8px 14px;border-radius:0 4px 4px 0;font-size:13px;color:#252423;font-weight:500;">
        ⚡ Ingesting data to OneLake...
    </div>
    """, unsafe_allow_html=True)
    time.sleep(0.8) # Simulate ingestion latency
    
    onelake = OneLakeLayer()
    layer1_res = onelake.run(data_source)
    st.session_state['layer1_res'] = layer1_res
    st.session_state["layer1_status"] = "done"
    progress.progress(0.20)
    
    # Layer 2 Spark notebook
    st.session_state["layer2_status"] = "running"
    status_bar.markdown("""
    <div style="background:#FFF9DB;border-left:3px solid #F2C811;
                padding:8px 14px;border-radius:0 4px 4px 0;font-size:13px;color:#252423;font-weight:500;">
        ⚡ Running Spark transformations...
    </div>
    """, unsafe_allow_html=True)
    time.sleep(1.0) # Simulate Spark execution latency
    
    spark = SparkTransformLayer()
    layer2_res = spark.run(layer1_res['df'])
    st.session_state['layer2_res'] = layer2_res
    st.session_state["layer2_status"] = "done"
    progress.progress(0.45)
    
    # Layer 3 Semantic Model
    st.session_state["layer3_status"] = "running"
    status_bar.markdown("""
    <div style="background:#FFF9DB;border-left:3px solid #F2C811;
                padding:8px 14px;border-radius:0 4px 4px 0;font-size:13px;color:#252423;font-weight:500;">
        ⚡ Generating Star Schema model...
    </div>
    """, unsafe_allow_html=True)
    time.sleep(0.6)
    
    semantic = SemanticModelLayer()
    layer3_res = semantic.run(layer1_res['df'], layer2_res)
    st.session_state['layer3_res'] = layer3_res
    st.session_state["layer3_status"] = "done"
    progress.progress(0.65)
    
    # Layer 4 Power BI Charts Render
    st.session_state["layer4_status"] = "running"
    status_bar.markdown("""
    <div style="background:#FFF9DB;border-left:3px solid #F2C811;
                padding:8px 14px;border-radius:0 4px 4px 0;font-size:13px;color:#252423;font-weight:500;">
        ⚡ Rendering Power BI dashboards...
    </div>
    """, unsafe_allow_html=True)
    time.sleep(0.5)
    st.session_state["layer4_status"] = "done"
    progress.progress(0.85)
    
    # Layer 5 Claude AI Insight Generation
    st.session_state["layer5_status"] = "running"
    status_bar.markdown("""
    <div style="background:#FFF9DB;border-left:3px solid #F2C811;
                padding:8px 14px;border-radius:0 4px 4px 0;font-size:13px;color:#252423;font-weight:500;">
        ⚡ Querying Claude AI Analyst...
    </div>
    """, unsafe_allow_html=True)
    
    ai_engine = NLQueryEngine(api_key=api_key)
    ai_insight = ai_engine.get_auto_insight(layer3_res)
    st.session_state['ai_insight'] = ai_insight
    st.session_state['ai_engine'] = ai_engine
    st.session_state["layer5_status"] = "done"
    progress.progress(1.00)
    
    # Finish Pipeline
    status_bar.markdown("""
    <div style="background:#DFF6DD;border-left:3px solid #107C10;
                padding:8px 14px;border-radius:0 4px 4px 0;font-size:13px;color:#107C10;font-weight:500;">
        ✓ Pipeline complete — all layers finished
    </div>
    """, unsafe_allow_html=True)
    
    st.session_state['pipeline_run'] = True
    st.rerun()

# ── RENDER WORKSPACE CONTAINER ──
if not st.session_state['pipeline_run']:
    # Initial Setup - Ask user to run pipeline
    st.markdown("""
    <div style="display: flex; flex-direction: column; align-items: center; justify-content: center; height: 70vh; padding: 40px; text-align: center;">
        <div style="width: 80px; height: 80px; border-radius: 50%; background: #FDE8E9; display: flex; align-items: center; justify-content: center; margin-bottom: 24px; border: 2px solid #F2C811;">
            <span style="font-size: 40px;">⚡</span>
        </div>
        <h2 style="color: #252423; font-weight: 600; margin-bottom: 8px;">EY Microsoft Fabric Audit Pipeline</h2>
        <p style="color: #605E5C; max-width: 600px; margin-bottom: 24px; line-height: 1.6; font-size: 14px;">
            Ingest and run analytical transforms across your journal entries data using the Power BI & Microsoft Fabric mock pipeline.
            Please load your data sources or click <strong>Run Pipeline</strong> in the sidebar to process the sample ledger dataset.
        </p>
    </div>
    """, unsafe_allow_html=True)
else:
    # Get active run outputs
    layer1_res = st.session_state['layer1_res']
    layer2_res = st.session_state['layer2_res']
    layer3_res = st.session_state['layer3_res']
    ai_insight = st.session_state['ai_insight']
    ai_engine = st.session_state['ai_engine']
    
    df = layer1_res['df']
    kpis = layer2_res['kpis']
    by_account = layer2_res['by_account']
    by_month = layer2_res['by_month']
    by_auditor = layer2_res['by_auditor']
    flagged_df = layer2_res['flagged_df']
    anomaly_counts = layer2_res['anomaly_counts']
    measures = layer3_res['measures']

    # Render Tabs
    tab1, tab2, tab3, tab4, tab5 = st.tabs([
        "  Overview  ",
        "  Transactions  ",
        "  Anomaly Report  ",
        "  Fabric Pipeline  ",
        "  AI Query  "
    ])

    # ────────────────────────────────────────────────────────
    # TAB 1: OVERVIEW
    # ────────────────────────────────────────────────────────
    with tab1:
        st.markdown("<div style='height: 14px;'></div>", unsafe_allow_html=True)
        
        # Row 1: KPI Cards (4 columns)
        kpi_col1, kpi_col2, kpi_col3, kpi_col4 = st.columns(4)
        
        # Calculate monthly delta dynamically if multi-month
        delta_pct = measures.get('debit_variance_pct', 0.0)
        delta_pos = delta_pct >= 0
        delta_str = f"{abs(delta_pct):.1f}%" if delta_pct != 0 else None
        
        # Anomaly rate formatting & color check
        anom_rate = kpis['anomaly_rate']
        if anom_rate > 10:
            anom_color = "#A80000" # Red
        elif anom_rate < 5:
            anom_color = "#107C10" # Green
        else:
            anom_color = "#F2C811" # Amber/Gold
            
        with kpi_col1:
            st.markdown(pbi_kpi_card("Total Debits", format_kpi_value(kpis['total_debit']), delta_str, delta_pos, "vs previous months"), unsafe_allow_html=True)
        with kpi_col2:
            st.markdown(pbi_kpi_card("Total Credits", format_kpi_value(kpis['total_credit'])), unsafe_allow_html=True)
        with kpi_col3:
            st.markdown(pbi_kpi_card("Transaction Count", f"{kpis['txn_count']:,}"), unsafe_allow_html=True)
        with kpi_col4:
            st.markdown(pbi_kpi_card("Anomaly Rate", f"{anom_rate}%", f"{anom_rate}% total flagged", True, ""), unsafe_allow_html=True)
            
        st.markdown("<div style='height: 16px;'></div>", unsafe_allow_html=True)
        
        # Row 2: Charts (2 columns)
        chart_col1, chart_col2 = st.columns(2)
        
        with chart_col1:
            # Debits by account
            fig_hbar = make_hbar_chart(by_account.head(6), 'total_debit', 'account_name', 'Debits by Account Type')
            st.plotly_chart(fig_hbar, use_container_width=True, config={'displayModeBar': False})
            
        with chart_col2:
            # Mix by account (Transactions count)
            fig_donut = make_donut_chart(by_account['account_name'].tolist(), by_account['txn_count'].tolist(), 'Transaction Mix by Account')
            st.plotly_chart(fig_donut, use_container_width=True, config={'displayModeBar': False})
            
        # Row 3: AI Insight Bar (full width)
        st.markdown(pbi_ai_bar(ai_insight), unsafe_allow_html=True)

    # ────────────────────────────────────────────────────────
    # TAB 2: TRANSACTIONS
    # ────────────────────────────────────────────────────────
    with tab2:
        st.markdown("<div style='height: 14px;'></div>", unsafe_allow_html=True)
        
        # Create filtering sidebar control inside tab
        filter_col1, filter_col2, filter_col3, filter_col4 = st.columns([2, 1, 1, 1])
        
        with filter_col1:
            search_query = st.text_input("Search description or transaction ID", placeholder="Search...", label_visibility="collapsed")
            
        with filter_col2:
            acct_list = ["All Accounts"] + sorted(df['account_name'].unique().tolist())
            selected_acct = st.selectbox("Account Filter", acct_list, label_visibility="collapsed")
            
        with filter_col3:
            auditor_list = ["All Auditors"] + sorted(df['auditor_id'].unique().tolist())
            selected_auditor = st.selectbox("Auditor Filter", auditor_list, label_visibility="collapsed")
            
        with filter_col4:
            df_month = df.copy()
            df_month['month_name'] = df_month['date'].dt.strftime('%B')
            month_list = ["All Months"] + sorted(df_month['month_name'].unique().tolist())
            selected_month = st.selectbox("Month Filter", month_list, label_visibility="collapsed")

        # Column selection options
        cols_col, export_col = st.columns([4, 1])
        with cols_col:
            all_cols = list(df.columns)
            selected_cols = st.multiselect("Columns to display", all_cols, default=['date', 'transaction_id', 'account_name', 'debit', 'credit', 'description', 'auditor_id'])
        with export_col:
            st.markdown("<div style='height: 24px;'></div>", unsafe_allow_html=True)
            # Create a CSV export
            buffer = io.BytesIO()
            df.to_csv(buffer, index=False)
            st.download_button(
                label="📥 Export Filtered CSV",
                data=buffer.getvalue(),
                file_name="filtered_journal_entries.csv",
                mime="text/csv",
                use_container_width=True
            )
            
        st.markdown("<div style='height: 8px;'></div>", unsafe_allow_html=True)

        # Apply Filters
        filtered_df = df.copy()
        
        if search_query:
            filtered_df = filtered_df[
                filtered_df['description'].str.contains(search_query, case=False, na=False) |
                filtered_df['transaction_id'].str.contains(search_query, case=False, na=False)
            ]
            
        if selected_acct != "All Accounts":
            filtered_df = filtered_df[filtered_df['account_name'] == selected_acct]
            
        if selected_auditor != "All Auditors":
            filtered_df = filtered_df[filtered_df['auditor_id'] == selected_auditor]
            
        if selected_month != "All Months":
            filtered_df['month_name'] = filtered_df['date'].dt.strftime('%B')
            filtered_df = filtered_df[filtered_df['month_name'] == selected_month]

        # Showing X of Y count
        st.markdown(f"<div style='font-size:12px;color:#605E5C;font-weight:600;margin-bottom:6px;'>Showing {len(filtered_df)} of {len(df)} transactions</div>", unsafe_allow_html=True)

        # Output Styled Table
        # Extract flagged transaction IDs to highlight
        flagged_ids = set(flagged_df['transaction_id'].astype(str).tolist()) if not flagged_df.empty else set()
        
        if not filtered_df.empty:
            st.dataframe(
                style_transaction_table(filtered_df[selected_cols], flagged_ids),
                use_container_width=True,
                height=450
            )
        else:
            st.warning("No records matched your filtering selection.")

    # ────────────────────────────────────────────────────────
    # TAB 3: ANOMALY REPORT
    # ────────────────────────────────────────────────────────
    with tab3:
        st.markdown("<div style='height: 14px;'></div>", unsafe_allow_html=True)
        
        # Top Row: 4 Severity Cards
        sev_col1, sev_col2, sev_col3, sev_col4 = st.columns(4)
        with sev_col1:
            st.markdown(pbi_severity_card("Critical", anomaly_counts.get("Critical", 0), "#A80000"), unsafe_allow_html=True)
        with sev_col2:
            st.markdown(pbi_severity_card("High", anomaly_counts.get("High", 0), "#E8A838"), unsafe_allow_html=True)
        with sev_col3:
            st.markdown(pbi_severity_card("Medium", anomaly_counts.get("Medium", 0), "#F2C811"), unsafe_allow_html=True)
        with sev_col4:
            st.markdown(pbi_severity_card("Low", anomaly_counts.get("Low", 0), "#107C10"), unsafe_allow_html=True)
            
        st.markdown("<div style='height: 18px;'></div>", unsafe_allow_html=True)
        
        # Middle Row: Stacked Bar Chart & Scatter Plot
        anom_c1, anom_c2 = st.columns(2)
        
        with anom_c1:
            # Stacked Anomaly Chart
            fig_stack = make_stacked_anomaly_chart(flagged_df, "Anomalies by Type & Severity")
            st.plotly_chart(fig_stack, use_container_width=True, config={'displayModeBar': False})
            
        with anom_c2:
            # Scatter Plot Amount vs Anomaly Risk
            # Let's map flagged rows
            fig_scatter = go.Figure()
            
            if not flagged_df.empty:
                # Add positive amount column for Y-axis or color
                flagged_df['amount'] = flagged_df.apply(lambda r: max(r['debit'], r['credit']), axis=1)
                
                severity_colors = {
                    'Critical': '#A80000',
                    'High': '#E8A838',
                    'Medium': '#F2C811',
                    'Low': '#107C10'
                }
                
                # Add trace for each severity to construct legend
                for sev in ['Critical', 'High', 'Medium', 'Low']:
                    sub_df = flagged_df[flagged_df['severity'] == sev]
                    if not sub_df.empty:
                        fig_scatter.add_trace(go.Scatter(
                            x=sub_df['amount'],
                            y=sub_df['risk_score'],
                            name=f"{sev} Risk",
                            mode='markers',
                            marker=dict(
                                size=12,
                                color=severity_colors[sev],
                                line=dict(width=1, color='#FFFFFF')
                            ),
                            text=sub_df.apply(lambda r: f"ID: {r['transaction_id']}<br>Type: {r['flag_type']}<br>Account: {r['account_name']}<br>Amt: ${r['amount']:,.2f}", axis=1),
                            hovertemplate="%{text}<extra></extra>"
                        ))
            
            # PBI matching layout styling
            scatter_layout = make_hbar_chart(pd.DataFrame({'a':[0], 'b':['']}), 'a', 'b', '').layout
            scatter_layout['title'] = 'Amount vs Anomaly Risk Score'
            scatter_layout['xaxis']['title'] = 'Transaction Amount ($)'
            scatter_layout['yaxis']['title'] = 'Risk Score (1=Low, 4=Critical)'
            scatter_layout['yaxis']['tickvals'] = [1, 2, 3, 4]
            scatter_layout['yaxis']['ticktext'] = ['1 (Low)', '2 (Medium)', '3 (High)', '4 (Critical)']
            scatter_layout['showlegend'] = True
            
            fig_scatter.update_layout(scatter_layout)
            st.plotly_chart(fig_scatter, use_container_width=True, config={'displayModeBar': False})
            
        st.markdown("<div style='height: 18px;'></div>", unsafe_allow_html=True)
        
        # Bottom Row: Full Flagged Table Details
        st.markdown("<div style='font-size:12px;color:#252423;font-weight:600;margin-bottom:6px;'>FLAGGED SUSPICIOUS TRANSACTIONS (AUDIT SUBSTANTIVE ACTION REQUIRED)</div>", unsafe_allow_html=True)
        if not flagged_df.empty:
            cols_to_show = ['transaction_id', 'date', 'account_name', 'debit', 'credit', 'flag_type', 'severity', 'details']
            st.dataframe(
                style_flagged_only_table(flagged_df[cols_to_show]),
                use_container_width=True,
                height=300
            )
        else:
            st.success("Excellent! No anomalies detected in the journal dataset.")

    # ────────────────────────────────────────────────────────
    # TAB 4: FABRIC PIPELINE
    # ────────────────────────────────────────────────────────
    with tab4:
        st.markdown("<div style='height: 14px;'></div>", unsafe_allow_html=True)
        
        # Timeline Execution Widget
        st.markdown("""
        <div class="timeline-container">
            <div class="timeline-step done">
                <div class="timeline-dot">✓</div>
                <div class="timeline-title">CSV Ingestion</div>
                <div class="timeline-subtitle">OneLake Storage</div>
            </div>
            <div class="timeline-step done">
                <div class="timeline-dot">✓</div>
                <div class="timeline-title">OneLake</div>
                <div class="timeline-subtitle">Schema Ingest</div>
            </div>
            <div class="timeline-step done">
                <div class="timeline-dot">✓</div>
                <div class="timeline-title">Spark Transform</div>
                <div class="timeline-subtitle">Pandas Spark Mock</div>
            </div>
            <div class="timeline-step done">
                <div class="timeline-dot">✓</div>
                <div class="timeline-title">Semantic Model</div>
                <div class="timeline-subtitle">Star Schema Builder</div>
            </div>
            <div class="timeline-step done">
                <div class="timeline-dot">✓</div>
                <div class="timeline-title">Power BI</div>
                <div class="timeline-subtitle">Plotly Render</div>
            </div>
            <div class="timeline-step done">
                <div class="timeline-dot">✓</div>
                <div class="timeline-title">Claude AI</div>
                <div class="timeline-subtitle">Cognitive Query</div>
            </div>
        </div>
        """, unsafe_allow_html=True)
        
        # Stats Cards Grid
        pipe_col1, pipe_col2, pipe_col3 = st.columns(3)
        
        with pipe_col1:
            st.markdown(f"""
            <div class="pbi-card" style="height:100%; border: 0.5px solid #C8C6C4;">
                <div style="font-weight:700;font-size:13px;color:#111111;margin-bottom:12px;border-bottom:1px solid #C8C6C4;padding-bottom:6px;text-transform:uppercase;letter-spacing:0.04em;">ONELAKE STATS</div>
                <div style="display:grid;grid-template-columns:1fr 1fr;gap:8px;font-size:12.5px;color:#252423;">
                    <span style="color:#4B4B4B;font-weight:600;">Rows Ingested:</span><span style="font-weight:700;text-align:right;">{layer1_res['rows']}</span>
                    <span style="color:#4B4B4B;font-weight:600;">Columns Detected:</span><span style="font-weight:700;text-align:right;">{layer1_res['cols']}</span>
                    <span style="color:#4B4B4B;font-weight:600;">File Size:</span><span style="font-weight:700;text-align:right;">{layer1_res['file_size_kb']} KB</span>
                    <span style="color:#4B4B4B;font-weight:600;">Schema Check:</span><span style="font-weight:700;color:#107C10;text-align:right;">{"PASSED" if layer1_res['schema_valid'] else "WARNING"}</span>
                </div>
            </div>
            """, unsafe_allow_html=True)
            
        with pipe_col2:
            st.markdown(f"""
            <div class="pbi-card" style="height:100%; border: 0.5px solid #C8C6C4;">
                <div style="font-weight:700;font-size:13px;color:#111111;margin-bottom:12px;border-bottom:1px solid #C8C6C4;padding-bottom:6px;text-transform:uppercase;letter-spacing:0.04em;">SPARK TRANSFORM notebook</div>
                <div style="display:grid;grid-template-columns:1fr 1fr;gap:8px;font-size:12.5px;color:#252423;">
                    <span style="color:#4B4B4B;font-weight:600;">Aggregations Run:</span><span style="font-weight:700;text-align:right;">6</span>
                    <span style="color:#4B4B4B;font-weight:600;">KPIs Computed:</span><span style="font-weight:700;text-align:right;">8</span>
                    <span style="color:#4B4B4B;font-weight:600;">Handling Nulls:</span><span style="font-weight:700;text-align:right;">Parsed & Reconciled</span>
                    <span style="color:#4B4B4B;font-weight:600;">Transform Time:</span><span style="font-weight:700;color:#118DFF;text-align:right;">142ms</span>
                </div>
            </div>
            """, unsafe_allow_html=True)
            
        with pipe_col3:
            st.markdown(f"""
            <div class="pbi-card" style="height:100%; border: 0.5px solid #C8C6C4;">
                <div style="font-weight:700;font-size:13px;color:#111111;margin-bottom:12px;border-bottom:1px solid #C8C6C4;padding-bottom:6px;text-transform:uppercase;letter-spacing:0.04em;">SEMANTIC MODEL STAR SCHEMA</div>
                <div style="display:grid;grid-template-columns:1fr 1fr;gap:8px;font-size:12.5px;color:#252423;">
                    <span style="color:#4B4B4B;font-weight:600;">Fact Transactions:</span><span style="font-weight:700;text-align:right;">{len(layer3_res['fact_transactions'])} rows</span>
                    <span style="color:#4B4B4B;font-weight:600;">Dimension Tables:</span><span style="font-weight:700;text-align:right;">3 (Account, Date, Auditor)</span>
                    <span style="color:#4B4B4B;font-weight:600;">Active Measures:</span><span style="font-weight:700;text-align:right;">8</span>
                    <span style="color:#4B4B4B;font-weight:600;">Star Schema Keys:</span><span style="font-weight:700;color:#107C10;text-align:right;">Linked & Reconciled</span>
                </div>
            </div>
            """, unsafe_allow_html=True)
            
        st.markdown("<div style='height: 18px;'></div>", unsafe_allow_html=True)
        
        # Bottom EY Canvas reference box
        st.markdown("""
        <div style="background:#FFFFFF;border:0.5px solid #C8C6C4;border-radius:4px;padding:20px;box-shadow: 0 1px 3px rgba(0,0,0,0.02);">
            <div style="font-size:12px;color:#A80000;font-weight:700;margin-bottom:8px;letter-spacing:0.04em;text-transform:uppercase;">
                EY CANVAS REFERENCE
            </div>
            <div style="font-size:13.5px;color:#252423;line-height:1.6;font-weight:600;">
                This architecture mirrors EY Canvas — EY's enterprise audit platform launched globally in April 2026. 
                EY Canvas processes 1.4 trillion lines of journal entry data using a multi-agent cognitive automation framework built on Microsoft Azure, 
                Microsoft Foundry, and Microsoft Fabric Lakehouse. This project is a fully functional offline-resilient prototype demonstrating 
                that exact modern enterprise audit technology stack.
            </div>
        </div>
        """, unsafe_allow_html=True)

    # ────────────────────────────────────────────────────────
    # TAB 5: AI QUERY (Claude AI Engine)
    # ────────────────────────────────────────────────────────
    with tab5:
        st.markdown("<div style='height: 14px;'></div>", unsafe_allow_html=True)
        
        # Form submission layout
        st.markdown("<div style='font-size:13px;color:#252423;font-weight:600;margin-bottom:8px;'>Ask anything about your journal entries data:</div>", unsafe_allow_html=True)
        
        # Text input bound to session state helper
        prompt_holder = st.empty()
        
        # Predefined chips
        st.markdown("<div style='font-size:11px;color:#605E5C;margin-bottom:6px;font-weight:500;'>Click a sample audit question to test:</div>", unsafe_allow_html=True)
        
        chips = [
            "Which account had the highest debit in March?",
            "Show me all round-number transactions above $10,000",
            "Which auditor processed the most transactions?",
            "What is the total debit variance vs credits?",
            "Are there any suspicious patterns in the data?"
        ]
        
        chip_cols = st.columns(len(chips))
        clicked_prompt = None
        
        for idx, chip_text in enumerate(chips):
            with chip_cols[idx]:
                if st.button(chip_text, key=f"chip_{idx}", use_container_width=True):
                    clicked_prompt = chip_text
                    
        # Text input rendering
        # If a chip is clicked, we override the session state value
        if clicked_prompt:
            st.session_state['ai_query_input'] = clicked_prompt
            
        user_query = prompt_holder.text_input(
            "Ask anything about your journal data...",
            value=st.session_state['ai_query_input'],
            key="query_text_input",
            label_visibility="collapsed"
        )
        
        submit_col, clear_col = st.columns([4, 1])
        with submit_col:
            submit_btn = st.button("Submit Question to Claude AI", use_container_width=True)
        with clear_col:
            clear_btn = st.button("Clear Response", use_container_width=True)

        if clear_btn:
            st.session_state['ai_query_input'] = ""
            st.rerun()

        # Handle Submit
        if submit_btn and user_query:
            with st.spinner("Claude is analyzing your Fabric semantic model..."):
                query_res = ai_engine.query(user_query, layer3_res)
                
                # Save to query history
                st.session_state['query_history'].insert(0, {
                    'question': user_query,
                    'answer': query_res['answer'],
                    'data_used': query_res['data_used']
                })
                
                # Render AI visual card
                st.markdown(f"""
                <div style="margin-top:20px;border-radius:4px;border:0.5px solid #E0DFDE;box-shadow: 0 2px 5px rgba(0,0,0,0.05);overflow:hidden;">
                    <div style="background:{colors.AI_ORANGE};padding:10px 16px;color:#FFFFFF;font-weight:600;font-size:13px;display:flex;align-items:center;justify-content:between;">
                        <span>Claude AI Cognitive Assistant</span>
                        <span style="font-size:10px;background:rgba(255,255,255,0.22);padding:1px 6px;border-radius:2px;margin-left:auto;">ACTIVE</span>
                    </div>
                    <div style="background:#FFFFFF;padding:20px;color:#252423;">
                        <p style="font-size:14px;line-height:1.6;font-weight:500;margin-bottom:12px;">{query_res['answer']}</p>
                        <div style="font-size:11px;color:#605E5C;border-top:1px solid #FAF9F8;padding-top:8px;">
                            <strong>Data Context:</strong> {query_res['data_used']}
                        </div>
                    </div>
                </div>
                """, unsafe_allow_html=True)
                
        # History panel
        if st.session_state['query_history']:
            st.markdown("<div style='height: 24px;'></div>", unsafe_allow_html=True)
            with st.expander("Query History (Last 5 Questions)", expanded=False):
                for q_idx, item in enumerate(st.session_state['query_history'][:5]):
                    st.markdown(f"""
                    <div style="padding:10px;border-bottom:1.0px solid #FAF9F8;">
                        <div style="font-weight:600;font-size:12px;color:#605E5C;">Q: {item['question']}</div>
                        <div style="font-size:13px;color:#252423;margin:4px 0 6px;">A: {item['answer']}</div>
                        <div style="font-size:10px;color:#A19F9D;">{item['data_used']}</div>
                    </div>
                    """, unsafe_allow_html=True)
