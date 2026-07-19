import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from typing import List, Dict, Any


class FeatureEngineer:
    def extract_text_features(self, texts: List[str]) -> Dict[str, List[float]]:
        text_lengths = [float(len(t)) for t in texts]
        word_counts = [float(len(t.split())) for t in texts]
        avg_word_length = [
            float(len(t) / len(t.split())) if len(t.split()) > 0 else 0.0
            for t in texts
        ]
        
        # Urgency proxy (exclamations, questions, caps)
        question_count = [float(t.count('?')) for t in texts]
        exclamation_count = [float(t.count('!')) for t in texts]
        
        return {
            "text_lengths": text_lengths,
            "word_counts": word_counts,
            "avg_word_length": avg_word_length,
            "question_count": question_count,
            "exclamation_count": exclamation_count
        }

    def build_tfidf_features(self, texts: List[str], max_features: int = 100) -> np.ndarray:
        if not texts:
            return np.zeros((0, max_features), dtype=np.float32)
            
        vectorizer = TfidfVectorizer(max_features=max_features, stop_words="english")
        try:
            tfidf_matrix = vectorizer.fit_transform(texts)
            return tfidf_matrix.toarray().astype(np.float32)
        except Exception:
            return np.zeros((len(texts), max_features), dtype=np.float32)

    def combine_features(self, embeddings: np.ndarray, text_features: Dict[str, List[float]]) -> np.ndarray:
        n_samples = len(embeddings)
        if n_samples == 0:
            return embeddings
            
        # Convert lists to columns
        features = []
        for name, vals in text_features.items():
            arr = np.array(vals, dtype=np.float32).reshape(-1, 1)
            # Normalize
            std = arr.std()
            if std > 0:
                arr = (arr - arr.mean()) / std
            features.append(arr)
            
        # Stack together
        extra_features = np.hstack(features)
        return np.hstack([embeddings, extra_features])


feature_engineer = FeatureEngineer()
