import os
from pathlib import Path
import hashlib
import json

from langchain_ollama import ChatOllama, OllamaEmbeddings
from langchain_google_genai import GoogleGenerativeAIEmbeddings
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_community.document_loaders import DirectoryLoader, PyMuPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_chroma import Chroma
from langchain_core.documents import Document
from langchain_tavily import TavilySearch
import os
from langgraph.graph import StateGraph, START, END
from typing import List
from nltk.tokenize import sent_tokenize
from dotenv import load_dotenv

from prompts import prompt, REFINE_PROMPT, GOOD_DOCS_PROMPT
from models import state, KeepOrDrop, GoodDocsOutput

from langchain_nvidia_ai_endpoints import NVIDIAEmbeddings
from langchain_nvidia_ai_endpoints import ChatNVIDIA
import os

load_dotenv()  # Load environment variables from .env file
# nltk.download('punkt')

#================================================================================================

# docs_refine_model = ChatNVIDIA(
#   model="nvidia/nemotron-3-ultra-550b-a55b",
#   api_key= os.getenv("NVIDIA_API_KEY"), 
#   temperature=1,
#   top_p=0.95,
#   chat_template_kwargs={"enable_thinking":True},
# )

embedding_model = NVIDIAEmbeddings(
  model="nvidia/nemotron-3.5-embed-8b",
  api_key=os.getenv("NVIDIA_API_KEY"),
  dimensions = 1024,
  truncate="END",
  )

docs_refine_model = ChatGoogleGenerativeAI(model="gemini-3.5-flash-lite")    
refiner_model = ChatGoogleGenerativeAI(model="gemini-3.5-flash-lite")
chat_model =  ChatGoogleGenerativeAI(model="gemini-3.5-flash-lite", streaming=True)
# embedding_model = GoogleGenerativeAIEmbeddings(model="gemini-embedding-001", output_dimensionality=1024)


BOOKS_DIRECTORY = Path("./books_pdf")
PERSIST_DIRECTORY = Path("./chroma_db")
COLLECTION_NAME = "books"

# ============== Generate a unique ID using the PDF path =========================
def generate_document_id(file_path): 
    return hashlib.sha256(str(file_path.resolve()).encode("utf-8")).hexdigest()

# ============ Load PDFs individually to preserve document identity ===============
splitter = RecursiveCharacterTextSplitter(
        chunk_size=1000, 
        chunk_overlap=200,
        separators=["\n\n", "\n", ". ", " ", ""]
        )

all_chunks = []

for pdf_path in BOOKS_DIRECTORY.glob("*.pdf"):
    loader = PyMuPDFLoader(str(pdf_path))
    docs = loader.load()
    document_id = generate_document_id(pdf_path)

    # Add document-level metadata
    for doc in docs:
        doc.metadata["source"] = pdf_path.name
        doc.metadata["document_id"] = document_id

    chunks = splitter.split_documents(docs)
    all_chunks.extend(chunks)

# ================== making Embeddings and storing in vector_store =============================
if os.path.exists(PERSIST_DIRECTORY) and os.listdir(PERSIST_DIRECTORY):
    print("Loading existing vector database...")
    vector_store = Chroma(
        collection_name=COLLECTION_NAME,
        embedding_function=embedding_model,
        persist_directory=PERSIST_DIRECTORY
    )
else:
    print("Creating new vector database...")
    vector_store = Chroma.from_documents(
        documents=all_chunks,
        embedding=embedding_model,
        persist_directory=PERSIST_DIRECTORY,
        collection_name=COLLECTION_NAME
    )


#====================== Insert only documents not already present ==========================
existing_docs_metadata = vector_store.get(include=["metadatas"])
existing_ids = {metadata.get("document_id") for metadata in existing_docs_metadata["metadatas"]}

# Filter out chunks that are not in the vector store
new_chunks = [
    chunk for chunk in all_chunks
    if chunk.metadata["document_id"] not in existing_ids]

# Add new chunks to the vector store
if new_chunks:
    vector_store.add_documents(new_chunks)
    print(f"Added {len(new_chunks)} chunks.")
else:
    print("No new documents to add.")

#============================ Create retriever ============================================
# retriever = vector_store.as_retriever(search_type="similarity", search_kwargs={"k": 5})

# mmr_retriever = vector_store.as_retriever(
#     search_type="mmr",
#     search_kwargs={
#         "k": 4,   # Final documents returned
#         "fetch_k": 10,  #Initial candidate documents
#         "lambda_mult": 0.5   #Balance between relevance and diversity
#     }
# )


from langchain_community.retrievers import BM25Retriever
from langchain_classic.retrievers import EnsembleRetriever

def create_hybrid_retriever(documents, vectorstore):
    # 1. BM25 keyword retriever
    bm25_retriever = BM25Retriever.from_documents(documents)
    bm25_retriever.k = 3

    # 2. ChromaDB semantic retriever
    chroma_retriever = vectorstore.as_retriever(search_type="similarity", search_kwargs={"k": 3})

    # 3. Combine both retrievers
    hybrid_retriever = EnsembleRetriever(
            retrievers=[bm25_retriever, chroma_retriever], 
            weights=[0.4, 0.6]
            )
    return hybrid_retriever

