import streamlit as st
import pandas as pd
import plotly.express as px
import sys
import os

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from utils.db_connection import get_snowflake_connection
from ai_layer.cortex_search import handle_query

# --------------------------------------------------
# PAGE CONFIG
# --------------------------------------------------

st.set_page_config(page_title="Movie Analytics Platform", layout="wide")

# --------------------------------------------------
# FIXED CSS (NO HIDING ISSUE)
# --------------------------------------------------

st.markdown("""
<style>

/* FIX: allow scrolling */
html, body, [data-testid="stAppViewContainer"] {
    height: 100vh;
    overflow-y: auto;
}

/* spacing */
.block-container {
    padding: 1rem 1.5rem;
}

/* reduce gaps */
.element-container {
    margin-bottom: 0.5rem;
}

/* KPI */
.kpi-card {
    background: linear-gradient(135deg, #1e293b, #0f172a);
    padding: 12px;
    border-radius: 12px;
    text-align: center;
    color: white;
}

/* title */
.title {
    font-size: 28px;
    font-weight: bold;
}

.subtitle {
    color: gray;
    margin-bottom: 10px;
}

</style>
""", unsafe_allow_html=True)

# --------------------------------------------------
# LOAD DATA
# --------------------------------------------------

@st.cache_data
def load_data():
    conn = get_snowflake_connection()
    df = pd.read_sql("SELECT * FROM SEMANTIC.OTT_ANALYTICS_VIEW", conn)
    conn.close()

    df["RELEASE_YEAR"] = pd.to_numeric(df["RELEASE_YEAR"], errors="coerce")
    df["RATING"] = pd.to_numeric(df["RATING"], errors="coerce")

    return df

df = load_data()

# --------------------------------------------------
# SIDEBAR FILTERS
# --------------------------------------------------

st.sidebar.header("🎯 Filters")

search = st.sidebar.text_input("Search")

genre = st.sidebar.selectbox(
    "Genre", ["All"] + sorted(df["GENRE"].dropna().unique())
)

country = st.sidebar.selectbox(
    "Country", ["All"] + sorted(df["COUNTRY"].dropna().unique())
)

# --------------------------------------------------
# FILTER LOGIC
# --------------------------------------------------

filtered_df = df.copy()

if search:
    filtered_df = filtered_df[
        filtered_df["TITLE"].str.contains(search, case=False, na=False) |
        filtered_df["GENRE"].str.contains(search, case=False, na=False) |
        filtered_df["COUNTRY"].str.contains(search, case=False, na=False)
    ]

if genre != "All":
    filtered_df = filtered_df[filtered_df["GENRE"] == genre]

if country != "All":
    filtered_df = filtered_df[filtered_df["COUNTRY"] == country]

# --------------------------------------------------
# HEADER (VISIBLE FIXED)
# --------------------------------------------------

st.markdown("<div class='title'>🎬 Movie Analytics Platform</div>", unsafe_allow_html=True)
st.markdown("<div class='subtitle'>OTT Insights Dashboard</div>", unsafe_allow_html=True)

# --------------------------------------------------
# KPI
# --------------------------------------------------

c1, c2, c3, c4 = st.columns(4)

year_series = filtered_df["RELEASE_YEAR"].dropna()
latest_year = int(year_series.max()) if not year_series.empty else 0

c1.markdown(f"<div class='kpi-card'>Movies<br><h2>{len(filtered_df)}</h2></div>", unsafe_allow_html=True)
c2.markdown(f"<div class='kpi-card'>Countries<br><h2>{filtered_df['COUNTRY'].nunique()}</h2></div>", unsafe_allow_html=True)
c3.markdown(f"<div class='kpi-card'>Genres<br><h2>{filtered_df['GENRE'].nunique()}</h2></div>", unsafe_allow_html=True)
c4.markdown(f"<div class='kpi-card'>Latest<br><h2>{latest_year}</h2></div>", unsafe_allow_html=True)

st.divider()

# --------------------------------------------------
# TABS
# --------------------------------------------------

tab1, tab2, tab3 = st.tabs(["📊 Overview", "📈 Trends", "🤖 AI"])

# --------------------------------------------------
# OVERVIEW TAB
# --------------------------------------------------

with tab1:

    col1, col2, col3 = st.columns(3)

    with col1:
        genre_count = filtered_df["GENRE"].value_counts().head(5)
        fig = px.bar(x=genre_count.index, y=genre_count.values, title="Top Genres")
        fig.update_layout(height=250, margin=dict(l=10,r=10,t=40,b=10))
        st.plotly_chart(fig, use_container_width=True)

    with col2:
        rating_count = filtered_df["RATING"].value_counts().head(5)
        fig = px.pie(
            names=rating_count.index,
            values=rating_count.values,
            hole=0.5,
            title="Ratings Distribution"
        )
        fig.update_layout(height=250, margin=dict(l=10,r=10,t=40,b=10))
        st.plotly_chart(fig, use_container_width=True)

    with col3:
        top_movies = filtered_df.sort_values(by="RATING", ascending=False).head(5)
        fig = px.bar(top_movies, x="TITLE", y="RATING", title="Top Movies")
        fig.update_layout(height=250, margin=dict(l=10,r=10,t=40,b=10))
        st.plotly_chart(fig, use_container_width=True)

# --------------------------------------------------
# TRENDS TAB
# --------------------------------------------------

with tab2:

    col1, col2 = st.columns(2)

    with col1:
        year_count = filtered_df["RELEASE_YEAR"].value_counts().sort_index()
        fig = px.line(x=year_count.index, y=year_count.values, title="Movies Over Time")
        fig.update_layout(height=300, margin=dict(l=10,r=10,t=40,b=10))
        st.plotly_chart(fig, use_container_width=True)

    with col2:
        country_count = filtered_df["COUNTRY"].value_counts().head(6)
        fig = px.bar(x=country_count.index, y=country_count.values, title="Top Countries")
        fig.update_layout(height=300, margin=dict(l=10,r=10,t=40,b=10))
        st.plotly_chart(fig, use_container_width=True)

# --------------------------------------------------
# AI TAB
# --------------------------------------------------

with tab3:

    st.markdown("### 🤖 AI Assistant")

    if "messages" not in st.session_state:
        st.session_state.messages = []

    for msg in st.session_state.messages:
        with st.chat_message(msg["role"]):
            if msg["type"] == "text":
                st.write(msg["content"])
            elif msg["type"] == "table":
                st.dataframe(msg["content"])
            elif msg["type"] == "chart":
                st.plotly_chart(msg["content"], use_container_width=True)

    user_query = st.chat_input("Ask about movies...")

    if user_query:

        st.session_state.messages.append({"role": "user", "content": user_query, "type": "text"})

        with st.chat_message("assistant"):

            response_type, response = handle_query(user_query)

            if response_type == "sql":

                if "TITLE" in response.columns:
                    fig = px.bar(response, x="TITLE")
                    st.plotly_chart(fig)
                    st.session_state.messages.append({"role": "assistant", "content": fig, "type": "chart"})
                else:
                    st.dataframe(response)
                    st.session_state.messages.append({"role": "assistant", "content": response, "type": "table"})

            else:
                st.write(response)
                st.session_state.messages.append({"role": "assistant", "content": response, "type": "text"})