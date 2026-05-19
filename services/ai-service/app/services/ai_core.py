import numpy as np
import faiss


class AIService:
    def __init__(self):
        self.model_name = "all-MiniLM-L6-v2"
        self.dimension = 384
        self.index = faiss.IndexFlatIP(self.dimension)
        self.model = None
        self._load_model()

    def _load_model(self):
        try:
            from sentence_transformers import SentenceTransformer
            self.model = SentenceTransformer(self.model_name)
        except ImportError:
            self.model = None

    def get_embedding(self, text: str) -> list[float]:
        if self.model:
            emb = self.model.encode(text, normalize_embeddings=True)
        else:
            emb = np.random.randn(self.dimension).astype(np.float32)
            emb = emb / np.linalg.norm(emb)
        vector = emb.astype(np.float32).tolist()
        return vector

    def compute_similarity(self, embedding1: list[float], embedding2: list[float]) -> float:
        a = np.array(embedding1, dtype=np.float32)
        b = np.array(embedding2, dtype=np.float32)
        dot = float(np.dot(a, b))
        norm = float(np.linalg.norm(a) * np.linalg.norm(b))
        if norm == 0:
            return 0.0
        return max(0.0, min(1.0, dot / norm))

    def classify_text(self, text: str, categories: list[str]) -> dict[str, float]:
        text_emb = np.array(self.get_embedding(text), dtype=np.float32)
        cat_embs = np.array([self.get_embedding(cat) for cat in categories], dtype=np.float32)
        text_norm = text_emb / np.linalg.norm(text_emb)
        cat_norms = cat_embs / np.linalg.norm(cat_embs, axis=1, keepdims=True)
        scores = np.dot(cat_norms, text_norm)
        scores = np.clip(scores, 0, 1)
        return {cat: float(score) for cat, score in zip(categories, scores)}

    def get_model_info(self) -> dict:
        return {
            "model_name": self.model_name,
            "dimension": self.dimension,
            "index_size": self.index.ntotal,
            "model_loaded": self.model is not None,
            "status": "ready" if self.model is not None else "fallback",
        }
