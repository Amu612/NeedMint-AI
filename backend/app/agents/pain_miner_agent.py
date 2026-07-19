import json
import re
from typing import Dict, Any
from app.agents.base_agent import BaseAgent
from app.models.schemas import AgentVerdict
from app.services.watsonx_service import watsonx_service
from app.utils.json_utils import parse_relaxed_json


class PainMinerAgent(BaseAgent):
    def __init__(self) -> None:
        super().__init__("pain_miner")

    def _run_deterministic(self, context: Dict[str, Any]) -> AgentVerdict:
        signals = context.get("signals", [])
        cluster = context.get("cluster", {})
        
        # Analyze predominant pain type
        pain_types = {}
        for s in signals:
            pt = s.get("pain_type", "unknown")
            pain_types[pt] = pain_types.get(pt, 0) + 1
            
        dominant_pain = max(pain_types.items(), key=lambda x: x[1])[0] if pain_types else "unknown"
        
        # Gather sample problems
        problems = [s.get("problem", "") for s in signals if s.get("problem")]
        
        keywords = cluster.get("keywords", [])
        keywords_str = ", ".join(keywords[:4]) if keywords else "unspecified keywords"
        
        reasoning = (
            f"The pain_miner evaluated {len(signals)} user signals related to {keywords_str}. "
            f"The dominant type of user pain is categorized as '{dominant_pain}'. "
            f"Users repeatedly complain about issues matching these keywords."
        )
        
        findings = {
            "core_unresolved_problem": f"Recurring challenges in area: {keywords_str}",
            "dominant_pain_category": dominant_pain,
            "pain_distribution": pain_types,
            "sample_user_problems": list(set(problems[:5]))
        }
        
        return AgentVerdict(
            agent_name=self.name,
            verdict="identified",
            confidence=0.8,
            reasoning=reasoning,
            findings=findings,
            limitations=["Based purely on statistical heuristics of text patterns."]
        )

    def _run_llm(self, context: Dict[str, Any]) -> AgentVerdict:
        signals_sample = context.get("signals", [])[:10]
        feedback_texts = "\n".join(f"- {s.get('original_text')}" for s in signals_sample)
        
        prompt = f"""
You are the "Pain Miner Agent" in an unmet demand analysis pipeline.
Your job is to identify the core unresolved recurring problem from the user feedback below.

User feedback records:
{feedback_texts}

Response must be in valid JSON conforming to the following structure:
{{
  "verdict": "identified" or "unclear",
  "confidence": float between 0.0 and 1.0,
  "core_unresolved_problem": "One-sentence summary of the core unresolved problem.",
  "reasoning": "Explain your logic.",
  "findings": {{
     "dominant_pain_category": "frustration/unmet_need/workaround/cost_pain/time_pain/quality_issue/unknown",
     "user_pain_impact": "Summary of how this affects users."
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
            verdict=data.get("verdict", "identified"),
            confidence=data.get("confidence", 0.9),
            reasoning=data.get("reasoning", "LLM Analysis successful"),
            findings=data.get("findings", {}),
            limitations=["LLM generation; validation of factual claims is recommended."]
        )
