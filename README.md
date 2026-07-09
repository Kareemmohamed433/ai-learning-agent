<div align="center">

# 🧠 AI Learning Agent
### End-to-End Adaptive Learning System — PDF Ingestion · RAG Retrieval · LLM-Generated Quizzes · YouTube Summarization

[![Python](https://img.shields.io/badge/Python-3.8%2B-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://python.org)
[![Streamlit](https://img.shields.io/badge/Streamlit-Dashboard-FF4B4B?style=for-the-badge&logo=streamlit&logoColor=white)](https://streamlit.io)
[![LangChain](https://img.shields.io/badge/LangChain-LLM_Framework-1C3C6C?style=for-the-badge&logo=langchain&logoColor=white)](https://python.langchain.com)
[![Groq](https://img.shields.io/badge/Groq-Llama_3.3-FF6B00?style=for-the-badge&logo=groq&logoColor=white)](https://groq.com)
[![FAISS](https://img.shields.io/badge/FAISS-Vector_Search-005CED?style=for-the-badge&logo=meta&logoColor=white)](https://github.com/facebookresearch/faiss)
[![License](https://img.shields.io/badge/License-Educational-22C55E?style=for-the-badge)]()

*A production-grade, adaptive AI learning assistant that transforms educational PDFs into an intelligent study ecosystem with personalized quizzes, flashcards, and YouTube-powered learning.*

</div>

---

## 📋 Project Overview

This repository implements a complete, end-to-end AI-powered learning assistant that turns passive PDF studying into an interactive learning experience. The system ingests lecture slides, builds a semantic knowledge base, generates context-aware quizzes and flashcards, provides an intelligent Q&A chat interface, and can recommend and summarize relevant YouTube content.

The workflow spans:
- Smart PDF ingestion and document analysis
- Hierarchical knowledge-map extraction with topic tracking
- Adaptive quiz generation targeting weak areas
- Personalized study planning based on exam dates and performance
- YouTube recommendations and transcript-based summaries
- Flashcard generation for rapid revision
- Persistent student profile and chat history

---

## 🛠️ System Architecture & Data Flow

```text
┌──────────────────────────────────────────────────────────────────────────────┐
│ END-TO-END PIPELINE ARCHITECTURE                                            │
└──────────────────────────────────────────────────────────────────────────────┘

┌──────────────────┐
│ User Uploads     │ PDF file upload through Streamlit
│ PDF File         │ PyPDF extracts text and page metadata
└────────┬─────────┘
         │
         ▼
┌──────────────────┐
│ document_        │ Token-optimized slide analysis
│ processor.py     │ • Batch processing
│                  │ • Low-info slide fallback
│                  │ • Chapter/topic extraction
└────────┬─────────┘
         │
         ▼
┌──────────────────┐
│ rag_service.py   │ RAG engine: chunking, embedding, FAISS
│                  │ • Topic segmentation
│                  │ • Recursive chunking
│                  │ • Vector search + retrieval
└────────┬─────────┘
         │
         ▼
┌──────────────────┐
│ knowledge_       │ Knowledge graph and student profile
│ agent.py         │ • Hierarchy extraction
│                  │ • Keywords and difficulty analysis
│                  │ • Performance tracking per topic
└────────┬─────────┘
         │
         ▼
┌──────────────────────────────────────────────────────────────────────────────┐
│ PRODUCTION FEATURES                                                       │
│ • Smart Chat Assistant                                                    │
│ • Adaptive Quizzes                                                        │
│ • Flashcards                                                              │
│ • Knowledge Map                                                           │
│ • Study Planner                                                           │
│ • YouTube Assistant                                                       │
└──────────────────────────────────────────────────────────────────────────────┘
```

---

## 📁 Codebase Structural Map

```text
ai-learning-agent/
│
├── app.py                      # Main Streamlit dashboard
├── src/
│   ├── adaptive_agent.py      # Performance analysis and recommendations
│   ├── config.py              # API keys and model configuration
│   ├── document_processor.py  # Batched slide analysis and preprocessing
│   ├── knowledge_agent.py     # Knowledge-map extraction and profile persistence
│   ├── observability.py       # LLM tracking and logging
│   ├── quiz_card_generator.py # Quiz and flashcard generation
│   ├── rag_service.py         # PDF ingestion, chunking, embeddings, FAISS
│   ├── study_planner.py       # Personalized study roadmap generation
│   └── youtube_service.py     # YouTube recommendations and summaries
├── data/                      # Chat history, profiles, and FAISS indexes
├── Requirements               # Python dependencies
└── README.md                  # Project documentation
```

---

## 🔬 Core Component Specification

### 📄 document_processor.py — Token-Optimized Analysis

| Feature | Description |
|:--------|:------------|
| Batch Processing | Processes slides in small batches to reduce API usage |
| Low-Info Detection | Handles simple slides locally without unnecessary LLM calls |
| Chapter Analysis | Extracts chapters, topics, key terms, summaries, and difficulty |
| Robust Output | Produces structured content for downstream retrieval and learning tools |

### 📄 rag_service.py — RAG Engine

| Component | Specification |
|:----------|:--------------|
| PDF Loading | Reads uploaded PDFs while preserving metadata |
| Topic Segmentation | Groups document content by chapter or topic |
| Chunking | Splits content into retrieval-friendly units |
| Embeddings | Uses Hugging Face embeddings for semantic search |
| Vector Store | Stores and retrieves content through FAISS |
| Persistence | Saves local indexes for reuse across sessions |

### 📄 adaptive_agent.py — Performance Analysis

| Metric | Implementation |
|:-------|:---------------|
| Weak Topic Extraction | Detects weaker topics from quiz performance |
| Mastery Levels | Tracks low, medium, and high understanding per topic |
| Performance Tracking | Monitors correct/total ratios and status labels |
| Study Advice | Generates supportive recommendations for improvement |

### 📄 quiz_card_generator.py — Content Generation

| Feature | Details |
|:--------|:--------|
| Quiz Types | MCQ and True/False questions |
| Difficulty | Easy / Medium / Hard question generation |
| Flashcards | Front/back review cards with categories and importance |
| JSON Parsing | Handles LLM output robustly with fallback logic |

### 📄 study_planner.py — Adaptive Planning

| Feature | Details |
|:--------|:--------|
| Days Calculation | Computes days remaining from exam date |
| Priority Weighting | Focuses on weaker and more important areas |
| Daily Blocks | Produces day-based study tasks and timelines |
| Readiness Warning | Highlights when time is insufficient |

### 📄 youtube_service.py — YouTube Assistant

| Feature | Details |
|:--------|:--------|
| Recommendations | Suggests educational videos related to weak topics |
| Transcript Summaries | Produces concise summaries of video content |
| Persistence | Saves summaries into the student profile |

---

## 🚀 Local Deployment & Execution Guide

### Prerequisites

```bash
# 1. Clone the repository
git clone <your-repo-url>
cd ai-learning-agent

# 2. Create and activate a virtual environment (recommended)
python -m venv venv
source venv/bin/activate      # macOS / Linux
# venv\Scripts\activate      # Windows

# 3. Install dependencies
pip install -r Requirements
```

### Configuration

Set your API credentials in [src/config.py](src/config.py):

```python
GOOGLE_API_KEY = "your-google-api-key"
GROQ_API_KEY = "your-groq-api-key"
HF_TOKEN = "your-huggingface-token"
YOUTUBE_API_KEY = "your-youtube-api-key"
```

> Make sure you have access to the LLM, embedding, and YouTube services before launching the app.

### Launch the Application

```bash
streamlit run app.py
```

Open your browser at http://localhost:8501/

**Dashboard Features:**
- 📄 PDF upload and processing
- 💬 Smart chat assistant grounded in document content
- 📝 Adaptive quiz generation
- 🃏 Flashcard creation
- 🗺️ Knowledge-map exploration
- 📺 YouTube recommendations and summaries

---

## 🧰 Technology Stack

| Layer | Technology |
|:-----|:-----------|
| Frontend | Streamlit |
| LLM Framework | LangChain |
| LLM Provider | Groq / Google Generative AI |
| Embeddings | Hugging Face Endpoint |
| Vector Search | FAISS |
| PDF Processing | PyPDF |
| Data Validation | Pydantic |
| Persistence | JSON + local FAISS indexes |

---

## 🔒 Data Governance

The following files are intentionally kept local and are not meant for public sharing:

```text
✅ Tracked: source code, configuration templates, README
⛔ Local-only: data/chat_history.json
⛔ Local-only: data/student_profile.json
⛔ Local-only: data/faiss_index/
```

This keeps student interaction data and generated knowledge bases local to the workspace.

---

<div align="center">
**Built with 🧠 adaptive intelligence · Designed for modern self-paced learning**

*Turning passive PDFs into personalized learning experiences — one interaction at a time.*

</div>
