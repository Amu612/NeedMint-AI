import json
import re
from typing import Dict, Any
from app.agents.base_agent import BaseAgent
from app.models.schemas import AgentVerdict
from app.services.watsonx_service import watsonx_service
from app.utils.json_utils import parse_relaxed_json


class EvidenceJudgeAgent(BaseAgent):
    def __init__(self) -> None:
        super().__init__("evidence_judge")

    def _run_deterministic(self, context: Dict[str, Any]) -> AgentVerdict:
        agent_verdicts = context.get("agent_verdicts", {})
        opportunity = context.get("opportunity", {})
        score = opportunity.get("score", {}) if isinstance(opportunity, dict) else getattr(opportunity, 'score', {})
        total_score = score.get("total", 0.0) if isinstance(score, dict) else getattr(score, 'total', 0.0)
        
        # Pull other agent verdicts
        pain_verdict = agent_verdicts.get("pain_miner", {}).get("verdict", "")
        demand_verdict = agent_verdicts.get("demand", {}).get("verdict", "")
        comp_verdict = agent_verdicts.get("competition", {}).get("verdict", "")
        contra_verdict = agent_verdicts.get("contradiction", {}).get("verdict", "")
        
        # Simple logical mapping
        if contra_verdict == "reject":
            verdict = "REJECT"
            reasoning = "The contradiction agent flagged severe risks (e.g., standard standardizations, low urgency, extreme duplicates) that override positive indicators."
        elif total_score > 60.0 and demand_verdict in ["strong_demand", "moderate_demand"] and comp_verdict != "high_competition":
            verdict = "ACCEPT"
            reasoning = f"The opportunity exhibits a strong opportunity score of {total_score:.1f}/100 with identified pain, sufficient demand volumes, and manageable competitive saturation."
        elif total_score < 35.0:
            verdict = "REJECT"
            reasoning = f"The opportunity score is low ({total_score:.1f}/100) indicating low volume, minimal urgency, or weak willingness-to-pay signal."
        else:
            verdict = "INVESTIGATE"
            reasoning = f"The opportunity is marginal (score: {total_score:.1f}/100). The evidence is mixed and requires manual validation or additional data collection."
            
        findings = {
            "final_verdict": verdict,
            "score_evaluated": total_score,
            "contradiction_status": contra_verdict,
            "demand_strength": demand_verdict,
            "competition_status": comp_verdict
        }

        return AgentVerdict(
            agent_name=self.name,
            verdict=verdict,
            confidence=0.8,
            reasoning=reasoning,
            findings=findings,
            limitations=["Combines input metrics via basic logical thresholds."]
        )

    def _run_llm(self, context: Dict[str, Any]) -> AgentVerdict:
        agent_verdicts = context.get("agent_verdicts", {})
        opportunity = context.get("opportunity", {})
        score = opportunity.get("score", {}) if isinstance(opportunity, dict) else getattr(opportunity, 'score', {})
        total_score = score.get("total", 0.0) if isinstance(score, dict) else getattr(score, 'total', 0.0)
        
        verdicts_summary = "\n".join(f"- Agent '{name}': Verdict: {data.get('verdict')}. Reasoning: {data.get('reasoning')}" for name, data in agent_verdicts.items())
        
        prompt = f"""
You are the final "Evidence Judge Agent" in an unmet demand analysis pipeline.
Evaluate the business opportunity based on the verdicts of all specialized agents below.

Opportunity:
Title: {opportunity.get('title')}
Total Score: {total_score}/100

Agent Verdicts:
{verdicts_summary}

Response must be in valid JSON conforming to the following structure:
{{
  "verdict": "ACCEPT" or "INVESTIGATE" or "REJECT",
  "confidence": float between 0.0 and 1.0,
  "reasoning": "Detailed justification combining the arguments of all agents.",
  "findings": {{
     "critical_assumptions": ["List of core assumptions that need testing"],
     "evidence_completeness": "Summary of evidence quality"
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
            verdict=data.get("verdict", "INVESTIGATE"),
            confidence=data.get("confidence", 0.9),
            reasoning=data.get("reasoning", "LLM Judge evaluation complete"),
            findings=data.get("findings", {}),
            limitations=["LLM decision synthesis; final business choice rests with users."]
        )
