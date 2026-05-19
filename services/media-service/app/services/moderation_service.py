import asyncio
import json
from datetime import datetime

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import settings
from app.models.media import MediaFile
from app.models.moderation import ModerationResult, ModerationQueueItem
from app.services.storage_service import storage_service


async def moderate_video(media_id: str, media: MediaFile | None = None) -> ModerationResult:
    from app.models.media import MediaFile
    db = None

    nsfw_score = _detect_nsfw(media)
    violence_score = _detect_violence(media)
    spam_score = _detect_spam(media)
    toxicity_score = _detect_toxicity(media)

    overall = max(nsfw_score, violence_score, spam_score, toxicity_score)
    is_flagged = overall >= 0.6

    flags = []
    if nsfw_score >= 0.6:
        flags.append("nsfw")
    if violence_score >= 0.6:
        flags.append("violence")
    if spam_score >= 0.6:
        flags.append("spam")
    if toxicity_score >= 0.6:
        flags.append("toxicity")

    action = None
    if is_flagged:
        if overall >= 0.9:
            action = "block"
        elif overall >= 0.7:
            action = "review"
        else:
            action = "flag"

    return ModerationResult(
        media_id=media_id,
        model_version="vision-v2.1",
        nsfw_score=nsfw_score,
        violence_score=violence_score,
        spam_score=spam_score,
        toxicity_score=toxicity_score,
        overall_score=overall,
        is_flagged=is_flagged,
        flags=flags,
        details={
            "nsfw_factors": _get_nsfw_factors(media),
            "violence_factors": _get_violence_factors(media),
            "spam_factors": _get_spam_factors(media),
        },
        action=action,
    )


def _detect_nsfw(media: MediaFile | None) -> float:
    score = 0.0
    if media and media.metadata_json:
        title_lower = (media.title or "").lower()
        desc_lower = (media.description or "").lower()
        nsfw_keywords = ["nsfw", "18+", "adult", "explicit", "xxx", "porn"]
        for kw in nsfw_keywords:
            if kw in title_lower or kw in desc_lower:
                score += 0.3
    return min(score, 1.0)


def _detect_violence(media: MediaFile | None) -> float:
    score = 0.0
    if media and media.metadata_json:
        title_lower = (media.title or "").lower()
        desc_lower = (media.description or "").lower()
        violence_keywords = ["violence", "gore", "blood", "death", "kill", "attack", "fight", "war"]
        for kw in violence_keywords:
            if kw in title_lower or kw in desc_lower:
                score += 0.2
    return min(score, 1.0)


def _detect_spam(media: MediaFile | None) -> float:
    score = 0.0
    if media:
        title = media.title or ""
        desc = media.description or ""
        spam_patterns = [
            "buy now", "click here", "free money", "subscribe", "follow me",
            "check out my", "limited time", "act now", "discount", "promo",
        ]
        combined = (title + " " + desc).lower()
        for pat in spam_patterns:
            if pat in combined:
                score += 0.15
        if len(media.metadata_json or {}) > 50:
            score += 0.2
    return min(score, 1.0)


def _detect_toxicity(media: MediaFile | None) -> float:
    score = 0.0
    if media:
        title = media.title or ""
        desc = media.description or ""
        toxic_patterns = ["hate", "stupid", "idiot", "loser", "die", "kill yourself"]
        combined = (title + " " + desc).lower()
        for pat in toxic_patterns:
            if pat in combined:
                score += 0.2
    return min(score, 1.0)


def _get_nsfw_factors(media: MediaFile | None) -> list[str]:
    factors = []
    if media:
        title = (media.title or "").lower()
        if any(kw in title for kw in ["nsfw", "18+", "adult", "explicit"]):
            factors.append("Title contains explicit terms")
    return factors


def _get_violence_factors(media: MediaFile | None) -> list[str]:
    factors = []
    if media:
        title = (media.title or "").lower()
        if any(kw in title for kw in ["violence", "gore", "blood", "fight"]):
            factors.append("Title suggests violent content")
    return factors


def _get_spam_factors(media: MediaFile | None) -> list[str]:
    factors = []
    if media:
        desc = (media.description or "").lower()
        if any(pat in desc for pat in ["buy now", "click here", "free money"]):
            factors.append("Description contains spam patterns")
        if len(media.metadata_json or {}) > 50:
            factors.append("Abnormal metadata size")
    return factors


async def auto_moderate(db: AsyncSession, media_id: str) -> ModerationResult:
    result = await db.execute(select(MediaFile).where(MediaFile.id == media_id))
    media = result.scalar_one_or_none()
    if not media:
        raise ValueError("Media not found")

    mod_result = await moderate_video(media_id, media)

    db.add(mod_result)
    await db.flush()

    if mod_result.is_flagged:
        queue_item = ModerationQueueItem(
            media_id=media_id,
            media_type=media.media_type,
            reason=", ".join(mod_result.flags) if mod_result.flags else "Flagged by AI",
            score=mod_result.overall_score,
            status="pending",
        )
        db.add(queue_item)

    media.moderation_status = mod_result.action or "approved"

    if mod_result.action == "block":
        media.status = "blocked"

    await db.flush()
    return mod_result


async def get_moderation_queue(
    db: AsyncSession,
    status: str | None = None,
    limit: int = 50,
) -> list[ModerationQueueItem]:
    query = select(ModerationQueueItem)
    if status:
        query = query.where(ModerationQueueItem.status == status)
    query = query.order_by(ModerationQueueItem.score.desc()).limit(limit)
    result = await db.execute(query)
    return list(result.scalars().all())


async def review_moderation_item(
    db: AsyncSession,
    item_id: str,
    status: str,
    reviewer_id: str,
    notes: str | None = None,
) -> ModerationQueueItem:
    result = await db.execute(
        select(ModerationQueueItem).where(ModerationQueueItem.id == item_id)
    )
    item = result.scalar_one_or_none()
    if not item:
        raise ValueError("Moderation queue item not found")

    item.status = status
    item.assigned_to = reviewer_id
    item.notes = notes
    item.reviewed_at = datetime.utcnow()

    mod_result = await db.execute(
        select(ModerationResult).where(ModerationResult.media_id == item.media_id)
    )
    mod = mod_result.scalar_one_or_none()
    if mod:
        mod.reviewed_by = reviewer_id
        if status == "resolved":
            mod.action = "approved"
        elif status == "rejected":
            mod.action = "blocked"

    media_result = await db.execute(
        select(MediaFile).where(MediaFile.id == item.media_id)
    )
    media = media_result.scalar_one_or_none()
    if media:
        if status == "resolved":
            media.moderation_status = "approved"
            if media.status == "blocked":
                media.status = "ready"
        elif status == "rejected":
            media.moderation_status = "blocked"
            media.status = "blocked"

    await db.flush()
    return item
