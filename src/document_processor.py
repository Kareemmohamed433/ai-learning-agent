# document_processor.py — Token-optimized version
# Key changes vs. original:
#   1. Slides are analyzed in BATCHES (default 4/call) instead of one LLM call per slide.
#   2. Low-information slides (titles, agendas, very short text) are resolved locally,
#      with ZERO LLM calls.
#   3. A circuit breaker disables LLM analysis for the rest of the document after
#      repeated rate-limit failures, so we never burn retries/tokens pointlessly.
#   4. analyze_segment() is kept as a thin wrapper for backward compatibility.

import re
import time
from typing import List, Dict, Optional

from langchain_groq import ChatGroq
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import JsonOutputParser
from pydantic import BaseModel, Field

import config


class ChapterAnalysis(BaseModel):
    slide_index: int = Field(description="0-based index of the slide within this batch")
    chapter_title: str = Field(description="Main chapter/section title")
    sub_chapter: str = Field(description="Sub-section or slide title")
    topics: List[str] = Field(description="List of sub-topics covered in this slide")
    key_terms: List[str] = Field(description="Key technical terms")
    summary: str = Field(description="Compact 1-2 sentence summary")
    difficulty_level: str = Field(description="Easy / Medium / Hard")
    importance: str = Field(description="High / Medium / Low")
    connections: List[str] = Field(description="Links to previous chapters, if any")


class BatchAnalysis(BaseModel):
    analyses: List[ChapterAnalysis] = Field(
        description="One analysis object per slide in the batch, in the SAME order as the input slides"
    )


# ---------------------------------------------------------------------- #
# Local heuristics — decide whether a slide even deserves an LLM call
# ---------------------------------------------------------------------- #
MIN_RICH_CONTENT_CHARS = 220     # below this length, an LLM call rarely adds value
MIN_UNIQUE_WORDS = 18            # below this, the slide is likely a title/agenda page

LOW_INFO_PATTERNS = re.compile(
    r"^(agenda|جدول المحتويات|أهداف الدرس|outline|thank you|شكرا|references|"
    r"المراجع|contents|table of contents)\s*$",
    re.IGNORECASE,
)


