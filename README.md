# 🚀 CRAG Chatbot | Corrective Retrieval-Augmented Generation

An intelligent document-based question-answering system built using **Python, LangChain, LangGraph, and ChromaDB**. This project implements the Corrective Retrieval-Augmented Generation (CRAG) architecture to improve the relevance and reliability of responses by evaluating retrieved documents before generating answers.

Unlike traditional RAG systems, this application uses a corrective retrieval workflow that evaluates retrieved chunks, rewrites queries when necessary, and performs another retrieval cycle to improve the quality of the final response.

---

## 📌 Project Overview

The CRAG Chatbot allows users to interact with PDF documents and obtain context-aware answers using Large Language Models (LLMs).

The system follows a structured retrieval pipeline:

1. Extract text from PDF documents.
2. Split documents into smaller chunks.
3. Generate embeddings and store them in ChromaDB.
4. Retrieve relevant document chunks based on the user's query.
5. Evaluate the relevance of retrieved documents using an LLM.
6. Generate an answer if relevant context is available.
7. Rewrite the query and retrieve documents again if the initial retrieval is insufficient.
8. Generate a final response grounded in the retrieved document context.

**Key objective:** Minimize irrelevant retrieval and reduce hallucinations by ensuring that generated answers are supported by the provided documents.

---

## ✨ Key Features

- **PDF Document Processing:** Extract text from PDF files using PyMuPDF.
- **Intelligent Text Chunking:** Split documents into manageable chunks using RecursiveCharacterTextSplitter.
- **Semantic Search:** Retrieve relevant document chunks using vector embeddings.
- **Vector Database:** Store and retrieve document embeddings using ChromaDB.
- **Document Relevance Grading:** Evaluate retrieved documents before answer generation.
- **Query Rewriting:** Improve search queries when retrieved documents are irrelevant.
- **Corrective Retrieval:** Perform additional retrieval when the initial results are insufficient.
- **LangGraph Workflow:** Manage the complete retrieval and generation pipeline through graph-based execution.
- **Context-Grounded Responses:** Generate answers using retrieved document context.
- **Fallback Handling:** Return a predefined response when the answer cannot be found in the provided documents.
- **Source Metadata:** Preserve document source and page information for traceability.

---

## 🏗️ System Architecture

 ```mermaid
flowchart TD
    A([User Question]) --> B[Document Retriever]
    B --> C[Retrieve Relevant Chunks from ChromaDB]
    B --> C[Retrieve Relevant Chunks from ChromaDB]
    C --> D[Document Relevance Grading]

    D --> E{Retrieval Verdict}

    E -->|CORRECT| F[Use Relevant Retrieved Documents]
    E -->|INCORRECT| G[Web Search using Tavily / Google]
    E -->|AMBIGUOUS| H[Combine Retrieved and Web Documents]

    F --> I[Context Refinement]
    G --> I
    H --> I

    I --> J[Sentence-Level Relevance Filtering]
    J --> K[Batch Processing of Sentences]
    K --> L[Build Refined Context]

    L --> M{Context Available?}
    M -->|Yes| N[LLM Answer Generation]
    M -->|No| O[Fallback Response]

    N --> P[Context-Grounded Response]
    O --> P

    P --> Q([Final Answer])

    D --> E{Retrieval Verdict}

    E -->|CORRECT| F[Use Relevant Retrieved Documents]
    E -->|INCORRECT| G[Web Search using Tavily / Google]
    E -->|AMBIGUOUS| H[Combine Retrieved and Web Documents]

    F --> I[Context Refinement]
    G --> I
    H --> I

    I --> J[Sentence-Level Relevance Filtering]
    J --> K[Batch Processing of Sentences]
    K --> L[Build Refined Context]

    L --> M{Context Available?}
    M -->|Yes| N[LLM Answer Generation]
    M -->|No| O[Fallback Response]

    N --> P[Context-Grounded Response]
    O --> P

    P --> Q([Final Answer])
```


### Workflow Explanation

| Component | Responsibility |
|---|---|
| Document Loader | Extracts content from PDF files |
| Text Splitter | Divides documents into smaller chunks |
| Embedding Model | Converts text into vector representations |
| ChromaDB | Stores and retrieves document embeddings |
| Retriever | Finds semantically relevant document chunks |
| Relevance Grader | Evaluates retrieved document relevance |
| Query Rewriter | Improves queries when retrieval is insufficient |
| Generator | Generates answers using relevant context |
| LangGraph | Controls workflow execution and conditional routing |

---

## 🛠️ Technology Stack

| Technology | Purpose |
|---|---|
| Python | Core programming language |
| LangChain | LLM integration and document processing |
| LangGraph | Workflow orchestration |
| ChromaDB | Vector database |
| PyMuPDF | PDF text extraction |
| RecursiveCharacterTextSplitter | Document chunking |
| Google Gemini / Ollama | Language model integration |
| Embedding Models | Semantic vector representation |
| Pydantic | Structured data validation |

---

## 📂 Project Structure

```text
CRAG-Chatbot/
│
├── app.py                  # Main application and workflow execution
│
├── books_pdf/              # PDF documents
│
├── chroma_db/              # Persistent ChromaDB storage
│
├── llm_chatbot_venv/       # Python virtual environment
│
├── requirements.txt        # Project dependencies
│
├── .env                    # API keys and configuration
│
├── .gitignore              # Git ignored files
│
└── README.md               # Project documentation
```

