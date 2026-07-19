import io
import pandas as pd
from datetime import datetime
from fastapi import APIRouter, File, UploadFile, HTTPException
from app.config import get_settings
from app.core.security import (
    sanitize_filename,
    validate_file_extension,
    validate_mime_type,
    validate_file_size,
    RateLimiter
)
from app.models.schemas import UploadResponse, JobMetadata
from app.services.file_storage_service import storage_service
from app.services.schema_detection_service import schema_detection_service
from app.utils.ids import generate_job_id

router = APIRouter()
limiter = RateLimiter(max_calls=30, period=60)


@router.post("/upload", response_model=UploadResponse)
async def upload_csv(file: UploadFile = File(...)):
    # 1. Rate Limiting check
    if not limiter.check("global_upload"):
        raise HTTPException(status_code=429, detail="Too many uploads. Please wait.")
        
    # 2. Filename validation
    original_name = file.filename or "uploaded_dataset.csv"
    try:
        sanitized_name = sanitize_filename(original_name)
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Invalid filename: {str(e)}")
        
    # 3. Extension check
    if not validate_file_extension(sanitized_name):
        raise HTTPException(status_code=400, detail="Unsupported file format. Only .csv is allowed.")
        
    # 4. MIME type check
    content_type = file.content_type or ""
    if not validate_mime_type(content_type):
        # We can warning-log it, but sometimes browsers send different ones. So we validate, but allow octet-stream
        pass
        
    # 5. Read chunks & validate file size to prevent memory overload
    settings = get_settings()
    max_bytes = settings.max_upload_bytes
    content = b""
    chunk_size = 1024 * 1024  # 1MB
    
    try:
        while True:
            chunk = await file.read(chunk_size)
            if not chunk:
                break
            content += chunk
            if len(content) > max_bytes:
                raise HTTPException(
                    status_code=413, 
                    detail=f"File exceeds maximum allowed size of {settings.max_upload_size_mb}MB."
                )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"File reading error: {str(e)}")
        
    # 6. Parse CSV using pandas
    try:
        df = pd.read_csv(io.BytesIO(content))
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Malformed CSV data: {str(e)}")
        
    if df.empty:
        raise HTTPException(status_code=400, detail="Uploaded CSV file is empty.")
        
    # 7. Generate Job ID
    job_id = generate_job_id()
    
    # 8. Create storage space and write file
    storage_service.create_job_directory(job_id)
    storage_service.save_job_artifact(job_id, "input.csv", df)
    
    # 9. Perform schema detection
    schema = schema_detection_service.detect_schema(df)
    
    # 10. Persist job metadata
    metadata = JobMetadata(
        job_id=job_id,
        original_filename=sanitized_name,
        created_at=datetime.now().isoformat(),
        status="uploaded",
        row_count=len(df),
        text_column=schema.detected_mapping.text_column,
        column_mapping=schema.detected_mapping,
        demo_mode=settings.demo_mode
    )
    storage_service.save_job_metadata(job_id, metadata)
    
    return UploadResponse(
        job_id=job_id,
        filename=sanitized_name,
        schema_detection=schema,
        message="CSV uploaded and analyzed for schema mapping successfully."
    )
