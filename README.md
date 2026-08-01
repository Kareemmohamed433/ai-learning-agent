# 🚀 Tips Hindawi Challenge (June–July) 2026

> An advanced AI-powered learning system that intelligently generates personalized study materials, tracks student performance, and provides adaptive learning recommendations using modern LLM technologies.

[![Python Version](https://img.shields.io/badge/python-3.8%2B-blue)](https://www.python.org/downloads/)
[![Streamlit](https://img.shields.io/badge/streamlit-1.0%2B-red)](https://streamlit.io/)
[![LangChain](https://img.shields.io/badge/langchain-core-green)](https://www.langchain.com/)
[![Groq](https://img.shields.io/badge/groq-llama3.3-orange)](https://groq.com/)

---

## 👤 Participant

| Field            | Value                                |
| ---------------- | ------------------------------------ |
| Full Name        | Kareem Mohamed Abd Monsief           |
| Project Name     | AI Learning Agent                    |
| GitHub Username  | [Kareemmohamed433](https://github.com/Kareemmohamed433) |
| Challenge Batch  | June–July 2026                       |
| Training Program | Large Language Models (LLMs) Program |
| Organization     | [**Edrak for Ai**](https://edrak4ai.com/en) |

---

## 📖 Project Overview

The **AI Learning Agent** is a comprehensive intelligent tutoring system built with Streamlit that leverages cutting-edge AI technologies to create a personalized learning experience. It processes educational documents, generates adaptive quiz materials, tracks student performance, recommends study strategies, and provides intelligent Q&A through Retrieval-Augmented Generation (RAG).

**Target Users:** Students, educators, and institutions seeking AI-powered personalized learning solutions.

---

## ✨ Features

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

## 🛠️ Technologies Used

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

## ⚙️ Installation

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

### 4. Set Up API Keys
See the Configuration section below for detailed setup instructions.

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

## 🚀 Usage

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

---

## 📸 Demo

### Feature 1: YouTube Video Summarization & Analysis
The system intelligently extracts and summarizes educational videos from YouTube. Users can:
- Paste YouTube URLs directly into the interface
- Get AI-powered video summaries with key concepts extracted
- View transcript-based learning insights
- Access structured key points from video content

**UI:** Clean input field with summarization button, displaying extracted summaries with key terminology highlighted.

---

### Feature 2: Interactive Dashboard & Document Management
The main dashboard displays:
- Uploaded document information with file details
- Difficulty levels assigned to chapters (Easy, Medium, Hard)
- Quick access to all document-related features
- Sidebar navigation for document, quiz, knowledge graph, and settings

**UI:** Professional card-based layout with bilingual support (Arabic/English), progress indicators, and categorized topics.

---

### Feature 3: Adaptive Quiz Generation
The system generates intelligent, difficulty-calibrated questions:
- **Multiple Choice Questions (MCQ)** with 4 options and instant feedback
- **True/False Questions** with difficulty badges
- **Real-time feedback** showing correct answers with explanations
- **Spaced repetition** cards for flashcard-style review
- **Difficulty levels:** Easy, Medium, High (color-coded for quick identification)

**Questions shown:**
- "What is the primary function of LiDAR in self-driving cars?" → Object detection
- "What is the highest level of automation defined by SAE?" → Level 3/4/5 options
- "What is Level 0 automation in autonomous driving?" → Detailed explanations

**UI:** Large, readable question layout with multi-option selection, colored difficulty badges, and answer validation.

---

### Feature 4: Performance Analytics & Weak Topic Detection
The application tracks student performance with:
- **Quiz Card Analytics** displaying current streak and performance metrics
- **Weak Topic Identification** showing topics that need review
- **Performance badges** (Easy, Medium, High) indicating mastery levels
- **Actionable insights** recommending specific areas for study

**Example metrics shown:**
- Total cards studied: 6
- Difficulty distribution across topics
- Topic mastery status (Weak, Needs Review, Strong)

**UI:** Summary cards with visual indicators, color-coded performance status, and quick-access improvement suggestions.

---

### Feature 5: Hierarchical Knowledge Graph
A comprehensive visualization showing:
- **Multi-level topic hierarchy** (Introduction → Subtopics → Concepts)
- **Progress tracking** per chapter (3 chapters, 6 subtopics shown)
- **Topic status indicators:**
  - 🟡 Yellow: Average (Needs Review)
  - 🟢 Green: Mastered
  - 🔴 Red: Weak (Target for Intensive Study)

**Topics displayed:**
- Definition of Self-Driving Cars (Easy) ✓
- History of Self-Driving Cars (Medium)
- SAE Levels of Automation (Average)
- Challenges in Autonomous Driving (Weak)
- Industry Applications (Not started)

**UI:** Expandable accordion-style interface with hierarchical nesting, color-coded difficulty, and progress bars.

---

### Feature 6: AI-Powered Video Recommendations
The system recommends relevant educational videos:
- **How Self-Driving Cars Work** - Overview for beginners
- **AI in STEM Education** - Animated explainer for students
- **Self-Driving AI Car Simulation in Python** - Technical deep dive

**Video Details displayed:**
- Video thumbnail preview
- Channel information with subscriber count
- View metrics (77.2K, 112.6K, 205.2K views)
- Topic relevance indicators
- Direct "Watch" action buttons

**UI:** Beautiful card-based gallery with embedded thumbnails, metadata, and easy-to-click viewing buttons.

---

## 📂 Project Structure

```
ai-learning-agent/
├── app.py                          # Main Streamlit application
├── config.py                       # Configuration and API keys
├── requirements.txt                # Python dependencies
├── document_processor.py           # PDF/document analysis
├── knowledge_graph.py              # Hierarchical topic extraction
├── rag_service.py                  # RAG and vector store management
├── quiz_generator.py               # Adaptive quiz creation
├── performance_analyzer.py         # Student analytics & weak topic detection
├── study_planner.py                # Exam planning & scheduling
├── youtube_service.py              # Video recommendations & transcripts
├── observability.py                # LLM call tracking
├── student_profile.json            # Persistent student data
├── faiss_index/                    # Vector store persistence
└── README.md                       # Documentation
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

## 📈 Results

The AI Learning Agent achieves significant improvements in personalized learning:

- **75% reduction in API calls** through intelligent batch processing
- **Real-time performance tracking** with multi-level topic hierarchy
- **Adaptive difficulty scaling** based on student mastery
- **Multi-language support** (Arabic & English) for global accessibility
- **Fast RAG retrieval** via optimized FAISS indices
- **YouTube integration** for supplemental learning resources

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

## 🎓 Use Cases

- **Students:** Personalized study material generation and performance tracking
- **Educators:** Automated quiz generation and student analytics
- **Institutions:** AI-powered adaptive learning platform
- **Online Courses:** Smart content recommendations and assessments

---

## 🔮 Future Improvements

- [ ] Multi-user authentication system
- [ ] Mobile app integration
- [ ] Advanced spaced repetition scheduling
- [ ] GPT-4 integration as alternative model
- [ ] Real-time collaboration features
- [ ] Video-based learning path recommendations
- [ ] Predictive performance forecasting
- [ ] Export to Anki/Quizlet formats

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

## 📄 License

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

## 📚 About the Challenge

This project was developed as part of the [**Tips Hindawi**](https://www.tipshindawi.com/) **Challenge (June–July) 2026**.

[Tips Hindawi](https://www.tipshindawi.com/) is the internships department of [**Edrak for Ai**](https://edrak4ai.com/en), and the challenge encourages participants to build real-world projects, apply practical skills, and showcase their work through GitHub.

For more information about the challenge, training programs, and upcoming batches, visit the official [Tips Hindawi](https://www.tipshindawi.com/) website.

---

**Built with ❤️ using Streamlit, LangChain, and Groq AI**
