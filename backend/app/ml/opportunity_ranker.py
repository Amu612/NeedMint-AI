import logging
from typing import List
from app.models.schemas import OpportunityCandidate

logger = logging.getLogger("needmint")


class OpportunityRanker:
    def rank_opportunities(self, opportunities: List[OpportunityCandidate]) -> List[OpportunityCandidate]:
        """Ranks opportunities based on score and sorts them. Higher total score is better."""
        ranked = sorted(opportunities, key=lambda x: x.score.total, reverse=True)
        return ranked


opportunity_ranker = OpportunityRanker()
