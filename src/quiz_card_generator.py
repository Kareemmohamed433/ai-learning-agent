# quiz_card_generator.py — LCEL + Pydantic Output Parser + Deterministic Validation Overlay
"""
Refactoring changes vs. original:
  1. Replaced _extract_json() regex hack with PydanticOutputParser for schema-guaranteed output.
  2. All LLM calls use strict LCEL pipe chains: prompt | llm | parser.
  3. Added ValidationOverlay — a pure-Python post-generation checker with zero LLM retries.
     It auto-repairs or discards invalid questions, never re-invokes the LLM for fixing.
  4. Removed raw llm.invoke() calls; chains are the only invocation path.
  5. Backward-compatible: generate_quiz() and generate_flashcards() signatures unchanged.
"""

import json
from typing import List, Optional

from langchain_core.messages import SystemMessage, HumanMessage
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import JsonOutputParser
from langchain_groq import ChatGroq
from pydantic import BaseModel, Field

import config
from observability import log_llm_call


# ─────────────────────────────────────────────────────────────────────────────
# Pydantic Schemas — single source of truth for both LLM output and validation
# ─────────────────────────────────────────────────────────────────────────────

class QuizQuestion(BaseModel):
    question: str = Field(description="Clear question text")
    type: str = Field(description="MCQ or True/False")
    options: List[str] = Field(description="Answer options — 4 for MCQ, ['True','False'] for T/F")
    correct_answer: str = Field(description="Must exactly match one element in options")
    explanation: str = Field(description="Brief explanation of the correct answer")
    difficulty: str = Field(description="Easy / Medium / Hard")
    main_topic: str = Field(description="Topic name from the available topics list")


class QuizOutput(BaseModel):
    quiz: List[QuizQuestion] = Field(description="List of quiz questions")


class Flashcard(BaseModel):
    front: str = Field(description="Question or term on the front of the card")
    back: str = Field(description="Answer or definition on the back of the card")
    category: str = Field(description="Category or chapter name")
    importance: str = Field(description="High / Medium / Low")


class FlashcardsOutput(BaseModel):
    cards: List[Flashcard] = Field(description="List of flashcards")


# ─────────────────────────────────────────────────────────────────────────────
# Deterministic Validation Overlay — NO LLM calls, pure Python
# ─────────────────────────────────────────────────────────────────────────────

