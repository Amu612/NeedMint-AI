import pandas as pd
from pathlib import Path
from typing import List, Any
from app.config import get_settings
from app.core.exceptions import NotFoundError, StorageError
from app.models.schemas import JobMetadata
from app.utils.json_utils import safe_json_dump, safe_json_load


class FileStorageService:
    def __init__(self) -> None:
        self.settings = get_settings()
        self.settings.jobs_dir.mkdir(parents=True, exist_ok=True)

    def create_job_directory(self, job_id: str) -> Path:
        job_dir = self.settings.jobs_dir / job_id
        job_dir.mkdir(parents=True, exist_ok=True)
        return job_dir

    def save_job_metadata(self, job_id: str, metadata: JobMetadata) -> None:
        job_dir = self.create_job_directory(job_id)
        metadata_file = job_dir / "metadata.json"
        safe_json_dump(metadata.model_dump(), metadata_file)

    def load_job_metadata(self, job_id: str) -> JobMetadata:
        metadata_file = self.settings.jobs_dir / job_id / "metadata.json"
        if not metadata_file.exists():
            raise NotFoundError(f"Job metadata for {job_id} not found.")
        data = safe_json_load(metadata_file)
        return JobMetadata(**data)

    def update_job_status(self, job_id: str, status: str, current_stage: str = "", error: str = None) -> None:
        metadata = self.load_job_metadata(job_id)
        metadata.status = status
        if current_stage:
            metadata.current_stage = current_stage
        if error:
            metadata.error = error
        self.save_job_metadata(job_id, metadata)

    def add_completed_stage(self, job_id: str, stage: str) -> None:
        metadata = self.load_job_metadata(job_id)
        if stage not in metadata.stages_completed:
            metadata.stages_completed.append(stage)
        self.save_job_metadata(job_id, metadata)

    def save_job_artifact(self, job_id: str, filename: str, data: Any) -> None:
        job_dir = self.create_job_directory(job_id)
        filepath = job_dir / filename
        
        if isinstance(data, pd.DataFrame):
            data.to_csv(filepath, index=False)
        elif isinstance(data, (dict, list)):
            safe_json_dump(data, filepath)
        elif isinstance(data, str):
            filepath.write_text(data, encoding="utf-8")
        else:
            raise StorageError(f"Unsupported artifact data type: {type(data)}")

    def load_job_artifact(self, job_id: str, filename: str) -> Any:
        job_dir = self.settings.jobs_dir / job_id
        filepath = job_dir / filename
        if not filepath.exists():
            raise NotFoundError(f"Artifact {filename} for job {job_id} not found.")
            
        suffix = filepath.suffix.lower()
        if suffix == ".json":
            return safe_json_load(filepath)
        elif suffix == ".csv":
            return pd.read_csv(filepath)
        else:
            return filepath.read_text(encoding="utf-8")

    def get_job_dir(self, job_id: str) -> Path:
        job_dir = self.settings.jobs_dir / job_id
        if not job_dir.exists():
            raise NotFoundError(f"Job directory for {job_id} not found.")
        return job_dir

    def list_jobs(self) -> List[str]:
        return [p.name for p in self.settings.jobs_dir.iterdir() if p.is_dir()]

    def job_exists(self, job_id: str) -> bool:
        return (self.settings.jobs_dir / job_id).exists()


storage_service = FileStorageService()
