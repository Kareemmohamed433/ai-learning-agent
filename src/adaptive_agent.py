# adaptive_agent.py — LCEL + Pydantic Output Parser refactor
"""
Refactoring changes vs. original:
  1. LLM swapped from ChatGoogleGenerativeAI to ChatGroq for consistency with all other modules
     (avoids a second provider dependency solely in this file).
  2. All LLM calls replaced with a strict LCEL pipe chain: prompt | llm | parser.
  3. No legacy LLMChain / SimpleSequentialChain usage.
  4. @log_llm_call decorator retained on analyze_student_performance().
  5. Backward-compatible: all public method signatures are unchanged.
"""

from langchain_groq import ChatGroq
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import JsonOutputParser
from pydantic import BaseModel, Field
from typing import List, Dict, Any

import config
from observability import log_llm_call


# ─────────────────────────────────────────────────────────────────────────────
# Pydantic Schemas
# ─────────────────────────────────────────────────────────────────────────────

class WeakTopic(BaseModel):
    topic: str = Field(description="Name of the weak sub-topic or concept")
    mastery_level: str = Field(description="Mastery level: Low / Medium / High")
    reason: str = Field(description="Reason for weakness based on student's mistakes")


class WeaknessAnalysis(BaseModel):
    weak_topics: List[WeakTopic] = Field(description="List of weak topics with details")
    overall_performance: str = Field(description="Overall performance evaluation of the student")
    recommendation: str = Field(description="Warm and detailed advice in Arabic")
    study_plan: List[str] = Field(description="Numbered study plan")
    next_focus: str = Field(description="Topic to focus on in the next quiz")


# ─────────────────────────────────────────────────────────────────────────────
# Agent
# ─────────────────────────────────────────────────────────────────────────────

