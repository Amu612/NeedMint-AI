import json
import re
from typing import Dict, Any
from app.agents.base_agent import BaseAgent
from app.models.schemas import AgentVerdict
from app.services.watsonx_service import watsonx_service
from app.utils.json_utils import parse_relaxed_json


class MVPAgent(BaseAgent):
    def __init__(self) -> None:
        super().__init__("mvp")

    def _run_deterministic(self, context: Dict[str, Any]) -> AgentVerdict:
        cluster = context.get("cluster", {})
        keywords = cluster.get("keywords", [])
        
        keywords_str = ", ".join(keywords[:3]) if keywords else "unspecified features"
        
        mvp_desc = f"A simple web tool or landing page targeting {keywords_str} problems, featuring a manual backend workflow."
        experiment = f"Launch landing page ads targeting keywords related to {keywords_str} and collect email signups."
        
        findings = {
            "smallest_testable_mvp": mvp_desc,
            "validation_experiment": experiment,
            "success_metrics": [
                "Landing page signup conversion rate > 5%",
                "At least 50 emails collected from qualified prospects in 2 weeks",
                "Minimum 5 scheduled follow-up user interviews"
            ]
        }

        return AgentVerdict(
            agent_name=self.name,
            verdict="mvp_proposed",
            confidence=0.6,
            reasoning=f"Proposing standard lean startup MVP template tailored to keywords: {keywords_str}.",
            findings=findings,
            limitations=["Heuristic proposals based on keywords; requires human product manager review."]
        )

    def _run_llm(self, context: Dict[str, Any]) -> AgentVerdict:
        cluster = context.get("cluster", {})
        opportunity = context.get("opportunity", {})
        
        prompt = f"""
You are the "MVP Agent" in an unmet demand analysis pipeline.
Propose the smallest testable MVP, a validation experiment, and key success metrics for the business opportunity described below.

Opportunity:
Title: {opportunity.get('title')}
Description: {opportunity.get('description')}
Keywords: {', '.join(cluster.get('keywords', []))}

Response must be in valid JSON conforming to the following structure:
{{
  "verdict": "mvp_proposed" or "unclear",
  "confidence": float between 0.0 and 1.0,
  "reasoning": "Explain your logic.",
  "findings": {{
     "smallest_testable_mvp": "Description of the MVP",
     "validation_experiment": "Description of how to test it with real users",
     "success_metrics": ["Metric 1", "Metric 2", "Metric 3"]
  }}
}}
JSON Output:
"""
        response_text = watsonx_service.generate_text(prompt)
        data = parse_relaxed_json(response_text)
        if not data:
            raise ValueError(f"Failed to parse LLM response for agent {self.name}")
        
        return AgentVerdict(
            agent_name=self.name,
            verdict=data.get("verdict", "mvp_proposed"),
            confidence=data.get("confidence", 0.8),
            reasoning=data.get("reasoning", "LLM MVP proposal generated"),
            findings=data.get("findings", {}),
            limitations=["MVP suggestions require user researcher confirmation."]
        )
