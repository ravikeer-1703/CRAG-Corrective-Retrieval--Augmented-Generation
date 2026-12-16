from SRC.RAG.docs_loading_chunking import PERSIST_DIRECTORY, COLLECTION_NAME, all_chunks
from SRC.RAG.llm_models import embedding_model
from langchain_chroma import Chroma
import os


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




# Insert only newly added documents

existing_docs_metadata = vector_store.get(include=["metadatas"])
existing_ids = {metadata.get("document_id") for metadata in existing_docs_metadata["metadatas"]}

# Filter out chunks that are not in the vector store
new_chunks = [
    chunk for chunk in all_chunks
    if chunk.metadata.get("document_id") not in existing_ids]

# Add new chunks to the vector store
if new_chunks:
    vector_store.add_documents(new_chunks)
    print(f"Added {len(new_chunks)} chunks.")
else:
    print("No new documents to add.")
