import logging
import datetime
from pathlib import Path
from typing import Any
import pandas as pd
from app.models.schemas import FinalReport, OpportunityCandidate
from app.services.file_storage_service import storage_service
from app.utils.json_utils import safe_json_dump, safe_json_load

logger = logging.getLogger("needmint")


class ReportService:
    def generate_report(self, job_id: str) -> FinalReport:
        metadata = storage_service.load_job_metadata(job_id)
        job_dir = storage_service.get_job_dir(job_id)
        
        # Load output data
        signals = safe_json_load(job_dir / "extracted_signals.json")
        clusters = safe_json_load(job_dir / "clusters.json")
        opportunities_data = safe_json_load(job_dir / "opportunities.json")
        
        # Read cleaned CSV to get cleaned rows count
        cleaned_rows = 0
        cleaned_path = job_dir / "cleaned.csv"
        if cleaned_path.exists():
            try:
                cleaned_df = pd.read_csv(cleaned_path)
                cleaned_rows = len(cleaned_df)
            except Exception:
                pass
                
        # Parse top opportunity list
        top_opps = []
        if isinstance(opportunities_data, list):
            for opp_dict in opportunities_data[:5]:
                try:
                    top_opps.append(OpportunityCandidate(**opp_dict))
                except Exception as e:
                    logger.warning(f"Error casting opportunity to model: {e}")
                    
        # Summary text
        summary = self._generate_summary(metadata.row_count, len(top_opps), top_opps)
        
        # Limitations
        limitations = []
        if metadata.demo_mode:
            limitations.append("Analysis ran in DEMO_MODE using heuristic extraction and template agents.")
        else:
            limitations.append("Granite instruction models were used; inferences depend on the input CSV quality.")
            
        report = FinalReport(
            job_id=job_id,
            created_at=datetime.datetime.now().isoformat(),
            total_rows=metadata.row_count,
            cleaned_rows=cleaned_rows,
            signals_extracted=len(signals) if isinstance(signals, list) else 0,
            clusters_found=len(clusters) if isinstance(clusters, list) else 0,
            opportunities_found=len(opportunities_data) if isinstance(opportunities_data, list) else 0,
            top_opportunities=top_opps,
            summary=summary,
            demo_mode=metadata.demo_mode,
            limitations=limitations
        )
        
        # Save to job directory
        storage_service.save_job_artifact(job_id, "final_report.json", report.model_dump())
        return report

    def _generate_summary(self, total_rows: int, opp_count: int, top_opps: list) -> str:
        if opp_count == 0:
            return f"Analysis of the dataset containing {total_rows} feedback entries did not reveal any high-confidence unmet demands or opportunity candidates."
            
        top_name = top_opps[0].title if top_opps else "N/A"
        top_score = top_opps[0].score.total if top_opps else 0.0
        
        return (
            f"NeedMint AI successfully processed the dataset with {total_rows} feedback records, identifying "
            f"{opp_count} business opportunity candidates. The leading opportunity identified is '{top_name}' "
            f"scoring {top_score:.1f}/100. This represents a significant concentration of user pain with sufficient evidence to justify investigation."
        )


report_service = ReportService()
