import json
import re
from typing import Dict, Any
from app.agents.base_agent import BaseAgent
from app.models.schemas import AgentVerdict
from app.services.watsonx_service import watsonx_service
from app.utils.json_utils import parse_relaxed_json


class DemandAgent(BaseAgent):
    def __init__(self) -> None:
        super().__init__("demand")

    def _run_deterministic(self, context: Dict[str, Any]) -> AgentVerdict:
        signals = context.get("signals", [])
        total_signals = context.get("total_signals", 1)
        trend = context.get("trend", {})
        
        freq_ratio = len(signals) / max(total_signals, 1)
        
        urgencies = [s.get("urgency_score", 0.0) for s in signals]
        avg_urgency = sum(urgencies) / len(urgencies) if urgencies else 0.0
        
        wtps = [s.get("willingness_to_pay_signal", 0.0) for s in signals]
        avg_wtp = sum(wtps) / len(wtps) if wtps else 0.0
        
        direction = trend.get("direction", "stable")
        
        # Determine demand strength
        demand_score = 0
        if freq_ratio > 0.08:
            demand_score += 3
        if avg_urgency > 0.5:
            demand_score += 2
        if direction == "growing":
            demand_score += 2
        if avg_wtp > 0.4:
            demand_score += 2
        if len(signals) >= 10:
            demand_score += 1

        if demand_score >= 7:
            verdict = "strong_demand"
        elif demand_score >= 4:
            verdict = "moderate_demand"
        else:
            verdict = "weak_demand"

        reasoning = (
            f"The demand agent calculated a Demand Score of {demand_score}/10. "
            f"Frequency ratio is {freq_ratio:.1%}, average urgency is {avg_urgency:.2f}, "
            f"willingness-to-pay signal is {avg_wtp:.2f}, and the category trend is '{direction}'."
        )

        findings = {
            "demand_score": demand_score,
            "frequency_ratio": round(freq_ratio, 3),
            "average_urgency": round(avg_urgency, 2),
            "average_willingness_to_pay": round(avg_wtp, 2),
            "trend_direction": direction,
            "evidence_count": len(signals)
        }

        return AgentVerdict(
            agent_name=self.name,
            verdict=verdict,
            confidence=0.85,
            reasoning=reasoning,
            findings=findings,
            limitations=["Uses a fixed heuristic mapping of parsed fields."]
        )

    def _run_llm(self, context: Dict[str, Any]) -> AgentVerdict:
        signals_sample = context.get("signals", [])[:10]
        feedback_texts = "\n".join(f"- Urgency: {s.get('urgency_score')}, PaySignal: {s.get('willingness_to_pay_signal')}, Text: {s.get('original_text')}" for s in signals_sample)
        trend = context.get("trend", {})
        
        prompt = f"""
You are the "Demand Agent" in an unmet demand analysis pipeline.
Evaluate the overall demand based on the user complaints and metrics below.

Trend info: Direction is {trend.get('direction', 'stable')}, slope is {trend.get('slope', 0.0)}.

User feedback sample:
{feedback_texts}

Response must be in valid JSON conforming to the following structure:
{{
  "verdict": "strong_demand" or "moderate_demand" or "weak_demand",
  "confidence": float between 0.0 and 1.0,
  "reasoning": "Explain your logic.",
  "findings": {{
     "urgency_rating": "high/medium/low",
     "volume_rating": "high/medium/low",
     "monetization_likelihood": "high/medium/low"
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
            verdict=data.get("verdict", "moderate_demand"),
            confidence=data.get("confidence", 0.9),
            reasoning=data.get("reasoning", "LLM Demand analysis complete"),
            findings=data.get("findings", {}),
            limitations=["LLM inferences based on a slice of the dataset."]
        )
