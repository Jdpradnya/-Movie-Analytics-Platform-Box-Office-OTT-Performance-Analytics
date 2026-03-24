from ai_layer.cortex_search import get_query_from_text, execute_query
from ai_layer.rag_pipeline import rag_query

def handle_user_query(user_query):
    
    # 1. Try NL → SQL
    sql_query = get_query_from_text(user_query)

    if sql_query:
        try:
            result_df = execute_query(sql_query)
            return "sql", result_df
        except:
            return "error", "SQL execution failed"

    # 2. Fallback → RAG
    rag_result = rag_query(user_query)
    return "rag", rag_result