import pandas as pd
from typing import Dict, Any
from app.utils.text_utils import clean_text, meets_min_length
from app.services.file_storage_service import storage_service


class PreprocessingService:
    def preprocess(self, job_id: str, text_column: str, df: pd.DataFrame) -> pd.DataFrame:
        df = df.copy()
        
        # 1. Clean column names to prevent issues
        df.columns = [col.strip() for col in df.columns]
        
        # 2. Add row_id if not present
        if 'row_id' not in df.columns:
            df['row_id'] = [f"row_{i:06d}" for i in range(1, len(df) + 1)]
            
        # 3. Drop rows with null text
        df = df.dropna(subset=[text_column])
        df = df[df[text_column].astype(str).str.strip() != ""]
        
        # 4. Clean text
        df['cleaned_text'] = df[text_column].astype(str).apply(clean_text)
        
        # 5. Remove duplicates based on cleaned_text
        df = df.drop_duplicates(subset=['cleaned_text'])
        
        # 6. Minimum text length filter (e.g., 10 characters)
        df = df[df['cleaned_text'].apply(lambda t: meets_min_length(t, 10))]
        
        # Reset index
        df = df.reset_index(drop=True)
        
        # Save to job directory
        storage_service.save_job_artifact(job_id, "cleaned.csv", df)
        
        return df

    def get_dataset_stats(self, df: pd.DataFrame, text_column: str) -> Dict[str, Any]:
        if df.empty:
            return {
                "row_count": 0,
                "null_count": 0,
                "duplicate_count": 0,
                "avg_text_length": 0.0,
                "min_text_length": 0,
                "max_text_length": 0
            }
            
        # Stats on raw text (assuming we got the raw input df here)
        row_count = len(df)
        null_count = int(df[text_column].isna().sum())
        
        # Duplicate count proxy
        text_series = df[text_column].dropna().astype(str).str.strip()
        duplicate_count = int(text_series.duplicated().sum())
        
        lengths = text_series.apply(len)
        avg_text_length = float(lengths.mean()) if not lengths.empty else 0.0
        min_text_length = int(lengths.min()) if not lengths.empty else 0
        max_text_length = int(lengths.max()) if not lengths.empty else 0
        
        return {
            "row_count": row_count,
            "null_count": null_count,
            "duplicate_count": duplicate_count,
            "avg_text_length": round(avg_text_length, 2),
            "min_text_length": min_text_length,
            "max_text_length": max_text_length
        }


preprocessing_service = PreprocessingService()
