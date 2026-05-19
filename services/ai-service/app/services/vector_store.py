import json
import numpy as np
import faiss


class VectorStoreManager:
    def __init__(self, dimension: int = 384):
        self.dimension = dimension
        self.index = faiss.IndexFlatIP(dimension)
        self.id_map: dict[int, str] = {}
        self.next_id = 0

    def add_vector(self, item_id: str, vector: list[float]):
        vec = np.array([vector], dtype=np.float32)
        faiss.normalize_L2(vec)
        self.index.add(vec)
        self.id_map[self.next_id] = item_id
        self.next_id += 1

    def search(self, query_vector: list[float], top_k: int = 20) -> list[dict]:
        vec = np.array([query_vector], dtype=np.float32)
        faiss.normalize_L2(vec)
        scores, indices = self.index.search(vec, top_k)
        results = []
        for score, idx in zip(scores[0], indices[0]):
            if idx >= 0 and idx in self.id_map:
                results.append({"item_id": self.id_map[idx], "score": float(score)})
        return results

    def remove_vector(self, item_id: str):
        to_remove = [k for k, v in self.id_map.items() if v == item_id]
        for k in to_remove:
            del self.id_map[k]

    def get_size(self) -> int:
        return self.index.ntotal

    def save(self, path: str):
        faiss.write_index(self.index, f"{path}.index")
        with open(f"{path}.map.json", "w") as f:
            json.dump({"id_map": self.id_map, "next_id": self.next_id}, f)

    def load(self, path: str):
        import os
        if os.path.exists(f"{path}.index"):
            self.index = faiss.read_index(f"{path}.index")
            with open(f"{path}.map.json") as f:
                data = json.load(f)
                self.id_map = {int(k): v for k, v in data["id_map"].items()}
                self.next_id = data["next_id"]


vector_store = VectorStoreManager()
