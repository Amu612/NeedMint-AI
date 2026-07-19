import sys
import shutil
import logging
import datetime
from pathlib import Path

# Setup path so we can import from app
sys.path.append(str(Path(__file__).resolve().parent))

from app.config import get_settings
from app.models.schemas import AnalysisRequest, JobMetadata, ColumnMapping
from app.services.file_storage_service import storage_service
from app.api.routes_analysis import run_pipeline_task
from app.utils.ids import generate_job_id
from app.core.logging_config import setup_logging

def main():
    # Setup basic logging
    setup_logging("info")
    logger = logging.getLogger("needmint")
    
    logger.info("Starting end-to-end pipeline verification...")
    
    settings = get_settings()
    
    # 1. Generate unique Job ID
    job_id = generate_job_id()
    logger.info(f"Generated Job ID: {job_id}")
    
    # 2. Create job directory
    job_dir = storage_service.create_job_directory(job_id)
    logger.info(f"Created job directory at {job_dir}")
    
    # 3. Locate demo dataset
    demo_csv = settings.data_dir / "raw" / "demo_dataset.csv"
    if not demo_csv.exists():
        logger.error("demo_dataset.csv not found!")
        sys.exit(1)
        
    # 4. Copy to job directory as input.csv
    shutil.copy(demo_csv, job_dir / "input.csv")
    logger.info("Copied demo_dataset.csv to job directory as input.csv")
    
    # 5. Create JobMetadata and save it
    mapping = ColumnMapping(
        text_column="text",
        timestamp_column="timestamp",
        rating_column="rating",
        location_column="location",
        category_column="category",
        source_column="source"
    )
    
    metadata = JobMetadata(
        job_id=job_id,
        original_filename="demo_dataset.csv",
        created_at=datetime.datetime.now().isoformat(),
        status="uploaded",
        row_count=332,
        text_column="text",
        column_mapping=mapping,
        demo_mode=settings.demo_mode
    )
    storage_service.save_job_metadata(job_id, metadata)
    logger.info("Initialized and saved job metadata.json")
    
    # 6. Create AnalysisRequest mapping
    request = AnalysisRequest(
        text_column="text",
        timestamp_column="timestamp",
        rating_column="rating",
        location_column="location",
        category_column="category",
        source_column="source"
    )
    
    # 7. Run the full background task pipeline synchronously
    logger.info("Running pipeline task...")
    run_pipeline_task(job_id, request)
    
    # 8. Check if final_report.json was produced
    report_file = job_dir / "final_report.json"
    if report_file.exists():
        logger.info("Pipeline verification SUCCESS! final_report.json was generated.")
        
        # Read and print final summary
        from app.utils.json_utils import safe_json_load
        report_data = safe_json_load(report_file)
        
        print("\n" + "="*50)
        print("PIPELINE RESULT SUMMARY:")
        print(f"Total Input Rows: {report_data.get('total_rows')}")
        print(f"Cleaned Rows: {report_data.get('cleaned_rows')}")
        print(f"Signals Extracted: {report_data.get('signals_extracted')}")
        print(f"Clusters Found: {report_data.get('clusters_found')}")
        print(f"Opportunities Found: {report_data.get('opportunities_found')}")
        print("\nTop Opportunity Title:")
        top_opps = report_data.get("top_opportunities", [])
        if top_opps:
            print(f"- {top_opps[0].get('title')} (Score: {top_opps[0].get('score', {}).get('total')})")
            print(f"  Description: {top_opps[0].get('description')}")
            print(f"  Consensus Verdict: {top_opps[0].get('verdict')}")
        else:
            print("- None found")
        print("="*50 + "\n")
        
        sys.exit(0)
    else:
        logger.error("Pipeline verification FAILED. final_report.json was not created.")
        metadata = storage_service.load_job_metadata(job_id)
        logger.error(f"Job Status: {metadata.status}")
        logger.error(f"Job Error: {metadata.error}")
        sys.exit(1)

if __name__ == "__main__":
    main()
