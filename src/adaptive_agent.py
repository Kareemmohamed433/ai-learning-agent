# adaptive_agent.py
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import JsonOutputParser
from pydantic import BaseModel, Field
from typing import List, Dict, Any
import config
import json
from observability import log_llm_call


# --- Improved Data Structures ---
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


class AdaptiveAgent:
    def __init__(self):
        self.llm = ChatGoogleGenerativeAI(
            model=config.LLM_MODEL_NAME,
            temperature=0.15
        )
        self.parser = JsonOutputParser(pydantic_object=WeaknessAnalysis)

    @log_llm_call("Student Performance Analysis")
    def analyze_student_performance(self, quiz_questions: list, user_answers: dict) -> dict:
        """Advanced analysis of student performance"""
        wrong_questions_context = ""
        total_questions = len(quiz_questions)
        correct_count = 0
        wrong_count = 0

        # Calculate score and build context for wrong answers
        for idx, q in enumerate(quiz_questions):
            u_ans = user_answers.get(idx)
            correct_ans = q.get('correct_answer', '')
           
            is_correct = str(u_ans).strip().lower() == str(correct_ans).strip().lower()
           
            if is_correct:
                correct_count += 1
            else:
                wrong_count += 1
                wrong_questions_context += (
                    f"- Question: {q['question']}\n"
                    f" Student Answer: {u_ans}\n"
                    f" Correct Answer: {correct_ans}\n"
                    f" Explanation: {q.get('explanation', 'No explanation provided')}\n"
                    f" Main Topic: {q.get('main_topic', 'Not specified')}\n\n"
                )

        score_percentage = (correct_count / total_questions * 100) if total_questions > 0 else 0

        # Perfect score case
        if wrong_count == 0:
            return {
                "weak_topics": [],
                "overall_performance": f"Excellent! ({score_percentage:.1f}%)",
                "recommendation": "Outstanding performance! You have mastered the material excellently. Keep up the great work.",
                "study_plan": [
                    "Review advanced concepts",
                    "Solve additional exercises",
                    "Start a new chapter"
                ],
                "next_focus": "Strengthen advanced concepts"
            }

        # LLM-based analysis prompt
        system_prompt = """
You are a highly intelligent educational expert and student performance analyst.
Carefully analyze the following errors and output the results in the exact required format:
{format_instructions}
"""

        prompt = ChatPromptTemplate.from_messages([
            ("system", system_prompt),
            ("human", f"""
Overall Result: {correct_count}/{total_questions} ({score_percentage:.1f}%)

Wrong Questions:
{wrong_questions_context}
""")
        ])

        chain = prompt | self.llm | self.parser

        try:
            result = chain.invoke({
                "format_instructions": self.parser.get_format_instructions()
            })
            return result.dict() if hasattr(result, 'dict') else dict(result)
        except Exception as e:
            print(f"⚠️ Error during performance analysis: {e}")
            return self._fallback_analysis(score_percentage)

    def _fallback_analysis(self, score_percentage: float) -> dict:
        """Fallback analysis when LLM call fails"""
        return {
            "weak_topics": [{"topic": "General Concepts", "mastery_level": "Low", "reason": "Multiple errors detected"}],
            "overall_performance": f"Needs Improvement ({score_percentage:.1f}%)",
            "recommendation": "Don't worry, every student goes through this phase. Focus on the basics.",
            "study_plan": [
                "Re-read the slides related to the mistakes",
                "Review basic terminology",
                "Take a new quiz after two days"
            ],
            "next_focus": "Basic topics"
        }

    def analyze_and_update_topics(self, quiz_questions: list, user_answers: dict, file_name: str, extracted_topics: list) -> dict:
        """Perform analysis and update the student's profile"""
        from knowledge_agent import KnowledgeGraphAgent
        k_agent = KnowledgeGraphAgent()
        all_profiles = k_agent.load_all_profiles()
       
        if file_name not in all_profiles:
            return {}

        current_profile = all_profiles[file_name]
        topics_perf = current_profile.get("topics_performance", {})
        
        # Get base analysis
        base_analysis = self.analyze_student_performance(quiz_questions, user_answers)

        valid_topic_names = set(topics_perf.keys())

        # Update performance per topic
        for idx, q in enumerate(quiz_questions):
            u_ans = user_answers.get(idx)
            is_correct = str(u_ans).strip().lower() == str(q.get('correct_answer', '')).strip().lower()
            
            matched_topic = (q.get("main_topic") or "").strip()
            
            # Fallback topic matching if main_topic is missing
            if matched_topic not in valid_topic_names:
                fallback_topic = "General Review"
                for main_topic in extracted_topics:
                    if main_topic.lower() in str(q.get('question', '')).lower():
                        fallback_topic = main_topic
                        break
                matched_topic = fallback_topic

            if matched_topic in topics_perf:
                topics_perf[matched_topic]["total"] = topics_perf[matched_topic].get("total", 0) + 1
                
                if is_correct:
                    topics_perf[matched_topic]["correct"] = topics_perf[matched_topic].get("correct", 0) + 1
               
                # Update status based on accuracy
                ratio = topics_perf[matched_topic]["correct"] / topics_perf[matched_topic]["total"]
                if ratio >= 0.8:
                    topics_perf[matched_topic]["status"] = "🟢 Excellent (Mastered)"
                elif ratio >= 0.5:
                    topics_perf[matched_topic]["status"] = "🟡 Average (Needs Review)"
                else:
                    topics_perf[matched_topic]["status"] = "🔴 Weak (Target for Intensive Study)"

        # Update profile with new analysis
        current_profile["topics_performance"] = topics_perf
        current_profile["weak_topics"] = base_analysis.get("weak_topics", [])
        current_profile["advisor_recommendation"] = base_analysis.get("recommendation", "")
        current_profile["study_plan"] = base_analysis.get("study_plan", [])
       
        # Save updated profiles
        all_profiles[file_name] = current_profile
        k_agent.save_all_profiles(all_profiles)
       
        return current_profile