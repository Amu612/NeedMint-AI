import logging
import numpy as np
from sklearn.ensemble import IsolationForest
from typing import List, Dict, Any

logger = logging.getLogger("needmint")


class AnomalyPipeline:
    def detect_anomalies(self, embeddings: np.ndarray, signal_ids: List[str], contamination: float = 0.08) -> List[Dict[str, Any]]:
        n_samples = len(embeddings)
        if n_samples < 5:
            # Too few samples for IsolationForest to fit properly
            return []
            
        try:
            # Set contamination bounded
            cont = min(0.2, max(0.01, contamination))
            
            # Train Isolation Forest
            clf = IsolationForest(
                contamination=cont,
                random_state=42,
                n_estimators=100
            )
            
            # -1 for anomaly, 1 for normal
            preds = clf.fit_predict(embeddings)
            
            # Higher anomaly score represents higher degree of anomaly (raw scores are negative)
            raw_scores = clf.score_samples(embeddings)
            
            # Min-max scale scores between 0 and 1 (where 1 is highly anomalous)
            min_s, max_s = raw_scores.min(), raw_scores.max()
            span = max_s - min_s
            
            anomalies = []
            for i, (pred, score) in enumerate(zip(preds, raw_scores)):
                if pred == -1:
                    normalized_score = 1.0 - ((score - min_s) / span) if span > 0 else 0.5
                    anomalies.append({
                        "signal_id": signal_ids[i],
                        "anomaly_score": round(float(normalized_score), 3),
                        "is_anomaly": True
                    })
            
            logger.info(f"Anomaly pipeline: detected {len(anomalies)} anomalous/emerging signals out of {n_samples}.")
            return anomalies
            
        except Exception as e:
            logger.error(f"Anomaly detection failed: {e}")
            return []


anomaly_pipeline = AnomalyPipeline()
