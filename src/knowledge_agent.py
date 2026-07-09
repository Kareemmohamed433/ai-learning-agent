# knowledge_agent.py
import json
import os
from langchain_groq import ChatGroq
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import JsonOutputParser
from pydantic import BaseModel, Field
from typing import List, Dict
import sys

sys.path.append(os.path.dirname(os.path.abspath(__file__)))
import config

PROFILE_PATH = "student_profile.json"


# --- Pydantic Models ---
class SubTopicModel(BaseModel):
    name: str = Field(description="Sub-topic name")
    difficulty: str = Field(description="Difficulty level: easy | medium | hard")
    definitions: List[str] = Field(description="Important definitions (3-6 definitions at most)")
    equations: List[str] = Field(description="Important equations or formulas (if any)")


class MainTopicModel(BaseModel):
    main_topic_name: str = Field(description="Main chapter or topic name")
    sub_topics: List[SubTopicModel] = Field(description="List of sub-topics")


class KnowledgeMap(BaseModel):
    hierarchy: List[MainTopicModel] = Field(description="Hierarchical structure of content")
    keywords: List[str] = Field(description="List of 8-15 important keywords")
    overall_difficulty: str = Field(description="Overall difficulty level: easy | medium | hard")


class KnowledgeGraphAgent:
    def __init__(self):
        self.llm = ChatGroq(
            model=config.LLM_MODEL_NAME,
            temperature=0.1,
            api_key=config.GROQ_API_KEY,
            max_tokens=2048,
        )
        self.parser = JsonOutputParser(pydantic_object=KnowledgeMap)

    def load_all_profiles(self) -> dict:
        if os.path.exists(PROFILE_PATH):
            try:
                with open(PROFILE_PATH, "r", encoding="utf-8") as f:
                    return json.load(f)
            except:
                return {}
        return {}

    def save_all_profiles(self, profiles_data: dict):
        with open(PROFILE_PATH, "w", encoding="utf-8") as f:
            json.dump(profiles_data, f, ensure_ascii=False, indent=4)

    def extract_and_register_hierarchy(self, file_name: str, full_text_content: str) -> dict:
        all_profiles = self.load_all_profiles()
        
        if file_name in all_profiles:
            print(f"📂 [Knowledge Agent] Loaded existing Profile for: {file_name}")
            return all_profiles[file_name]

        print(f"🧠 [Knowledge Agent] Extracting knowledge map for: {file_name}...")

        system_prompt = """
You are an academic expert specializing in building Knowledge Maps in English.

Read the following text carefully, then create a comprehensive analysis:

1. **keywords**: 8-15 distinctive and technical keywords.
2. **hierarchy**: Dynamic hierarchical structure (3-20 main topics).
3. **overall_difficulty**: Overall assessment (easy | medium | hard).

{format_instructions}
"""

        prompt = ChatPromptTemplate.from_messages([
            ("system", system_prompt),
            ("human", f"Full text of the file:\n\n{full_text_content[:48000]}")
        ])

        chain = prompt | self.llm | self.parser

        try:
            raw_map = chain.invoke({"format_instructions": self.parser.get_format_instructions()})

            hierarchy_list = []
            for m in raw_map.get("hierarchy", []):
                hierarchy_list.append(m.dict() if hasattr(m, 'dict') else dict(m))

            # Build topics_performance
            topics_performance = {}
            for main_topic in hierarchy_list:
                main_name = main_topic.get("main_topic_name", "Main Topic")
                sub_list = main_topic.get("sub_topics", [])
                topics_performance[main_name] = {
                    "sub_topics": sub_list,
                    "correct": 0,
                    "total": 0,
                    "status": "Not started yet ⚪"
                }

            file_profile = {
                "file_name": file_name,
                "document_id": "",
                "keywords": raw_map.get("keywords", []),
                "hierarchy": hierarchy_list,
                "overall_difficulty": raw_map.get("overall_difficulty", "medium"),
                "topics_performance": topics_performance,
                "youtube_summaries": {},   # ← Support for YouTube summaries
                "report": "Knowledge map created successfully ✓"
            }

            all_profiles[file_name] = file_profile
            self.save_all_profiles(all_profiles)

            print(f"✅ [Knowledge Agent] Extracted {len(file_profile['keywords'])} keywords and {len(hierarchy_list)} topics.")
            return file_profile

        except Exception as e:
            print(f"⚠️ Knowledge Agent error: {e}")
            fallback = {
                "file_name": file_name,
                "document_id": f"fallback_{file_name}",
                "keywords": ["Basic concepts", "Definitions", "Practical examples"],
                "hierarchy": [{
                    "main_topic_name": "General Review",
                    "sub_topics": [{
                        "name": "Basic Concepts",
                        "difficulty": "medium",
                        "definitions": ["Initial definition"],
                        "equations": []
                    }]
                }],
                "overall_difficulty": "medium",
                "topics_performance": {
                    "General Review": {
                        "sub_topics": [{"name": "Basic Concepts", "difficulty": "medium", "definitions": ["Initial definition"], "equations": []}],
                        "correct": 0, "total": 0, "status": "Not started yet ⚪"
                    }
                },
                "youtube_summaries": {},
                "report": "Fallback Profile created."
            }
            all_profiles[file_name] = fallback
            self.save_all_profiles(all_profiles)
            return fallback

    # New function to save YouTube summary
    def save_youtube_summary(self, file_name: str, video_url: str, summary: str):
        all_profiles = self.load_all_profiles()
        if file_name in all_profiles:
            if "youtube_summaries" not in all_profiles[file_name]:
                all_profiles[file_name]["youtube_summaries"] = {}
            all_profiles[file_name]["youtube_summaries"][video_url] = summary
            self.save_all_profiles(all_profiles)