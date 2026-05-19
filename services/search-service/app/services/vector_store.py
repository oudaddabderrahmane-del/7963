import os
import pickle
import numpy as np

try:
    import faiss
    FAISS_AVAILABLE = True
except ImportError:
    FAISS_AVAILABLE = False

try:
    from sentence_transformers import SentenceTransformer
    _model = SentenceTransformer("all-MiniLM-L6-v2")
    MODEL_AVAILABLE = True
except Exception:
    _model = None
    MODEL_AVAILABLE = False


class VectorStore:
    def __init__(self, dimension: int = 384):
        self.dimension = dimension
        self.index_map: dict[int, str] = {}
        self._next_id = 0
        if FAISS_AVAILABLE:
            self.index = faiss.IndexFlatIP(dimension)
        else:
            self.index = None

    def add_embedding(self, id: str, embedding: list[float]) -> None:
        if self.index is None:
            return
        vec = np.array([embedding], dtype=np.float32)
        if faiss and not self.index.is_trained:
            self.index.train(vec)
        faiss_id = self._next_id
        self.index_map[faiss_id] = id
        self._next_id += 1
        self.index.add(vec)

    def search(self, query_embedding: list[float], k: int = 10) -> tuple[list[str], list[float]]:
        if self.index is None or self.index.ntotal == 0:
            return [], []
        vec = np.array([query_embedding], dtype=np.float32)
        distances, indices = self.index.search(vec, min(k, self.index.ntotal))
        ids = [self.index_map[idx] for idx in indices[0] if idx in self.index_map]
        scores = [float(distances[0][i]) for i in range(len(indices[0])) if indices[0][i] in self.index_map]
        return ids, scores

    def save(self, path: str) -> None:
        if self.index is None:
            return
        os.makedirs(os.path.dirname(path), exist_ok=True)
        faiss.write_index(self.index, f"{path}.faiss")
        with open(f"{path}.map", "wb") as f:
            pickle.dump({"index_map": self.index_map, "next_id": self._next_id}, f)

    def load(self, path: str) -> None:
        if not FAISS_AVAILABLE:
            return
        if os.path.exists(f"{path}.faiss"):
            self.index = faiss.read_index(f"{path}.faiss")
        if os.path.exists(f"{path}.map"):
            with open(f"{path}.map", "rb") as f:
                data = pickle.load(f)
                self.index_map = data["index_map"]
                self._next_id = data["next_id"]

    @staticmethod
    def get_embedding(text: str) -> list[float]:
        if not MODEL_AVAILABLE or _model is None:
            return [0.0] * 384
        emb = _model.encode(text, normalize_embeddings=True)
        return emb.tolist()
