# Corrective RAG Chatbot

A Python proof-of-concept that answers questions using PDF documents and applies a corrective retrieval flow. It checks retrieved passages for relevance, uses document context when it is strong enough, and searches the web when the retrieved documents are judged irrelevant.

## How it works

1. Loads PDF files from `books_pdf/`, extracts their text, and splits it into overlapping chunks.
2. Creates or opens a persistent Chroma vector database in `chroma_db/` and embeds document chunks with NVIDIA's embedding API.
3. Retrieves passages relevant to the question and asks a Gemini model to score their relevance.
4. If the documents are relevant, filters the context down to useful sentences. If they are judged irrelevant, searches the web with Tavily and refines the search results.
5. Generates an answer with Gemini using the refined context.

Scores at or above `0.5` are treated as relevant; scores below `0.3` are treated as irrelevant. Intermediate scores take the ambiguous path and do not trigger web search.

## Requirements

- Python and `pip`
- API credentials for NVIDIA, Google Gemini, and Tavily
- Internet access for the hosted model and search APIs

Dependencies are listed in [`requirement.txt`](requirement.txt).

## Setup

From the project directory, create and activate a virtual environment, then install the dependencies:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirement.txt
```

Create a `.env` file in the project root and add your API keys:

```dotenv
NVIDIA_API_KEY=your_nvidia_api_key
GOOGLE_API_KEY=your_google_api_key
TAVILY_API_KEY=your_tavily_api_key
```

Keep `.env` private; it is excluded from Git.

## Add PDF documents

Place PDF files in `books_pdf/`. On startup, the script reads PDFs in that directory and adds documents it has not already indexed to the persistent Chroma database.

The document identity is based on the PDF's path. Replacing a PDF without changing its path does not automatically refresh its existing vectors; take care when rebuilding or changing the database.

## Run

```powershell
python app.py
```

The current script runs a single example question (`what is the today news about AI ?`) and prints the generated answer. To ask a different question, edit the `query` value near the bottom of `app.py`. The project does not currently expose a chat UI or command-line prompt.

## Project files

- `app.py` — PDF ingestion, retrieval, relevance evaluation, web fallback, and LangGraph workflow.
- `models.py` — State and structured model-output definitions.
- `prompts.py` — Prompts for answering, document refinement, and relevance scoring.
- `books_pdf/` — Input PDF documents.
- `chroma_db/` — Persistent local vector database created by the application.
- `requirement.txt` — Pinned Python dependencies.

## Notes

- Model names and API usage are configured in `app.py`; a valid key alone may not guarantee access to a particular model.
- The first run may take longer because it needs to extract, embed, and index the PDFs.
- Keep backups of `chroma_db/` if you need to preserve the indexed data.
