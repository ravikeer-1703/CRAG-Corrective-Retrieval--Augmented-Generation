from langchain_community.retrievers import BM25Retriever
from langchain_classic.retrievers import EnsembleRetriever
from SRC.RAG.docs_loading_chunking import all_chunks
from SRC.RAG.embeddings import vector_store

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