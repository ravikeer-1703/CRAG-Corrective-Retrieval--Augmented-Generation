from langchain_community.document_loaders import PyMuPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_core.documents import Document
from pathlib import Path
from uuid import uuid4
import hashlib
import re




BOOKS_DIRECTORY = Path("./books_pdf")
PERSIST_DIRECTORY = Path("SRC/RAG/chroma_db")
COLLECTION_NAME = "books"

# # Generate a unique ID for each document
# def generate_document_id(file_path): 
#     return hashlib.sha256(str(file_path.resolve()).encode("utf-8")).hexdigest()



def clean_text(text: str) -> str:
    # Remove extra spaces and tabs
    text = re.sub(r'[ \t]+', ' ', text)
    # Remove excessive blank lines
    text = re.sub(r'\n\s*\n+', '\n\n', text)
    # Remove leading and trailing whitespace
    text = text.strip()
    return text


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

    clean_docs_text = []
    for doc in docs:
        clean_docs = clean_text(doc.page_content)
        clean_docs_text.append(Document(clean_docs))

    # Add document-level metadata
    for doc in clean_docs_text:
        doc.metadata["source"] = pdf_path.name
        doc.metadata["document_id"] = str(uuid4())

    chunks = text_splitter.split_documents(docs)
    all_chunks.extend(chunks)


