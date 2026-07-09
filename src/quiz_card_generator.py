# quiz_card_generator.py — Fixed & Enhanced
import json
import re
from langchain_core.messages import SystemMessage, HumanMessage
import config
from typing import List
from observability import log_llm_call


# ── Helper: extract JSON from LLM text ──────────────────────────────────────
def _extract_json(text: str):
    """Try multiple strategies to pull valid JSON."""
    # Strategy 1: ```json ... ```
    m = re.search(r"```(?:json)?\s*([\s\S]+?)\s*```", text)
    if m:
        try:
            return json.loads(m.group(1).strip())
        except:
            pass

    # Strategy 2: First { to last }
    s = text.find("{")
    e = text.rfind("}")
    if s != -1 and e > s:
        try:
            return json.loads(text[s:e+1])
        except:
            pass

    # Strategy 3: First [ to last ]
    s = text.find("[")
    e = text.rfind("]")
    if s != -1 and e > s:
        try:
            return json.loads(text[s:e+1])
        except:
            pass

    return None


from langchain_groq import ChatGroq


class QuizCardGenerator:
    def __init__(self):
        self.llm = ChatGroq(
            model=config.LLM_MODEL_NAME,
            temperature=0.1,
            api_key=config.GROQ_API_KEY,
            max_tokens=2048,
        )

    @log_llm_call("Quiz Generation")
    def generate_quiz(
        self,
        context_text: str,
        weak_topics: List[str] = None,
        num_questions: int = 6,
        main_topics: List[str] = None,
    ) -> list:

        weak_focus = f"Focus on: {', '.join(weak_topics[:3])}" if weak_topics else ""
        topics_instruction = ""
        if main_topics:
            t_list = "\n".join(f"- {t}" for t in main_topics)
            topics_instruction = f"Available topics:\n{t_list}\nUse 'General Review' if not applicable."

        schema_str = (
            '{\n'
            '  "quiz": [\n'
            '    {\n'
            '      "question": "Question text",\n'
            '      "type": "MCQ",\n'
            '      "options": ["A) ...", "B) ...", "C) ...", "D) ..."],\n'
            '      "correct_answer": "A) ...",\n'
            '      "explanation": "Explanation",\n'
            '      "difficulty": "Medium",\n'
            '      "main_topic": "Topic name"\n'
            '    }\n'
            '  ]\n'
            '}'
        )

        system_text = (
            f"Create {num_questions} good educational questions.\n"
            "Rules:\n"
            "1. From the content only.\n"
            "2. MCQ: 4 options.\n"
            "3. True/False: True or False.\n"
            f"{weak_focus}\n"
            f"{topics_instruction}\n"
            "Output only JSON:\n" + schema_str
        )

        human_text = f"Content:\n\n{context_text[:12000]}"

        try:
            response = self.llm.invoke([
                SystemMessage(content=system_text),
                HumanMessage(content=human_text),
            ])
            raw = response.content if hasattr(response, "content") else str(response)
            data = _extract_json(raw)

            if data is None:
                return self._fallback_quiz()

            questions = data.get("quiz", []) if isinstance(data, dict) else (data if isinstance(data, list) else [])

            questions = [self._normalise_q(q) for q in questions if isinstance(q, dict)]
            questions = [q for q in questions if q]

            # Align main_topic
            if main_topics:
                norm = {t.strip().lower(): t for t in main_topics}
                for q in questions:
                    raw_t = (q.get("main_topic") or "").strip().lower()
                    q["main_topic"] = norm.get(raw_t) or next((t for t in main_topics if t.lower() in raw_t), "General Review")

            return questions or self._fallback_quiz()

        except Exception as e:
            print(f"⚠️ Quiz Generation Error: {e}")
            return self._fallback_quiz()

    def _normalise_q(self, q: dict):
        if not all(k in q for k in ["question", "type", "correct_answer"]):
            return None
        q.setdefault("options", [])
        q.setdefault("explanation", "")
        q.setdefault("difficulty", "Medium")
        q.setdefault("main_topic", "General Review")

        if "true" in str(q.get("type", "")).lower() or "صح" in str(q.get("type", "")):
            q["type"] = "True/False"
            if not q["options"]:
                q["options"] = ["True", "False"]
        else:
            q["type"] = "MCQ"
        return q

    @log_llm_call("Flashcards Generation")
    def generate_flashcards(self, context_text: str, num_cards: int = 8) -> list:
        schema_str = (
            '{\n'
            '  "cards": [\n'
            '    {"front": "...", "back": "...", "category": "...", "importance": "High"}\n'
            '  ]\n'
            '}'
        )

        system_text = (
            f"Create {num_cards} high-quality flashcards.\n"
            "Focus on definitions and concepts.\n"
            "Output only JSON:\n" + schema_str
        )

        human_text = f"Content:\n\n{context_text[:10000]}"

        try:
            response = self.llm.invoke([
                SystemMessage(content=system_text),
                HumanMessage(content=human_text),
            ])
            raw = response.content if hasattr(response, "content") else str(response)
            data = _extract_json(raw)

            if data is None:
                return self._fallback_flashcards()

            cards = data.get("cards", []) if isinstance(data, dict) else (data if isinstance(data, list) else [])
            out = []
            for c in cards:
                if isinstance(c, dict) and c.get("front") and c.get("back"):
                    c.setdefault("category", "Concept")
                    c.setdefault("importance", "Medium")
                    out.append(c)
            return out or self._fallback_flashcards()

        except Exception as e:
            print(f"⚠️ Flashcards Error: {e}")
            return self._fallback_flashcards()

    def _fallback_quiz(self):
        return [{
            "question": "An error occurred during generation — please try again",
            "type": "True/False",
            "options": ["True", "False"],
            "correct_answer": "True",
            "explanation": "Temporary error.",
            "difficulty": "Easy",
            "main_topic": "General Review",
        }]

    def _fallback_flashcards(self):
        return [{
            "front": "What are the basic concepts?",
            "back": "Review the slides.",
            "category": "General",
            "importance": "High",
        }]