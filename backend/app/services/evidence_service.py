import logging
import numpy as np
from typing import List, Dict, Any
from app.models.schemas import ClusterResult, OpportunityCandidate, EvidenceItem

logger = logging.getLogger("needmint")


class EvidenceService:
    def collect_evidence(
        self,
        opportunities: List[OpportunityCandidate],
        signals: List[Dict[str, Any]],
        clusters: List[ClusterResult],
        embeddings: np.ndarray = None,
        texts: list = None
    ) -> Dict[str, Any]:
        """Groups evidence into supporting and contradicting lists for each opportunity."""
        evidence_map = {}
        
        # Build cluster to signals map
        cluster_map = {c.cluster_id: c for c in clusters}
        signal_map = {s["signal_id"]: s for s in signals if "signal_id" in s}

        for opp in opportunities:
            cluster = cluster_map.get(opp.cluster_id)
            if not cluster:
                continue
                
            supporting = []
            contradicting = []
            
            for sid in cluster.signal_ids:
                sig = signal_map.get(sid)
                if not sig:
                    continue
                    
                text = sig.get("original_text", "")
                row_id = sig.get("source_row_id", "")
                sol_mentioned = sig.get("solution_mentioned", False)
                workaround = sig.get("current_workaround", "")
                
                # Check confidence/similarity proxy
                similarity = sig.get("confidence", 0.8)
                
                evidence_item = EvidenceItem(
                    signal_id=sid,
                    text=text,
                    similarity_score=similarity,
                    evidence_type="contradicting" if sol_mentioned else "supporting",
                    source_row_id=row_id
                )
                
                if sol_mentioned:
                    contradicting.append(evidence_item)
                else:
                    supporting.append(evidence_item)

            evidence_map[opp.opportunity_id] = {
                "supporting": [item.model_dump() for item in supporting],
                "contradicting": [item.model_dump() for item in contradicting],
                "supporting_count": len(supporting),
                "contradicting_count": len(contradicting)
            }
            
        return evidence_map


evidence_service = EvidenceService()
