from common_pkg.app.ai.optimizer import ai_queue


async def batch_embedding_processor(batch: list[dict]) -> list[dict]:
    return [{"embedding": [0.0] * 384} for _ in batch]


async def start_ai_processor():
    await ai_queue.start(batch_embedding_processor)


async def stop_ai_processor():
    await ai_queue.stop()
