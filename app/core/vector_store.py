import asyncio
import logging
import os
import pickle
import time
from pathlib import Path
from typing import (Any, Callable, Dict, List, Optional,
                    Tuple, TypeVar)
from dataclasses import dataclass, field
import numpy as np

from app.config import settings

logger = logging.getLogger("7963.vector_store")

T = TypeVar("T")


@dataclass
class VectorRecord:
    id: str
    vector: np.ndarray
    metadata: Dict[str, Any] = field(default_factory=dict)
    created_at: float = field(default_factory=time.time)


class FAISSVectorStore:
    def __init__(self):
        self._index = None
        self._id_map: Dict[str, int] = {}
        self._reverse_id_map: Dict[int, str] = {}
        self._metadata: Dict[str, Dict] = {}
        self._dimension = settings.vector_dimension
        self._next_id = 0
        self._index_path = os.path.join(
            settings.vector_store_abspath, "faiss.index"
        )
        self._metadata_path = os.path.join(
            settings.vector_store_abspath, "metadata.pkl"
        )
        self._initialized = False
        self._stats = {
            "vectors": 0, "searches": 0, "avg_search_ms": 0.0
        }
        self._total_search_time: float = 0.0

    async def initialize(self):
        import faiss

        os.makedirs(settings.vector_store_abspath, exist_ok=True)

        if os.path.exists(self._index_path) and os.path.exists(self._metadata_path):
            try:
                self._index = faiss.read_index(self._index_path)
                with open(self._metadata_path, "rb") as f:
                    meta = pickle.load(f)
                    self._id_map = meta["id_map"]
                    self._reverse_id_map = {
                        v: k for k, v in self._id_map.items()
                    }
                    self._metadata = meta["metadata"]
                    self._next_id = meta["next_id"]
                logger.info(
                    f"Vector store loaded: {self._index.ntotal} vectors"
                )
            except Exception as e:
                logger.error(f"Vector store load error: {e}")
                await self._create_new_index()
        else:
            await self._create_new_index()

        self._initialized = True

    async def _create_new_index(self):
        import faiss

        if settings.vector_index_type == "IVF_FLAT":
            quantizer = faiss.IndexFlatIP(self._dimension)
            self._index = faiss.IndexIVFFlat(
                quantizer, self._dimension,
                settings.vector_nlist,
                faiss.METRIC_INNER_PRODUCT
            )
            self._index.train(np.random.randn(1000, self._dimension).astype(np.float32))
        elif settings.vector_index_type == "HNSW":
            self._index = faiss.IndexHNSWFlat(
                self._dimension,
                32
            )
            self._index.hnsw.efConstruction = 200
        elif settings.vector_index_type == "Flat":
            self._index = faiss.IndexFlatIP(self._dimension)
        else:
            self._index = faiss.IndexFlatIP(self._dimension)

        if not self._index.is_trained and settings.vector_index_type.startswith("IVF"):
            self._index.train(np.random.randn(1000, self._dimension).astype(np.float32))

        logger.info(f"Created FAISS index: {settings.vector_index_type}")

    async def shutdown(self):
        await self.save()

    async def save(self):
        if self._index is None:
            return
        try:
            import faiss
            faiss.write_index(self._index, self._index_path)
            with open(self._metadata_path, "wb") as f:
                pickle.dump({
                    "id_map": self._id_map,
                    "metadata": self._metadata,
                    "next_id": self._next_id,
                }, f, protocol=pickle.HIGHEST_PROTOCOL)
            logger.debug(f"Vector store saved: {self._index.ntotal} vectors")
        except Exception as e:
            logger.error(f"Vector store save error: {e}")

    async def add_vector(self, record_id: str, vector: List[float],
                          metadata: Optional[Dict] = None):
        if not self._initialized:
            await self.initialize()

        vec = np.array([vector], dtype=np.float32)
        if not self._index.is_trained:
            self._index.train(vec)

        idx = self._next_id
        self._next_id += 1

        self._index.add_with_ids(vec, np.array([idx], dtype=np.int64))
        self._id_map[record_id] = idx
        self._reverse_id_map[idx] = record_id
        self._metadata[record_id] = metadata or {}
        self._stats["vectors"] = self._index.ntotal

    async def add_vectors_batch(self, records: List[VectorRecord]):
        if not records:
            return
        if not self._initialized:
            await self.initialize()

        vectors = []
        ids = []
        for record in records:
            vectors.append(record.vector)
            idx = self._next_id
            self._next_id += 1
            ids.append(idx)
            self._id_map[record.id] = idx
            self._reverse_id_map[idx] = record.id
            self._metadata[record.id] = record.metadata

        vec_array = np.array(vectors, dtype=np.float32)
        id_array = np.array(ids, dtype=np.int64)

        if not self._index.is_trained:
            self._index.train(vec_array)

        self._index.add_with_ids(vec_array, id_array)
        self._stats["vectors"] = self._index.ntotal

    async def search(self, query_vector: List[float],
                      top_k: int = 10,
                      nprobe: Optional[int] = None,
                      include_vectors: bool = False) -> List[Dict]:
        start = time.time()
        if not self._initialized:
            await self.initialize()

        if self._index.ntotal == 0:
            return []

        import faiss
        if nprobe:
            faiss.ParameterSpace().set_index_parameter(
                self._index, "nprobe", nprobe
            )

        query = np.array([query_vector], dtype=np.float32)
        distances, indices = self._index.search(query, top_k)

        results = []
        for dist, idx in zip(distances[0], indices[0]):
            if idx == -1:
                continue
            record_id = self._reverse_id_map.get(int(idx))
            if record_id:
                result = {
                    "id": record_id,
                    "score": float(dist),
                    "metadata": self._metadata.get(record_id, {}),
                }
                results.append(result)

        elapsed = (time.time() - start) * 1000
        self._stats["searches"] += 1
        self._total_search_time += elapsed
        self._stats["avg_search_ms"] = (
            self._total_search_time / self._stats["searches"]
        )

        return results

    async def remove_vector(self, record_id: str):
        if record_id in self._id_map:
            idx = self._id_map[record_id]
            self._index.remove_ids(np.array([idx], dtype=np.int64))
            del self._id_map[record_id]
            del self._reverse_id_map[idx]
            self._metadata.pop(record_id, None)
            self._stats["vectors"] = self._index.ntotal

    async def get_vector(self, record_id: str) -> Optional[np.ndarray]:
        idx = self._id_map.get(record_id)
        if idx is not None:
            import faiss
            vectors = self._index.reconstruct_n(idx, 1)
            if vectors is not None and len(vectors) > 0:
                return vectors[0]
        return None

    async def count(self) -> int:
        return self._index.ntotal if self._index else 0

    async def get_stats(self) -> Dict:
        return {
            **self._stats,
            "dimension": self._dimension,
            "index_type": settings.vector_index_type,
        }

    async def clear(self):
        import faiss
        if settings.vector_index_type == "IVF_FLAT":
            quantizer = faiss.IndexFlatIP(self._dimension)
            self._index = faiss.IndexIVFFlat(
                quantizer, self._dimension,
                settings.vector_nlist,
                faiss.METRIC_INNER_PRODUCT
            )
        else:
            self._index = faiss.IndexFlatIP(self._dimension)
        self._id_map.clear()
        self._reverse_id_map.clear()
        self._metadata.clear()
        self._next_id = 0
        self._stats["vectors"] = 0


class EmbeddingService:
    def __init__(self):
        self._model = None
        self._model_name = settings.embedding_model
        self._initialized = False

    async def initialize(self):
        try:
            from sentence_transformers import SentenceTransformer
            self._model = SentenceTransformer(self._model_name)
            self._initialized = True
            logger.info(f"Embedding model loaded: {self._model_name}")
        except Exception as e:
            logger.error(f"Embedding model load error: {e}")

    async def encode(self, texts: List[str]) -> np.ndarray:
        if not self._initialized:
            await self.initialize()

        loop = asyncio.get_event_loop()
        embeddings = await loop.run_in_executor(
            None,
            lambda: self._model.encode(
                texts,
                batch_size=settings.embedding_batch_size,
                show_progress_bar=False,
                normalize_embeddings=True,
            )
        )
        return embeddings

    async def encode_single(self, text: str) -> List[float]:
        embeddings = await self.encode([text])
        return embeddings[0].tolist()

    async def shutdown(self):
        self._model = None


vector_store = FAISSVectorStore()
embedding_service = EmbeddingService()
