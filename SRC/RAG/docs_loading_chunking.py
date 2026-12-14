from langchain_community.document_loaders import PyMuPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from pathlib import Path
import hashlib




BOOKS_DIRECTORY = Path("./books_pdf")
PERSIST_DIRECTORY = Path("SRC/RAG/chroma_db")
COLLECTION_NAME = "books"

# Generate a unique ID for each document
def generate_document_id(file_path): 
    return hashlib.sha256(str(file_path.resolve()).encode("utf-8")).hexdigest()


# text splitter
text_splitter = RecursiveCharacterTextSplitter(
        chunk_size = 1000,
        chunk_overlap = 200,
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

    chunks = text_splitter.split_documents(docs)
    all_chunks.extend(chunks)