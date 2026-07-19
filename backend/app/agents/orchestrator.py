import logging
from typing import List, Dict, Any
from app.config import get_settings
from app.models.schemas import ClusterResult, OpportunityCandidate
from app.utils.json_utils import safe_json_dump
from app.agents.pain_miner_agent import PainMinerAgent
from app.agents.demand_agent import DemandAgent
from app.agents.competition_agent import CompetitionAgent
from app.agents.contradiction_agent import ContradictionAgent
from app.agents.market_agent import MarketAgent
from app.agents.mvp_agent import MVPAgent
from app.agents.evidence_judge_agent import EvidenceJudgeAgent

logger = logging.getLogger("needmint")


class AgentOrchestrator:
    def __init__(self) -> None:
        # Initialize the pipeline agents
        self.pain_miner = PainMinerAgent()
        self.demand = DemandAgent()
        self.competition = CompetitionAgent()
        self.contradiction = ContradictionAgent()
        self.market = MarketAgent()
        self.mvp = MVPAgent()
        self.judge = EvidenceJudgeAgent()

    def run_pipeline(
        self,
        job_id: str,
        opportunities: List[Dict[str, Any]],
        signals: List[Dict[str, Any]],
        clusters: List[ClusterResult],
        trends: Dict[str, Any]
    ) -> Dict[str, Dict[str, Any]]:
        
        logger.info(f"AgentOrchestrator: running multi-agent pipeline for job {job_id}...")
        
        # Maps opportunity_id -> dictionary of agent verdicts
        all_verdicts = {}
        
        # Build cluster mapping
        cluster_map = {c.cluster_id: c for c in clusters}
        signal_map = {s["signal_id"]: s for s in signals if "signal_id" in s}

        for opp in opportunities:
            opp_id = opp.get("opportunity_id")
            cid = opp.get("cluster_id")
            
            cluster = cluster_map.get(cid)
            if not cluster:
                continue
                
            # Filter signals related to this cluster
            cluster_signals = [signal_map[sid] for sid in cluster.signal_ids if sid in signal_map]
            cluster_trend = trends.get("trends", {}).get(str(cid), {})
            
            # Setup context shared between agents
            context = {
                "opportunity": opp,
                "signals": cluster_signals,
                "cluster": cluster.model_dump(),
                "trend": cluster_trend,
                "total_signals": len(signals)
            }
            
            opp_verdicts = {}
            
            opp_verdicts = {}
            
            # 1. Pain Miner (Runs first to feed findings into other agents)
            opp_verdicts["pain_miner"] = self.pain_miner.run(context).model_dump()
            context["pain_findings"] = opp_verdicts["pain_miner"].get("findings", {})
            
            # 2. Run Demand, Competition, Contradiction, Market, and MVP agents in parallel
            from concurrent.futures import ThreadPoolExecutor
            agents_to_run = {
                "demand": self.demand,
                "competition": self.competition,
                "contradiction": self.contradiction,
                "market": self.market,
                "mvp": self.mvp
            }
            
            with ThreadPoolExecutor(max_workers=5) as executor:
                futures = {
                    executor.submit(agent.run, context): name
                    for name, agent in agents_to_run.items()
                }
                
                for future in futures:
                    name = futures[future]
                    try:
                        opp_verdicts[name] = future.result().model_dump()
                    except Exception as e:
                        logger.error(f"Parallel execution failed for agent {name}: {e}")
                        opp_verdicts[name] = agents_to_run[name]._run_deterministic(context).model_dump()
            
            # 3. Final Evidence Judge evaluates all verdicts
            context["agent_verdicts"] = opp_verdicts
            opp_verdicts["evidence_judge"] = self.judge.run(context).model_dump()
            
            all_verdicts[opp_id] = opp_verdicts
            
        # Persist verdicts
        settings = get_settings()
        job_dir = settings.jobs_dir / job_id
        safe_json_dump(all_verdicts, job_dir / "agent_verdicts.json")
        
        logger.info(f"AgentOrchestrator: successfully ran agent pipeline for {len(opportunities)} opportunities.")
        return all_verdicts


orchestrator = AgentOrchestrator()