class SmartDocumentProcessor:
    BATCH_SIZE = 4  # slides grouped together per LLM call

    def __init__(self):
        self.llm = ChatGroq(
            model=config.LLM_MODEL_NAME,   # سيأخذ "llama-3.1-70b-versatile"
            temperature=0.1,
            api_key=config.GROQ_API_KEY,
            max_tokens=2048,
        )
        self.batch_parser = JsonOutputParser(pydantic_object=BatchAnalysis)
        self._llm_disabled_until_reset = False

    # ------------------------------------------------------------------ #
    # Heuristics
    # ------------------------------------------------------------------ #
    @staticmethod
    def _is_low_info_slide(text: str) -> bool:
        stripped = text.strip()
        if len(stripped) < MIN_RICH_CONTENT_CHARS:
            return True
        first_line = stripped.split("\n")[0].strip()
        if LOW_INFO_PATTERNS.match(first_line):
            return True
        unique_words = len(set(re.findall(r"\b[\w\u0621-\u064A]{3,}\b", stripped.lower())))
        if unique_words < MIN_UNIQUE_WORDS:
            return True
        return False

    # ------------------------------------------------------------------ #
    # Local (no-LLM) analysis — smarter fallback than a plain placeholder
    # ------------------------------------------------------------------ #
    def _local_analysis(self, text_content: str, previous_chapter: Optional[str]) -> dict:
        stripped = (text_content or "").strip()
        first_line = stripped.split("\n")[0][:120] if stripped else "Slide"
        words = re.findall(r"\b[\w\u0621-\u064A]{3,}\b", stripped)
        key_terms = list(dict.fromkeys(words))[:8]  # dedup, preserve order, no extra libs

        unique_ratio = len(set(words)) / max(len(words), 1)
        if not words:
            difficulty = "Easy"
        elif len(words) > 120 and unique_ratio > 0.6:
            difficulty = "Hard"
        else:
            difficulty = "Medium"

        return {
            "chapter_title": previous_chapter or "General Section",
            "sub_chapter": first_line or "Untitled",
            "topics": key_terms[:3] or ["Core concepts"],
            "key_terms": key_terms,
            "summary": f"Local summary preview: {first_line}",
            "difficulty_level": difficulty,
            "importance": "Medium",
            "connections": [],
        }

    # ------------------------------------------------------------------ #
    # Batched LLM call — analyzes several slides in ONE request
    # ------------------------------------------------------------------ #
    def analyze_batch(self, slides_content: List[str], previous_chapter: Optional[str] = None) -> List[dict]:
        """
        Analyze up to BATCH_SIZE slides in a single LLM call.
        Returns a list of analysis dicts aligned index-for-index with slides_content.
        Low-information slides never reach the LLM at all.
        """
        results: List[Optional[dict]] = [None] * len(slides_content)
        llm_indices, llm_texts = [], []
        running_previous = previous_chapter

        for i, text in enumerate(slides_content):
            text = (text or "").strip()
            if not text:
                results[i] = self._local_analysis(text, running_previous)
                continue
            if self._is_low_info_slide(text) or self._llm_disabled_until_reset:
                results[i] = self._local_analysis(text, running_previous)
                if results[i]["chapter_title"] != "General Section":
                    running_previous = results[i]["chapter_title"]
                continue
            llm_indices.append(i)
            llm_texts.append(text[:3500])  # per-slide cap keeps the batch prompt bounded

        if llm_texts:
            batch_result = self._call_llm_batch(llm_texts, running_previous)
            for pos, idx in enumerate(llm_indices):
                if pos < len(batch_result):
                    results[idx] = batch_result[pos]
                    if results[idx].get("chapter_title"):
                        running_previous = results[idx]["chapter_title"]
                else:
                    results[idx] = self._local_analysis(slides_content[idx], running_previous)

        return [r if r is not None else self._local_analysis("", running_previous) for r in results]

    def _call_llm_batch(self, texts: List[str], previous_chapter: Optional[str]) -> List[dict]:
        numbered = "\n\n".join(f"[Slide {i}]\n{t}" for i, t in enumerate(texts))
        context_info = f"\nPrevious chapter context: {previous_chapter}" if previous_chapter else ""

        system_prompt = """You are an academic content analyst. You will receive several numbered slides.
Return ONE analysis object per slide, in the SAME order, inside an 'analyses' array.
Keep every field concise — this feeds structured indexing, not prose.

{format_instructions}"""

        prompt = ChatPromptTemplate.from_messages([
            ("system", system_prompt),
            ("human", f"{numbered}{context_info}"),
        ])
        chain = prompt | self.llm | self.batch_parser

        for attempt in range(3):
            try:
                result = chain.invoke({"format_instructions": self.batch_parser.get_format_instructions()})
                analyses = result.get("analyses", []) if isinstance(result, dict) else result.analyses
                return [a.dict() if hasattr(a, "dict") else dict(a) for a in analyses]

            except Exception as e:
                err = str(e).lower()
                if "resource_exhausted" in err or "429" in err:
                    wait = (2 ** attempt) * 8
                    print(f"⏳ Rate limit — waiting {wait}s before retry...")
                    time.sleep(wait)
                    continue
                print(f"⚠️ Batch analysis error: {e}")
                break

        # Repeated failures -> stop hammering the API for the rest of this document.
        print("🔌 Disabling LLM analysis for the remainder of this document (repeated failures).")
        self._llm_disabled_until_reset = True
        return [self._local_analysis(t, previous_chapter) for t in texts]

    # ------------------------------------------------------------------ #
    # Backward-compatible single-slide entry point (now routed through batching)
    # ------------------------------------------------------------------ #
    def analyze_segment(self, text_content: str, previous_chapter: str = None) -> dict:
        return self.analyze_batch([text_content], previous_chapter)[0]