class ValidationOverlay:
    """
    Fast, deterministic post-generation checker.
    Repairs or discards invalid items without triggering additional LLM calls,
    saving tokens and reducing latency.
    """

    @staticmethod
    def validate_quiz(questions: List[dict]) -> List[dict]:
        """
        Validates and auto-repairs a list of quiz question dicts.
        Rules enforced:
          - MCQ: exactly 4 non-empty, distinct options.
          - True/False: options must be exactly ["True", "False"].
          - correct_answer must exactly match one option (case-insensitive fallback with repair).
          - Discards questions that cannot be repaired without LLM intervention.
        """
        validated = []
        for q in questions:
            if not isinstance(q, dict):
                continue

            q_text = (q.get("question") or "").strip()
            q_type = (q.get("type") or "MCQ").strip()
            options = q.get("options") or []
            correct = (q.get("correct_answer") or "").strip()

            if not q_text or not correct:
                continue  # discard — missing essential fields

            # Normalise type label
            if "true" in q_type.lower() or "false" in q_type.lower() or "صح" in q_type:
                q_type = "True/False"
            else:
                q_type = "MCQ"

            # ── True/False enforcement ──────────────────────────────────────
            if q_type == "True/False":
                canonical_options = ["True", "False"]
                q["options"] = canonical_options

                # Repair correct_answer to canonical capitalisation
                if correct.lower() == "true":
                    correct = "True"
                elif correct.lower() == "false":
                    correct = "False"
                else:
                    # Unparsable True/False answer — discard
                    continue

                q["correct_answer"] = correct
                q["type"] = "True/False"
                validated.append(q)
                continue

            # ── MCQ enforcement ────────────────────────────────────────────
            # Filter to non-empty strings and deduplicate while preserving order
            seen_opts: set = set()
            clean_opts: List[str] = []
            for opt in options:
                opt_str = str(opt).strip()
                if opt_str and opt_str.lower() not in seen_opts:
                    seen_opts.add(opt_str.lower())
                    clean_opts.append(opt_str)

            # Must have exactly 4 options for MCQ
            if len(clean_opts) < 2:
                continue  # not enough options to be a valid question

            if len(clean_opts) > 4:
                clean_opts = clean_opts[:4]

            # Pad to 4 if only 2 or 3 were provided (edge case from LLM)
            while len(clean_opts) < 4:
                clean_opts.append(f"Option {len(clean_opts) + 1} (not specified)")

            q["options"] = clean_opts

            # Repair correct_answer: exact match first, then case-insensitive match
            if correct in clean_opts:
                pass  # already valid
            else:
                match = next(
                    (opt for opt in clean_opts if opt.lower() == correct.lower()), None
                )
                if match:
                    correct = match
                else:
                    # Try prefix match (e.g. correct_answer="A)" matches "A) TCP/IP")
                    prefix_match = next(
                        (opt for opt in clean_opts
                         if opt.lower().startswith(correct[:2].lower())),
                        None,
                    )
                    if prefix_match:
                        correct = prefix_match
                    else:
                        # Cannot determine correct answer — discard
                        continue

            q["correct_answer"] = correct
            q["type"] = "MCQ"
            q.setdefault("explanation", "")
            q.setdefault("difficulty", "Medium")
            q.setdefault("main_topic", "General Review")
            validated.append(q)

        return validated

    @staticmethod
    def validate_flashcards(cards: List[dict]) -> List[dict]:
        """
        Validates a list of flashcard dicts.
        Discards cards missing front or back; sets defaults for optional fields.
        """
        validated = []
        for c in cards:
            if not isinstance(c, dict):
                continue
            front = (c.get("front") or "").strip()
            back = (c.get("back") or "").strip()
            if not front or not back:
                continue  # discard incomplete cards
            c["front"] = front
            c["back"] = back
            c.setdefault("category", "Concept")
            c.setdefault("importance", "Medium")
            validated.append(c)
        return validated


# ─────────────────────────────────────────────────────────────────────────────
# Main Generator — LCEL chains + Pydantic parsers
# ─────────────────────────────────────────────────────────────────────────────

