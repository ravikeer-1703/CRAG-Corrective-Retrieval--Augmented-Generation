from langgraph.graph import StateGraph, START, END
from SRC.RAG.models import state
from SRC.RAG.prompts import FINAL_TEXT_GENERATING_PROMPT
from SRC.RAG.llm_models import final_text_generating_model
from SRC.RAG.docs_retrieved import retrieves_docs
from SRC.RAG.docs_refined import refined_good_docs
from SRC.RAG.docs_content_refined import refined_context
from SRC.RAG.tavily_google_search import web_search_node


def ambiguous_node(state: state) -> dict:
    web_docs = state.get("web_docs", [])
    good_docs = state.get("good_docs", [])
    combined_docs = web_docs + good_docs
    return {"good_web_docs": combined_docs}

# ======================= Routing function ===================================
def route_after_eval(state:state) -> state:
    if state['verdict'] == 'CORRECT':
        return 'refined_context'
    elif state['verdict'] == 'INCORRECT':
        return 'web_search_node'
    else:
        return "ambiguous_node"


def generate(state: state) -> state:
    context = state.get("refined_context", [])
    question = state.get("question")
    # Generate an answer using the generative model based on the query and retrieved documents
    answer_chain = FINAL_TEXT_GENERATING_PROMPT | final_text_generating_model
    answer = answer_chain.invoke({"question": question, "context": context})
    return {'answer': answer.content}


#====================================== Building Graph ================================================
def workflow():
    graph = StateGraph(state)
    graph.add_node("retrieves_docs", retrieves_docs)
    graph.add_node("filter_good_docs", refined_good_docs)
    graph.add_node("refined_context", refined_context)
    graph.add_node("web_search_node", web_search_node)
    graph.add_node("ambiguous_node", ambiguous_node)
    graph.add_node("generate", generate)

    graph.add_edge(START, "retrieves_docs")
    graph.add_edge("retrieves_docs", "filter_good_docs")
    graph.add_conditional_edges("filter_good_docs", 
                                route_after_eval, 
                                {"refined_context":"refined_context", 
                                "web_search_node":"web_search_node", 
                                "ambiguous_node":"ambiguous_node"})

    graph.add_edge("web_search_node", "refined_context") 
    graph.add_edge("ambiguous_node", "refined_context")
    graph.add_edge("refined_context", "generate")  
    graph.add_edge("generate", END)

    return graph.compile()

workflow_object = workflow()

# query = "what are the activation functions in deep learning?"
# graph_invoke = workflow_object.invoke({"question": query, "docs": [], "answer": ""})
# print(graph_invoke['answer'])
