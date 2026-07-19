import logging
import numpy as np
from pathlib import Path
from app.config import get_settings

logger = logging.getLogger("needmint")


class EmbeddingService:
    def __init__(self) -> None:
        self.model = None
        self.dimension = 384
        self._loaded = False
        self._load_failed = False

    def _load_model(self) -> None:
        if self._loaded or self._load_failed:
            return
            
        try:
            from sentence_transformers import SentenceTransformer
            settings = get_settings()
            logger.info(f"Loading embedding model: {settings.embedding_model}...")
            self.model = SentenceTransformer(settings.embedding_model)
            self.dimension = self.model.get_sentence_embedding_dimension()
            self._loaded = True
            logger.info(f"Successfully loaded sentence-transformer model: {settings.embedding_model} (dim={self.dimension})")
        except Exception as e:
            logger.warning(f"Could not load sentence-transformers model: {e}. Falling back to deterministic pseudo-embeddings.")
            self._load_failed = True
            self.dimension = 384

    def encode(self, texts: list[str]) -> np.ndarray:
        self._load_model()
        
        if self._loaded and self.model:
            try:
                embeddings = self.model.encode(texts, batch_size=32, show_progress_bar=False)
                return np.array(embeddings, dtype=np.float32)
            except Exception as e:
                logger.error(f"Encoding failed: {e}. Using deterministic fallback.")
                
        return self._fallback_encode(texts)

    def _fallback_encode(self, texts: list[str]) -> np.ndarray:
        """Fallback deterministic pseudo-embeddings for development and testing."""
        embeddings = np.zeros((len(texts), self.dimension), dtype=np.float32)
        for i, text in enumerate(texts):
            words = text.lower().split()
            for j, word in enumerate(words[:self.dimension]):
                # Compute a simple deterministic hash-like value for a word
                hash_val = sum(ord(c) * (k + 1) for k, c in enumerate(word)) % 10000 / 10000.0
                embeddings[i][j % self.dimension] += hash_val
                
            # Normalize the vector to unit L2 norm
            norm = np.linalg.norm(embeddings[i])
            if norm > 0:
                embeddings[i] /= norm
            else:
                embeddings[i][0] = 1.0  # fallback unit vector
                
        return embeddings

    def save_embeddings(self, embeddings: np.ndarray, path: Path) -> None:
        np.save(str(path), embeddings)

    def load_embeddings(self, path: Path) -> np.ndarray:
        return np.load(str(path))


embedding_service = EmbeddingService()
