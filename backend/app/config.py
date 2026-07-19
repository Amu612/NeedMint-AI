from functools import lru_cache
from pathlib import Path
from typing import List
from pydantic_settings import BaseSettings, SettingsConfigDict
from pydantic import model_validator


class Settings(BaseSettings):
    demo_mode: bool = True
    watsonx_api_key: str = ""
    watsonx_project_id: str = ""
    watsonx_url: str = "https://us-south.ml.cloud.ibm.com"
    host: str = "0.0.0.0"
    port: int = 8000
    log_level: str = "info"
    cors_origins: str = "http://localhost:5173,http://localhost:3000"
    max_upload_size_mb: int = 50
    embedding_model: str = "all-MiniLM-L6-v2"

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore"
    )

    @model_validator(mode='after')
    def check_watsonx_creds(self) -> 'Settings':
        if not self.watsonx_api_key or not self.watsonx_project_id:
            self.demo_mode = True
        return self

    @property
    def cors_origin_list(self) -> List[str]:
        if not self.cors_origins:
            return []
        return [origin.strip() for origin in self.cors_origins.split(",") if origin.strip()]

    @property
    def max_upload_bytes(self) -> int:
        return self.max_upload_size_mb * 1024 * 1024

    @property
    def is_watsonx_configured(self) -> bool:
        return bool(self.watsonx_api_key and self.watsonx_project_id)

    @property
    def base_dir(self) -> Path:
        return Path(__file__).resolve().parent.parent

    @property
    def data_dir(self) -> Path:
        d = self.base_dir / "data"
        d.mkdir(parents=True, exist_ok=True)
        return d

    @property
    def storage_dir(self) -> Path:
        s = self.base_dir / "storage"
        s.mkdir(parents=True, exist_ok=True)
        return s

    @property
    def uploads_dir(self) -> Path:
        u = self.data_dir / "uploads"
        u.mkdir(parents=True, exist_ok=True)
        return u

    @property
    def raw_dir(self) -> Path:
        r = self.data_dir / "raw"
        r.mkdir(parents=True, exist_ok=True)
        return r

    @property
    def processed_dir(self) -> Path:
        p = self.data_dir / "processed"
        p.mkdir(parents=True, exist_ok=True)
        return p

    @property
    def jobs_dir(self) -> Path:
        j = self.storage_dir / "jobs"
        j.mkdir(parents=True, exist_ok=True)
        return j

    @property
    def results_dir(self) -> Path:
        r = self.storage_dir / "results"
        r.mkdir(parents=True, exist_ok=True)
        return r

    @property
    def reports_dir(self) -> Path:
        r = self.storage_dir / "reports"
        r.mkdir(parents=True, exist_ok=True)
        return r

    @property
    def vector_index_dir(self) -> Path:
        v = self.storage_dir / "vector_index"
        v.mkdir(parents=True, exist_ok=True)
        return v


@lru_cache()
def get_settings() -> Settings:
    return Settings()
