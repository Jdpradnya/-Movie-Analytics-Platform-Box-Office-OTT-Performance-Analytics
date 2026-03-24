🎬 Movie Analytics Platform

📌 Overview

The Movie Analytics Platform is a cloud-based data engineering solution designed to analyze Box Office and OTT performance data.

It provides insights into:

- Revenue trends  
- Genre performance  
- Regional distribution  
- OTT analytics  

---

🏗️ Architecture

Medallion Architecture:

- Bronze (RAW) → Raw data ingestion  
- Silver (DW) → Cleaned + Star Schema (SCD Type 2)  
- Gold (SEMANTIC) → Analytics-ready views  
- OPS → Pipeline monitoring & logging  

---

⚙️ Tech Stack

- PySpark (Data Processing)  
- Apache Airflow (Orchestration)  
- Snowflake (Data Warehouse)  
- Streamlit (Dashboard)  
- Plotly (Visualization)  
- Python (Core Logic)  
- Snowflake Cortex (AI Layer)  

---

🔄 Data Pipeline

1. CSV ingestion using PySpark  
2. Data validation and reject handling  
3. Load into Snowflake RAW tables  
4. Transform into DW (Star Schema + SCD Type 2)  
5. Create SEMANTIC views  
6. Dashboard visualization  

---

📊 Features

✅ Data Engineering

- Automated ingestion pipelines (PySpark + Airflow)  
- Star Schema (Fact & Dimension model)  
- SCD Type 2 implementation  
- Data validation and reject handling  
- Reconciliation checks  
- OPS logging for monitoring  

---

📈 Analytics

- KPI dashboard  
- Genre performance  
- Country-wise analysis  
- Time-based trends  

---

🤖 AI Layer (Snowflake Cortex)

- Natural Language → SQL (Cortex Analyst style)  
- Semantic Search using Cortex Search Service  
- AI-powered Q&A using LLM + RAG pipeline  
- Conversational analytics via Streamlit Chat UI  

---

💬 Example Queries

top 5 movies  
rating distribution  
action movies in india  
which country produces most movies  

---

🗂️ Project Structure

movie-analytics-platform/
│
├── airflow_dags/movie_pipeline.dag
├── data/
├── dashboards/
│   └── app.py
├── ai_layer/
│   ├── cortex_search.py
│   └── rag_pipeline.py
├── utils/
├── sql/
├── requirements.txt
└── README.md

---

🚀 How to Run

1. Activate environment

venv\Scripts\activate

---

2. Start Airflow (WSL)

cd /mnt/d/movie-analytics-platform  
source airflow_env/bin/activate  
./start_airflow.sh  

Open: http://localhost:8080  

---

3. Run Dashboard

streamlit run dashboards/app.py  

Open: http://localhost:8501  

---

🧠 Key Concepts

- Medallion Architecture  
- Star Schema  
- Slowly Changing Dimensions (SCD Type 2)  
- Data Pipeline Orchestration  
- Natural Language Analytics  
- Retrieval-Augmented Generation (RAG)  

---

📸 Dashboard Preview



---

📌 Conclusion

This project demonstrates an end-to-end data engineering pipeline with scalable architecture, real-time analytics, and AI-powered querying using Snowflake Cortex.