import json
import re
from typing import Dict, Any
from app.agents.base_agent import BaseAgent
from app.models.schemas import AgentVerdict
from app.services.watsonx_service import watsonx_service
from app.utils.json_utils import parse_relaxed_json


class CompetitionAgent(BaseAgent):
    def __init__(self) -> None:
        super().__init__("competition")

    def _run_deterministic(self, context: Dict[str, Any]) -> AgentVerdict:
        signals = context.get("signals", [])
        
        # Look for keywords about competitors
        competitor_mentions = []
        for s in signals:
            text = s.get("original_text", "").lower()
            sol_mentioned = s.get("solution_mentioned", False)
            workaround = s.get("current_workaround", "")
            
            # Look for specific keywords in text
            matches = re.findall(r'\b(competitor|alternative|app|tool|service|platform|software|system)\b', text)
            if sol_mentioned or matches or (workaround and workaround.lower() != "none identified"):
                competitor_mentions.append(s.get("original_text", "")[:120] + "...")

        ratio = len(competitor_mentions) / len(signals) if signals else 0.0
        
        if ratio > 0.4:
            verdict = "high_competition"
        elif ratio > 0.15:
            verdict = "moderate_competition"
        else:
            verdict = "low_competition"
            
        reasoning = (
            f"The competition agent parsed {len(signals)} complaints, finding {len(competitor_mentions)} "
            f"potential mentions of existing tools, platforms, or workarounds. "
            f"The ratio of competitor indicators is {ratio:.1%}, representing '{verdict}'."
        )
        
        findings = {
            "competitor_evidence_ratio": round(ratio, 3),
            "alternatives_count": len(competitor_mentions),
            "sample_alternatives_mentions": competitor_mentions[:4]
        }

        return AgentVerdict(
            agent_name=self.name,
            verdict=verdict,
            confidence=0.7,
            reasoning=reasoning,
            findings=findings,
            limitations=[
                "Competition analysis is based strictly on internal dataset mentions.",
                "No external active web crawling/market research was performed."
            ]
        )

    def _run_llm(self, context: Dict[str, Any]) -> AgentVerdict:
        signals_sample = context.get("signals", [])[:10]
        feedback_texts = "\n".join(f"- Text: {s.get('original_text')}\n  Workaround: {s.get('current_workaround')}" for s in signals_sample)
        
        prompt = f"""
You are the "Competition Agent" in an unmet demand analysis pipeline.
Evaluate whether users are already using specific competitors or software based on the complaints below.
Remember, do not invent external competitor info, base it ONLY on what users say.

User feedback sample:
{feedback_texts}

Response must be in valid JSON conforming to the following structure:
{{
  "verdict": "high_competition" or "moderate_competition" or "low_competition",
  "confidence": float between 0.0 and 1.0,
  "reasoning": "Explain your logic.",
  "findings": {{
     "mentions_of_existing_software": ["List any specific tools mentioned by users, or empty list"],
     "satisfaction_with_workarounds": "How satisfied are they with their hacks/workarounds?"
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
            verdict=data.get("verdict", "low_competition"),
            confidence=data.get("confidence", 0.8),
            reasoning=data.get("reasoning", "LLM Competition analysis complete"),
            findings=data.get("findings", {}),
            limitations=[
                "Based strictly on dataset evidence.",
                "No live web connector was invoked."
            ]
        )