retriever = create_hybrid_retriever(all_chunks, vector_store)

#============================= retrieve good documents based on query ======================
upper_threshold = 0.5
lower_threshold = 0.3

# Chain for evaluating documents based on relevance to the question
docs_eval_chain = GOOD_DOCS_PROMPT | docs_refine_model.with_structured_output(GoodDocsOutput)  

def filter_good_docs(state: state) -> state:
    question = state['question']
    docs = state["docs"]

    good_docs: List[Document] = []
    scores: List[float] = []
    reasons: List[str] = []

     # Handle empty retrieval
    if not docs:
        return {
            "good_docs": [],
            "verdict": "INCORRECT",
            "reasons": "No documents were retrieved."
        }

    docs_chunk = "\n\n".join(
           f""" 
           document_index: {i}
           content: {doc.page_content}
           """
           for i , doc in enumerate(docs)
    )

    # LLM call
    result = docs_eval_chain.invoke({"question": question, "chunk": docs_chunk})
    scores = result.scores
    reasons = result.reasons

      # Validate model output
    if len(scores) != len(docs):
        raise ValueError(
            f"Mismatch: Retrieved {len(docs)} documents, "
            f"but received {len(scores)} relevance scores."
        )
    
    # for CORRECT case we will refine only the docs which have score > lower_threshold
    for score, doc in zip(scores, docs):
        if score > lower_threshold:
            good_docs.append(doc)


    #1. If any document has a score above the upper threshold, return CORRECT with the good documents.     
    if any(s >= upper_threshold for s in scores):
        return {
            'good_docs': good_docs,
            'verdict': "CORRECT",
            'reasons': reasons}
    
    #2. If all documents have scores below the lower threshold, return INCORRECT.
    if all(s < lower_threshold for s in scores):
        return {
            'good_docs': [],
            'verdict': "INCORRECT",
            'reasons': reasons}
    
    #3. If some documents have scores above the lower threshold but none exceed the upper threshold, return AMBIGUOUS.
    return {
            'good_docs': good_docs,
            'verdict': "AMBIGUOUS",
            'reasons': reasons}


#======================= Refine =================================================================
# Chain for filtering sentences based on relevance to the question
filter_chain = REFINE_PROMPT | refiner_model.with_structured_output(KeepOrDrop)  

def refined_context(state: state) -> state:
    question = state['question']

    if state["verdict"] == "CORRECT":
        context = "\n\n".join([doc.page_content for doc in state['good_docs']])
    elif state["verdict"] == "INCORRECT":
        context = "\n\n".join([doc.page_content for doc in state['web_docs']])
    else:
        context = "\n\n".join([doc.page_content for doc in state['good_web_docs']])

    sentences = sent_tokenize(context)

    batch_size = 5
    sentence_batches = [sentences[i:i + batch_size] for i in range(0, len(sentences), batch_size)]

    kept: List[str] = []
    for batches in sentence_batches:
        result = filter_chain.invoke({"question": question, "sentences": "\n".join(batches)})
        if result.keep:
            kept.extend(batches) 
            
    refined_context = "\n\n".join(kept)

    if not refined_context.strip():
        return {
            "strips": [],
            "kept_strips": [],
            "refined_context": ""
    }

    return {
        'strips': sentences,
        'kept_strips': kept,
        'refined_context': refined_context
    }


#======================== Generation code ========================================
def retrieves_docs(state: state) -> state:
    """
    Retrieves relevant documents based on the given question.
    Args:
        question (str): The input question for which documents are sought.
    Returns:
        state: A TypedDict containing the retrieved documents.
    """
    # Retrieve relevant documents based on the query
    docs = retriever.invoke(state['question'])
    return {'docs': docs}


def generate(state: state) -> state:
    context = state['refined_context']
    # Generate an answer using the generative model based on the query and retrieved documents
    answer_chain = prompt | chat_model
    answer = answer_chain.invoke({"question": state['question'], "context": context})
    return {'answer': answer.content}

# =================================== Tavily for google search ============================================== 
tavily_tool = TavilySearch(
    max_results=5,
    topic="general",
    search_depth="basic"
)

def web_search_node(state:state) -> state:
    query = state["question"]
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


# ==================== for if verdict is ambiguous ===================================================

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


#====================================== Building Graph ================================================
# Define the state graph for the question-answering process
graph = StateGraph(state)
graph.add_node("retrieves_docs", retrieves_docs)
graph.add_node("filter_good_docs", filter_good_docs)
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

compiled_graph = graph.compile()


query = "what is LSTM ?"
res = compiled_graph.invoke({"question": query, "docs": [], "answer": ""})
print(res['answer'][0]["text"])







