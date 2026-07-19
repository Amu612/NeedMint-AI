import json
import re
from typing import Dict, Any
from app.agents.base_agent import BaseAgent
from app.models.schemas import AgentVerdict
from app.services.watsonx_service import watsonx_service
from app.utils.json_utils import parse_relaxed_json


class ContradictionAgent(BaseAgent):
    def __init__(self) -> None:
        super().__init__("contradiction")

    def _run_deterministic(self, context: Dict[str, Any]) -> AgentVerdict:
        signals = context.get("signals", [])
        cluster = context.get("cluster", {})
        
        risks = []
        
        # 1. Low urgency check
        urgency_vals = [s.get("urgency_score", 0.0) for s in signals]
        avg_urgency = sum(urgency_vals) / len(urgency_vals) if urgency_vals else 0.0
        if avg_urgency < 0.4:
            risks.append(f"Low average urgency ({avg_urgency:.2f}) - problem might be a mild inconvenience.")
            
        # 2. Existing solutions check
        sol_count = sum(1 for s in signals if s.get("solution_mentioned", False))
        sol_ratio = sol_count / len(signals) if signals else 0.0
        if sol_ratio > 0.35:
            risks.append(f"High solution saturation ({sol_ratio:.1%}) - users report existing options that might already resolve this.")
            
        # 3. Small sample size check (sampling bias)
        if len(signals) < 6:
            risks.append(f"Small evidence base ({len(signals)} signals) - high probability of sampling bias.")
            
        # 4. Duplicate complaint checks
        texts = [s.get("original_text", "")[:60].lower().strip() for s in signals]
        unique_texts = set(texts)
        dupes_pct = 1.0 - (len(unique_texts) / len(texts)) if texts else 0.0
        if dupes_pct > 0.3:
            risks.append(f"High duplicate rate ({dupes_pct:.1%}) - signal count is likely artificially inflated by repetitive complaints.")

        if len(risks) >= 3:
            verdict = "reject"
        elif len(risks) >= 1:
            verdict = "caution"
        else:
            verdict = "no_contradictions"
            
        reasoning = (
            f"Adversarial analysis found {len(risks)} risk factors. "
            f"Average urgency is {avg_urgency:.2f}, solution ratio is {sol_ratio:.1%}, "
            f"duplicate content rate is {dupes_pct:.1%}, sample size is {len(signals)}."
        )

        findings = {
            "risk_factors_identified": risks,
            "risk_severity": verdict,
            "average_urgency": round(avg_urgency, 2),
            "solution_saturation_ratio": round(sol_ratio, 3),
            "duplicate_text_ratio": round(dupes_pct, 3),
            "evidence_count": len(signals)
        }

        return AgentVerdict(
            agent_name=self.name,
            verdict=verdict,
            confidence=0.8,
            reasoning=reasoning,
            findings=findings,
            limitations=["Evaluates constraints deterministically based on standard dataset benchmarks."]
        )

    def _run_llm(self, context: Dict[str, Any]) -> AgentVerdict:
        signals_sample = context.get("signals", [])[:12]
        feedback_texts = "\n".join(f"- Text: {s.get('original_text')}" for s in signals_sample)
        
        prompt = f"""
You are the "Contradiction Agent" in an unmet demand analysis pipeline.
Your job is to be the DEVIL'S ADVOCATE. Look at the feedback below and try to REJECT the business opportunity.
Find reasons why this is a BAD business opportunity (e.g. low urgency, user complains about standard things, existing solutions exist, people just want free things, sampling size is tiny, etc.)

User complaints:
{feedback_texts}

Response must be in valid JSON conforming to the following structure:
{{
  "verdict": "reject" or "caution" or "no_contradictions",
  "confidence": float between 0.0 and 1.0,
  "reasoning": "Detailed reasons explaining why we should be careful or reject this.",
  "findings": {{
     "critical_risks": ["List of identified risks"],
     "evidence_weakness": "Are the complaints weak/vague?"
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
            verdict=data.get("verdict", "caution"),
            confidence=data.get("confidence", 0.85),
            reasoning=data.get("reasoning", "LLM Adversarial evaluation complete"),
            findings=data.get("findings", {}),
            limitations=["LLM subjective critical review based on the provided sample."]
        )
