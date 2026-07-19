from fastapi import APIRouter, HTTPException, BackgroundTasks
from app.services.file_storage_service import storage_service
from app.utils.json_utils import safe_json_load, safe_json_dump
from app.models.schemas import ClusterResult
from app.agents.orchestrator import orchestrator

router = APIRouter()


def run_agents_in_background(job_id: str) -> None:
    try:
        job_dir = storage_service.get_job_dir(job_id)
        
        # Load necessary artifacts
        opportunities = safe_json_load(job_dir / "opportunities.json")
        signals = safe_json_load(job_dir / "extracted_signals.json")
        clusters_data = safe_json_load(job_dir / "clusters.json")
        trends = safe_json_load(job_dir / "trends.json")
        
        clusters = [ClusterResult(**c) for c in clusters_data]
        
        # Run orchestrator
        agent_verdicts = orchestrator.run_pipeline(job_id, opportunities, signals, clusters, trends)
        
        # Backport results into opportunities list
        for opp in opportunities:
            opp_id = opp.get("opportunity_id")
            if opp_id in agent_verdicts:
                opp["verdict"] = agent_verdicts[opp_id].get("evidence_judge", {}).get("verdict", "pending")
                opp["agent_verdicts"] = agent_verdicts[opp_id]
                
        # Save updated opportunities
        storage_service.save_job_artifact(job_id, "opportunities.json", opportunities)
        
    except Exception as e:
        import logging
        logger = logging.getLogger("needmint")
        logger.error(f"Manual agents run failed for job {job_id}: {e}")


@router.post("/jobs/{job_id}/agents/run")
async def run_agents(job_id: str, background_tasks: BackgroundTasks):
    if not storage_service.job_exists(job_id):
        raise HTTPException(status_code=404, detail=f"Job {job_id} not found.")
        
    metadata = storage_service.load_job_metadata(job_id)
    if metadata.status == "processing":
        raise HTTPException(status_code=409, detail="Pipeline or agents are currently processing for this job.")
        
    background_tasks.add_task(run_agents_in_background, job_id)
    return {"status": "started", "message": "Multi-agent evaluation pipeline scheduled in background."}
