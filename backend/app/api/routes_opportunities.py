from fastapi import APIRouter, HTTPException
from app.services.file_storage_service import storage_service
from app.utils.json_utils import safe_json_load

router = APIRouter()


@router.get("/jobs/{job_id}/opportunities")
async def list_opportunities(job_id: str):
    if not storage_service.job_exists(job_id):
        raise HTTPException(status_code=404, detail=f"Job {job_id} not found.")
        
    job_dir = storage_service.get_job_dir(job_id)
    opps_file = job_dir / "opportunities.json"
    
    if not opps_file.exists():
        return {"opportunities": [], "count": 0}
        
    opportunities = safe_json_load(opps_file)
    return {"opportunities": opportunities, "count": len(opportunities)}


@router.get("/jobs/{job_id}/opportunities/{opportunity_id}")
async def get_opportunity_detail(job_id: str, opportunity_id: str):
    if not storage_service.job_exists(job_id):
        raise HTTPException(status_code=404, detail=f"Job {job_id} not found.")
        
    job_dir = storage_service.get_job_dir(job_id)
    opps_file = job_dir / "opportunities.json"
    evidence_file = job_dir / "evidence.json"
    
    if not opps_file.exists():
        raise HTTPException(status_code=404, detail="No opportunities generated yet.")
        
    opportunities = safe_json_load(opps_file)
    evidence_map = safe_json_load(evidence_file)
    
    # Search for the requested opportunity ID
    opportunity = None
    for opp in opportunities:
        if opp.get("opportunity_id") == opportunity_id:
            opportunity = opp
            break
            
    if not opportunity:
        raise HTTPException(status_code=404, detail=f"Opportunity {opportunity_id} not found.")
        
    # Inject evidence lists into response
    opportunity["evidence"] = evidence_map.get(opportunity_id, {"supporting": [], "contradicting": []})
    
    return opportunity
