# EY Fabric Analytics — Power BI-Style Journal Entry Intelligence Dashboard

> **A simulated Microsoft Fabric + Power BI cognitive data pipeline and dashboard built for EY's modern assurance and financial audit practice.**

[![Python](https://img.shields.io/badge/Python-3.9+-blue.svg)](https://www.python.org/)
[![Streamlit](https://img.shields.io/badge/Streamlit-1.45.0-red.svg)](https://streamlit.io/)
[![Plotly](https://img.shields.io/badge/Plotly-5.22.0-orange.svg)](https://plotly.com/)
[![Claude API](https://img.shields.io/badge/Claude_API-0.50.0-green.svg)](https://www.anthropic.com/)
[![Microsoft Fabric](https://img.shields.io/badge/Microsoft_Fabric-Ingest_&_Transform-gold.svg)](https://azure.microsoft.com/en-us/solutions/microsoft-fabric/)

---

## 🛠️ Architecture & Pipeline Flow

This application is architected to mirror EY's enterprise assurance platforms, mapping a five-layer data processing pipeline that simulates a enterprise-grade Microsoft Fabric + Azure Star Schema environment:

```
[ CSV/Excel Upload ]
        │
        ▼
┌──────────────────────────────────────────────┐
│ LAYER 1: OneLake Ingestion (Simulated)       │ ──► Schema verification, type-casting,
│ (layer1_onelake.py)                          │     and file size calculations.
└──────────────────────────────────────────────┘
        │
        ▼
┌──────────────────────────────────────────────┐
│ LAYER 2: Spark Transform (Simulated)         │ ──► KPIs, grouped aggregations, and
│ (layer2_spark.py)                            │     6 substantive audit anomaly flagging.
└──────────────────────────────────────────────┘
        │
        ▼
┌──────────────────────────────────────────────┐
│ LAYER 3: Semantic Model (Star Schema)        │ ──► Fact table + Dimensions mappings, 
│ (layer3_semantic.py)                         │     measures definition & AI JSON summaries.
└──────────────────────────────────────────────┘
        │
        ▼
┌──────────────────────────────────────────────┐
│ LAYER 4: Power BI Report (Frontend UI)       │ ──► Multi-page styled Streamlit dashboard, 
│ (app.py & charts/*)                          │     Plotly charts, and styled styling.
└──────────────────────────────────────────────┘
        │
        ▼
┌──────────────────────────────────────────────┐
│ LAYER 5: Claude AI NL Query & Insights       │ ──► Dynamic audit answers, key citations, 
│ (ai/nl_query.py)                             │     and automatic top-level summaries.
└──────────────────────────────────────────────┘
```

---

## 🚀 How to Run Locally

### Step 1 — Clone the Subdirectory
Navigate into your local workspace directory:
```bash
cd ey-fabric-dashboard
```

### Step 2 — Install Dependencies
Install all package requirements specified in `requirements.txt`:
```bash
pip install -r requirements.txt
```

### Step 3 — Launch the Application
Start the Streamlit development server locally:
```bash
streamlit run app.py
```

---

## ☁️ How to Deploy on Streamlit Cloud

1. Push this directory (`ey-fabric-dashboard`) to a dedicated GitHub repository.
2. Log in to [Streamlit Share](https://share.streamlit.io/) and click **New App**.
3. Select your repository, branch, and specify `app.py` as the **Main file path**.
4. (Optional) Set your API keys in the **Advanced Settings** as secrets (e.g., `ANTHROPIC_API_KEY=sk-ant-...`).
5. Click **Deploy!**

---

## 📊 Tab Descriptions

* **Overview:** The main dashboard view featuring 4 custom Power BI metric cards, dynamic month-over-month variances, a horizontal bar chart displaying debits by account type, a donut chart illustrating transaction mix, and a full-width gold AI Insight bar populated with high-level summaries.
* **Transactions:** An interactive, searchable tabular database featuring real-time description search, account name, month, and auditor dropdown filters, column visibility toggles, styled alternating rows, light yellow anomaly highlights, and custom CSV exports.
* **Anomaly Report:** Comprehensive risk-rating center detailing counts across Low, Medium, High, and Critical severity categories. Contains stacked bar anomaly counts, a scatter plot mapping transaction amounts against risk scores, and a flagged-only detail table highlighted by severity risk profiles.
* **Fabric Pipeline:** An interactive step timeline detailing record throughput and validation statuses at every layer (OneLake, Spark, Semantic Model, Power BI Desktop, and Claude AI) alongside simulated computation times and EY reference cards.
* **AI Query:** An advanced natural language interface allowing auditors to pose free-text questions. Includes interactive clickable question chips (highest debit searches, round numbers, auditor risk, imbalances, etc.), clean AI result cards citing referenced database columns, and a session-based 5-query history tracker.

---

## 🏛️ EY Fabric Reference (EY Canvas Integration)

This architecture directly reflects **EY Canvas** — Ernst & Young's enterprise audit platform launched globally in **April 2026**. Processing over 1.4 trillion lines of transactional ledger data annually, EY Canvas operates on a multi-agent cognitive architecture utilizing Microsoft Azure, Microsoft Foundry, and Microsoft Fabric Lakehouse. This dashboard demonstrates a lightweight, offline-resilient prototype mapping those exact star schema concepts, audit-trail validation procedures, and cognitive natural language querying layers.

---

## ⚡ Microsoft Fabric Setup Guide

Since this app simulates Fabric locally using local Pandas and memory operations, you can easily migrate this codebase to a live Azure/Fabric cloud stack:

1. **Create Workspace:** Create a Microsoft Fabric workspace (free trial available at [fabric.microsoft.com](https://fabric.microsoft.com)).
2. **OneLake Storage:** Upload your CSV file to OneLake (Data Engineering ──► Lakehouse ──► Upload Files).
3. **Notebook Execution:** Create a Fabric Spark notebook, copy the aggregation and anomaly detection logic from `pipeline/layer2_spark.py`, and run it as an automated notebook job.
4. **Star Schema Model:** Build a Power BI semantic model by linking the output tables inside your Fabric Lakehouse.
5. **Connect Power BI:** Open Power BI Desktop, select "Microsoft Fabric" as a data source, and load the semantic model relationships.
6. **API Integration:** Replace layers 1 to 3 in `app.py` with standard Azure REST API calls (leveraging the `azure-identity` and `sempy` Python libraries) to interact with live Fabric elements.

---

## 💻 Tech Stack Table

| Component | Technology | Description |
| :--- | :--- | :--- |
| **Ingestion Storage** | Microsoft Fabric OneLake (Simulated) | Flat-file structured storage, schema checking, and type castings. |
| **Analytical Spark** | Pandas / Python Notebooks (Simulated) | Substantive anomaly checks, aggregations, and KPI math. |
| **Semantic Data Layer** | Star Schema Model (Simulated) | Dimension & Fact relationships mapping with DAX measures. |
| **Analytics Front** | Streamlit | Core application and custom global CSS layout styling. |
| **Interactive Charts** | Plotly | Dynamic horizontal bars, donuts, and scatter plots. |
| **Cognitive AI** | Anthropic Claude API / Local Fallback | Natural Language processing, intent-matching, and audit summaries. |

---

## 📄 License

This project is licensed under the MIT License - see the LICENSE details.
