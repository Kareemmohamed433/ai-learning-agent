# rag_service.py — LCEL + observability refactor
"""
Refactoring changes vs. original:
  1. _create_rag_chain() is now a pure LCEL chain including document formatting,
     using RunnableMap (dict) + RunnableLambda pattern; no raw lambda closures
     that break chain serialisation.
  2. track_llm_call() is used strictly as a context manager (its documented role);
     the extra= kwarg is removed since UnifiedTracker absorbs *args/**kwargs but
     the cleaner interface passes only component_name.
  3. query_agent() is @log_llm_call-decorated for unified observability.
  4. RAGEngine.create_quiz_for_student() and create_flashcards_for_student()
     delegate to QuizCardGenerator whose output is validated by ValidationOverlay
     (defined in quiz_card_generator.py) — no duplicate logic here.
  5. No legacy LLMChain / SimpleSequentialChain usage.
  6. All public signatures unchanged (backward compatible with app.py).
"""

import os
import re
import json
import uuid
from typing import List, Dict, Any

from langchain_community.document_loaders import PyPDFLoader
from langchain_community.vectorstores import FAISS
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from langchain_core.runnables import RunnableLambda, RunnableMap
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_groq import ChatGroq
from langchain_huggingface import HuggingFaceEndpointEmbeddings

from document_processor import SmartDocumentProcessor
from quiz_card_generator import QuizCardGenerator
from observability import log_llm_call, track_llm_call
import config


# ─────────────────────────────────────────────────────────────────────────────
# RAG Engine
# ─────────────────────────────────────────────────────────────────────────────

