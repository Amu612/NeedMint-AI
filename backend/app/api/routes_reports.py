from fastapi import APIRouter, HTTPException
from app.services.file_storage_service import storage_service
from app.services.report_service import report_service
from app.utils.json_utils import safe_json_load

router = APIRouter()


@router.get("/jobs/{job_id}/report")
async def get_report(job_id: str):
    if not storage_service.job_exists(job_id):
        raise HTTPException(status_code=404, detail=f"Job {job_id} not found.")
        
    job_dir = storage_service.get_job_dir(job_id)
    report_file = job_dir / "final_report.json"
    
    # If report already exists, load and return it
    if report_file.exists():
        return safe_json_load(report_file)
        
    # Generate on demand if missing
    try:
        report = report_service.generate_report(job_id)
        return report.model_dump()
    except Exception as e:
        raise HTTPException(
            status_code=500, 
            detail=f"Failed to generate final report: {str(e)}"
        )
