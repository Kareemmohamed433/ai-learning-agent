# app.py — AI Learning Agent (Ultimate Modern Edition)
import streamlit as st
import os
import json
import datetime as _dt

# ====================== Page Config ======================
st.set_page_config(
    page_title="AI Learning Agent",
    page_icon="🧠",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ====================== CSS Theme (Modern Light Edition) ======================
st.markdown("""
<style>
/* ── Google Fonts ── */
@import url('https://fonts.googleapis.com/css2?family=Tajawal:wght@300;400;500;700;800;900&family=Inter:wght@400;500;600;700;800&family=JetBrains+Mono:wght@400;600&display=swap');

/* ── Root palette (Light / 60-30-10) ── */
:root {
    --bg:          #FFFFFF;
    --surface:     #F8F9FA;
    --surface2:    #F1F3F5;
    --surface3:    #ECEFF3;
    --border:      #E6E9EE;
    --navy:        #16305C;
    --navy-soft:   #2E4C82;
    --accent:      #2E5AAC;
    --accent-soft: #4C7BD1;
    --accent-glow: rgba(46,90,172,0.08);
    --emerald:     #10b981;
    --amber:       #f59e0b;
    --rose:        #e04a63;
    --sky:         #2E5AAC;
    --pastel-blue:   #E7F1FC;
    --pastel-blue-fg:#2E7BC4;
    --pastel-green:  #E5F7EC;
    --pastel-green-fg:#3FA671;
    --pastel-yellow: #FFF7DE;
    --pastel-yellow-fg:#C9971F;
    --text:        #1F2937;
    --text-muted:  #8A94A6;
    --radius:      16px;
    --shadow:      0 6px 24px rgba(20,30,60,0.06);
    --shadow-sm:   0 2px 10px rgba(20,30,60,0.05);
}

/* ── Base reset ── */
html, body, [class*="css"] {
    font-family: 'Tajawal', 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
    background-color: var(--bg) !important;
    color: var(--text) !important;
    direction: rtl;
}

/* ── App background ── */
[data-testid="stAppViewContainer"], [data-testid="stApp"] {
    background: var(--bg) !important;
}

/* ── Smooth scroll ── */
::-webkit-scrollbar { width: 8px; height: 8px; }
::-webkit-scrollbar-track { background: var(--surface); border-radius: 10px; }
::-webkit-scrollbar-thumb { background: var(--border); border-radius: 10px; }
::-webkit-scrollbar-thumb:hover { background: var(--accent-soft); }

/* ── Hide default Streamlit chrome ── */
#MainMenu, footer, header { visibility: hidden; }
.block-container {
    padding: 2rem 2.5rem !important;
    max-width: 1440px;
    margin: 0 auto;
}

/* ── Light sidebar (right-hand side via RTL) ── */
[data-testid="stSidebar"] {
    background: var(--surface) !important;
    border-left: 1px solid var(--border);
    box-shadow: none;
}
[data-testid="stSidebar"] > div:first-child {
    padding: 1.75rem 1.25rem;
}
[data-testid="stSidebar"] * {
    color: var(--text) !important;
}
[data-testid="stSidebar"] h3 {
    font-family: 'Tajawal', sans-serif !important;
    font-weight: 500 !important;
    font-size: 18px !important;
    color: #2B2F38 !important;
}
[data-testid="stSidebar"] .stCaption, [data-testid="stSidebar"] small {
    color: var(--text-muted) !important;
}

/* ── Hero header (white, soft shadow) ── */
.hero {
    background: #FFFFFF;
    background-image: linear-gradient(135deg, #FBFCFE 0%, #FFFFFF 60%);
    border: 1px solid var(--border);
    border-radius: 20px;
    padding: 2.25rem 2.75rem;
    margin-bottom: 2rem;
    position: relative;
    overflow: hidden;
    box-shadow: var(--shadow-sm);
}
.hero h1 {
    font-size: 2.1rem;
    font-weight: 800;
    margin: 0;
    letter-spacing: -0.5px;
    color: var(--navy);
}
.hero p {
    color: var(--text-muted);
    margin: 0.6rem 0 0;
    font-size: 1.02rem;
    font-weight: 400;
}

/* ── Tab bar → pill-shaped quick action chips ── */
[data-testid="stTabs"] {
    gap: 0.5rem;
}
[data-testid="stTabs"] [data-baseweb="tab-list"] {
    gap: 0.6rem !important;
    background: transparent !important;
    border-bottom: none !important;
    flex-wrap: wrap;
}
[data-testid="stTabs"] button {
    font-family: 'Tajawal', sans-serif !important;
    font-weight: 700 !important;
    font-size: 0.85rem !important;
    color: var(--navy-soft) !important;
    border-radius: 999px !important;
    padding: 0.6rem 1.3rem !important;
    transition: all 0.25s ease !important;
    background: var(--pastel-blue) !important;
    border: 1px solid transparent !important;
}
[data-testid="stTabs"] button:nth-child(2) { background: var(--pastel-green) !important; }
[data-testid="stTabs"] button:nth-child(3) { background: var(--pastel-yellow) !important; }
[data-testid="stTabs"] button:nth-child(4) { background: var(--pastel-blue) !important; }
[data-testid="stTabs"] button:nth-child(5) { background: var(--pastel-green) !important; }
[data-testid="stTabs"] button:hover {
    filter: brightness(0.97);
    border-color: rgba(46, 90, 172, 0.15) !important;
}
[data-testid="stTabs"] button[aria-selected="true"] {
    background: var(--navy) !important;
    color: #FFFFFF !important;
    border: 1px solid var(--navy) !important;
    box-shadow: 0 4px 14px rgba(22, 48, 92, 0.25) !important;
}
[data-testid="stTabs"] [data-baseweb="tab-highlight"],
[data-testid="stTabs"] [data-baseweb="tab-border"] {
    display: none !important;
}

/* ── Cards (crisp white, soft shadow) ── */
.card {
    background: #FFFFFF;
    border: 1px solid var(--border);
    border-radius: var(--radius);
    padding: 1.25rem 1.5rem;
    margin-bottom: 1rem;
    transition: all 0.25s cubic-bezier(0.4, 0, 0.2, 1);
}
.card:hover {
    border-color: rgba(46, 90, 172, 0.25);
    box-shadow: var(--shadow);
    transform: translateY(-2px);
}

.card-title {
    font-size: 0.7rem;
    font-weight: 700;
    text-transform: uppercase;
    letter-spacing: 1.5px;
    color: var(--text-muted);
    margin-bottom: 0.5rem;
}

/* ── Status badges (soft pastel) ── */
.badge {
    display: inline-block;
    padding: 3px 12px;
    border-radius: 20px;
    font-size: 0.7rem;
    font-weight: 700;
    letter-spacing: 0.5px;
}
.badge-green  { background: var(--pastel-green);  color: var(--pastel-green-fg);  border: 1px solid rgba(63,166,113,.25); }
.badge-yellow { background: var(--pastel-yellow); color: var(--pastel-yellow-fg); border: 1px solid rgba(201,151,31,.25); }
.badge-red    { background: #FDEAEC;               color: #C23B52;               border: 1px solid rgba(224,74,99,.25); }
.badge-gray   { background: var(--surface2);        color: var(--text-muted);     border: 1px solid var(--border); }
.badge-purple { background: var(--pastel-blue);      color: var(--pastel-blue-fg); border: 1px solid rgba(46,123,196,.25); }

/* ── Progress bar ── */
.progress-wrap {
    background: var(--surface2);
    border-radius: 99px;
    height: 6px;
    overflow: hidden;
    margin: 6px 0;
}
.progress-fill {
    height: 100%;
    border-radius: 99px;
    transition: width 0.8s cubic-bezier(0.4, 0, 0.2, 1);
    background: linear-gradient(90deg, var(--accent), var(--accent-soft));
}

/* ── Quiz cards ── */
.quiz-card {
    background: #FFFFFF;
    border: 1px solid var(--border);
    border-radius: var(--radius);
    padding: 1.5rem;
    margin-bottom: 1.2rem;
    transition: all 0.25s ease;
}
.quiz-card:hover {
    border-color: rgba(46, 90, 172, 0.25);
    box-shadow: var(--shadow);
}
.quiz-card .q-num {
    font-size: 0.65rem;
    font-weight: 700;
    color: var(--accent);
    text-transform: uppercase;
    letter-spacing: 2px;
}
.quiz-card .q-text {
    font-size: 1.05rem;
    font-weight: 600;
    margin: 0.5rem 0 1rem;
    line-height: 1.7;
    color: var(--text);
}

/* ── Result cards ── */
.result-correct {
    background: var(--pastel-green);
    border: 1px solid rgba(63,166,113,.3);
    border-radius: var(--radius);
    padding: 1rem 1.25rem;
    margin-bottom: 0.75rem;
}
.result-wrong {
    background: #FDEAEC;
    border: 1px solid rgba(224,74,99,.25);
    border-radius: var(--radius);
    padding: 1rem 1.25rem;
    margin-bottom: 0.75rem;
}

/* ── Flashcard ── */
.flash-card {
    background: #FFFFFF;
    border: 1px solid var(--border);
    border-radius: 14px;
    padding: 1.5rem;
    min-height: 160px;
    display: flex;
    flex-direction: column;
    gap: 0.75rem;
    margin-bottom: 1rem;
    transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
}
.flash-card:hover {
    transform: translateY(-4px);
    border-color: rgba(46, 90, 172, 0.25);
    box-shadow: var(--shadow);
}
.flash-front { font-size: 1rem; font-weight: 600; color: var(--text); }
.flash-back { font-size: 0.9rem; color: var(--accent); border-top: 1px solid var(--border); padding-top: 0.75rem; }

/* ── Expander ── */
[data-testid="stExpander"] {
    border: 1px solid var(--border) !important;
    border-radius: var(--radius) !important;
    background: #FFFFFF !important;
    margin-bottom: 0.75rem !important;
    box-shadow: var(--shadow-sm);
}
[data-testid="stExpander"] summary {
    font-weight: 600 !important;
    font-size: 0.95rem !important;
    padding: 0.75rem 1rem !important;
    color: var(--text) !important;
}

/* ── Buttons ── */
.stButton > button {
    font-family: 'Tajawal', sans-serif !important;
    font-weight: 700 !important;
    border-radius: 999px !important;
    transition: all 0.25s cubic-bezier(0.4, 0, 0.2, 1) !important;
    border: 1px solid var(--border) !important;
    background: #FFFFFF !important;
    color: var(--navy) !important;
}
.stButton > button:hover {
    border-color: var(--accent) !important;
    color: var(--accent) !important;
}
.stButton > button[kind="primary"] {
    background: linear-gradient(135deg, var(--navy), var(--accent)) !important;
    border: none !important;
    color: #fff !important;
    box-shadow: 0 4px 15px rgba(22,48,92,0.25);
}
.stButton > button[kind="primary"]:hover {
    box-shadow: 0 8px 24px rgba(22,48,92,0.35) !important;
    transform: translateY(-2px) !important;
    color: #fff !important;
}

/* ── Chat messages ── */
[data-testid="stChatMessage"] {
    background: #FFFFFF !important;
    border: 1px solid var(--border) !important;
    border-radius: var(--radius) !important;
    padding: 1rem !important;
    box-shadow: var(--shadow-sm);
}

/* ── Chat input → pill shaped ── */
[data-testid="stChatInput"] {
    border-radius: 999px !important;
}
[data-testid="stChatInput"] textarea {
    border-radius: 999px !important;
}
[data-testid="stChatInput"] > div {
    border-radius: 999px !important;
    border: 1px solid var(--border) !important;
    background: #FFFFFF !important;
    box-shadow: var(--shadow-sm);
}

/* ── Text inputs / selects (soft rounded, thin border) ── */
.stTextInput input, .stNumberInput input, .stSelectbox [data-baseweb="select"] > div {
    border-radius: 12px !important;
    border: 1px solid var(--border) !important;
    background: #FFFFFF !important;
    color: var(--text) !important;
}

/* ── File uploader → large dashed drop zone with cloud icon ── */
[data-testid="stFileUploaderDropzone"] {
    background: var(--pastel-blue) !important;
    border: 1.5px dashed #A9CBEF !important;
    border-radius: 8px !important;
    padding: 2rem 1rem !important;
    position: relative;
}
[data-testid="stFileUploaderDropzoneInstructions"] {
    position: relative;
    padding-top: 2.4rem;
}
[data-testid="stFileUploaderDropzoneInstructions"]::before {
    content: "☁";
    position: absolute;
    top: -0.6rem;
    left: 50%;
    transform: translateX(-50%);
    font-size: 2.1rem;
    color: var(--accent);
}
[data-testid="stFileUploaderDropzoneInstructions"] span {
    font-weight: 700 !important;
    color: var(--text) !important;
}
[data-testid="stFileUploaderDropzoneInstructions"] small {
    color: var(--text-muted) !important;
}
[data-testid="stFileUploaderDropzone"] button {
    border-radius: 999px !important;
    border: 1px solid var(--accent) !important;
    background: #FFFFFF !important;
    color: var(--accent) !important;
    font-weight: 700 !important;
}
[data-testid="stFileUploaderDropzone"] button:hover {
    background: var(--pastel-blue) !important;
}

/* ── Score display ── */
.score-ring {
    text-align: center;
    padding: 2rem;
}
.score-ring .score-num {
    font-size: 4rem;
    font-weight: 900;
    color: var(--navy);
}
.score-ring .score-label { color: var(--text-muted); font-size: 0.9rem; margin-top: -0.5rem; }

/* ── YouTube video card ── */
.yt-card {
    background: #FFFFFF;
    border: 1px solid var(--border);
    border-radius: var(--radius);
    overflow: hidden;
    margin-bottom: 0.75rem;
    display: flex;
    gap: 0;
    transition: all 0.25s ease;
}
.yt-card:hover {
    border-color: rgba(224, 74, 99, 0.3);
    box-shadow: var(--shadow);
}

/* ── YouTube Summary ── */
.yt-summary {
    background: #FFFFFF;
    border: 1px solid var(--border);
    border-radius: var(--radius);
    padding: 1.25rem;
    margin: 1rem 0;
    border-right: 3px solid var(--accent);
    box-shadow: var(--shadow-sm);
}
.yt-summary .summary-title {
    font-weight: 700;
    color: var(--navy);
    margin-bottom: 0.5rem;
    font-size: 1rem;
}
.yt-summary .summary-content {
    color: var(--text);
    line-height: 1.9;
    font-size: 0.95rem;
}

/* ── Sidebar stat pill ── */
.stat-pill {
    background: #FFFFFF;
    border: 1px solid var(--border);
    border-radius: 10px;
    padding: 0.6rem 1rem;
    margin-bottom: 0.5rem;
    font-size: 0.85rem;
}
.stat-pill strong { color: var(--accent); }

/* ── Chat history → card-based UI ── */
.hist-item {
    background: #FFFFFF;
    border: 1px solid var(--border);
    border-radius: 12px;
    padding: 0.7rem 0.9rem;
    margin-bottom: 0.5rem;
    font-size: 0.82rem;
    cursor: pointer;
    color: var(--text-muted);
    transition: all 0.25s ease;
    box-shadow: var(--shadow-sm);
}
.hist-item:hover {
    border-color: var(--accent);
    color: var(--text);
    box-shadow: var(--shadow);
}

/* Restyle chat-history buttons in sidebar to look like cards */
[data-testid="stSidebar"] .stButton > button {
    text-align: right !important;
    background: #FFFFFF !important;
    border: 1px solid var(--border) !important;
    border-radius: 12px !important;
    box-shadow: var(--shadow-sm);
    white-space: pre-line !important;
    line-height: 1.5 !important;
    font-weight: 600 !important;
}
[data-testid="stSidebar"] .stButton > button:hover {
    border-color: var(--accent) !important;
    box-shadow: var(--shadow);
}

/* ── Keyword chips ── */
.chip {
    display: inline-block;
    background: var(--pastel-blue);
    color: var(--pastel-blue-fg);
    border: 1px solid rgba(46,123,196,.2);
    border-radius: 20px;
    padding: 3px 14px;
    font-size: 0.75rem;
    margin: 2px;
    font-weight: 600;
    letter-spacing: 0.3px;
    transition: all 0.25s ease;
}
.chip:hover {
    background: #D9EBFA;
}

/* ── YouTube Recommendations Grid ── */
.yt-recommendation {
    background: #FFFFFF;
    border: 1px solid var(--border);
    border-radius: var(--radius);
    padding: 1rem;
    height: 100%;
    display: flex;
    flex-direction: column;
    transition: all 0.25s cubic-bezier(0.4, 0, 0.2, 1);
}
.yt-recommendation:hover {
    border-color: rgba(46, 90, 172, 0.25);
    transform: translateY(-4px);
    box-shadow: var(--shadow);
}
.yt-recommendation .thumb {
    border-radius: 10px;
    width: 100%;
    aspect-ratio: 16/9;
    object-fit: cover;
    margin-bottom: 0.75rem;
}
.yt-recommendation .title {
    font-weight: 600;
    font-size: 0.9rem;
    color: var(--text);
    margin: 0.25rem 0;
    line-height: 1.4;
    display: -webkit-box;
    -webkit-line-clamp: 2;
    -webkit-box-orient: vertical;
    overflow: hidden;
}
.yt-recommendation .meta {
    color: var(--text-muted);
    font-size: 0.75rem;
    margin: 0.25rem 0;
}
.yt-recommendation .views {
    color: var(--accent);
    font-size: 0.7rem;
    font-weight: 600;
    margin-top: auto;
}

/* ── Metric cards ── */
.metric-card {
    background: #FFFFFF;
    border: 1px solid var(--border);
    border-radius: var(--radius);
    padding: 1rem;
    text-align: center;
    transition: all 0.25s ease;
}
.metric-card:hover {
    border-color: rgba(46, 90, 172, 0.25);
    box-shadow: var(--shadow);
}
.metric-card .value {
    font-size: 2rem;
    font-weight: 900;
    color: var(--navy);
}
.metric-card .label {
    color: var(--text-muted);
    font-size: 0.75rem;
    margin-top: 0.25rem;
    font-weight: 500;
}

/* ── Misc ── */
hr { border-color: var(--border) !important; margin: 1.5rem 0 !important; }
[data-testid="stAlert"] {
    border-radius: var(--radius) !important;
    font-family: 'Tajawal', sans-serif !important;
    border: 1px solid var(--border) !important;
}
code, pre { font-family: 'JetBrains Mono', monospace !important; }
.sub-title {
    font-size: 1.5rem;
    font-weight: 800;
    color: var(--navy);
    margin-bottom: 0.5rem;
}
</style>
""", unsafe_allow_html=True)

# ====================== Engines (cached) ======================
@st.cache_resource
def get_engines():
    from rag_service import RAGEngine
    from knowledge_agent import KnowledgeGraphAgent
    from youtube_service import YouTubeRecommender, YouTubeTranscriptSummarizer
    return RAGEngine(), KnowledgeGraphAgent(), YouTubeRecommender(), YouTubeTranscriptSummarizer()

rag_engine, knowledge_agent, youtube_recommender, transcript_summarizer = get_engines()

# ====================== Chat History Helpers ======================
HISTORY_FILE = "chat_history.json"

def load_all_histories() -> dict:
    if os.path.exists(HISTORY_FILE):
        try:
            with open(HISTORY_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            return {}
    return {}

def save_history(doc_name: str, messages: list):
    all_h = load_all_histories()
    all_h[doc_name] = {
        "messages": messages,
        "saved_at": _dt.datetime.now().isoformat(timespec="minutes")
    }
    with open(HISTORY_FILE, "w", encoding="utf-8") as f:
        json.dump(all_h, f, ensure_ascii=False, indent=2)

# ====================== Hero Header ======================
st.markdown("""
<div class="hero">
  <h1>🧠 AI Learning Agent</h1>
  <p>ارفع سلايداتك → استوعب بعمق → اختبر نفسك → تتبع تقدمك → استفد من يوتيوب</p>
</div>
""", unsafe_allow_html=True)

# ====================== Sidebar ======================
with st.sidebar:
    st.markdown("### 📁 رفع المحتوى الدراسي")
    uploaded_file = st.file_uploader("اختر ملف PDF", type=["pdf"], label_visibility="collapsed")

    stats = rag_engine.get_stats()
    all_profiles = knowledge_agent.load_all_profiles()
    current_file_name = st.session_state.get("current_file", "")
    file_profile = all_profiles.get(current_file_name, {})

    if uploaded_file:
        temp_pdf_path = f"temp_{uploaded_file.name}"
        with open(temp_pdf_path, "wb") as f:
            f.write(uploaded_file.getbuffer())

        if "current_file" not in st.session_state or st.session_state.current_file != uploaded_file.name:
            with st.spinner("⏳ بناء قاعدة المعرفة…"):
                try:
                    doc_id = rag_engine.build_knowledge_base(temp_pdf_path, file_name=uploaded_file.name)
                    st.session_state.current_file = uploaded_file.name

                    # Extract text for Knowledge Map
                    chunks = rag_engine.vector_store.similarity_search("", k=80)
                    full_text = "\n".join([d.page_content for d in chunks])
                    fp = knowledge_agent.extract_and_register_hierarchy(uploaded_file.name, full_text)
                    if fp.get("document_id") == "":
                        fp["document_id"] = doc_id
                        all_p = knowledge_agent.load_all_profiles()
                        all_p[uploaded_file.name] = fp
                        knowledge_agent.save_all_profiles(all_p)

                    for key in ["quiz_questions","flashcards","weak_topics",
                                "advisor_recommendation","study_plan","advisor_analyzed",
                                "messages","study_roadmap"]:
                        st.session_state.pop(key, None)

                    st.success("✅ جاهز للتعلم!")
                    st.rerun()
                except Exception as e:
                    st.error(f"❌ {e}")
                finally:
                    if os.path.exists(temp_pdf_path):
                        os.remove(temp_pdf_path)

    st.markdown("---")

    # System status
    if stats.get("total_chunks", 0) > 0:
        st.markdown(f"""
        <div class="stat-pill">📦 <strong>{stats['total_chunks']}</strong> مقطع نصي محمّل</div>
        <div class="stat-pill">📄 <strong>{current_file_name or '—'}</strong></div>
        """, unsafe_allow_html=True)

        # Keywords chips
        keywords = file_profile.get("keywords", [])
        if keywords:
            st.markdown("**🔑 كلمات مفتاحية:**")
            chips_html = "".join(f'<span class="chip">{k}</span>' for k in keywords)
            st.markdown(f'<div style="line-height:2.2">{chips_html}</div>', unsafe_allow_html=True)

        st.markdown("")
        if st.button("🗑️ مسح قاعدة المعرفة", use_container_width=True):
            rag_engine.clear_knowledge_base()
            for key in list(st.session_state.keys()):
                del st.session_state[key]
            st.rerun()
    else:
        st.info("ارفع ملف PDF للبدء")

    # ── Chat History sidebar ──
    st.markdown("---")
    st.markdown("### 🕑 سجل المحادثات")
    all_histories = load_all_histories()
    if all_histories:
        for doc, hist_data in list(all_histories.items())[-5:]:
            short_name = doc[:28] + "…" if len(doc) > 28 else doc
            saved_at = hist_data.get("saved_at", "")
            if st.button(f"📋 {short_name}\n{saved_at}", key=f"hist_{doc}", use_container_width=True):
                st.session_state.messages = hist_data.get("messages", [])
                st.session_state.loaded_history_doc = doc
                st.rerun()
    else:
        st.caption("لا توجد محادثات محفوظة بعد.")

# ====================== Main content guard ======================
if stats.get("total_chunks", 0) == 0:
    st.markdown("""
    <div class="card" style="text-align:center;padding:3rem;">
      <div style="font-size:3.5rem;margin-bottom:1rem;">📂</div>
      <div style="font-size:1.3rem;font-weight:700;margin-bottom:0.5rem;">ابدأ برفع ملف PDF</div>
      <div style="color:var(--text-muted)">استخدم الشريط الجانبي لرفع سلايدات المحاضرة وبناء قاعدة المعرفة</div>
    </div>
    """, unsafe_allow_html=True)
    st.stop()

# Reload fresh profile after potential changes
all_profiles = knowledge_agent.load_all_profiles()
file_profile = all_profiles.get(current_file_name, {})
hierarchy_topics = file_profile.get("topics_performance", {})

# ====================== Tabs ======================
tab1, tab2, tab3, tab4, tab5 = st.tabs([
    "💬 المحادثة الذكية",
    "📝 الاختبار التكيفي",
    "🃏 كروت الاستذكار",
    "🗺️ الخريطة المعرفية",
    "🎬 مساعد يوتيوب",
])

# ───────────────────────────────────────────────
# TAB 1 — SMART CHAT
# ───────────────────────────────────────────────
with tab1:
    col_chat, col_meta = st.columns([3, 1])

    with col_chat:
        st.markdown('<h3 class="sub-title">💬 اسأل عن أي شيء في السلايدات</h3>', unsafe_allow_html=True)

        if "messages" not in st.session_state:
            st.session_state.messages = []

        # Render history
        for msg in st.session_state.messages:
            with st.chat_message(msg["role"]):
                st.markdown(msg["content"])

        if prompt := st.chat_input("مثلاً: ما هي أنواع حساسات السيارات ذاتية القيادة؟"):
            st.session_state.messages.append({"role": "user", "content": prompt})
            with st.chat_message("user"):
                st.markdown(prompt)

            with st.chat_message("assistant"):
                with st.spinner("🔍 جاري التحليل…"):
                    result = rag_engine.query_agent(prompt)
                    answer = result["answer"]
                    sources = result["sources"]

                if sources:
                    sources_md = "\n\n---\n**📌 المراجع:**\n"
                    for src in sorted(sources, key=lambda x: x.get("slide_number", 0)):
                        sources_md += f"- **صفحة {src.get('slide_number')}**: {src.get('slide_title','')}\n"
                    answer += sources_md

                st.markdown(answer)
                st.session_state.messages.append({"role": "assistant", "content": answer})

            # Auto-save history
            save_history(current_file_name, st.session_state.messages)

    with col_meta:
        st.markdown("#### ℹ️ معلومات الملف")
        st.markdown(f"""
        <div class="card">
          <div class="card-title">الملف الحالي</div>
          <div style="font-size:0.85rem;word-break:break-all">{current_file_name or '—'}</div>
        </div>
        <div class="card">
          <div class="card-title">مستوى الصعوبة</div>
          <span class="badge badge-yellow">{file_profile.get('overall_difficulty','متوسط')}</span>
        </div>
        <div class="card">
          <div class="card-title">عدد الموضوعات</div>
          <div style="font-size:1.8rem;font-weight:900;color:var(--accent-soft)">{len(hierarchy_topics)}</div>
        </div>
        """, unsafe_allow_html=True)

        if st.session_state.messages:
            if st.button("💾 حفظ المحادثة", use_container_width=True):
                save_history(current_file_name, st.session_state.messages)
                st.success("✅ تم الحفظ")
            if st.button("🗑️ مسح المحادثة", use_container_width=True):
                st.session_state.messages = []
                st.rerun()

# ───────────────────────────────────────────────
# TAB 2 — ADAPTIVE QUIZ
# ───────────────────────────────────────────────
with tab2:
    st.markdown('<h3 class="sub-title">📝 الاختبار التكيفي الموجّه</h3>', unsafe_allow_html=True)

    col_opt, col_info = st.columns([2, 1])
    with col_opt:
        quiz_mode = st.selectbox(
            "نطاق الاختبار:",
            [
                "🧠 تكيفي تلقائي — بناءً على نقاط ضعفك",
                "📚 موضوع رئيسي محدد",
                "🎲 اختبار شامل لكامل المحاضرة",
            ],
        )

        selected_topic = None
        if quiz_mode == "📚 موضوع رئيسي محدد" and hierarchy_topics:
            selected_topic = st.selectbox("اختر الشابتر:", list(hierarchy_topics.keys()))

    with col_info:
        weak_topics_list = file_profile.get("weak_topics", [])
        if weak_topics_list and quiz_mode.startswith("🧠"):
            topics_str = "، ".join(
                [wt.get("topic", wt) if isinstance(wt, dict) else str(wt) for wt in weak_topics_list[:4]]
            )
            st.markdown(f"""
            <div class="card" style="border-color:rgba(244,63,94,0.2);">
              <div class="card-title" style="color:var(--rose)">نقاط الضعف المكتشفة</div>
              <div style="font-size:0.85rem">{topics_str}</div>
            </div>
            """, unsafe_allow_html=True)

    if st.button("🔄 توليد اختبار جديد", type="primary", use_container_width=True, key="gen_quiz"):
        with st.spinner("🎲 جاري صياغة الأسئلة من المحتوى…"):
            if quiz_mode == "📚 موضوع رئيسي محدد" and selected_topic:
                target_weak = [selected_topic]
            elif quiz_mode.startswith("🧠") and weak_topics_list:
                target_weak = [wt.get("topic", wt) if isinstance(wt, dict) else wt for wt in weak_topics_list]
            else:
                target_weak = None

            st.session_state.quiz_questions = rag_engine.create_quiz_for_student(
                weak_topics=target_weak,
                main_topics=list(hierarchy_topics.keys()) if hierarchy_topics else None,
            )
            st.session_state.user_answers = {}
            st.session_state.quiz_submitted = False
            st.session_state.advisor_analyzed = False

    # ── Render quiz ──
    if st.session_state.get("quiz_questions"):
        questions = st.session_state.quiz_questions
        total_q = len(questions)

        if not st.session_state.get("quiz_submitted", False):
            with st.form("quiz_form"):
                for idx, q in enumerate(questions):
                    badge_color = {"Easy": "badge-green", "Medium": "badge-yellow", "Hard": "badge-red"}.get(
                        q.get("difficulty", "Medium"), "badge-yellow"
                    )
                    q_type_label = "اختيار من متعدد" if q.get("type") == "MCQ" else "صح / خطأ"

                    st.markdown(f"""
                    <div class="quiz-card">
                      <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:0.4rem">
                        <span class="q-num">سؤال {idx+1} / {total_q}</span>
                        <span>
                          <span class="badge {badge_color}">{q.get('difficulty','Medium')}</span>
                          &nbsp;<span class="badge badge-purple">{q_type_label}</span>
                        </span>
                      </div>
                      <div class="q-text">{q['question']}</div>
                    </div>
                    """, unsafe_allow_html=True)

                    if q.get("type") == "MCQ":
                        options = q.get("options", [])
                        st.radio("الإجابة:", options, key=f"q_{idx}", label_visibility="collapsed")
                    else:
                        st.radio("الإجابة:", ["True", "False"], key=f"q_{idx}", label_visibility="collapsed")

                submitted = st.form_submit_button("📤 تسليم الإجابات", type="primary", use_container_width=True)

            if submitted:
                for idx in range(total_q):
                    st.session_state.user_answers[idx] = st.session_state.get(f"q_{idx}")
                st.session_state.quiz_submitted = True
                st.rerun()

        else:
            # ── Results ──
            score = sum(
                1 for idx, q in enumerate(questions)
                if str(st.session_state.user_answers.get(idx, "")).strip().lower()
                == str(q.get("correct_answer", "")).strip().lower()
            )
            pct = score / total_q * 100

            score_color = "#10b981" if pct >= 80 else "#f59e0b" if pct >= 50 else "#f43f5e"
            st.markdown(f"""
            <div class="card" style="text-align:center;padding:2rem;">
              <div style="font-size:3.5rem;font-weight:900;color:{score_color}">{pct:.0f}%</div>
              <div style="color:var(--text-muted);font-size:1rem">{score} / {total_q} إجابات صحيحة</div>
            </div>
            """, unsafe_allow_html=True)

            st.markdown("#### 📋 مراجعة الإجابات")
            for idx, q in enumerate(questions):
                u_ans = st.session_state.user_answers.get(idx, "")
                correct = str(u_ans).strip().lower() == str(q.get("correct_answer", "")).strip().lower()
                css_cls = "result-correct" if correct else "result-wrong"
                icon = "✅" if correct else "❌"

                st.markdown(f"""
                <div class="{css_cls}">
                  <div style="font-weight:700;margin-bottom:0.4rem">{icon} {q['question']}</div>
                  <div style="font-size:0.85rem;color:var(--text-muted)">
                    إجابتك: <strong style="color:{'#34d399' if correct else '#fb7185'}">{u_ans}</strong>
                    {"" if correct else f" &nbsp;|&nbsp; الصحيحة: <strong style='color:#34d399'>{q.get('correct_answer','')}</strong>"}
                  </div>
                  <div style="font-size:0.82rem;color:var(--text-muted);margin-top:0.4rem;border-top:1px solid rgba(99,102,241,0.08);padding-top:0.4rem">
                    💡 {q.get('explanation','')}
                  </div>
                </div>
                """, unsafe_allow_html=True)

            # Advisor analysis
            if not st.session_state.get("advisor_analyzed", False):
                from adaptive_agent import AdaptiveAgent
                with st.spinner("🧠 جاري تحديث ملفك الأكاديمي…"):
                    advisor = AdaptiveAgent()
                    available_topics = list(hierarchy_topics.keys()) if hierarchy_topics else ["مراجعة عامة"]
                    advisor.analyze_and_update_topics(
                        quiz_questions=questions,
                        user_answers=st.session_state.user_answers,
                        file_name=current_file_name,
                        extracted_topics=available_topics,
                    )
                    st.session_state.advisor_analyzed = True
                    st.rerun()
            else:
                fresh = knowledge_agent.load_all_profiles().get(current_file_name, {})
                rec = fresh.get("advisor_recommendation", "")
                if rec:
                    st.markdown("---")
                    st.markdown("#### 🤖 المستشار الأكاديمي")
                    st.info(rec)
                if fresh.get("study_plan"):
                    st.markdown("**📋 خطة المراجعة المقترحة:**")
                    for i, step in enumerate(fresh["study_plan"], 1):
                        st.markdown(f"**{i}.** {step}")

            if st.button("🔄 اختبار جديد", type="primary", use_container_width=True, key="retry_quiz"):
                for k in ["quiz_questions", "user_answers", "quiz_submitted", "advisor_analyzed"]:
                    st.session_state.pop(k, None)
                st.rerun()

# ───────────────────────────────────────────────
# TAB 3 — FLASHCARDS
# ───────────────────────────────────────────────
with tab3:
    st.markdown('<h3 class="sub-title">🃏 كروت الاستذكار السريع</h3>', unsafe_allow_html=True)
    st.caption("تُولَّد من محتوى ملفك مباشرةً — مفيدة لمراجعة المصطلحات والتعريفات")

    col_fc1, col_fc2 = st.columns([1, 3])
    with col_fc1:
        num_cards = st.number_input("عدد الكروت:", min_value=3, max_value=20, value=8, step=1)
    with col_fc2:
        if st.button("✨ توليد كروت جديدة", type="primary", use_container_width=True, key="gen_flash"):
            with st.spinner("✂️ جاري استخراج أهم المفاهيم…"):
                st.session_state.flashcards = rag_engine.create_flashcards_for_student(num_cards=int(num_cards))

    cards = st.session_state.get("flashcards", [])
    if cards:
        st.markdown(f"**{len(cards)} كرت استذكار جاهزة**")
        cols = st.columns(2)
        for i, card in enumerate(cards):
            with cols[i % 2]:
                importance = card.get("importance", "Medium")
                imp_badge = {
                    "High": '<span class="badge badge-red">High</span>',
                    "Medium": '<span class="badge badge-yellow">Medium</span>',
                    "Low": '<span class="badge badge-green">Low</span>',
                }.get(importance, "")
                st.markdown(f"""
                <div class="flash-card">
                  <div style="display:flex;justify-content:space-between;align-items:flex-start">
                    <span class="badge badge-purple">{card.get('category','—')}</span>
                    {imp_badge}
                  </div>
                  <div class="flash-front">❓ {card.get('front','')}</div>
                  <div class="flash-back">✅ {card.get('back','')}</div>
                </div>
                """, unsafe_allow_html=True)

# ───────────────────────────────────────────────
# TAB 4 — KNOWLEDGE MAP (with YouTube Summarizer)
# ───────────────────────────────────────────────
with tab4:
    st.markdown('<h3 class="sub-title">🗺️ الخريطة المعرفية الهرمية</h3>', unsafe_allow_html=True)

    # Analytics
    hierarchy_topics = file_profile.get("topics_performance", {})
    weak_count = sum(1 for p in hierarchy_topics.values() if "🔴" in p.get("status", ""))
    total_chapters = len(hierarchy_topics)
    
    col1, col2, col3 = st.columns(3)
    with col1:
        st.markdown(f"""
        <div class="metric-card">
          <div class="value">{total_chapters}</div>
          <div class="label">📚 عدد الشباتر</div>
        </div>
        """, unsafe_allow_html=True)
    with col2:
        st.markdown(f"""
        <div class="metric-card">
          <div class="value" style="color:{'#f43f5e' if weak_count > 0 else '#10b981'}">{weak_count}</div>
          <div class="label">🟡 نقاط ضعف</div>
        </div>
        """, unsafe_allow_html=True)
    with col3:
        diff = file_profile.get("overall_difficulty", "متوسط")
        diff_emoji = {"صعب": "🔴", "متوسط": "🟡", "سهل": "🟢"}.get(diff, "⚪")
        st.markdown(f"""
        <div class="metric-card">
          <div class="value">{diff_emoji}</div>
          <div class="label">📊 المستوى العام</div>
        </div>
        """, unsafe_allow_html=True)

    st.markdown("---")

    hierarchy_data = file_profile.get("hierarchy", [])

    if not hierarchy_data:
        st.info("لا توجد بيانات هرمية — ارفع ملفاً لإنشاء الخريطة.")
    else:
        for main_topic in hierarchy_data:
            m_name = main_topic.get("main_topic_name", "موضوع")
            perf = hierarchy_topics.get(m_name, {"correct": 0, "total": 0, "status": "لم يبدأ بعد ⚪"})
            status_str = perf.get("status", "⚪ لم يبدأ")

            # Progress calc
            total_q = perf.get("total", 0)
            correct_q = perf.get("correct", 0)
            pct = int(correct_q / total_q * 100) if total_q > 0 else 0
            bar_color = "#10b981" if pct >= 80 else "#f59e0b" if pct >= 50 else "#f43f5e"

            with st.expander(f"📁 {m_name}   {status_str}", expanded=False):
                # Progress row
                if total_q > 0:
                    st.markdown(f"""
                    <div style="display:flex;align-items:center;gap:1rem;margin-bottom:0.75rem">
                      <div class="progress-wrap" style="flex:1">
                        <div class="progress-fill" style="width:{pct}%;"></div>
                      </div>
                      <div style="font-size:0.85rem;color:{bar_color};font-weight:700;white-space:nowrap">
                        {correct_q}/{total_q} ({pct}%)
                      </div>
                    </div>
                    """, unsafe_allow_html=True)

                # Sub-topics
                subs = main_topic.get("sub_topics", [])
                if subs:
                    st.markdown("**🔹 المواضيع الفرعية:**")
                    for sub in subs:
                        diff_s = sub.get("difficulty", "متوسط")
                        diff_b = {"صعب": "badge-red", "متوسط": "badge-yellow", "سهل": "badge-green"}.get(diff_s, "badge-yellow")
                        st.markdown(f"""
                        <div style="margin:0.5rem 0 0.25rem;font-weight:600">
                          {sub.get('name','')}
                          <span class="badge {diff_b}" style="margin-right:0.5rem;font-size:0.7rem">{diff_s}</span>
                        </div>
                        """, unsafe_allow_html=True)

                        defs = sub.get("definitions", [])
                        if defs:
                            for d in defs:
                                st.markdown(f"<div style='font-size:0.83rem;color:var(--sky);margin-right:1rem'>💡 {d}</div>", unsafe_allow_html=True)

                        eqs = sub.get("equations", [])
                        if eqs:
                            for eq in eqs:
                                st.code(eq)

                # YouTube — only for weak topics 🔴
                if "🔴" in status_str:
                    st.markdown("---")
                    st.markdown("""
                    <div style="font-size:0.85rem;color:var(--rose);font-weight:600;margin-bottom:0.5rem">
                      ⚠️ هذا الموضوع يحتاج تعزيزاً — ابحث عن فيديوهات شرح
                    </div>
                    """, unsafe_allow_html=True)

                    yt_key = f"yt__{m_name}"
                    if st.button(f"🎥 فيديوهات تعليمية: {m_name[:40]}", key=f"yt_btn_{m_name}"):
                        with st.spinner("🔎 البحث على YouTube…"):
                            try:
                                st.session_state[yt_key] = youtube_recommender.search_educational_videos(
                                    chapter_title=m_name,
                                    keywords=file_profile.get("keywords", []),
                                )
                            except Exception as e:
                                st.session_state[yt_key] = []
                                st.error(f"❌ {e}")

                    vids = st.session_state.get(yt_key, [])
                    for v in vids:
                        v_cols = st.columns([1, 3])
                        with v_cols[0]:
                            if v.get("thumbnail"):
                                st.image(v["thumbnail"], use_container_width=True)
                        with v_cols[1]:
                            dur = youtube_recommender.format_duration(v.get("duration_seconds", 0))
                            st.markdown(f"**[{v.get('title','')}]({v.get('url','')})**")
                            st.caption(f"📺 {v.get('channel','')} · ⏱️ {dur} · 👁️ {v.get('view_count',0):,}")

    # ── YouTube Summarizer Section ──
    st.markdown("---")
    st.markdown("#### 🎥 تلخيص فيديوهات يوتيوب")
    
    col_yt1, col_yt2 = st.columns([2, 1])
    with col_yt1:
        youtube_url = st.text_input(
            "أدخل رابط فيديو يوتيوب للتلخيص:", 
            placeholder="https://youtu.be/... أو https://www.youtube.com/watch?v=...",
            key="youtube_url_input"
        )
    
    with col_yt2:
        st.markdown("<br>", unsafe_allow_html=True)
        if st.button("📋 لخص الفيديو", type="primary", use_container_width=True, key="summarize_yt"):
            if youtube_url:
                with st.spinner("🎬 جاري استخراج النص والتلخيص…"):
                    result = transcript_summarizer.summarize(youtube_url)
                    if "error" in result:
                        st.error(f"❌ {result['error']}")
                    else:
                        st.success("✅ تم التلخيص بنجاح!")
                        
                        st.markdown(f"""
                        <div class="yt-summary">
                            <div class="summary-title">📝 ملخص الفيديو</div>
                            <div class="summary-content">{result['summary']}</div>
                            <div style="margin-top:0.75rem;color:var(--text-muted);font-size:0.85rem;">
                                ⏱️ مدة التلخيص: {_dt.datetime.now().strftime('%H:%M:%S')}
                            </div>
                        </div>
                        """, unsafe_allow_html=True)
                        
                        knowledge_agent.save_youtube_summary(
                            current_file_name, 
                            youtube_url, 
                            result["summary"]
                        )
                        st.rerun()
            else:
                st.warning("⚠️ يرجى إدخال رابط فيديو يوتيوب")

    # ── Display saved summaries ──
    saved_summaries = file_profile.get("youtube_summaries", {})
    if saved_summaries:
        st.markdown("#### 📚 الملخصات المحفوظة")
        for url, summary_data in list(saved_summaries.items())[-5:]:
            with st.expander(f"📹 {url[:40]}…", expanded=False):
                st.markdown(f"""
                <div class="yt-summary" style="margin:0.5rem 0;">
                    <div class="summary-content">{summary_data}</div>
                </div>
                """, unsafe_allow_html=True)

# ───────────────────────────────────────────────
# TAB 5 — YOUTUBE ASSISTANT (NEW)
# ───────────────────────────────────────────────
with tab5:
    st.markdown('<h3 class="sub-title">📺 مساعد يوتيوب الذكي</h3>', unsafe_allow_html=True)
    st.markdown("<p style='color:var(--text-muted);margin-bottom:1.5rem;'>اكتشف فيديوهات تعليمية مخصصة لمنهجك ولخصها في ثوانٍ معدودة باستخدام الـ AI.</p>", unsafe_allow_html=True)

    # ── Recommendations Section ──
    st.markdown("### 🌟 فيديوهات مقترحة لك")
    
    # Build search query from profile
    search_query = "machine learning artificial intelligence"  # Default
    if current_file_name and current_file_name in all_profiles:
        prof = all_profiles[current_file_name]
        if prof and prof.get("keywords"):
            search_query = " ".join(prof.get("keywords")[:3])
        else:
            search_query = os.path.splitext(current_file_name)[0].replace("_", " ")
    
    with st.spinner("🔍 جلب أفضل الفيديوهات التعليمية المناسبة لك..."):
        recommendations = youtube_recommender.get_recommendations(search_query)

    if recommendations:
        cols = st.columns(min(len(recommendations), 4))
        for idx, video in enumerate(recommendations[:4]):  # Show top 4
            with cols[idx]:
                st.markdown(f"""
                <div class="yt-recommendation">
                    <img src="{video.get('thumbnail', '')}" class="thumb" alt="thumbnail">
                    <div class="title">{video.get('title', '')}</div>
                    <div class="meta">👤 {video.get('channel_title', '')}</div>
                    <div class="meta">⏱️ {video.get('duration_seconds', 0) // 60} دقيقة</div>
                    <div class="views">👁️ {video.get('views', 0):,} مشاهدة</div>
                    <div style="margin-top:0.75rem;">
                        <button onclick="window.open('{video.get('url', '#')}','_blank')" style="
                            background: linear-gradient(135deg, #6366f1, #8b5cf6);
                            border: none;
                            color: white;
                            padding: 0.4rem 1rem;
                            border-radius: 8px;
                            font-weight: 600;
                            cursor: pointer;
                            width: 100%;
                            font-size: 0.8rem;
                            transition: all 0.3s ease;
                        ">▶️ مشاهدة</button>
                    </div>
                </div>
                """, unsafe_allow_html=True)
                
                # Use Streamlit button for interaction
# ✅ الكود الجديد الصحيح:
            def set_youtube_url(url):
                st.session_state["youtube_url_input"] = url

            # بنباصي الـ Callback والـ Arguments للـ button
            st.button(
                f"📋 استخدام للتلخيص #{idx+1}",
                key=f"rec_use_{idx}",
                on_click=set_youtube_url,
                args=(video.get('url', ''),)
            )
    else:
        st.info("ℹ️ لم نتمكن من جلب توصيات حالياً، يمكنك البحث باستخدام أي رابط يدوي بالأسفل.")

    st.markdown("---")

    # ── Summarizer Section ──
    st.markdown("### 📝 تلخيص فيديو معين")
    
    default_url = st.session_state.get("youtube_url_input", "")
    yt_url = st.text_input("🔗 أدخل رابط فيديو يوتيوب هنا:", value=default_url, placeholder="https://www.youtube.com/watch?v=...")

    if st.button("✨ ابدأ استخراج وتلخيص الفيديو", type="primary", use_container_width=True):
        if not yt_url.strip():
            st.warning("⚠️ الرجاء إدخال رابط صحيح.")
        elif not current_file_name:
            st.error("🛑 برجاء اختيار ملف مادة دراسية أولاً ليتم حفظ التلخيص داخل ملفك.")
        else:
            with st.spinner("⏳ جلب النص التلقائي للفيديو وترجمته وتلخيصه عبر Groq..."):
                res = transcript_summarizer.summarize(yt_url)

                if "success" in res:
                    st.success("✅ تم التلخيص بنجاح!")
                    
                    # Save summary to profile
                    knowledge_agent.save_youtube_summary(
                        file_name=current_file_name,
                        video_url=yt_url,
                        summary=res["summary"]
                    )
                    
                    st.markdown(f"""
                    <div class="yt-summary">
                        <div class="summary-title">📋 ملخص الفيديو التعليمي:</div>
                        <div class="summary-content">{res['summary']}</div>
                    </div>
                    """, unsafe_allow_html=True)
                    
                    # Refresh to show updated profile
                    st.rerun()
                else:
                    st.error(f"❌ فشل التلخيص: {res.get('error', 'خطأ غير معروف')}")

    # ── Display saved summaries for current file ──
    saved_summaries = file_profile.get("youtube_summaries", {})
    if saved_summaries:
        st.markdown("---")
        st.markdown("#### 📚 ملخصاتك المحفوظة")
        for url, summary_data in list(saved_summaries.items())[-5:]:
            with st.expander(f"📹 {url[:50]}…", expanded=False):
                st.markdown(f"""
                <div class="yt-summary" style="margin:0.5rem 0;">
                    <div class="summary-content">{summary_data}</div>
                </div>
                """, unsafe_allow_html=True)