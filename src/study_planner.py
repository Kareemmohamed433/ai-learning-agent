# study_planner.py
"""
Adaptive Study Planner (Phase 6: Dynamic Study Planner)
===========================================================
"""

from datetime import date, datetime
from typing import List, Dict, Union
from pydantic import BaseModel, Field
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import JsonOutputParser
from langchain_groq import ChatGroq

import config
from knowledge_agent import KnowledgeGraphAgent
from observability import log_llm_call


# --- Study Plan Data Structure ---
class StudyDayBlock(BaseModel):
    day_range: str = Field(description="Day range, e.g., 'Day 1-2' or 'Day 5'")
    focus_chapters: List[str] = Field(description="Chapters to focus on")
    priority: str = Field(description="Priority level: Critical / High / Medium / Low")
    daily_tasks: List[str] = Field(description="Specific and actionable tasks")
    estimated_hours_per_day: float = Field(description="Suggested hours per day")


class StudyRoadmap(BaseModel):
    total_days_available: int = Field(description="Number of available days")
    plan: List[StudyDayBlock] = Field(description="Timeline schedule")
    overall_strategy: str = Field(description="Strategy overview")
    exam_readiness_warning: str = Field(description="Warning or advice")


class StudyPlannerAgent:
    def __init__(self):
        self.llm = ChatGroq(
            model=config.LLM_MODEL_NAME,
            temperature=0.1,
            api_key=config.GROQ_API_KEY,
            max_tokens=2048,
        )
        self.parser = JsonOutputParser(pydantic_object=StudyRoadmap)
        self.k_agent = KnowledgeGraphAgent()

    @staticmethod
    def _days_remaining(exam_date: Union[str, date]) -> int:
        if isinstance(exam_date, str):
            exam_date = datetime.strptime(exam_date, "%Y-%m-%d").date()
        today = date.today()
        return max((exam_date - today).days, 0)

    def _build_chapters_summary(self, file_profile: dict):
        topics_perf = file_profile.get("topics_performance", {})
        chapters_info = []

        for chapter_name, perf in topics_perf.items():
            total = perf.get("total", 0)
            correct = perf.get("correct", 0)
            ratio = (correct / total) if total > 0 else None
            sub_topics = perf.get("sub_topics", [])
            sub_names = [s.get("name", "") for s in sub_topics] if sub_topics else []

            chapters_info.append({
                "name": chapter_name,
                "status": perf.get("status", "Not started yet ⚪"),
                "ratio": ratio,
                "sub_topics_count": len(sub_names) or 1,
                "sub_topics_names": sub_names,
            })

        chapters_info.sort(key=lambda c: -1 if c["ratio"] is None else c["ratio"])

        summary_lines = []
        for c in chapters_info:
            ratio_str = f"{c['ratio'] * 100:.0f}%" if c["ratio"] is not None else "Not tested yet"
            sub_preview = ", ".join(c["sub_topics_names"][:5])
            summary_lines.append(
                f"- {c['name']} | {c['status']} | {ratio_str} | {c['sub_topics_count']} topics ({sub_preview})"
            )

        return "\n".join(summary_lines), chapters_info

    @log_llm_call("Study Plan Generation")
    def generate_plan(self, file_name: str, exam_date: Union[str, date]) -> dict:
        all_profiles = self.k_agent.load_all_profiles()
        file_profile = all_profiles.get(file_name)

        if not file_profile:
            return {"error": "No profile exists for this file."}

        days_left = self._days_remaining(exam_date)
        chapters_summary, chapters_info = self._build_chapters_summary(file_profile)

        if days_left <= 0:
            return {
                "total_days_available": 0,
                "plan": [],
                "overall_strategy": "Exam date is today or in the past.",
                "exam_readiness_warning": "⚠️ Insufficient time — emergency review mode.",
            }

        system_prompt = """
You are an academic expert in building personalized study plans.

- Distribute days based on priority (weakest first).
- daily_tasks should be practical tasks.
- Provide a clear warning if time is limited.

{format_instructions}
"""

        human_prompt = f"""
Available days: {days_left} days

Performance summary (sorted from weakest):
{chapters_summary}
"""

        prompt = ChatPromptTemplate.from_messages([
            ("system", system_prompt),
            ("human", human_prompt),
        ])

        chain = prompt | self.llm | self.parser

        try:
            result = chain.invoke({"format_instructions": self.parser.get_format_instructions()})
            plan_dict = result.dict() if hasattr(result, "dict") else dict(result)
            plan_dict["total_days_available"] = days_left

            self._persist_plan(file_name, all_profiles, file_profile, plan_dict, exam_date)
            return plan_dict

        except Exception as e:
            print(f"⚠️ Error generating plan: {e}")
            fallback = self._fallback_plan(days_left, chapters_info)
            self._persist_plan(file_name, all_profiles, file_profile, fallback, exam_date)
            return fallback

    def _persist_plan(self, file_name, all_profiles, file_profile, plan_dict, exam_date):
        file_profile["study_roadmap"] = plan_dict
        file_profile["exam_date"] = str(exam_date)
        all_profiles[file_name] = file_profile
        self.k_agent.save_all_profiles(all_profiles)

    def _fallback_plan(self, days_left: int, chapters_info: list) -> dict:
        if not chapters_info:
            return {
                "total_days_available": days_left,
                "plan": [],
                "overall_strategy": "No data available.",
                "exam_readiness_warning": "Upload a file and complete quizzes.",
            }

        weights = []
        for c in chapters_info:
            ratio = c["ratio"] if c["ratio"] is not None else 0.0
            weight = max(1 - ratio, 0.15) * (1 + 0.1 * c["sub_topics_count"])
            weights.append(weight)

        total_weight = sum(weights) or 1
        plan_blocks = []
        day_cursor = 1

        for c, w in zip(chapters_info, weights):
            if day_cursor > days_left:
                break
            allocated_days = max(round((w / total_weight) * days_left), 1)
            start_day = day_cursor
            end_day = min(day_cursor + allocated_days - 1, days_left)
            day_cursor = end_day + 1

            priority = "Critical" if (c["ratio"] is None or c["ratio"] < 0.5) else "High" if c["ratio"] < 0.8 else "Low"

            plan_blocks.append({
                "day_range": f"Day {start_day}" if start_day == end_day else f"Day {start_day}-{end_day}",
                "focus_chapters": [c["name"]],
                "priority": priority,
                "daily_tasks": [
                    f"Review {c['name']}",
                    "Complete targeted quiz",
                    "Summarize key terms"
                ],
                "estimated_hours_per_day": round(2 + (1 - (c["ratio"] or 0)), 1),
            })

        warning = "⚠️ Time is tight — focus on Critical topics" if days_left < len(chapters_info) else "Sufficient time with focus on weak areas."

        return {
            "total_days_available": days_left,
            "plan": plan_blocks,
            "overall_strategy": "Fallback plan without LLM.",
            "exam_readiness_warning": warning,
        }