import logging
import traceback
import pandas as pd
import numpy as np
from fastapi import APIRouter, BackgroundTasks, HTTPException
from app.config import get_settings
from app.models.schemas import AnalysisRequest, AnalysisStatus
from app.services.file_storage_service import storage_service
from app.services.preprocessing_service import preprocessing_service
from app.services.signal_extraction_service import signal_extraction_service
from app.services.embedding_service import embedding_service
from app.services.clustering_service import clustering_service
from app.services.trend_service import trend_service
from app.services.scoring_service import scoring_service
from app.services.evidence_service import evidence_service
from app.services.rag_service import rag_service
from app.services.report_service import report_service
from app.agents.orchestrator import orchestrator
from app.ml.anomaly_pipeline import anomaly_pipeline
from app.utils.json_utils import safe_json_dump

logger = logging.getLogger("needmint")
router = APIRouter()

# Global list of pipeline stages for progress tracking
PIPELINE_STAGES = [
    "preprocessing",
    "signal_extraction",
    "embedding",
    "clustering",
    "anomaly_detection",
    "trend_analysis",
    "scoring",
    "evidence_collection",
    "rag_indexing",
    "agent_evaluation",
    "report_generation"
]


def run_pipeline_task(job_id: str, request: AnalysisRequest) -> None:
    try:
        logger.info(f"Background task starting for job: {job_id}")
        settings = get_settings()
        job_dir = settings.jobs_dir / job_id
        
        # Load metadata and save updated mapping choice
        metadata = storage_service.load_job_metadata(job_id)
        metadata.text_column = request.text_column
        
        if metadata.column_mapping is None:
            from app.models.schemas import ColumnMapping
            metadata.column_mapping = ColumnMapping(text_column=request.text_column)
            
        metadata.column_mapping.text_column = request.text_column
        metadata.column_mapping.timestamp_column = request.timestamp_column
        metadata.column_mapping.rating_column = request.rating_column
        metadata.column_mapping.location_column = request.location_column
        metadata.column_mapping.category_column = request.category_column
        metadata.column_mapping.source_column = request.source_column
        storage_service.save_job_metadata(job_id, metadata)

        # ---- Stage 1: Preprocessing ----
        storage_service.update_job_status(job_id, "processing", "preprocessing")
        df_input = pd.read_csv(job_dir / "input.csv")
        df_cleaned = preprocessing_service.preprocess(job_id, request.text_column, df_input)
        storage_service.add_completed_stage(job_id, "preprocessing")

        if len(df_cleaned) == 0:
            raise ValueError("Preprocessing removed all rows. Check text column content or increase dataset size.")

        # ---- Stage 2: Signal Extraction ----
        storage_service.update_job_status(job_id, "processing", "signal_extraction")
        signals = signal_extraction_service.extract_signals(
            job_id, df_cleaned, request.text_column, request.location_column
        )
        storage_service.add_completed_stage(job_id, "signal_extraction")

        if not signals:
            raise ValueError("No structured problem signals could be extracted from dataset.")

        # Prepare records lists
        signals_dict_list = [s.model_dump() for s in signals]
        texts = [s.original_text for s in signals]
        signal_ids = [s.signal_id for s in signals]

        # ---- Stage 3: Embedding ----
        storage_service.update_job_status(job_id, "processing", "embedding")
        embeddings = embedding_service.encode(texts)
        embedding_service.save_embeddings(embeddings, job_dir / "embeddings.npy")
        storage_service.add_completed_stage(job_id, "embedding")

        # ---- Stage 4: Clustering ----
        storage_service.update_job_status(job_id, "processing", "clustering")
        clusters = clustering_service.cluster(embeddings, texts, signal_ids)
        storage_service.save_job_artifact(job_id, "clusters.json", [c.model_dump() for c in clusters])
        storage_service.add_completed_stage(job_id, "clustering")

        # ---- Stage 5: Anomaly Detection ----
        storage_service.update_job_status(job_id, "processing", "anomaly_detection")
        anomalies = anomaly_pipeline.detect_anomalies(embeddings, signal_ids)
        storage_service.save_job_artifact(job_id, "anomalies.json", anomalies)
        storage_service.add_completed_stage(job_id, "anomaly_detection")

        # ---- Stage 6: Trend Analysis ----
        storage_service.update_job_status(job_id, "processing", "trend_analysis")
        trends = trend_service.analyze_trends(df_cleaned, signals_dict_list, clusters, request.timestamp_column)
        storage_service.save_job_artifact(job_id, "trends.json", trends)
        storage_service.add_completed_stage(job_id, "trend_analysis")

        # ---- Stage 7: Scoring ----
        storage_service.update_job_status(job_id, "processing", "scoring")
        opportunities = scoring_service.score_opportunities(
            clusters, signals_dict_list, trends, anomalies, len(signals), request.location_column
        )
        storage_service.save_job_artifact(job_id, "opportunities.json", [o.model_dump() for o in opportunities])
        storage_service.add_completed_stage(job_id, "scoring")

        # ---- Stage 8: Evidence Collection ----
        storage_service.update_job_status(job_id, "processing", "evidence_collection")
        evidence_map = evidence_service.collect_evidence(
            opportunities, signals_dict_list, clusters, embeddings, texts
        )
        storage_service.save_job_artifact(job_id, "evidence.json", evidence_map)
        
        # Backport supporting/contradicting counts to opportunities JSON
        for opp in opportunities:
            opp_id = opp.opportunity_id
            if opp_id in evidence_map:
                opp.supporting_evidence_count = evidence_map[opp_id].get("supporting_count", 0)
                opp.contradicting_evidence_count = evidence_map[opp_id].get("contradicting_count", 0)
        storage_service.save_job_artifact(job_id, "opportunities.json", [o.model_dump() for o in opportunities])
        storage_service.add_completed_stage(job_id, "evidence_collection")

        # ---- Stage 9: RAG Indexing ----
        storage_service.update_job_status(job_id, "processing", "rag_indexing")
        rag_service.build_index(embeddings, texts, signal_ids, job_id)
        storage_service.add_completed_stage(job_id, "rag_indexing")

        # ---- Stage 10: Agent Evaluation ----
        storage_service.update_job_status(job_id, "processing", "agent_evaluation")
        agent_verdicts = orchestrator.run_pipeline(
            job_id, [o.model_dump() for o in opportunities], signals_dict_list, clusters, trends
        )
        
        # Attach final verdicts and agent findings back to opportunities JSON
        for opp in opportunities:
            opp_id = opp.opportunity_id
            if opp_id in agent_verdicts:
                opp.verdict = agent_verdicts[opp_id].get("evidence_judge", {}).get("verdict", "pending")
                opp.agent_verdicts = agent_verdicts[opp_id]
        storage_service.save_job_artifact(job_id, "opportunities.json", [o.model_dump() for o in opportunities])
        storage_service.add_completed_stage(job_id, "agent_evaluation")

        # ---- Stage 11: Report Generation ----
        storage_service.update_job_status(job_id, "processing", "report_generation")
        report_service.generate_report(job_id)
        storage_service.add_completed_stage(job_id, "report_generation")

        # Finalize
        storage_service.update_job_status(job_id, "completed", "")
        logger.info(f"Background pipeline run completed successfully for job: {job_id}")
        
    except Exception as e:
        error_msg = str(e)
        logger.error(f"Pipeline task error on job {job_id}: {error_msg}")
        logger.error(traceback.format_exc())
        storage_service.update_job_status(job_id, "failed", "", error=error_msg)


