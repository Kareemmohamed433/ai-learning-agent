# 🧠 AI Learning Agent — Intelligent Adaptive Educational Platform

> An advanced AI-powered learning system that intelligently generates personalized study materials, tracks student performance, and provides adaptive learning recommendations using modern LLM technologies.

[![Python Version](https://img.shields.io/badge/python-3.8%2B-blue)](https://www.python.org/downloads/)
[![Streamlit](https://img.shields.io/badge/streamlit-1.0%2B-red)](https://streamlit.io/)
[![LangChain](https://img.shields.io/badge/langchain-core-green)](https://www.langchain.com/)
[![Groq](https://img.shields.io/badge/groq-llama3.3-orange)](https://groq.com/)

---

## 📋 Table of Contents

- [Overview](#overview)
- [Architecture](#architecture)
- [Key Features](#key-features)
- [Prerequisites](#prerequisites)
- [Installation](#installation)
- [Configuration](#configuration)
- [Usage](#usage)
- [Project Structure](#project-structure)
- [Core Components](#core-components)
- [Technologies](#technologies)
- [API Keys Required](#api-keys-required)
- [Development Notes](#development-notes)

---

## 🎯 Overview

The **AI Learning Agent** is a comprehensive intelligent tutoring system built with Streamlit that leverages cutting-edge AI technologies to create a personalized learning experience. It processes educational documents, generates adaptive quiz materials, tracks student performance, recommends study strategies, and provides intelligent Q&A through Retrieval-Augmented Generation (RAG).

**Target Users:** Students, educators, and institutions seeking AI-powered personalized learning solutions.

---

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                   Streamlit Web Interface                    │
│              (Modern Light Theme, RTL Support)                │
└─────────────────────────────────────────────────────────────┘
                            ▼
        ┌───────────────────────────────────────────┐
        │         Core Processing Modules            │
        ├───────────────────────────────────────────┤
        │  • Document Processor                      │
        │  • Knowledge Graph Agent                   │
        │  • RAG Engine (FAISS + Embeddings)        │
        │  • Quiz Card Generator                     │
        │  • Adaptive Performance Analyzer           │
        │  • Study Planner                           │
        │  • YouTube Service                         │
        └───────────────────────────────────────────┘
                            ▼
        ┌───────────────────────────────────────────┐
        │         LLM & Vector Layers                │
        ├───────────────────────────────────────────┤
        │  • Groq LLM (llama-3.3-70b-versatile)    │
        │  • HuggingFace Embeddings                 │
        │  • FAISS Vector Store                     │
        │  • LangChain LCEL Chains                  │
        └───────────────────────────────────────────┘
                            ▼
        ┌───────────────────────────────────────────┐
        │      External APIs & Services              │
        ├───────────────────────────────────────────┤
        │  • YouTube Data API (Recommendations)      │
        │  • Google API (Embeddings)                │
        │  • HuggingFace API (Inference)            │
        └───────────────────────────────────────────┘
```

---

## ✨ Key Features

### 1. **Smart Document Processing**
- Intelligent slide/document analysis with semantic understanding
- Low-information slide detection and heuristics
- Batch processing with rate-limiting and retry logic
- Automatic chapter/topic hierarchy extraction

### 2. **Knowledge Graph Extraction**
- Hierarchical topic structure building
- Key term and keyword extraction
- Difficulty level assessment
- Persistent student profiles with learning history

### 3. **Intelligent Quiz Generation**
- Adaptive question generation (MCQ & True/False)
- Difficulty level customization
- Question validation overlay (Pydantic + deterministic checks)
- Flashcard generation for spaced repetition

### 4. **Adaptive Learning Analytics**
- Real-time student performance tracking
- Weakness identification and topic mastery analysis
- Personalized recommendations based on quiz results
- Study plan generation with priority-based scheduling

### 5. **RAG-Powered Q&A System**
- Retrieval-Augmented Generation for contextual answers
- FAISS vector database for efficient retrieval
- Multi-language support (Arabic & English)
- Document-specific knowledge retrieval

### 6. **YouTube Integration**
- Educational video recommendations based on topics
- Video transcript extraction and summarization
- Topic-relevant video filtering
- Performance metrics (view count, duration)

### 7. **Study Planning & Scheduling**
- Exam date-based countdown planning
- Intelligent day-to-day study allocation
- Priority-weighted chapter scheduling
- Actionable daily tasks generation

### 8. **Observability & Metrics**
- Unified tracking across all LLM calls
- Execution time monitoring
- Token usage estimation
- Context manager and decorator support

---

## 📦 Prerequisites

### System Requirements
- **Python:** 3.8 or higher
- **RAM:** 4GB minimum (8GB recommended)
- **Storage:** 2GB for vector indices and models

### Required Libraries (Core)
```
streamlit >= 1.0.0
langchain-core >= 0.1.0
langchain >= 0.1.0
langchain-groq >= 0.1.0
langchain-community >= 0.0.1
langchain-huggingface >= 0.0.1
faiss-cpu >= 1.7.4 (or faiss-gpu)
pydantic >= 2.0.0
```

### Optional but Recommended
```
youtube-transcript-api >= 0.6.0
google-api-python-client >= 2.88.0
python-dotenv >= 1.0.0
```

---

## 🚀 Installation

### 1. Clone or Extract the Repository
```bash
# Navigate to project directory
cd ai-learning-agent
```

### 2. Create Virtual Environment
```bash
# Using venv
python -m venv venv

# Activate virtual environment
# On Linux/macOS:
source venv/bin/activate

# On Windows:
venv\Scripts\activate
```

### 3. Install Dependencies
```bash
# Install all required packages
pip install -r requirements.txt

# Or install core packages individually
pip install streamlit langchain langchain-groq langchain-community pydantic faiss-cpu youtube-transcript-api google-api-python-client
```

### 4. Set Up API Keys (See Configuration section)

---

## ⚙️ Configuration

### 1. Create `config.py` or Set Environment Variables

Edit `config.py` with your API keys:

```python
# config.py
import os

# Google API Key (for embeddings and YouTube)
GOOGLE_API_KEY = "your_google_api_key_here"
os.environ["GOOGLE_API_KEY"] = GOOGLE_API_KEY

# Groq API Key (for LLM)
GROQ_API_KEY = "your_groq_api_key_here"
os.environ["GROQ_API_KEY"] = GROQ_API_KEY

# HuggingFace Token (for embeddings inference)
HF_TOKEN = "your_huggingface_token_here"
os.environ["HF_TOKEN"] = HF_TOKEN

# YouTube API Key (for video recommendations)
YOUTUBE_API_KEY = "your_youtube_api_key_here"
os.environ["YOUTUBE_API_KEY"] = YOUTUBE_API_KEY

# Model Configuration
LLM_MODEL_NAME = "llama-3.3-70b-versatile"  # Groq model
EMBEDDING_MODEL_NAME = "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2"

# Hyperparameters
TEMPERATURE = 0.3
RETRIEVER_K = 4  # Number of similar documents to retrieve
```

### 2. Alternative: Using Environment Variables
```bash
export GOOGLE_API_KEY="your_key"
export GROQ_API_KEY="your_key"
export HF_TOKEN="your_token"
export YOUTUBE_API_KEY="your_key"
```

### 3. Verify Configuration
```bash
python -c "import config; print('✅ Config loaded successfully')"
```

---

## 🎮 Usage

### Starting the Application

```bash
# Launch Streamlit app
streamlit run app.py

# The app will be available at: http://localhost:8501
```

### Workflow Overview

#### **Phase 1: Document Upload & Analysis**
1. Upload PDF or text document via sidebar
2. System automatically extracts and analyzes content
3. Knowledge hierarchy is built and stored in student profile

#### **Phase 2: Quiz Generation & Performance Tracking**
1. Click "Generate Quiz" for adaptive questions
2. Answer quiz questions
3. System analyzes performance and identifies weak topics
4. Results update student knowledge profile

#### **Phase 3: Adaptive Recommendations**
1. View performance analysis dashboard
2. Receive personalized weak topic identification
3. Get study plan with priority-based scheduling

#### **Phase 4: YouTube Integration**
1. Get educational video recommendations related to topics
2. View video summaries and transcripts
3. Learn from curated educational content

#### **Phase 5: Smart Q&A (RAG)**
1. Ask questions about uploaded documents
2. System retrieves relevant content and generates answers
3. Answers are grounded in document context

#### **Phase 6: Study Planning**
1. Set exam date
2. Generate personalized study roadmap
3. Follow daily tasks and milestones

---

## 📁 Project Structure

```
ai-learning-agent/
│
├── app.py                          # 🎬 Main Streamlit application
├── config.py                       # ⚙️  API keys and configuration
│
├── document_processor.py           # 📄 Smart document analysis (LCEL)
├── knowledge_agent.py              # 🧠 Knowledge graph extraction
├── quiz_card_generator.py          # 🎯 Quiz & flashcard generation
├── adaptive_agent.py               # 📊 Performance analysis & recommendations
├── rag_service.py                  # 🔍 RAG engine with FAISS
├── study_planner.py                # 📅 Study plan generation
├── youtube_service.py              # 🎬 Video recommendations & transcripts
│
├── observability.py                # 📈 Unified metrics tracking
│
├── student_profile.json            # 👤 Persistent student data
├── faiss_index/                    # 📚 Vector database indices
│
├── requirements.txt                # 📦 Python dependencies
└── README.md                       # 📖 This file
```

---

## 🔧 Core Components

### **1. SmartDocumentProcessor** (`document_processor.py`)
Intelligently analyzes documents using LCEL chains with Pydantic output parsing.

**Key Methods:**
- `analyze_batch()` - Process multiple slides efficiently
- `analyze_segment()` - Backward-compatible single-slide analysis
- `_is_low_info_slide()` - Heuristic detection of non-content slides

**Output:** Structured analysis with chapter titles, topics, difficulty levels, and key terms.

---

### **2. KnowledgeGraphAgent** (`knowledge_agent.py`)
Builds hierarchical knowledge maps and maintains student profiles.

**Key Methods:**
- `extract_and_register_hierarchy()` - Build knowledge map from document
- `load_all_profiles()` / `save_all_profiles()` - Profile persistence
- `save_youtube_summary()` - Store video summaries with documents

**Output:** JSON-structured hierarchy with topics, subtopics, and definitions.

---

### **3. QuizCardGenerator** (`quiz_card_generator.py`)
Generates validated quiz questions and flashcards using LCEL + Pydantic validation.

**Key Methods:**
- `generate_quiz()` - Create adaptive MCQ questions
- `generate_flashcards()` - Create spaced-repetition flashcards
- `_validate_questions()` - Deterministic validation overlay

**Features:**
- Zero LLM retries (validation is post-processing only)
- Question difficulty adaptation
- Flashcard importance scoring

---

### **4. AdaptiveAgent** (`adaptive_agent.py`)
Analyzes quiz performance and identifies weaknesses using LLM + profile updates.

**Key Methods:**
- `analyze_student_performance()` - Generate performance report with recommendations
- `analyze_and_update_topics()` - Update student profile with quiz results

**Output:** Weak topic identification, study recommendations, and next-focus areas.

---

### **5. RAGEngine** (`rag_service.py`)
Implements Retrieval-Augmented Generation for document-specific Q&A.

**Key Methods:**
- `load_pdf()` - Load and chunk documents
- `query_agent()` - Answer questions using document context
- `create_quiz_for_student()` - Generate quiz from document

**Technology Stack:**
- FAISS for vector similarity search
- HuggingFace embeddings (multilingual)
- LCEL RAG chains for context formatting

---

### **6. StudyPlannerAgent** (`study_planner.py`)
Generates personalized study schedules based on exam dates and performance.

**Key Methods:**
- `generate_plan()` - Create day-by-day study roadmap
- `_build_chapters_summary()` - Prioritize topics by weakness

**Allocation Strategy:**
- Weakest topics get more time (weight-based)
- Critical priorities handled first
- Exam countdown scheduling

---

### **7. YouTubeService** (`youtube_service.py`)
Provides educational video recommendations and transcript summarization.

**Components:**
- `YouTubeRecommender` - Search and filter educational videos
- `YouTubeTranscriptSummarizer` - Extract and summarize transcripts

**Features:**
- Duration filtering (eliminates Shorts)
- View-count ranking
- Multi-language transcript support (Arabic/English)
- Groq-powered fast summarization

---

### **8. UnifiedTracker** (`observability.py`)
Comprehensive observability for all LLM operations.

**Dual Mode:**
- **Decorator:** `@log_llm_call()` - Wrap functions
- **Context Manager:** `with track_llm_call():` - Block-level timing

**Metrics Tracked:**
- Execution duration
- Token usage estimation
- Error capture and logging

---

## 💻 Technologies

### **Core Framework**
- **Streamlit** - Web UI framework
- **LangChain** - LLM orchestration and LCEL chains
- **Pydantic** - Data validation and schema definition

### **LLM & Embeddings**
- **Groq API** - Fast inference (llama-3.3-70b-versatile)
- **HuggingFace Embeddings** - Multilingual sentence transformers
- **FAISS** - Vector similarity search

### **Document Processing**
- **PyPDFLoader** - PDF extraction
- **RecursiveCharacterTextSplitter** - Smart text chunking
- **youtube-transcript-api** - Video transcript extraction

### **APIs**
- **Google API** - YouTube Data and embeddings
- **Groq API** - High-speed LLM inference
- **HuggingFace API** - Embedding generation

---

## 🔑 API Keys Required

### 1. **Groq API Key**
- **Purpose:** Fast LLM inference (llama-3.3-70b-versatile)
- **Get it:** https://console.groq.com
- **Free tier:** Yes (up to 30 requests/minute)
- **Setup:** `GROQ_API_KEY`

### 2. **Google API Key**
- **Purpose:** YouTube Data API + Embeddings
- **Get it:** https://console.cloud.google.com
- **Free tier:** Yes (with quotas)
- **Setup:** `GOOGLE_API_KEY`
- **Required APIs:**
  - YouTube Data API v3
  - Google Generative AI API

### 3. **HuggingFace API Token**
- **Purpose:** Access HuggingFace embedding models
- **Get it:** https://huggingface.co/settings/tokens
- **Type:** Read-only token recommended
- **Setup:** `HF_TOKEN`

### 4. **YouTube API Key** (optional if using Google API)
- **Purpose:** YouTube video recommendations
- **Get it:** https://console.cloud.google.com
- **Setup:** `YOUTUBE_API_KEY`

### Quick Setup Checklist
```bash
# Copy and fill in your config.py
cp config.example.py config.py

# Add your API keys
nano config.py

# Verify
python -c "import config; print('✅ Ready!')"
```

---

## 📊 Data Persistence

### **Student Profiles** (`student_profile.json`)
```json
{
  "document_name": {
    "file_name": "...",
    "keywords": ["..."],
    "hierarchy": [...],
    "topics_performance": {
      "Topic Name": {
        "correct": 5,
        "total": 10,
        "status": "🟡 Average (Needs Review)",
        "sub_topics": [...]
      }
    },
    "weak_topics": [...],
    "study_roadmap": {...},
    "youtube_summaries": {...}
  }
}
```

### **FAISS Indices** (`faiss_index/`)
- Persistent vector store per document
- Enables fast similarity search without re-indexing
- Safe directory names with MD5 hashing

---

## 🔄 LLM Pipeline Architecture (LCEL)

All components use **LangChain Expression Language (LCEL)** for composable chains:

```python
# Example: Document Analysis Chain
prompt | llm | parser
↓       ↓    ↓
Input → Model → Structured Output (Pydantic)
```

**Benefits:**
- **Serializable:** Chains can be saved/loaded
- **Observable:** Builtin logging and tracing
- **Composable:** Chain components together seamlessly
- **Typed:** Pydantic ensures schema compliance

---

## 🧪 Development Notes

### **Refactoring Highlights**
1. **LCEL Migration:** All LLM calls use strict `prompt | llm | parser` chains
2. **Pydantic Output Parsers:** Replaces regex JSON extraction with schema validation
3. **Deterministic Validation:** Post-generation validation without LLM retries
4. **Unified Observability:** Single tracking interface across all components
5. **Backward Compatibility:** All public APIs unchanged

### **Circuit Breaker Pattern**
Document processor includes rate-limit handling:
```python
# Automatic retry with exponential backoff
if "429" in error:
    wait_time = (2 ** attempt) * 8  # 8s, 16s, 32s...
    time.sleep(wait_time)
```

### **Low-Information Heuristics**
Slides are skipped locally (no LLM) if:
- Content < 220 characters
- First line matches agenda/references/thank you patterns
- Unique words < 18

---

## 🤝 Contributing

### Code Style
- Follow PEP 8
- Use type hints throughout
- Add docstrings to functions
- Include error handling with meaningful messages

### Adding New Features
1. Create new module in root directory
2. Use Pydantic BaseModel for output schemas
3. Implement LCEL chains (not raw llm.invoke)
4. Add @log_llm_call decorator for observability
5. Update app.py with new sidebar tab

### Testing
```bash
# Basic import test
python -c "from app import *; print('✅ All imports OK')"

# Config validation
python -c "import config; print(f'Model: {config.LLM_MODEL_NAME}')"
```

---

## ⚠️ Troubleshooting

### **"API Key not found"**
```bash
# Check config.py
python -c "import config; print(config.GROQ_API_KEY[:10])"

# Verify environment variables
echo $GROQ_API_KEY
```

### **"Rate limit exceeded (429)"**
- Document processor will automatically retry
- Reduce MAX_RESULTS_TO_SCAN in youtube_service.py
- Spread requests over time

### **"FAISS index not found"**
- First document load is slower (creates index)
- Subsequent loads use cached index
- Check `faiss_index/` directory permissions

### **"Memory error with large PDFs"**
- Increase chunk size in rag_service.py
- Use document splitting strategy
- Process in batches

### **"Streamlit connection refused"**
```bash
# Verify port availability
lsof -i :8501

# Use different port
streamlit run app.py --server.port 8502
```

---

## 📈 Performance Optimization

### **Batch Processing**
- Document processor groups 4 slides per LLM call
- Reduces API calls by 75%

### **Caching**
- Student profiles cached in memory
- FAISS indices cached on disk
- YouTube recommendations filtered locally

### **Rate Limiting**
- Exponential backoff for API failures
- Circuit breaker disables LLM on repeated failures
- Local heuristics avoid unnecessary LLM calls

---

## 📝 License

This project is provided as-is for educational purposes. Modify and distribute freely with attribution.

---

## 🆘 Support & Resources

### **Documentation**
- [LangChain Docs](https://python.langchain.com)
- [Streamlit Docs](https://docs.streamlit.io)
- [Groq API Docs](https://console.groq.com/docs)
- [Pydantic Docs](https://docs.pydantic.dev)

### **Tutorials & Guides**
- [LCEL Guide](https://python.langchain.com/docs/expression_language)
- [RAG Pattern](https://python.langchain.com/docs/use_cases/question_answering/)
- [FAISS Vector Store](https://github.com/facebookresearch/faiss)

---

## 🎓 Use Cases

- **Students:** Personalized study material generation and performance tracking
- **Educators:** Automated quiz generation and student analytics
- **Institutions:** AI-powered adaptive learning platform
- **Online Courses:** Smart content recommendations and assessments

---

## 🚀 Roadmap

- [ ] Multi-user authentication system
- [ ] Mobile app integration
- [ ] Advanced spaced repetition scheduling
- [ ] GPT-4 integration as alternative model
- [ ] Real-time collaboration features
- [ ] Video-based learning path recommendations
- [ ] Predictive performance forecasting
- [ ] Export to Anki/Quizlet formats

---

**Built with ❤️ using Streamlit, LangChain, and Groq AI**

*Last Updated: 2024*
