import logging
import pandas as pd
import numpy as np
from typing import List, Dict, Any, Optional
from app.models.schemas import ClusterResult

logger = logging.getLogger("needmint")


class TrendService:
    def analyze_trends(self, df: pd.DataFrame, signals: List[Dict[str, Any]], clusters: List[ClusterResult], timestamp_column: Optional[str] = None) -> Dict[str, Any]:
        if not timestamp_column or timestamp_column not in df.columns:
            logger.info("Trend analysis skipped: No timestamp column provided or present in data.")
            return {"available": False, "trends": {}}

        try:
            # Parse timestamps
            df = df.copy()
            df["_parsed_date"] = pd.to_datetime(df[timestamp_column], errors="coerce")
            df = df.dropna(subset=["_parsed_date"])
            
            if len(df) < 5:
                logger.info("Trend analysis skipped: Too few rows with valid date values.")
                return {"available": False, "trends": {}}
                
            # Create a lookup mapping from signal_id -> row_id -> timestamp
            signal_to_date = {}
            row_to_date = dict(zip(df["row_id"], df["_parsed_date"]))
            
            for sig in signals:
                sid = sig.get("signal_id")
                srid = sig.get("source_row_id")
                if sid and srid in row_to_date:
                    signal_to_date[sid] = row_to_date[srid]

            trends = {}
            for cluster in clusters:
                cid = str(cluster.cluster_id)
                cluster_dates = [signal_to_date[sid] for sid in cluster.signal_ids if sid in signal_to_date]
                
                if len(cluster_dates) < 3:
                    trends[cid] = {
                        "slope": 0.0,
                        "direction": "stable",
                        "data_points": len(cluster_dates),
                        "monthly_counts": []
                    }
                    continue

                # Aggregate by Month-Year
                dates_series = pd.Series(cluster_dates)
                monthly = dates_series.dt.to_period("M").value_counts().sort_index()
                
                if len(monthly) < 2:
                    trends[cid] = {
                        "slope": 0.0,
                        "direction": "stable",
                        "data_points": len(monthly),
                        "monthly_counts": monthly.values.tolist()
                    }
                    continue

                # Run regression slope
                x = np.arange(len(monthly), dtype=float)
                y = monthly.values.astype(float)
                
                # y = mx + c
                coeffs = np.polyfit(x, y, 1)
                slope = float(coeffs[0])
                
                # Classify trend direction
                if slope > 0.1:
                    direction = "growing"
                elif slope < -0.1:
                    direction = "declining"
                else:
                    direction = "stable"
                    
                trends[cid] = {
                    "slope": round(slope, 4),
                    "direction": direction,
                    "data_points": len(monthly),
                    "monthly_counts": y.tolist()
                }

            return {"available": True, "trends": trends}
            
        except Exception as e:
            logger.error(f"Trend analysis failed with exception: {e}")
            return {"available": False, "trends": {}}


trend_service = TrendService()
