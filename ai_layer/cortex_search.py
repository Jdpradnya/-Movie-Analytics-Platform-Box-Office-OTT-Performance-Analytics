import pandas as pd
from utils.db_connection import get_snowflake_connection
import re

# -----------------------------------------------------
# EXECUTE QUERY
# -----------------------------------------------------

def execute_query(query):
    conn = get_snowflake_connection()
    df = pd.read_sql(query, conn)
    conn.close()
    return df


# -----------------------------------------------------
# LLM (CORTEX COMPLETE)
# -----------------------------------------------------

def generate_ai_response(prompt):
    query = f"""
    SELECT SNOWFLAKE.CORTEX.COMPLETE(
        'mistral-large',
        $$ {prompt} $$
    ) AS RESPONSE
    """
    df = execute_query(query)
    return df.iloc[0]["RESPONSE"]


# -----------------------------------------------------
# NL → SQL (CORTEX ANALYST STYLE)
# -----------------------------------------------------

def get_query_from_text(user_input):
    user_input = user_input.lower()

    if "top" in user_input:
        match = re.search(r'\d+', user_input)
        limit = int(match.group()) if match else 10

        return f"""
        SELECT TITLE, RATING
        FROM SEMANTIC.OTT_ANALYTICS_VIEW
        LIMIT {limit}
        """

    elif "rating" in user_input:
        return """
        SELECT RATING, COUNT(*) AS TOTAL
        FROM SEMANTIC.OTT_ANALYTICS_VIEW
        GROUP BY RATING
        ORDER BY TOTAL DESC
        """

    elif "country" in user_input:
        return """
        SELECT COUNTRY, COUNT(*) AS TOTAL
        FROM SEMANTIC.OTT_ANALYTICS_VIEW
        GROUP BY COUNTRY
        ORDER BY TOTAL DESC
        """

    elif "total" in user_input:
        return """
        SELECT COUNT(*) AS TOTAL_MOVIES
        FROM SEMANTIC.OTT_ANALYTICS_VIEW
        """

    return None


# -----------------------------------------------------
# CORTEX SEARCH (REAL 🔥)
# -----------------------------------------------------

def cortex_search(query_text):
    query = f"""
    SELECT PARSE_JSON(
        SNOWFLAKE.CORTEX.SEARCH_PREVIEW(
            'MOVIE_ANALYTICS.SEMANTIC.MOVIE_SEARCH_SERVICE',
            '{{
                "query": "{query_text}",
                "columns": ["TITLE", "GENRE", "COUNTRY", "RELEASE_YEAR"],
                "limit": 5
            }}'
        )
    )['results'] AS RESULTS
    """

    df = execute_query(query)

    if df.empty:
        return []

    return df.iloc[0]["RESULTS"]


# -----------------------------------------------------
# RAG USING CORTEX SEARCH + LLM
# -----------------------------------------------------

def cortex_rag_answer(user_query):

    results = cortex_search(user_query)

    if not results:
        return "❌ No relevant results found."

    context = "\n".join([item["TITLE"] for item in results])

    prompt = f"""
    Based on the following movies:

    {context}

    Answer the question:
    {user_query}

    Give a clear and short answer.
    """

    return generate_ai_response(prompt)


# -----------------------------------------------------
# FINAL AI ROUTER (MASTER BRAIN 🔥)
# -----------------------------------------------------

def handle_query(user_query):

    # 1️⃣ NL → SQL
    sql_query = get_query_from_text(user_query)

    if sql_query:
        try:
            df = execute_query(sql_query)
            return "sql", df
        except:
            return "error", "SQL query failed"

    # 2️⃣ Cortex RAG
    try:
        rag_answer = cortex_rag_answer(user_query)
        return "rag", rag_answer
    except:
        pass

    # 3️⃣ LLM fallback
    try:
        llm_answer = generate_ai_response(user_query)
        return "llm", llm_answer
    except:
        return "error", "AI processing failed"