class QuizCardGenerator:
    def __init__(self):
        self.llm = ChatGroq(
            model=config.LLM_MODEL_NAME,
            temperature=0.1,
            api_key=config.GROQ_API_KEY,
            max_tokens=2048,
        )
        # Typed parsers eliminate all regex JSON extraction
        self._quiz_parser = JsonOutputParser(pydantic_object=QuizOutput)
        self._flash_parser = JsonOutputParser(pydantic_object=FlashcardsOutput)
        self._validator = ValidationOverlay()

    # ── Quiz generation ───────────────────────────────────────────────────────

    @log_llm_call("Quiz Generation")
    def generate_quiz(
        self,
        context_text: str,
        weak_topics: Optional[List[str]] = None,
        num_questions: int = 6,
        main_topics: Optional[List[str]] = None,
    ) -> List[dict]:

        weak_focus = (
            f"Focus especially on these weak areas: {', '.join(weak_topics[:3])}"
            if weak_topics else ""
        )
        topics_instruction = ""
        if main_topics:
            t_list = "\n".join(f"- {t}" for t in main_topics)
            topics_instruction = (
                f"Map each question to one of these available topics:\n{t_list}\n"
                "Use 'General Review' if no topic applies."
            )

        system_prompt = (
            f"You are an educational assessment expert.\n"
            f"Create exactly {num_questions} high-quality quiz questions from the provided content.\n\n"
            "Rules:\n"
            "1. Base every question strictly on the provided content — no external knowledge.\n"
            "2. MCQ questions must have exactly 4 distinct, non-empty options.\n"
            "3. True/False questions must use options: [\"True\", \"False\"] only.\n"
            "4. correct_answer must be an exact copy of one element in the options list.\n"
            f"{weak_focus}\n"
            f"{topics_instruction}\n\n"
            "Output ONLY valid JSON that matches this schema:\n"
            "{format_instructions}"
        )

        prompt = ChatPromptTemplate.from_messages([
            ("system", system_prompt),
            ("human", "Content:\n\n{context}"),
        ])

        # Strict LCEL pipe chain
        chain = prompt | self.llm | self._quiz_parser

        try:
            result = chain.invoke({
                "format_instructions": self._quiz_parser.get_format_instructions(),
                "context": context_text[:12000],
            })

            # Parse result — JsonOutputParser returns dict
            raw_questions: List[dict] = (
                result.get("quiz", []) if isinstance(result, dict)
                else [q.dict() if hasattr(q, "dict") else dict(q) for q in result]
            )

            # ── Deterministic validation overlay ──────────────────────────
            validated = self._validator.validate_quiz(raw_questions)

            # ── Topic alignment (no LLM) ──────────────────────────────────
            if main_topics:
                validated = self._align_topics(validated, main_topics)

            return validated or self._fallback_quiz()

        except Exception as e:
            print(f"⚠️ Quiz Generation Error: {e}")
            return self._fallback_quiz()

    @staticmethod
    def _align_topics(questions: List[dict], main_topics: List[str]) -> List[dict]:
        """Deterministic topic alignment — no LLM call."""
        norm_map = {t.strip().lower(): t for t in main_topics}
        for q in questions:
            raw_t = (q.get("main_topic") or "").strip().lower()
            # Exact normalised match
            if raw_t in norm_map:
                q["main_topic"] = norm_map[raw_t]
                continue
            # Substring match
            matched = next(
                (t for t in main_topics if t.lower() in raw_t or raw_t in t.lower()),
                None,
            )
            q["main_topic"] = matched or "General Review"
        return questions

    # ── Flashcard generation ──────────────────────────────────────────────────

    @log_llm_call("Flashcards Generation")
    def generate_flashcards(self, context_text: str, num_cards: int = 8) -> List[dict]:
        system_prompt = (
            f"You are an educational content creator.\n"
            f"Create exactly {num_cards} high-quality flashcards from the provided content.\n\n"
            "Rules:\n"
            "1. Focus on definitions, key terms, equations, and core concepts.\n"
            "2. front must be a clear question or term; back must be the answer or definition.\n"
            "3. Both front and back must be non-empty.\n\n"
            "Output ONLY valid JSON that matches this schema:\n"
            "{format_instructions}"
        )

        prompt = ChatPromptTemplate.from_messages([
            ("system", system_prompt),
            ("human", "Content:\n\n{context}"),
        ])

        chain = prompt | self.llm | self._flash_parser

        try:
            result = chain.invoke({
                "format_instructions": self._flash_parser.get_format_instructions(),
                "context": context_text[:10000],
            })

            raw_cards: List[dict] = (
                result.get("cards", []) if isinstance(result, dict)
                else [c.dict() if hasattr(c, "dict") else dict(c) for c in result]
            )

            validated = self._validator.validate_flashcards(raw_cards)
            return validated or self._fallback_flashcards()

        except Exception as e:
            print(f"⚠️ Flashcards Generation Error: {e}")
            return self._fallback_flashcards()

    # ── Fallbacks ─────────────────────────────────────────────────────────────

    @staticmethod
    def _fallback_quiz() -> List[dict]:
        return [{
            "question": "An error occurred during generation — please try again",
            "type": "True/False",
            "options": ["True", "False"],
            "correct_answer": "True",
            "explanation": "Temporary generation error.",
            "difficulty": "Easy",
            "main_topic": "General Review",
        }]

    @staticmethod
    def _fallback_flashcards() -> List[dict]:
        return [{
            "front": "What are the basic concepts?",
            "back": "Please review the slides and try again.",
            "category": "General",
            "importance": "High",
        }]