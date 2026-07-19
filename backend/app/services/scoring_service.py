import logging
import numpy as np
from typing import List, Dict, Any, Optional
from app.models.schemas import ClusterResult, OpportunityCandidate, OpportunityScore
from app.utils.ids import generate_opportunity_id

logger = logging.getLogger("needmint")


class ScoringService:
    def score_opportunities(
        self,
        clusters: List[ClusterResult],
        signals: List[Dict[str, Any]],
        trends: Dict[str, Any],
        anomalies: List[Dict[str, Any]],
        total_signals: int,
        location_column: Optional[str] = None
    ) -> List[OpportunityCandidate]:
        candidates = []
        
        # Build anomaly lookup
        anomaly_map = {a["signal_id"]: a["anomaly_score"] for a in anomalies if "signal_id" in a}
        
        # Build signal lookup map for efficiency
        signal_map = {s["signal_id"]: s for s in signals if "signal_id" in s}

        for cluster in clusters:
            cluster_signals = [signal_map[sid] for sid in cluster.signal_ids if sid in signal_map]
            
            # Calculate opportunity score components
            score_data = self._calculate_score(
                cluster,
                cluster_signals,
                trends,
                anomaly_map,
                total_signals,
                bool(location_column)
            )
            
            # Identify trend
            trend_direction = "stable"
            if trends.get("available"):
                trend_direction = trends.get("trends", {}).get(str(cluster.cluster_id), {}).get("direction", "stable")
                
            # Create Candidate
            opp = OpportunityCandidate(
                opportunity_id=generate_opportunity_id(),
                title=cluster.label,
                description=self._generate_description(cluster, score_data),
                cluster_id=cluster.cluster_id,
                score=score_data,
                keywords=cluster.keywords,
                signal_count=len(cluster_signals),
                trend=trend_direction
            )
            candidates.append(opp)
            
        # Sort opportunities by total score descending
        candidates.sort(key=lambda x: x.score.total, reverse=True)
        return candidates

    def _calculate_score(
        self,
        cluster: ClusterResult,
        cluster_signals: List[Dict[str, Any]],
        trends: Dict[str, Any],
        anomaly_map: Dict[str, float],
        total_signals: int,
        has_locations: bool
    ) -> OpportunityScore:
        missing = []
        
        # 1. Frequency Score (20 pts): Proportion of signals in this cluster
        freq_ratio = len(cluster_signals) / max(total_signals, 1)
        # Scaled: e.g. 20% of signals gives full marks, or linear scaling
        frequency = min(20.0, freq_ratio * 100.0)
        
        # 2. Urgency Score (15 pts): Avg urgency of signals in cluster
        urgency_vals = [s.get("urgency_score", 0.0) for s in cluster_signals]
        avg_urgency = float(np.mean(urgency_vals)) if urgency_vals else 0.0
        urgency = avg_urgency * 15.0
        
        # 3. Growth/Trend Score (15 pts)
        growth_trend = 0.0
        if trends.get("available"):
            cluster_trend = trends.get("trends", {}).get(str(cluster.cluster_id), {})
            direction = cluster_trend.get("direction", "stable")
            if direction == "growing":
                growth_trend = 15.0
            elif direction == "stable":
                growth_trend = 7.5
            else:
                growth_trend = 2.0
        else:
            missing.append("growth_trend")
            
        # 4. Evidence Diversity (10 pts): Unique pain types represented
        pain_types = {s.get("pain_type", "unknown") for s in cluster_signals if s.get("pain_type") != "unknown"}
        # Max out at 4 different pain types
        evidence_diversity = min(10.0, len(pain_types) * 2.5)
        
        # 5. Cluster Coherence Score (10 pts)
        cluster_coherence = cluster.coherence_score * 10.0
        
        # 6. Willingness to Pay Signal (10 pts): Avg WTP
        wtp_vals = [s.get("willingness_to_pay_signal", 0.0) for s in cluster_signals]
        avg_wtp = float(np.mean(wtp_vals)) if wtp_vals else 0.0
        willingness_to_pay = avg_wtp * 10.0
        
        # 7. Solution Gap Score (10 pts): Inverse of solution mentioned
        sol_mentioned_count = sum(1 for s in cluster_signals if s.get("solution_mentioned", False))
        sol_gap_ratio = 1.0 - (sol_mentioned_count / len(cluster_signals)) if cluster_signals else 1.0
        solution_gap = sol_gap_ratio * 10.0
        
        # 8. Geographic Concentration (5 pts)
        geographic_concentration = 0.0
        if has_locations:
            locations = [s.get("location") for s in cluster_signals if s.get("location")]
            if locations:
                from collections import Counter
                loc_counts = Counter(locations)
                most_common_pct = loc_counts.most_common(1)[0][1] / len(locations)
                # Higher concentration is positive or negative? Usually high geographical concentration 
                # helps targeted MVP launching -> positive.
                geographic_concentration = most_common_pct * 5.0
            else:
                missing.append("geographic_concentration")
        else:
            missing.append("geographic_concentration")
            
        # 9. Anomaly/Emergence Score (5 pts)
        anomaly_emergence = 0.0
        cluster_anomaly_scores = [anomaly_map[s["signal_id"]] for s in cluster_signals if s["signal_id"] in anomaly_map]
        if cluster_anomaly_scores:
            # Higher anomaly score means emerging, unusual pattern
            avg_anomaly = float(np.mean(cluster_anomaly_scores))
            anomaly_emergence = min(5.0, avg_anomaly * 5.0)
        else:
            missing.append("anomaly_emergence")

        total = frequency + urgency + growth_trend + evidence_diversity + cluster_coherence + willingness_to_pay + solution_gap + geographic_concentration + anomaly_emergence
        total = min(100.0, max(0.0, total))
        
        # Calculate score confidence
        available_components = 9 - len(missing)
        confidence = available_components / 9.0
        
        explanation = self._generate_explanation(
            total, frequency, urgency, growth_trend, willingness_to_pay, solution_gap, missing
        )

        return OpportunityScore(
            total=round(total, 2),
            frequency=round(frequency, 2),
            urgency=round(urgency, 2),
            growth_trend=round(growth_trend, 2),
            evidence_diversity=round(evidence_diversity, 2),
            cluster_coherence=round(cluster_coherence, 2),
            willingness_to_pay=round(willingness_to_pay, 2),
            solution_gap=round(solution_gap, 2),
            geographic_concentration=round(geographic_concentration, 2),
            anomaly_emergence=round(anomaly_emergence, 2),
            explanation=explanation,
            confidence=round(confidence, 2),
            missing_components=missing
        )

    def _generate_explanation(
        self,
        total: float,
        frequency: float,
        urgency: float,
        growth: float,
        wtp: float,
        sol_gap: float,
        missing: list
    ) -> str:
        strengths = []
        if frequency > 12.0:
            strengths.append("high frequency/volume")
        if urgency > 10.0:
            strengths.append("high user urgency")
        if growth > 10.0:
            strengths.append("growing interest trend")
        if wtp > 6.0:
            strengths.append("strong willingness-to-pay indicator")
        if sol_gap > 7.0:
            strengths.append("clear solution/tooling gap")
            
        strength_str = ", ".join(strengths) if strengths else "moderate scores across multiple indicators"
        
        explanation = f"This opportunity scored {total:.1f}/100, driven by {strength_str}."
        if missing:
            explanation += f" Warning: missing indicators for {', '.join(missing)}."
            
        return explanation

    def _generate_description(self, cluster: ClusterResult, score: OpportunityScore) -> str:
        keywords_str = ", ".join(cluster.keywords[:5])
        return f"Recurring user problems centered around: {keywords_str}. Urgency: {score.urgency:.1f}/15, Willingness-to-pay: {score.willingness_to_pay:.1f}/10."


scoring_service = ScoringService()
