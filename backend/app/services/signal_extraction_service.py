import json
import logging
import re
from typing import List, Dict, Any, Optional
import pandas as pd
from app.models.schemas import Signal
from app.utils.ids import generate_signal_id
from app.utils.json_utils import safe_json_dump, parse_relaxed_json
from app.services.watsonx_service import watsonx_service
from app.services.file_storage_service import storage_service

logger = logging.getLogger("needmint")


class SignalExtractionService:
    PAIN_KEYWORDS = {
        "frustration": ["frustrated", "annoy", "hate", "terrible", "worst", "awful", "sucks", "disappoint", "pain", "angry"],
        "unmet_need": ["wish", "need", "want", "looking for", "if only", "would love", "hope", "desire", "missing", "lack"],
        "workaround": ["hack", "workaround", "instead i", "have to", "forced to", "manually", "excel", "spreadsheet", "custom script"],
        "cost_pain": ["expensive", "overpriced", "cost", "afford", "waste money", "rip off", "price", "charge", "fee"],
        "time_pain": ["slow", "takes forever", "waste time", "hours", "waiting", "delay", "latency", "tedious"],
        "quality_issue": ["bug", "crash", "freeze", "error", "broken", "defect", "unreliable", "down", "fails"]
    }
    
    URGENCY_KEYWORDS = {
        "urgent": 0.9, "immediately": 0.9, "desperate": 1.0, "asap": 0.8, "critical": 0.85, 
        "emergency": 0.95, "need now": 0.85, "can't wait": 0.8, "blocking": 0.9, "crucial": 0.75,
        "takes forever": 0.7, "forever": 0.6
    }
    
    PAYMENT_KEYWORDS = {
        "pay": 0.6, "worth paying": 0.9, "would buy": 0.8, "subscription": 0.7, "pricing": 0.5, 
        "invest": 0.6, "budget": 0.5, "money": 0.4, "premium": 0.7, "willing to pay": 1.0, 
        "purchase": 0.6, "cost me": 0.5
    }

    def extract_signals(self, job_id: str, df: pd.DataFrame, text_column: str, location_column: Optional[str] = None) -> List[Signal]:
        signals = []
        
        # Use LLM if available, otherwise fallback
        if watsonx_service.is_available():
            logger.info("Using IBM watsonx.ai for signal extraction...")
            signals = self._extract_with_llm(df, text_column, location_column)
        else:
            logger.info("Using deterministic fallback extraction...")
            signals = self._extract_deterministic(df, text_column, location_column)
            
        # Save to job storage
        storage_service.save_job_artifact(job_id, "extracted_signals.json", [s.model_dump() for s in signals])
        return signals

    def _extract_deterministic(self, df: pd.DataFrame, text_column: str, location_column: Optional[str] = None) -> List[Signal]:
        signals = []
        for _, row in df.iterrows():
            row_id = str(row.get('row_id', 'unknown'))
            text = str(row[text_column])
            
            loc = None
            if location_column and location_column in df.columns:
                loc = str(row[location_column]) if pd.notna(row[location_column]) else None
                
            signal = self._extract_single_deterministic(row_id, text, loc)
            signals.append(signal)
        return signals

    def _extract_single_deterministic(self, row_id: str, text: str, location: Optional[str] = None) -> Signal:
        text_lower = text.lower()
        
        # Extract problem statement using regex heuristics
        problem = ""
        problem_patterns = [
            r"(?:i wish|i need|want|looking for)\s+([^.,?!]+)",
            r"(?:frustrated with|issue with|problem with|fail to|cannot|can't)\s+([^.,?!]+)",
            r"(?:problem is|issue is|difficulty is)\s+([^.,?!]+)"
        ]
        
        for pat in problem_patterns:
            match = re.search(pat, text_lower)
            if match:
                problem = match.group(1).strip()
                break
                
        if not problem:
            # Fallback: first 80 characters or first sentence
            sentences = re.split(r'[.!?]', text)
            problem = sentences[0].strip() if sentences else text[:80]
            
        # Classify pain type
        pain_type_counts = {}
        for pt, kws in self.PAIN_KEYWORDS.items():
            count = sum(1 for kw in kws if kw in text_lower)
            if count > 0:
                pain_type_counts[pt] = count
                
        pain_type = "unknown"
        if pain_type_counts:
            pain_type = max(pain_type_counts.items(), key=lambda x: x[1])[0]
            
        # Calculate urgency score
        urgency = 0.3  # Base urgency
        for kw, score in self.URGENCY_KEYWORDS.items():
            if kw in text_lower:
                urgency = max(urgency, score)
                
        # Calculate willingness to pay
        wtp = 0.1  # Base willingness
        for kw, score in self.PAYMENT_KEYWORDS.items():
            if kw in text_lower:
                wtp = max(wtp, score)
                
        # Detect solution mentioned
        solution_mentioned = any(kw in text_lower for kw in ["found a way", "use alternative", "switched to", "there is a tool", "competitor", "instead I use"])
        
        # Detect workaround
        workaround = ""
        workaround_patterns = [
            r"(?:workaround is|i have to|forced to|manually)\s+([^.,?!]+)",
            r"(?:hack is|use a script to|use excel to)\s+([^.,?!]+)"
        ]
        for pat in workaround_patterns:
            match = re.search(pat, text_lower)
            if match:
                workaround = match.group(1).strip()
                break
        if not workaround and pain_type == "workaround":
            workaround = "Indicated by keywords: " + ", ".join([kw for kw in self.PAIN_KEYWORDS["workaround"] if kw in text_lower])

        # Infer affected user
        affected_user = "general"
        user_match = re.search(r"(?:as a|for a|for my)\s+([a-zA-Z]+(?:\s+[a-zA-Z]+){0,2})", text_lower)
        if user_match:
            affected_user = user_match.group(1).strip()
            
        confidence = 0.5
        if problem and pain_type != "unknown":
            confidence += 0.2
        if urgency > 0.3 or wtp > 0.1:
            confidence += 0.1
            
        return Signal(
            signal_id=generate_signal_id(),
            source_row_id=row_id,
            original_text=text,
            problem=problem.capitalize(),
            affected_user=affected_user,
            context=text[:150] + "..." if len(text) > 150 else text,
            current_workaround=workaround.capitalize() if workaround else "None identified",
            pain_type=pain_type,
            urgency_score=round(float(urgency), 2),
            willingness_to_pay_signal=round(float(wtp), 2),
            solution_mentioned=solution_mentioned,
            location=location,
            confidence=round(confidence, 2)
        )

    def _extract_with_llm(self, df: pd.DataFrame, text_column: str, location_column: Optional[str] = None) -> List[Signal]:
        signals = []
        max_llm_rows = 30
        
        # Split rows into LLM list and fallback list
        llm_rows = []
        fallback_rows = []
        
        for idx, row in df.iterrows():
            row_id = str(row.get('row_id', 'unknown'))
            text = str(row[text_column])
            loc = str(row[location_column]) if location_column and pd.notna(row.get(location_column)) else None
            
            if idx < max_llm_rows:
                llm_rows.append((row_id, text, loc))
            else:
                fallback_rows.append((row_id, text, loc))
                
        # Run LLM rows in parallel
        if llm_rows:
            from concurrent.futures import ThreadPoolExecutor, as_completed
            # Use 6 workers for quick parallel execution
            with ThreadPoolExecutor(max_workers=6) as executor:
                # Map futures
                future_to_row = {
                    executor.submit(self._extract_single_llm, r_id, txt, l): (r_id, txt, l)
                    for r_id, txt, l in llm_rows
                }
                
                # Retrieve results as completed
                results_map = {}
                for future in as_completed(future_to_row):
                    r_id, txt, l = future_to_row[future]
                    try:
                        results_map[r_id] = future.result()
                    except Exception as e:
                        logger.warning(f"LLM signal extraction failed for row {r_id}: {e}. Falling back to deterministic.")
                        results_map[r_id] = self._extract_single_deterministic(r_id, txt, l)
            
            # Add LLM results in original order
            for r_id, _, _ in llm_rows:
                if r_id in results_map:
                    signals.append(results_map[r_id])
                    
        # Add deterministic fallback results
        for r_id, txt, l in fallback_rows:
            signals.append(self._extract_single_deterministic(r_id, txt, l))
            
        return signals

    def _extract_single_llm(self, row_id: str, text: str, location: Optional[str] = None) -> Signal:
        prompt = f"""
Analyze the following user feedback/complaint and extract structured signal info in valid JSON format.
Feedback: "{text}"

JSON Schema:
{{
  "problem": "One sentence summary of the core unresolved problem. Empty if none.",
  "affected_user": "The persona or user type affected. 'general' if not specified.",
  "context": "Context or background setting under which the problem occurs.",
  "current_workaround": "Any active workaround or manual alternative they mentioned. 'None' if none.",
  "pain_type": "One of: frustration, unmet_need, workaround, cost_pain, time_pain, quality_issue, unknown",
  "urgency_score": float between 0.0 (low) and 1.0 (high),
  "willingness_to_pay_signal": float between 0.0 (no signal) and 1.0 (high willingness),
  "solution_mentioned": boolean (true if they mentioned an existing product or alternative they found/use, false otherwise)
}}

Response must contain ONLY valid JSON:
"""
        response_text = watsonx_service.generate_text(prompt)
        
        # Parse JSON — extract only the first valid JSON object
        try:
            data = parse_relaxed_json(response_text)
            if data is None:
                raise ValueError(f"No valid JSON object found in response")
                
            return Signal(
                signal_id=generate_signal_id(),
                source_row_id=row_id,
                original_text=text,
                problem=data.get("problem", text[:80]),
                affected_user=data.get("affected_user", "general"),
                context=data.get("context", text[:100]),
                current_workaround=data.get("current_workaround", "None"),
                pain_type=data.get("pain_type", "unknown"),
                urgency_score=round(float(data.get("urgency_score", 0.3)), 2),
                willingness_to_pay_signal=round(float(data.get("willingness_to_pay_signal", 0.1)), 2),
                solution_mentioned=bool(data.get("solution_mentioned", False)),
                location=location,
                confidence=0.9
            )
        except Exception as e:
            logger.warning(f"Error parsing LLM response: {e}. Raw response (first 300 chars): {response_text[:300]}")
            raise e

    @staticmethod
    def _parse_first_json_object(text: str) -> Optional[dict]:
        """Extract the first balanced JSON object from a string that may contain repeated blocks."""
        start = text.find('{')
        if start == -1:
            return None
        depth = 0
        in_string = False
        escape_next = False
        for i in range(start, len(text)):
            c = text[i]
            if escape_next:
                escape_next = False
                continue
            if c == '\\' and in_string:
                escape_next = True
                continue
            if c == '"' and not escape_next:
                in_string = not in_string
                continue
            if in_string:
                continue
            if c == '{':
                depth += 1
            elif c == '}':
                depth -= 1
                if depth == 0:
                    try:
                        return json.loads(text[start:i+1])
                    except json.JSONDecodeError:
                        return None
        return None


signal_extraction_service = SignalExtractionService()

