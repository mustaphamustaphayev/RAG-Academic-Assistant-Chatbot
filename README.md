# 🎓 RAG-Based AI Academic Assistant Chatbot (BHOS/BANM)

An end-to-end, production-ready **Retrieval-Augmented Generation (RAG)** pipeline developed to act as an official Academic Assistant for Baku Higher Oil School. The system autonomously scrapes university data, builds a persistent vector knowledge base, and utilizes local LLMs with advanced retrieval techniques to serve context-aware, bilingual responses.

---

## 📁 Core Architecture & Component Breakdown

### 1. 🕷️ Data Acquisition (`scraper.py`)
* **Recursive Web Crawler:** Traverses internal nodes (`/page/`, `/news/`, `/contents/`) of the official BHOS domain using a dynamic queue structure.
* **HTML Dom Stripping:** Employs `BeautifulSoup4` to surgically remove layout noise such as `<header>`, `<footer>`, `<nav>`, and `<form>` elements via decomposition, ensuring zero garbage tokens enter the system.
* **Polite Rate-Limiting:** Integrates explicit sleep intervals to respect host server policies and avoid request throttling.

### 2. 🗄️ Vector Ingestion Pipeline (`ingest.py`)
* **Text Normalization & Deduplication:** Cleans raw unstructured logs, tracks seen lines via hash sets to remove layout duplication, and tracks data back to its specific source URL.
* **Semantic Chunking:** Leverages LangChain's `RecursiveCharacterTextSplitter` with an optimized configuration (`chunk_size=600`, `chunk_overlap=100`) to preserve contextual coherence across breaks.
* **Multilingual Embeddings:** Vectorizes document chunks utilizing the advanced `intfloat/multilingual-e5-base` model to provide robust Azerbaijani and English cross-lingual embedding matches.
* **Vector Store Persistence:** Saves generated high-dimensional vectors into a persistent local **ChromaDB** directory.

### 3. 🤖 Interactive RAG App (`app.py`)
* **User Interface:** Built using `Streamlit` with dynamic session tracking for seamless conversation history persistence.
* **Smart Query-Routing:** Intercepts user inputs and maps slang/shorthand queries (e.g., student clubs, faculty staff) into explicitly formulated semantic search terms.
* **Advanced Retrieval (MMR):** Employs **Max Marginal Relevance (MMR)** search (`k=15`, `fetch_k=50`) to maximize query relevance while strictly avoiding semantic redundancy within retrieved documentation.
* **Local Inference:** Connects to local LLM frameworks via `LangChain Ollama` using the **Gemma2** model configured with a low temperature (`0.3`) to strictly eliminate hallucination and enforce rigid prompt system rules.

---

## 🧰 Technical Stack

* **Language:** Python 3.x
* **RAG & LLM Orchestration:** LangChain (Core, HuggingFace, Community, Ollama)
* **Vector Database:** ChromaDB
* **Inference Engine:** Ollama (`gemma2`)
* **Embedding Model:** `intfloat/multilingual-e5-base` (HuggingFace)
* **Frontend UI:** Streamlit
* **Scraping & Networking:** BeautifulSoup4, Requests