class RAGEngine:
    def __init__(self):
        # Cloud embedding via Hugging Face
        self.embeddings = HuggingFaceEndpointEmbeddings(
            model=config.EMBEDDING_MODEL_NAME,
            huggingfacehub_api_token=config.HF_TOKEN,
            task="feature-extraction",
        )

        # Groq LLM for Q&A
        self.llm = ChatGroq(
            model=config.LLM_MODEL_NAME,
            temperature=config.TEMPERATURE,
            api_key=config.GROQ_API_KEY,
            max_tokens=2048,
        )

        self.vector_store = None
        self.rag_chain = None
        self.retriever = None

        self.index_root = "faiss_index"
        self.current_document_id = None
        self.current_file_name = None

    # ── ID / path helpers ─────────────────────────────────────────────────────

    def _generate_document_id(self, file_name: str) -> str:
        return f"{file_name}_{uuid.uuid4().hex[:12]}"

    @staticmethod
    def _safe_dir_name(file_name: str) -> str:
        import hashlib
        safe = re.sub(r"[^a-zA-Z0-9_\-]+", "_", file_name)[:60]
        h = hashlib.md5(file_name.encode("utf-8")).hexdigest()[:10]
        return f"{safe}_{h}"

    def _doc_index_path(self, file_name: str) -> str:
        return os.path.join(self.index_root, self._safe_dir_name(file_name))

    # ── Knowledge base construction ───────────────────────────────────────────

    def build_knowledge_base(
        self, pdf_path: str, file_name: str, force_rebuild: bool = False
    ) -> str:
        doc_index_path = self._doc_index_path(file_name)
        meta_path = os.path.join(doc_index_path, "meta.json")
        self.current_file_name = file_name

        # ── Try loading existing FAISS index ─────────────────────────────────
        if not force_rebuild and os.path.exists(doc_index_path):
            print(f"📂 [FAISS] Loading existing index for '{file_name}'...")
            try:
                self.vector_store = FAISS.load_local(
                    doc_index_path,
                    self.embeddings,
                    allow_dangerous_deserialization=True,
                )
                document_id = None
                if os.path.exists(meta_path):
                    try:
                        with open(meta_path, "r", encoding="utf-8") as f:
                            document_id = json.load(f).get("document_id")
                    except Exception:
                        document_id = None
                if not document_id:
                    document_id = self._generate_document_id(file_name)

                self.current_document_id = document_id
                self._create_rag_chain()
                return document_id

            except Exception as e:
                print(f"⚠️ [FAISS] Failed to load index ({e}) — rebuilding...")
                import shutil
                shutil.rmtree(doc_index_path, ignore_errors=True)

        # ── Build new index ───────────────────────────────────────────────────
        document_id = self._generate_document_id(file_name)
        self.current_document_id = document_id

        print(f"⏳ [PDF Loader] Processing: {file_name}...")
        try:
            loader = PyPDFLoader(pdf_path)
            slides = loader.load()
        except Exception as e:
            raise ValueError(
                f"Failed to read file '{file_name}'. Ensure it is a valid PDF. ({e})"
            )

        slides = [s for s in slides if s.page_content and s.page_content.strip()]
        if not slides:
            raise ValueError("File is empty or contains no extractable text.")

        for i, s in enumerate(slides):
            s.metadata["page_num"] = s.metadata.get("page", i) + 1

        # ── Batched Smart Analysis ────────────────────────────────────────────
        print("🧠 [Smart Analysis] Running batched analysis...")
        smart_processor = SmartDocumentProcessor()
        batch_size = smart_processor.BATCH_SIZE
        slide_texts = [s.page_content for s in slides]

        analyses: List[dict] = []
        previous_chapter = None
        for start in range(0, len(slide_texts), batch_size):
            batch = slide_texts[start : start + batch_size]
            batch_analyses = smart_processor.analyze_batch(
                batch, previous_chapter=previous_chapter
            )
            analyses.extend(batch_analyses)
            for a in batch_analyses:
                if a.get("chapter_title") and a["chapter_title"] != "General Section":
                    previous_chapter = a["chapter_title"]

        # ── Topic segmentation + chunking ─────────────────────────────────────
        segments = []
        current_seg = None
        for slide, analysis in zip(slides, analyses):
            chapter = analysis.get("chapter_title", "General Section")
            if current_seg and current_seg["chapter"] == chapter:
                current_seg["slides"].append(slide)
                current_seg["analyses"].append(analysis)
            else:
                current_seg = {
                    "chapter": chapter,
                    "slides": [slide],
                    "analyses": [analysis],
                }
                segments.append(current_seg)

        print(f"🧩 [Topic Segmentation] {len(segments)} segments.")

        text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=900,
            chunk_overlap=200,
            separators=["\n\n", "\n", ".", "،", " "],
        )

        all_chunks = []
        for seg in segments:
            seg_text = "\n\n".join(s.page_content for s in seg["slides"])
            if not seg_text.strip():
                continue

            sub_chapters = [
                a.get("sub_chapter", "")
                for a in seg["analyses"]
                if a.get("sub_chapter")
            ]
            topics_union = sorted(
                {t for a in seg["analyses"] for t in a.get("topics", [])}
            )
            key_terms_union = sorted(
                {k for a in seg["analyses"] for k in a.get("key_terms", [])}
            )
            importance = max(
                [a.get("importance", "Medium") for a in seg["analyses"]],
                key=lambda x: ["Low", "Medium", "High"].index(x),
            )
            difficulty = max(
                [a.get("difficulty_level", "Medium") for a in seg["analyses"]],
                key=lambda x: ["Easy", "Medium", "Hard"].index(x),
            )
            page_start = seg["slides"][0].metadata.get("page_num")
            page_end = seg["slides"][-1].metadata.get("page_num")

            seg_chunks = text_splitter.create_documents(
                [seg_text],
                metadatas=[{
                    "document_id": document_id,
                    "source": file_name,
                    "chapter": seg["chapter"],
                    "sub_chapter": sub_chapters[0] if sub_chapters else "",
                    "topics": ", ".join(topics_union[:6]),
                    "key_terms": ", ".join(key_terms_union[:10]),
                    "importance": importance,
                    "difficulty": difficulty,
                    "slide_number": page_start,
                    "page_range": (
                        f"{page_start}-{page_end}"
                        if page_start != page_end
                        else str(page_start)
                    ),
                    "slide_title": (
                        seg["slides"][0].page_content.strip().split("\n")[0][:150]
                    ),
                }],
            )
            all_chunks.extend(seg_chunks)

        all_chunks = [c for c in all_chunks if c.page_content.strip()]
        if not all_chunks:
            raise ValueError("Chunking failed — no valid text.")

        # ── Build vector store ────────────────────────────────────────────────
        try:
            with track_llm_call("RAGEngine — build_embeddings"):
                self.vector_store = FAISS.from_documents(all_chunks, self.embeddings)
        except Exception as e:
            raise RuntimeError(f"⚠️ Failed to build knowledge base: {e}")

        os.makedirs(doc_index_path, exist_ok=True)
        self.vector_store.save_local(doc_index_path)

        # Save meta.json
        try:
            with open(meta_path, "w", encoding="utf-8") as f:
                json.dump(
                    {"document_id": document_id, "file_name": file_name},
                    f,
                    ensure_ascii=False,
                    indent=2,
                )
        except Exception as e:
            print(f"⚠️ Failed to save meta.json: {e}")

        print(
            f"✅ [FAISS] Saved | Document ID: {document_id} | {len(all_chunks)} chunks"
        )
        self._create_rag_chain()
        return document_id

    # ── RAG chain construction ────────────────────────────────────────────────

    def _create_rag_chain(self) -> None:
        """Build a pure LCEL chain for retrieval-augmented Q&A."""
        if not self.vector_store:
            return

        self.retriever = self.vector_store.as_retriever(
            search_type="mmr", search_kwargs={"k": 6, "fetch_k": 20}
        )

        def _format_docs(docs: list) -> str:
            return "\n\n".join(
                f"[{d.metadata.get('chapter', '')} — page {d.metadata.get('page_range')}] "
                f"{d.page_content}"
                for d in docs
            )

        system_prompt = (
            "You are a smart study assistant. "
            "Only rely on the provided content. Answer in Arabic."
        )
        prompt = ChatPromptTemplate.from_messages([
            ("system", system_prompt),
            ("human", "Context:\n{context}\n\nQuestion: {input}"),
        ])

        # Strict LCEL chain: format context → fill prompt → LLM → parse text
        self.rag_chain = (
            RunnableMap({
                "context": RunnableLambda(lambda x: _format_docs(x["context"])),
                "input": RunnableLambda(lambda x: x["input"]),
            })
            | prompt
            | self.llm
            | StrOutputParser()
        )

    # ── Q&A ───────────────────────────────────────────────────────────────────

    @log_llm_call("RAGEngine — query_agent")
    def query_agent(self, question: str) -> Dict[str, Any]:
        if not self.retriever or not self.rag_chain:
            return {
                "answer": "Please upload a PDF file first to activate the assistant.",
                "sources": [],
            }

        try:
            docs = self.retriever.invoke(question)

            with track_llm_call("RAGEngine — rag_chain_invoke") as tracker:
                answer = self.rag_chain.invoke({"context": docs, "input": question})
                tracker["response"] = answer

            sources = [
                {
                    "slide_number": d.metadata.get("slide_number"),
                    "page_range": d.metadata.get("page_range", ""),
                    "slide_title": d.metadata.get("slide_title", ""),
                    "chapter": d.metadata.get("chapter", ""),
                }
                for d in docs
            ]
            return {"answer": answer, "sources": sources}

        except Exception as e:
            print(f"⚠️ [RAGEngine] Error while answering question: {e}")
            return {
                "answer": (
                    "⚠️ A temporary error occurred while connecting to the answer engine "
                    "(may be due to internet outage or usage limit exceeded). "
                    "Please try again in a moment."
                ),
                "sources": [],
            }

    # ── Context sampling for quiz/flashcard generation ────────────────────────

    def _get_broad_context(self, n_chunks: int = 20) -> str:
        """Pull a wide, diverse sample of the document for quiz generation."""
        if not self.vector_store:
            return ""

        queries = [
            "Introduction and basic definitions",
            "Technical concepts and components",
            "Examples and applications",
            "Types and classifications",
            "Problems, challenges, and solutions",
        ]
        seen_ids: set = set()
        all_docs: list = []

        for q in queries:
            for d in self.vector_store.similarity_search(q, k=6):
                chunk_id = id(d)
                if chunk_id not in seen_ids:
                    seen_ids.add(chunk_id)
                    all_docs.append(d)
            if len(all_docs) >= n_chunks:
                break

        return "\n\n".join(
            f"[Page {d.metadata.get('slide_number')} — {d.metadata.get('chapter', '')}]\n"
            f"{d.page_content}"
            for d in all_docs[:n_chunks]
        )

    # ── Quiz creation ─────────────────────────────────────────────────────────

    def create_quiz_for_student(
        self,
        weak_topics: list = None,
        main_topics: list = None,
        num_questions: int = 6,
    ) -> list:
        if not self.vector_store:
            return []

        generator = QuizCardGenerator()

        if weak_topics:
            seen: set = set()
            all_chunks: list = []
            for topic in weak_topics[:3]:
                for d in self.vector_store.similarity_search(topic, k=8):
                    cid = id(d)
                    if cid not in seen:
                        seen.add(cid)
                        all_chunks.append(d)
            context_text = "\n\n".join(
                f"[{d.metadata.get('chapter', '')} — page {d.metadata.get('slide_number')}]\n"
                f"{d.page_content}"
                for d in all_chunks
            )
        else:
            context_text = self._get_broad_context(n_chunks=20)

        context_text = context_text[:12000]

        return generator.generate_quiz(
            context_text,
            weak_topics=weak_topics,
            num_questions=num_questions,
            main_topics=main_topics,
        )

    # ── Flashcard creation ────────────────────────────────────────────────────

    def create_flashcards_for_student(self, num_cards: int = 8) -> list:
        if not self.vector_store:
            return []

        queries = [
            "Definitions and terms",
            "Basic concepts",
            "Equations and formulas",
            "Types and classifications",
        ]
        seen: set = set()
        docs: list = []

        for q in queries:
            if not q or q.isspace():
                continue
            for d in self.vector_store.similarity_search(q, k=5):
                cid = id(d)
                if cid not in seen:
                    seen.add(cid)
                    docs.append(d)

        if not docs:
            return []

        context_text = "\n\n".join(
            f"[{d.metadata.get('chapter', '')}]\n{d.page_content}"
            for d in docs
            if d.page_content.strip()
        )[:10000]

        if not context_text.strip():
            return []

        generator = QuizCardGenerator()
        return generator.generate_flashcards(context_text, num_cards=num_cards)

    # ── Stats / management ────────────────────────────────────────────────────

    def get_stats(self) -> Dict:
        if not self.vector_store:
            return {"status": "Not built", "total_chunks": 0}
        return {
            "status": "Ready",
            "total_chunks": len(self.vector_store.docstore._dict),
            "document_id": self.current_document_id,
        }

    def clear_knowledge_base(self) -> None:
        """Clear all indexes completely."""
        if os.path.exists(self.index_root):
            import shutil
            shutil.rmtree(self.index_root, ignore_errors=True)
        self.vector_store = None
        self.rag_chain = None
        self.retriever = None
        self.current_document_id = None
        self.current_file_name = None