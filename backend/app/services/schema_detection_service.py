import pandas as pd
from typing import Optional, List, Dict, Any
from app.models.schemas import SchemaDetection, ColumnMapping


class SchemaDetectionService:
    def detect_schema(self, df: pd.DataFrame) -> SchemaDetection:
        columns = list(df.columns)
        row_count = len(df)
        
        # 1. Detect Text Column (Mandatory)
        text_col = self._detect_text_column(df)
        
        # 2. Detect other optional columns
        timestamp_col = self._detect_timestamp_column(df, exclude=[text_col])
        rating_col = self._detect_rating_column(df, exclude=[text_col, timestamp_col])
        location_col = self._detect_location_column(df, exclude=[text_col, timestamp_col, rating_col])
        user_id_col = self._detect_user_id_column(df, exclude=[text_col, timestamp_col, rating_col, location_col])
        source_col = self._detect_source_column(df, exclude=[text_col, timestamp_col, rating_col, location_col, user_id_col])
        category_col = self._detect_category_column(df, exclude=[text_col, timestamp_col, rating_col, location_col, user_id_col, source_col])
        
        mapping = ColumnMapping(
            text_column=text_col,
            timestamp_column=timestamp_col,
            rating_column=rating_col,
            location_column=location_col,
            category_column=category_col,
            source_column=source_col,
            user_id_column=user_id_col
        )
        
        # Build column stats
        column_stats = {}
        for col in columns:
            col_type = str(df[col].dtype)
            missing = int(df[col].isna().sum())
            unique = int(df[col].nunique())
            column_stats[col] = {
                "type": col_type,
                "missing_pct": round((missing / row_count) * 100, 2) if row_count > 0 else 0.0,
                "unique_count": unique
            }
            
        # First 5 rows as sample dicts
        sample_df = df.head(5).fillna("")
        sample_rows = sample_df.to_dict(orient="records")
        
        return SchemaDetection(
            columns=columns,
            detected_mapping=mapping,
            row_count=row_count,
            sample_rows=sample_rows,
            column_stats=column_stats
        )

    def _detect_text_column(self, df: pd.DataFrame) -> str:
        # Find string/object columns
        str_cols = []
        for col in df.columns:
            # Check if type is object/string, or convert to string check
            non_null_vals = df[col].dropna()
            if non_null_vals.empty:
                continue
            if df[col].dtype == object or isinstance(non_null_vals.iloc[0], str):
                str_cols.append(col)
                
        if not str_cols:
            # Fallback to the first column in the dataset
            return str(df.columns[0])
            
        # Score columns based on average string length
        best_col = str_cols[0]
        max_avg_len = 0.0
        
        for col in str_cols:
            lengths = df[col].dropna().astype(str).apply(len)
            avg_len = lengths.mean() if not lengths.empty else 0.0
            
            # Prioritize columns with name matching keywords
            name_lower = col.lower()
            weight = 1.0
            if any(k in name_lower for k in ["text", "complaint", "review", "feedback", "body", "comment", "problem", "description"]):
                weight = 2.0
            if any(k in name_lower for k in ["id", "date", "rating", "score", "location", "city", "country", "source"]):
                weight = 0.1
                
            score = avg_len * weight
            if score > max_avg_len:
                max_avg_len = score
                best_col = col
                
        return best_col

    def _detect_timestamp_column(self, df: pd.DataFrame, exclude: List[str]) -> Optional[str]:
        for col in df.columns:
            if col in exclude:
                continue
                
            name_lower = col.lower()
            if any(k in name_lower for k in ["date", "time", "timestamp", "created", "updated"]):
                return col
                
            # If numeric, do not parse as date unless name implies it
            if pd.api.types.is_numeric_dtype(df[col]):
                continue
                
            # Try parsing a small sample
            sample = df[col].dropna().head(10)
            if sample.empty:
                continue
            try:
                pd.to_datetime(sample, errors='raise')
                return col
            except Exception:
                pass
        return None

    def _detect_rating_column(self, df: pd.DataFrame, exclude: List[str]) -> Optional[str]:
        for col in df.columns:
            if col in exclude:
                continue
                
            name_lower = col.lower()
            if any(k in name_lower for k in ["rating", "score", "stars", "value"]):
                return col
                
            # Skip ID-like columns
            if any(k in name_lower for k in ["id", "uid", "index"]):
                continue
                
            # If numeric and values mostly in 1-5 or 1-10
            if pd.api.types.is_numeric_dtype(df[col]):
                vals = df[col].dropna()
                if not vals.empty:
                    if vals.min() >= 0 and vals.max() <= 10:
                        return col
        return None

    def _detect_location_column(self, df: pd.DataFrame, exclude: List[str]) -> Optional[str]:
        for col in df.columns:
            if col in exclude:
                continue
            name_lower = col.lower()
            if any(k in name_lower for k in ["location", "city", "state", "country", "region", "geo", "address", "latitude", "longitude"]):
                return col
        return None

    def _detect_category_column(self, df: pd.DataFrame, exclude: List[str]) -> Optional[str]:
        for col in df.columns:
            if col in exclude:
                continue
            name_lower = col.lower()
            if any(k in name_lower for k in ["category", "topic", "tag", "label", "industry", "segment"]):
                return col
                
            # Fallback: Low cardinality string column
            non_null = df[col].dropna()
            if non_null.empty:
                continue
            if (df[col].dtype == object or isinstance(non_null.iloc[0], str)):
                unique = df[col].nunique()
                if 1 < unique < 30:
                    return col
        return None

    def _detect_source_column(self, df: pd.DataFrame, exclude: List[str]) -> Optional[str]:
        for col in df.columns:
            if col in exclude:
                continue
            name_lower = col.lower()
            if any(k in name_lower for k in ["source", "channel", "medium", "platform", "origin", "site"]):
                return col
        return None

    def _detect_user_id_column(self, df: pd.DataFrame, exclude: List[str]) -> Optional[str]:
        for col in df.columns:
            if col in exclude:
                continue
            name_lower = col.lower()
            if any(k in name_lower for k in ["user", "customer", "uid", "email", "author", "profile", "client", "userid"]):
                return col
        return None


schema_detection_service = SchemaDetectionService()