*The structure above represents the main project components; adjust filenames if your implementation separates the graph, prompts, models, or state into additional modules.*

---

## ⚙️ Installation and Setup

### 1. Clone the Repository

```bash
git clone https://github.com/YOUR_USERNAME/CRAG-Chatbot.git
```

```bash
cd CRAG-Chatbot
```

### 2. Create a Virtual Environment

```bash
python -m venv llm_chatbot_venv
```

Activate the environment on Windows:

```powershell
.\llm_chatbot_venv\Scripts\Activate.ps1
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure Environment Variables

Create a `.env` file in the project root.

For Google Gemini integration:

```env
GOOGLE_API_KEY=your_google_api_key
```

Keep your API keys private. Never commit your `.env` file to GitHub.

### 5. Add PDF Documents

Place your PDF documents inside:

```text
books_pdf/
```

### 6. Run the Application

```bash
python app.py
```

---

## 🔍 Document Processing Configuration

The project uses configurable document chunking and retrieval parameters.

| Parameter | Configuration |
|---|---|
| Chunk Size | 1000 |
| Chunk Overlap | 200 |
| Retrieval Strategy | Similarity Search |
| Top-K Documents | 4 |
| Vector Database | ChromaDB |
| Collection Name | books |
| Persistence Directory | ./chroma_db |

These settings can be adjusted according to document size and retrieval requirements.

---

## 🧠 Corrective Retrieval vs Traditional RAG

| Feature | Traditional RAG | CRAG |
|---|---|---|
| Document Retrieval | Yes | Yes |
| Document Relevance Evaluation | Not necessarily | Yes |
| Query Rewriting | Not necessarily | Yes |
| Corrective Retrieval | No | Yes |
| Conditional Workflow | Usually simpler | Yes |
| Context-Based Generation | Yes | Yes |
| Handling Irrelevant Retrieval | Limited | Improved through correction |

The main advantage of CRAG is its ability to identify potentially irrelevant retrieval results and attempt corrective retrieval before generating an answer.

---

## 🌐 Tavily Web Search Integration

The project integrates **Tavily Search** to extend the chatbot's information retrieval capabilities beyond locally uploaded PDF documents.

Tavily provides web search functionality that allows the system to retrieve relevant external information based on user queries.

### How It Works

1. The user submits a question.
2. The system attempts to retrieve relevant information from the uploaded PDF documents.
3. An LLM evaluates the relevance of retrieved documents.
4. If sufficient document context is unavailable, the query can be rewritten.
5. Tavily Search retrieves relevant information from external web sources.
6. The retrieved information is passed to the LLM for answer generation.

### Benefits

- Access to external web information.
- Improved information coverage when local documents are insufficient.
- Reduced dependency on locally uploaded documents.
- Additional retrieval capabilities through search integration.
- More flexible question-answering workflows.

### Technologies Used

- Tavily Search API
- LangChain Tavily
- LangGraph
- Large Language Models (LLMs)

---

## 🎯 Example Interaction

**User Question:**

```text
What is the main objective of deep learning?
```

**CRAG Processing:**

```text
User Question
     ↓
Document Retrieval
     ↓
Relevance Grading
     ↓
Conditional Routing
     ↓
Query Rewriting (if required)
     ↓
Corrective Retrieval
     ↓
Answer Generation
```


**Expected Response:**

The chatbot generates an answer based on the available document context.

If the provided documents do not contain sufficient information, the system returns:

```text
I don't know based on the provided documents.
```

---

## 🔒 Important Considerations

- Answers are generated using retrieved document context.
- The system should not invent information that is absent from the documents.
- Document source and page metadata should be preserved throughout the retrieval workflow.
- Changing the embedding model or embedding dimensions requires rebuilding the existing ChromaDB collection.
- API keys should be stored securely in environment variables.
- Query rewriting and repeated retrieval can increase execution time and LLM API usage.

---

## 🚀 Future Improvements

- [ ] Batch document relevance grading to reduce LLM requests.
- [ ] Add a Streamlit-based interactive chatbot interface.
- [ ] Support multiple document formats such as DOCX and TXT.
- [ ] Implement document-level and chunk-level deduplication.
- [ ] Add document upload and deletion functionality.
- [ ] Implement hybrid search using semantic and keyword retrieval.
- [ ] Add response streaming.
- [ ] Improve retrieval performance through reranking.
- [ ] Add source citations with page numbers in chatbot responses.
- [ ] Deploy the application using Docker and a cloud platform.

---

## 💡 Learning Outcomes

Through this project, I explored and implemented:

- Retrieval-Augmented Generation (RAG).
- Corrective Retrieval-Augmented Generation (CRAG).
- LangChain and LangGraph integration.
- Vector databases and semantic search.
- Embedding models and similarity search.
- Conditional graph execution and state management.
- Document relevance evaluation.
- Query transformation and retrieval optimization.
- Grounded LLM response generation.

---

## 👨‍💻 Author

**Ravi Kumar**

Aspiring AI / Machine Learning Engineer | Generative AI Enthusiast

---

⭐ If you find this project interesting, consider giving the repository a star!
