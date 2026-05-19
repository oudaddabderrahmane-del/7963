import json
from celery import shared_task
from common_pkg.database.session import async_session_maker
from common_pkg.ai.optimizer import ai_queue


@shared_task
def batch_embedding_task(items_json: str) -> str:
    items = json.loads(items_json)
    import asyncio
    results = asyncio.run(_process_batch(items))
    return json.dumps(results)


async def _process_batch(items: list[dict]) -> list[dict]:
    from app.services.ai_core import AIService
    ai = AIService()
    results = []
    for item in items:
        text = item.get("text", "")
        emb = ai.get_embedding(text)
        results.append({"id": item.get("id"), "embedding": emb})
    return results


@shared_task
def recompute_virality_scores():
    import asyncio
    asyncio.run(_recompute_virality_async())


async def _recompute_virality_async():
    async with async_session_maker() as db:
        from sqlalchemy import text as sa_text
        from app.config import settings
        import redis.asyncio as aioredis
        r = await aioredis.from_url(settings.REDIS_URL, decode_responses=True)
        content_ids = await db.execute(sa_text("SELECT id FROM content WHERE is_active = true ORDER BY created_at DESC LIMIT 200"))
        from app.services.virality_predictor import virality_predictor
        for row in content_ids.fetchall():
            cid = row[0]
            result = await virality_predictor.analyze_content_virality(db, cid)
            await db.execute(
                sa_text("UPDATE content_vectors SET virality_score = :score WHERE content_id = :cid"),
                {"score": result["viral_score"], "cid": cid},
            )
            if result["is_viral"]:
                await r.publish("viral_content", json.dumps({"content_id": cid, "score": result["viral_score"]}))
        await db.commit()
        await r.close()