@router.post("/analyze/{job_id}")
async def start_analysis(job_id: str, request: AnalysisRequest, background_tasks: BackgroundTasks):
    if not storage_service.job_exists(job_id):
        raise HTTPException(status_code=404, detail=f"Job {job_id} not found.")
        
    metadata = storage_service.load_job_metadata(job_id)
    if metadata.status == "processing":
        raise HTTPException(status_code=409, detail="Analysis is already running for this job.")
        
    # Kick off background task
    background_tasks.add_task(run_pipeline_task, job_id, request)
    return {"job_id": job_id, "status": "processing", "message": "Discovery pipeline scheduled."}


@router.get("/jobs")
async def list_jobs():
    try:
        job_ids = storage_service.list_jobs()
        jobs = []
        for job_id in job_ids:
            try:
                metadata = storage_service.load_job_metadata(job_id)
                completed = len(metadata.stages_completed)
                total_stages = len(PIPELINE_STAGES)
                progress_pct = (completed / total_stages) * 100 if total_stages > 0 else 0.0
                if metadata.status == "completed":
                    progress_pct = 100.0
                jobs.append({
                    "job_id": job_id,
                    "status": metadata.status,
                    "current_stage": metadata.current_stage,
                    "stages_completed": metadata.stages_completed,
                    "progress_percent": round(progress_pct, 1),
                    "error": metadata.error,
                    "created_at": metadata.created_at,
                    "filename": metadata.original_filename,
                    "row_count": metadata.row_count
                })
            except Exception as e:
                logger.warning(f"Failed to load job {job_id} metadata: {e}")
                jobs.append({
                    "job_id": job_id,
                    "status": "failed",
                    "current_stage": "",
                    "stages_completed": [],
                    "progress_percent": 0.0,
                    "error": f"Metadata load error: {str(e)}",
                    "created_at": "",
                    "filename": "Unknown",
                    "row_count": 0
                })
        return {"jobs": jobs}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to list jobs: {str(e)}")


@router.get("/jobs/{job_id}", response_model=AnalysisStatus)
async def get_job_status(job_id: str):
    if not storage_service.job_exists(job_id):
        raise HTTPException(status_code=404, detail=f"Job {job_id} not found.")
        
    try:
        metadata = storage_service.load_job_metadata(job_id)
        
        # Calculate progress percentage
        completed = len(metadata.stages_completed)
        total_stages = len(PIPELINE_STAGES)
        progress_pct = (completed / total_stages) * 100 if total_stages > 0 else 0.0
        if metadata.status == "completed":
            progress_pct = 100.0
            
        return AnalysisStatus(
            job_id=job_id,
            status=metadata.status,
            current_stage=metadata.current_stage,
            stages_completed=metadata.stages_completed,
            progress_percent=round(progress_pct, 1),
            error=metadata.error
        )
    except Exception as e:
        logger.error(f"Error loading job {job_id} status: {e}")
        return AnalysisStatus(
            job_id=job_id,
            status="failed",
            current_stage="",
            stages_completed=[],
            progress_percent=0.0,
            error=f"Error loading metadata: {str(e)}"
        )
