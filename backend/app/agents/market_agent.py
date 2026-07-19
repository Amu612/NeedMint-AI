import json
import re
from typing import Dict, Any
from app.agents.base_agent import BaseAgent
from app.models.schemas import AgentVerdict
from app.services.watsonx_service import watsonx_service
from app.utils.json_utils import parse_relaxed_json


class MarketAgent(BaseAgent):
    def __init__(self) -> None:
        super().__init__("market")

    def _run_deterministic(self, context: Dict[str, Any]) -> AgentVerdict:
        signals = context.get("signals", [])
        cluster = context.get("cluster", {})
        
        # Look for explicit user roles mentioned in signal affected_user fields
        user_roles = [s.get("affected_user", "") for s in signals if s.get("affected_user") and s.get("affected_user") != "general"]
        
        basis = "inference"
        if user_roles:
            from collections import Counter
            counts = Counter(user_roles)
            primary_segment = counts.most_common(1)[0][0]
            basis = "measured"
        else:
            # Fallback inference based on keywords
            keywords = cluster.get("keywords", [])
            primary_segment = f"Consumers/professionals dealing with: " + ", ".join(keywords[:3])
            
        reasoning = (
            f"Proposing first customer segment based on {basis} evidence. "
            f"Dataset contains {len(user_roles)} explicit role descriptors out of {len(signals)} entries."
        )

        findings = {
            "first_customer_segment": primary_segment,
            "segment_basis": basis,
            "explicit_roles_found": list(set(user_roles[:5])),
            "target_audience_profile": f"Users facing immediate challenges with {', '.join(cluster.get('keywords', [])[:3])}."
        }

        return AgentVerdict(
            agent_name=self.name,
            verdict="segment_identified",
            confidence=0.6,
            reasoning=reasoning,
            findings=findings,
            limitations=["Market sizing and profile are inferred from feedback text, not verified from external directories."]
        )

    def _run_llm(self, context: Dict[str, Any]) -> AgentVerdict:
        signals_sample = context.get("signals", [])[:10]
        feedback_texts = "\n".join(f"- Role: {s.get('affected_user')}, Text: {s.get('original_text')}" for s in signals_sample)
        cluster = context.get("cluster", {})
        
        prompt = f"""
You are the "Market Agent" in an unmet demand analysis pipeline.
Propose a plausible first customer segment (early adopter profile) for a service addressing this cluster of user needs.
Identify what is measured (explicitly stated in user text) vs. what is inferred (your logical extension).

User feedback context:
{feedback_texts}

Keywords: {', '.join(cluster.get('keywords', []))}

Response must be in valid JSON conforming to the following structure:
{{
  "verdict": "segment_identified" or "unclear",
  "confidence": float between 0.0 and 1.0,
  "reasoning": "Explain your logic.",
  "findings": {{
     "primary_target_segment": "Description of the first target segment.",
     "measured_evidence": ["Explicit statements about who they are from texts"],
     "inferred_characteristics": ["Logical characteristics you infer about these users"]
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
            verdict=data.get("verdict", "segment_identified"),
            confidence=data.get("confidence", 0.8),
            reasoning=data.get("reasoning", "LLM Market analysis complete"),
            findings=data.get("findings", {}),
            limitations=["Segment hypotheses are generated and require independent user discovery confirmation."]
        )
