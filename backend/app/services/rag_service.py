import logging
import numpy as np
from pathlib import Path
from typing import List, Tuple
from app.config import get_settings
from app.models.schemas import EvidenceItem, RAGResponse
from app.utils.json_utils import safe_json_dump, safe_json_load
from app.services.embedding_service import embedding_service
from app.services.watsonx_service import watsonx_service

logger = logging.getLogger("needmint")


class RAGService:
    def __init__(self) -> None:
        self.faiss_available = False
        try:
            import faiss
            self.faiss_available = True
            logger.info("FAISS is available for RAG search.")
        except ImportError:
            logger.info("FAISS is not available. Using fallback cosine similarity for RAG.")

    def build_index(self, embeddings: np.ndarray, texts: List[str], signal_ids: List[str], job_id: str) -> None:
        settings = get_settings()
        job_dir = settings.jobs_dir / job_id
        
        # Save raw embeddings and metadata
        np.save(str(job_dir / "embeddings.npy"), embeddings)
        metadata = {
            "texts": texts,
            "signal_ids": signal_ids
        }
        safe_json_dump(metadata, job_dir / "index_meta.json")
        
        if self.faiss_available:
            try:
                import faiss
                dimension = embeddings.shape[1]
                # IndexFlatL2 L2 distance index
                index = faiss.IndexFlatL2(dimension)
                index.add(embeddings.astype('float32'))
                faiss.write_index(index, str(job_dir / "faiss.index"))
                logger.info(f"Successfully built FAISS vector index for job {job_id}.")
            except Exception as e:
                logger.warning(f"Failed to build FAISS index: {e}. Falling back to numpy/cosine.")

    def query(self, job_id: str, question: str, top_k: int = 5) -> List[EvidenceItem]:
        settings = get_settings()
        job_dir = settings.jobs_dir / job_id
        
        meta_file = job_dir / "index_meta.json"
        embed_file = job_dir / "embeddings.npy"
        
        if not meta_file.exists() or not embed_file.exists():
            logger.warning(f"RAG files not found for job {job_id}")
            return []
            
        meta = safe_json_load(meta_file)
        texts = meta.get("texts", [])
        signal_ids = meta.get("signal_ids", [])
        embeddings = np.load(str(embed_file))
        
        if not texts:
            return []
            
        # Get query embedding
        query_vector = embedding_service.encode([question])[0]
        
        scores = []
        indices = []
        
        # Try FAISS search
        faiss_index_file = job_dir / "faiss.index"
        if self.faiss_available and faiss_index_file.exists():
            try:
                import faiss
                index = faiss.read_index(str(faiss_index_file))
                # query_vector shape: (1, dim)
                distances, ids = index.search(np.array([query_vector], dtype='float32'), min(top_k, len(texts)))
                
                # Convert L2 distance to a mock similarity score between 0 and 1
                for idx, dist in zip(ids[0], distances[0]):
                    if idx >= 0:
                        sim = float(1.0 / (1.0 + dist))
                        scores.append(sim)
                        indices.append(int(idx))
            except Exception as e:
                logger.warning(f"FAISS search failed: {e}. Falling back to cosine similarity.")
                scores, indices = self._cosine_fallback(query_vector, embeddings, top_k)
        else:
            scores, indices = self._cosine_fallback(query_vector, embeddings, top_k)

        # Build evidence items
        evidence = []
        for idx, score in zip(indices, scores):
            if idx < len(texts) and idx < len(signal_ids):
                evidence.append(
                    EvidenceItem(
                        signal_id=signal_ids[idx],
                        text=texts[idx],
                        similarity_score=round(score, 3),
                        evidence_type="supporting" if score > 0.3 else "weak"
                    )
                )
                
        return evidence

    def _cosine_fallback(self, query_vector: np.ndarray, embeddings: np.ndarray, top_k: int) -> Tuple[List[float], List[int]]:
        # Compute cosine similarity
        q_norm = np.linalg.norm(query_vector)
        if q_norm == 0:
            return [0.0] * min(top_k, len(embeddings)), list(range(min(top_k, len(embeddings))))
            
        sims = []
        for emb in embeddings:
            e_norm = np.linalg.norm(emb)
            if e_norm > 0:
                sims.append(np.dot(emb, query_vector) / (e_norm * q_norm))
            else:
                sims.append(0.0)
                
        sims = np.array(sims)
        # Get top-k indices
        top_indices = sims.argsort()[-top_k:][::-1]
        top_scores = sims[top_indices].tolist()
        
        return top_scores, top_indices.tolist()

    def answer_question(self, job_id: str, question: str, opportunity_id: str = "") -> RAGResponse:
        evidence = self.query(job_id, question, top_k=5)
        
        if not evidence:
            return RAGResponse(
                answer="No relevant evidence found in the dataset to answer this question.",
                evidence=[],
                limitations=["No indexed files found for job."]
            )
            
        limitations = []
        if get_settings().demo_mode:
            limitations.append("Running in DEMO_MODE. Generative answer is synthesized using templates and heuristics.")
        if not self.faiss_available:
            limitations.append("Using fallback cosine similarity index for retrieval.")

        # Generate answer using watsonx or fallbacks
        if watsonx_service.is_available() and not get_settings().demo_mode:
            try:
                # Prompt with evidence context
                context_str = "\n".join(f"- {item.text}" for item in evidence)
                prompt = f"""
You are an expert market analyst. Answer the user's question about a business opportunity based only on the evidence provided below.
If the evidence does not contain enough info, state that.

Evidence context:
{context_str}

Question: "{question}"

Answer:
"""
                answer = watsonx_service.generate_text(prompt)
                return RAGResponse(
                    answer=answer.strip(),
                    evidence=evidence,
                    limitations=limitations
                )
            except Exception as e:
                logger.warning(f"watsonx answer generation failed: {e}. Using rule fallback.")
                limitations.append(f"LLM generation failed: {e}")

        # Rule-based fallback answer
        top_text = evidence[0].text
        answer = f"Evidence shows recurring problems: \"{top_text}\". In total, {len(evidence)} related user complaints were retrieved (top matching score: {evidence[0].similarity_score:.2f})."
        
        return RAGResponse(
            answer=answer,
            evidence=evidence,
            limitations=limitations
        )


rag_service = RAGService()
