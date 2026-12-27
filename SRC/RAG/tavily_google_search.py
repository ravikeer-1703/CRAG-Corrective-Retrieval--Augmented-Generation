from langchain_tavily import TavilySearch
from langchain_core.documents import Document
from SRC.RAG.models import state
import json


tavily_tool = TavilySearch(
    max_results=5,
    topic="general",
    search_depth="basic"
)

def web_search_node(state:state) -> state:
    query = state.get("question")
    tavily_result = tavily_tool.invoke({"query":query })

    # Handle string response
    if isinstance(tavily_result, str):
        tavily_result = json.loads(tavily_result)

    # Extract search results
    if isinstance(tavily_result, dict):
        results = tavily_result.get("results", [])
    elif isinstance(tavily_result, list):
        results = tavily_result
    else:
        raise TypeError(f"Unexpected Tavily response type: {type(tavily_result)}")

    web_search_docs = []
    for result in results:
        title = result.get("title", "")
        url = result.get("url", "")
        content = result.get("content", "") or result.get("snippet", "") 

        text = f"TITLE: {title}\nURL: {url}\nCONTENT:\n{content}"
        web_search_docs.append(Document(page_content=text, metadata = {"url":url, "title":title}))

    return {"web_docs": web_search_docs}
