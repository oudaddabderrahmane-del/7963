import logging
from typing import Any, Optional
from uuid import UUID

from app.config import settings
from app.core.vector_store import vector_store, embedding_service

logger = logging.getLogger("7963.ai_service")


class AIService:
    def __init__(self):
        self._initialized = False

    async def initialize(self):
        if not self._initialized:
            await embedding_service.initialize()
            await vector_store.initialize()
            self._initialized = True
            logger.info("AI Service initialized")

    async def generate_embedding(self, text: str) -> list[float]:
        if not self._initialized:
            await self.initialize()
        return await embedding_service.embed(text)

    async def generate_embeddings_batch(self, texts: list[str]) -> list[list[float]]:
        if not self._initialized:
            await self.initialize()
        return await embedding_service.embed_batch(texts)

    async def index_item(self, item_type: str, item_id: str | UUID, text: str, metadata: dict[str, Any] | None = None):
        vec = await self.generate_embedding(text)
        key = f"{item_type}:{item_id}"
        await vector_store.add_vector(key, vec, metadata or {})

    async def remove_item(self, item_type: str, item_id: str | UUID):
        key = f"{item_type}:{item_id}"
        await vector_store.remove_vector(key)

    async def search_similar(self, query: str, top_k: int = 20) -> list[dict]:
        vec = await self.generate_embedding(query)
        results = await vector_store.search(vec, top_k=top_k)
        return [
            {
                "id": r.get("id"),
                "score": r.get("score", 0),
                "metadata": r.get("metadata", {}),
            }
            for r in results
        ]

    async def compute_similarity(self, text_a: str, text_b: str) -> float:
        vec_a = await self.generate_embedding(text_a)
        vec_b = await self.generate_embedding(text_b)
        import numpy as np
        a = np.array(vec_a)
        b = np.array(vec_b)
        norm = np.linalg.norm(a) * np.linalg.norm(b)
        if norm == 0:
            return 0.0
        return float(np.dot(a, b) / norm)


ai_service = AIService()
