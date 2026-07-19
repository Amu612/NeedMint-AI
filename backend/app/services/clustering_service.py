import logging
import numpy as np
from typing import List
from sklearn.cluster import KMeans, DBSCAN
from sklearn.metrics import silhouette_score
from sklearn.feature_extraction.text import TfidfVectorizer
from app.models.schemas import ClusterResult

logger = logging.getLogger("needmint")


class ClusteringService:
    def cluster(self, embeddings: np.ndarray, texts: list[str], signal_ids: list[str]) -> List[ClusterResult]:
        n_samples = len(texts)
        if n_samples < 3:
            # Not enough samples to cluster, create a single cluster
            return [
                ClusterResult(
                    cluster_id=0,
                    label="All Problems",
                    keywords=self._extract_keywords(texts, 5),
                    size=n_samples,
                    coherence_score=1.0,
                    representative_texts=texts[:5],
                    signal_ids=signal_ids
                )
            ]

        # 1. Determine optimal K using Silhouette Score
        max_k = min(int(np.sqrt(n_samples)) + 1, 15)
        min_k = 2
        
        if max_k <= min_k:
            max_k = min_k + 1

        best_score = -2.0
        best_k = 2
        best_labels = None

        for k in range(min_k, max_k):
            try:
                # Run KMeans
                kmeans = KMeans(n_clusters=k, random_state=42, n_init=10)
                labels = kmeans.fit_predict(embeddings)
                
                # Verify we have more than 1 class
                if len(np.unique(labels)) > 1:
                    score = float(silhouette_score(embeddings, labels))
                    if score > best_score:
                        best_score = score
                        best_k = k
                        best_labels = labels
            except Exception as e:
                logger.warning(f"KMeans failed for k={k}: {e}")

        # If KMeans auto-k search failed, fallback to default K=3
        if best_labels is None:
            try:
                kmeans = KMeans(n_clusters=min(3, n_samples), random_state=42, n_init=10)
                best_labels = kmeans.fit_predict(embeddings)
                best_k = len(np.unique(best_labels))
            except Exception:
                best_labels = np.zeros(n_samples, dtype=int)
                best_k = 1

        # 2. Build cluster results
        clusters = []
        unique_labels = np.unique(best_labels)
        
        for cid in unique_labels:
            if cid == -1:
                # DBSCAN noise indicator
                continue
                
            mask = (best_labels == cid)
            cluster_texts = [texts[i] for i, m in enumerate(mask) if m]
            cluster_signal_ids = [signal_ids[i] for i, m in enumerate(mask) if m]
            cluster_embeddings = embeddings[mask]
            
            # Keywords using TF-IDF
            keywords = self._extract_keywords(cluster_texts, 8)
            
            # Label
            label = f"Demand Cluster {cid}: " + ", ".join(keywords[:3])
            
            # Compute coherence (average cosine similarity to centroid)
            coherence = self._calculate_coherence(cluster_embeddings)
            
            # Select representative texts (closest to centroid)
            rep_texts = self._select_representative_texts(cluster_texts, cluster_embeddings)
            
            clusters.append(
                ClusterResult(
                    cluster_id=int(cid),
                    label=label,
                    keywords=keywords,
                    size=len(cluster_texts),
                    coherence_score=round(float(coherence), 2),
                    representative_texts=rep_texts[:5],
                    signal_ids=cluster_signal_ids
                )
            )
            
        return clusters

    def _extract_keywords(self, texts: list[str], top_n: int = 8) -> list[str]:
        if not texts:
            return []
        try:
            # Setup TF-IDF
            vectorizer = TfidfVectorizer(
                max_features=50, 
                stop_words='english',
                token_pattern=r'(?u)\b[a-zA-Z]{3,}\b' # only words >= 3 chars
            )
            tfidf = vectorizer.fit_transform(texts)
            scores = np.asarray(tfidf.mean(axis=0)).flatten()
            words = vectorizer.get_feature_names_out()
            
            # Sort words by tfidf average score
            top_indices = scores.argsort()[-top_n:][::-1]
            return [str(words[i]) for i in top_indices]
        except Exception:
            # Fallback simple split count
            from collections import Counter
            all_words = []
            for t in texts:
                all_words.extend([w.lower() for w in t.split() if len(w) > 3])
            
            stopwords = {"with", "they", "that", "this", "from", "have", "about", "your", "them", "then", "some"}
            filtered = [w for w in all_words if w not in stopwords]
            counts = Counter(filtered)
            return [w for w, _ in counts.most_common(top_n)]

    def _calculate_coherence(self, embeddings: np.ndarray) -> float:
        if len(embeddings) <= 1:
            return 1.0
            
        centroid = embeddings.mean(axis=0)
        
        # Calculate cosine similarity to centroid
        centroid_norm = np.linalg.norm(centroid)
        if centroid_norm == 0:
            return 0.0
            
        similarities = []
        for emb in embeddings:
            emb_norm = np.linalg.norm(emb)
            if emb_norm > 0:
                sim = np.dot(emb, centroid) / (emb_norm * centroid_norm)
                similarities.append(sim)
            else:
                similarities.append(0.0)
                
        return float(np.mean(similarities))

    def _select_representative_texts(self, texts: list[str], embeddings: np.ndarray) -> list[str]:
        if not texts or len(texts) <= 5:
            return texts
            
        centroid = embeddings.mean(axis=0)
        centroid_norm = np.linalg.norm(centroid)
        if centroid_norm == 0:
            return texts[:5]
            
        distances = []
        for i, emb in enumerate(embeddings):
            emb_norm = np.linalg.norm(emb)
            if emb_norm > 0:
                sim = np.dot(emb, centroid) / (emb_norm * centroid_norm)
                # Maximize similarity -> minimize distance
                distances.append((1.0 - sim, texts[i]))
            else:
                distances.append((1.0, texts[i]))
                
        distances.sort(key=lambda x: x[0])
        return [text for _, text in distances[:5]]


clustering_service = ClusteringService()
