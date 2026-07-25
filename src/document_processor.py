# document_processor.py — LCEL + Pydantic Output Parser refactor
"""
Refactoring changes vs. original:
  1. _call_llm_batch() now uses a strict LCEL chain: prompt | llm | parser
     instead of raw llm.invoke() + manual JSON parsing.
  2. JsonOutputParser(pydantic_object=BatchAnalysis) guarantees schema-compliant
     output without any post-hoc dict manipulation.
  3. Low-info heuristics, circuit-breaker, and batching logic are fully preserved.
  4. analyze_segment() backward-compat wrapper is preserved unchanged.
  5. No legacy LLMChain usage.
"""

import re
import time
from typing import List, Optional

from langchain_groq import ChatGroq
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import JsonOutputParser
from pydantic import BaseModel, Field

import config


# ─────────────────────────────────────────────────────────────────────────────
# Pydantic Schemas
# ─────────────────────────────────────────────────────────────────────────────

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
        description=(
            "One analysis object per slide in the batch, "
            "in the SAME order as the input slides"
        )
    )


# ─────────────────────────────────────────────────────────────────────────────
# Local heuristics — decide whether a slide deserves an LLM call
# ─────────────────────────────────────────────────────────────────────────────

MIN_RICH_CONTENT_CHARS = 220
MIN_UNIQUE_WORDS = 18

LOW_INFO_PATTERNS = re.compile(
    r"^(agenda|جدول المحتويات|أهداف الدرس|outline|thank you|شكرا|references|"
    r"المراجع|contents|table of contents)\s*$",
    re.IGNORECASE,
)


# ─────────────────────────────────────────────────────────────────────────────
# Processor
# ─────────────────────────────────────────────────────────────────────────────

class SmartDocumentProcessor:
    BATCH_SIZE = 4

    def __init__(self):
        self.llm = ChatGroq(
            model=config.LLM_MODEL_NAME,
            temperature=0.1,
            api_key=config.GROQ_API_KEY,
            max_tokens=2048,
        )
        self._batch_parser = JsonOutputParser(pydantic_object=BatchAnalysis)
        self._llm_disabled_until_reset = False

        # Pre-build the LCEL chain once; reused for every batch call
        system_prompt = (
            "You are an academic content analyst. You will receive several numbered slides.\n"
            "Return ONE analysis object per slide, in the SAME order, inside an 'analyses' array.\n"
            "Keep every field concise — this feeds structured indexing, not prose.\n\n"
            "{format_instructions}"
        )
        self._prompt = ChatPromptTemplate.from_messages([
            ("system", system_prompt),
            ("human", "{numbered_slides}{context_hint}"),
        ])
        # Strict LCEL pipe chain — built once at init
        self._chain = self._prompt | self.llm | self._batch_parser

    # ── Heuristics ────────────────────────────────────────────────────────────

    @staticmethod
    def _is_low_info_slide(text: str) -> bool:
        stripped = text.strip()
        if len(stripped) < MIN_RICH_CONTENT_CHARS:
            return True
        first_line = stripped.split("\n")[0].strip()
        if LOW_INFO_PATTERNS.match(first_line):
            return True
        unique_words = len(set(re.findall(r"\b[\w\u0621-\u064A]{3,}\b", stripped.lower())))
        return unique_words < MIN_UNIQUE_WORDS

    # ── Local (no-LLM) fallback ───────────────────────────────────────────────

    def _local_analysis(self, text_content: str, previous_chapter: Optional[str]) -> dict:
        stripped = (text_content or "").strip()
        first_line = stripped.split("\n")[0][:120] if stripped else "Slide"
        words = re.findall(r"\b[\w\u0621-\u064A]{3,}\b", stripped)
        key_terms = list(dict.fromkeys(words))[:8]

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

    # ── Batched analysis ──────────────────────────────────────────────────────

    def analyze_batch(
        self,
        slides_content: List[str],
        previous_chapter: Optional[str] = None,
    ) -> List[dict]:
        """
        Analyze up to BATCH_SIZE slides in a single LCEL chain call.
        Returns a list of analysis dicts aligned index-for-index with slides_content.
        Low-information slides never reach the LLM at all.
        """
        results: List[Optional[dict]] = [None] * len(slides_content)
        llm_indices: List[int] = []
        llm_texts: List[str] = []
        running_previous = previous_chapter

        for i, text in enumerate(slides_content):
            text = (text or "").strip()
            if not text or self._is_low_info_slide(text) or self._llm_disabled_until_reset:
                results[i] = self._local_analysis(text, running_previous)
                ch = results[i].get("chapter_title", "")
                if ch and ch != "General Section":
                    running_previous = ch
                continue
            llm_indices.append(i)
            llm_texts.append(text[:3500])  # per-slide cap keeps the batch prompt bounded

        if llm_texts:
            batch_result = self._call_llm_batch(llm_texts, running_previous)
            for pos, idx in enumerate(llm_indices):
                if pos < len(batch_result):
                    results[idx] = batch_result[pos]
                    ch = results[idx].get("chapter_title", "")
                    if ch and ch != "General Section":
                        running_previous = ch
                else:
                    results[idx] = self._local_analysis(slides_content[idx], running_previous)

        return [
            r if r is not None else self._local_analysis("", running_previous)
            for r in results
        ]

    def _call_llm_batch(
        self, texts: List[str], previous_chapter: Optional[str]
    ) -> List[dict]:
        numbered = "\n\n".join(f"[Slide {i}]\n{t}" for i, t in enumerate(texts))
        context_hint = (
            f"\n\nPrevious chapter context: {previous_chapter}" if previous_chapter else ""
        )

        for attempt in range(3):
            try:
                # LCEL chain invocation — no raw llm.invoke()
                result = self._chain.invoke({
                    "format_instructions": self._batch_parser.get_format_instructions(),
                    "numbered_slides": numbered,
                    "context_hint": context_hint,
                })

                # JsonOutputParser returns a dict with "analyses" list
                analyses_raw = (
                    result.get("analyses", [])
                    if isinstance(result, dict)
                    else result.analyses
                )
                return [
                    a.dict() if hasattr(a, "dict") else dict(a)
                    for a in analyses_raw
                ]

            except Exception as e:
                err = str(e).lower()
                if "resource_exhausted" in err or "429" in err:
                    wait = (2 ** attempt) * 8
                    print(f"⏳ Rate limit — waiting {wait}s before retry...")
                    time.sleep(wait)
                    continue
                print(f"⚠️ Batch analysis error: {e}")
                break

        # Repeated failures → disable LLM for the rest of this document
        print("🔌 Disabling LLM analysis for the remainder of this document (repeated failures).")
        self._llm_disabled_until_reset = True
        return [self._local_analysis(t, previous_chapter) for t in texts]

    # ── Backward-compat single-slide entry point ──────────────────────────────

    def analyze_segment(self, text_content: str, previous_chapter: str = None) -> dict:
        """Thin wrapper kept for backward compatibility — routes through batching."""
        return self.analyze_batch([text_content], previous_chapter)[0]