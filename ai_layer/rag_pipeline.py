from ai_layer.cortex_search import search_movies

def rag_query(question):
    words = question.lower().split()

    # pick meaningful keyword (last word is too naive)
    keyword = words[-1]

    results = search_movies(keyword)

    if results.empty:
        return "❌ No matching movies found."

    response = "🎬 Top matching movies:\n\n"

    for _, row in results.iterrows():
        response += f"• {row['TITLE']} ({row['GENRE']}, {row['COUNTRY']})\n"

    return response