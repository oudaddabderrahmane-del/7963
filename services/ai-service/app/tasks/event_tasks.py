import json
from datetime import datetime, timezone
from celery import shared_task
from common_pkg.database.session import async_session_maker
from app.services.identity_graph import IdentityGraphService
from app.services.ai_core import AIService


@shared_task
def process_interaction_event(event_data: str):
    data = json.loads(event_data)
    import asyncio
    asyncio.run(_process_event_async(data))


async def _process_event_async(data: dict):
    async with async_session_maker() as db:
        identity = IdentityGraphService()
        await identity.track_event(
            db,
            user_id=data["user_id"],
            event_type=data.get("action", "view"),
            event_data={
                "content_id": data.get("content_id"),
                "content_type": data.get("content_type"),
                "source": data.get("source", "api"),
                "session_id": data.get("session_id"),
                **data.get("metadata", {}),
            },
        )
        await db.commit()


@shared_task
def update_user_profile(user_id: str):
    import asyncio
    asyncio.run(_update_profile_async(user_id))


async def _update_profile_async(user_id: str):
    async with async_session_maker() as db:
        identity = IdentityGraphService()
        profile = await identity.build_user_profile(db, user_id)
        from app.models.ai_models import UserVector
        from sqlalchemy import select, text as sa_text
        result = await db.execute(
            sa_text("SELECT id FROM user_vectors WHERE user_id = :uid"),
            {"uid": user_id},
        )
        existing = result.scalar_one_or_none()
        if existing:
            await db.execute(
                sa_text("UPDATE user_vectors SET embedding = :emb, interests = :interests, last_updated = NOW() WHERE user_id = :uid"),
                {"emb": json.dumps(profile.get("interest_vector")), "interests": json.dumps({"interests": profile.get("preferred_categories")}), "uid": user_id},
            )
        else:
            await db.execute(
                sa_text("INSERT INTO user_vectors (user_id, embedding, interests, last_updated) VALUES (:uid, :emb, :interests, NOW())"),
                {"uid": user_id, "emb": json.dumps(profile.get("interest_vector")), "interests": json.dumps({"interests": profile.get("preferred_categories")})},
            )
        await db.commit()


@shared_task
def precompute_trending():
    import asyncio
    asyncio.run(_precompute_trending_async())


async def _precompute_trending_async():
    async with async_session_maker() as db:
        from app.services.virality_predictor import virality_predictor
        viral = await virality_predictor.get_viral_content(db, 50)
        from app.config import settings
        import redis.asyncio as aioredis
        r = await aioredis.from_url(settings.REDIS_URL, decode_responses=True)
        await r.setex("trending:viral", 300, json.dumps(viral, default=str))
        await r.close()
