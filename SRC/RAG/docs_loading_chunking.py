from langchain_community.document_loaders import PyMuPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_core.documents import Document

from pathlib import Path
import hashlib
import re


BOOKS_DIRECTORY = Path("./books_pdf")
PERSIST_DIRECTORY = Path("SRC/RAG/chroma_db")
COLLECTION_NAME = "books"


def clean_text(text: str) -> str:
    text = re.sub(r'[ \t]+', ' ', text)
    text = re.sub(r'\n\s*\n+', '\n\n', text)
    return text.strip()


def generate_document_id(file_path):
    return hashlib.sha256(file_path.read_bytes()).hexdigest()


text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=1000,
        chunk_overlap=200,
        separators=["\n\n", "\n", ". ", " ", ""]
    )


all_chunks = []

for pdf_path in BOOKS_DIRECTORY.glob("*.pdf"):
    print(f"Processing: {pdf_path.name}")
    loader = PyMuPDFLoader(str(pdf_path))
    docs = loader.load()
    document_id = generate_document_id(pdf_path)

    clean_docs = []

    for doc in docs:
        cleaned_content = clean_text(doc.page_content)
        if not cleaned_content:
            continue
        clean_doc = Document(
            page_content=cleaned_content,
            metadata={**doc.metadata, "source": pdf_path.name, "document_id": document_id})
        clean_docs.append(clean_doc)

    chunks = text_splitter.split_documents(clean_docs)

    # Generate deterministic chunk IDs
    for chunk in chunks:
        chunk_id = hashlib.sha256(
            (
                f"{document_id}_"
                f"{chunk.metadata.get('page', '')}_"
                f"{chunk.page_content}"
            ).encode("utf-8")).hexdigest()
        chunk.metadata["chunk_id"] = chunk_id
    all_chunks.extend(chunks)


print(f"Total chunks generated: {len(all_chunks)}")