class AdaptiveAgent:
    def __init__(self):
        self.llm = ChatGroq(
            model=config.LLM_MODEL_NAME,
            temperature=0.15,
            api_key=config.GROQ_API_KEY,
            max_tokens=2048,
        )
        self.parser = JsonOutputParser(pydantic_object=WeaknessAnalysis)

    # ── Core analysis ─────────────────────────────────────────────────────────

    @log_llm_call("Student Performance Analysis")
    def analyze_student_performance(
        self, quiz_questions: list, user_answers: dict
    ) -> dict:
        """Advanced analysis of student performance using an LCEL chain."""

        total_questions = len(quiz_questions)
        correct_count = 0
        wrong_count = 0
        wrong_questions_context = ""

        for idx, q in enumerate(quiz_questions):
            u_ans = user_answers.get(idx)
            correct_ans = q.get("correct_answer", "")
            is_correct = str(u_ans).strip().lower() == str(correct_ans).strip().lower()

            if is_correct:
                correct_count += 1
            else:
                wrong_count += 1
                wrong_questions_context += (
                    f"- Question: {q['question']}\n"
                    f"  Student Answer: {u_ans}\n"
                    f"  Correct Answer: {correct_ans}\n"
                    f"  Explanation: {q.get('explanation', 'No explanation provided')}\n"
                    f"  Main Topic: {q.get('main_topic', 'Not specified')}\n\n"
                )

        score_percentage = (correct_count / total_questions * 100) if total_questions > 0 else 0

        # Perfect score — no LLM call needed
        if wrong_count == 0:
            return {
                "weak_topics": [],
                "overall_performance": f"Excellent! ({score_percentage:.1f}%)",
                "recommendation": (
                    "Outstanding performance! You have mastered the material excellently. "
                    "Keep up the great work."
                ),
                "study_plan": [
                    "Review advanced concepts",
                    "Solve additional exercises",
                    "Start a new chapter",
                ],
                "next_focus": "Strengthen advanced concepts",
            }

        # ── LCEL chain ────────────────────────────────────────────────────────
        system_prompt = (
            "You are a highly intelligent educational expert and student performance analyst.\n"
            "Carefully analyze the following errors and output the results in the exact required format.\n\n"
            "{format_instructions}"
        )

        human_prompt = (
            "Overall Result: {score}\n\n"
            "Wrong Questions:\n{wrong_context}"
        )

        prompt = ChatPromptTemplate.from_messages([
            ("system", system_prompt),
            ("human", human_prompt),
        ])

        chain = prompt | self.llm | self.parser

        try:
            result = chain.invoke({
                "format_instructions": self.parser.get_format_instructions(),
                "score": f"{correct_count}/{total_questions} ({score_percentage:.1f}%)",
                "wrong_context": wrong_questions_context,
            })
            # JsonOutputParser returns a dict or a pydantic object
            return result.dict() if hasattr(result, "dict") else dict(result)

        except Exception as e:
            print(f"⚠️ Error during performance analysis: {e}")
            return self._fallback_analysis(score_percentage)

    # ── Profile update ────────────────────────────────────────────────────────

    def analyze_and_update_topics(
        self,
        quiz_questions: list,
        user_answers: dict,
        file_name: str,
        extracted_topics: list,
    ) -> dict:
        """Perform analysis and update the student's knowledge profile."""
        from knowledge_agent import KnowledgeGraphAgent

        k_agent = KnowledgeGraphAgent()
        all_profiles = k_agent.load_all_profiles()

        if file_name not in all_profiles:
            return {}

        current_profile = all_profiles[file_name]
        topics_perf: Dict[str, Any] = current_profile.get("topics_performance", {})

        base_analysis = self.analyze_student_performance(quiz_questions, user_answers)
        valid_topic_names = set(topics_perf.keys())

        for idx, q in enumerate(quiz_questions):
            u_ans = user_answers.get(idx)
            is_correct = (
                str(u_ans).strip().lower()
                == str(q.get("correct_answer", "")).strip().lower()
            )

            matched_topic = (q.get("main_topic") or "").strip()

            # Fallback topic matching when main_topic is absent or unknown
            if matched_topic not in valid_topic_names:
                fallback_topic = "General Review"
                for main_topic in extracted_topics:
                    if main_topic.lower() in str(q.get("question", "")).lower():
                        fallback_topic = main_topic
                        break
                matched_topic = fallback_topic

            if matched_topic in topics_perf:
                perf = topics_perf[matched_topic]
                perf["total"] = perf.get("total", 0) + 1
                if is_correct:
                    perf["correct"] = perf.get("correct", 0) + 1

                ratio = perf["correct"] / perf["total"]
                if ratio >= 0.8:
                    perf["status"] = "🟢 Excellent (Mastered)"
                elif ratio >= 0.5:
                    perf["status"] = "🟡 Average (Needs Review)"
                else:
                    perf["status"] = "🔴 Weak (Target for Intensive Study)"

        current_profile["topics_performance"] = topics_perf
        current_profile["weak_topics"] = base_analysis.get("weak_topics", [])
        current_profile["advisor_recommendation"] = base_analysis.get("recommendation", "")
        current_profile["study_plan"] = base_analysis.get("study_plan", [])

        all_profiles[file_name] = current_profile
        k_agent.save_all_profiles(all_profiles)

        return current_profile

    # ── Fallback ──────────────────────────────────────────────────────────────

    @staticmethod
    def _fallback_analysis(score_percentage: float) -> dict:
        return {
            "weak_topics": [{
                "topic": "General Concepts",
                "mastery_level": "Low",
                "reason": "Multiple errors detected",
            }],
            "overall_performance": f"Needs Improvement ({score_percentage:.1f}%)",
            "recommendation": (
                "Don't worry, every student goes through this phase. "
                "Focus on the basics and try again."
            ),
            "study_plan": [
                "Re-read the slides related to the mistakes",
                "Review basic terminology",
                "Take a new quiz after two days",
            ],
            "next_focus": "Basic topics",
        }