import logging
import re
from typing import Any, Optional
from uuid import UUID

from app.core.database import db
from app.core.redis_manager import redis_manager
from app.models.moderation import ModerationReport, ModeratedContent
from app.models.user import User
from sqlalchemy import select, desc, func

logger = logging.getLogger("7963.moderation")


class ModerationEngine:
    SPAM_PATTERNS = [
        r"(buy|cheap|free|click|subscribe)\s*(now|here|link|followers|views)",
        r"(http|https|www\.)\S+{2,}",
        r"(follow|sub)\s*(me|back|4follow|4sub)",
        r"(make|earn)\s*(money|cash|\$)",
        r"(promo|promotion|advertisement)",
        r"\b(bot|automated|auto\s*follow)\b",
    ]
    TOXIC_PATTERNS = [
        r"\b(hate|kill|die|stupid|idiot|trash|garbage|suck)\b",
        r"\b(fuck|shit|ass|bitch|damn|crap|dick)\b",
        r"\b(slut|whore|nazi|racist)\b",
    ]
    BOT_PATTERNS = [
        r"^\s*$",
        r"^(follow|check|join|visit|click)\s*(my|our|this)\s*(page|profile|link|channel)",
        r"\d{6,}",
        r"(bot|auto|script|crawler)\s*(user|account|profile)",
    ]

    async def moderate_content(self, content_text: str, content_id: str,
                                 content_type: str, user_id: str) -> dict[str, Any]:
        toxicity = self._score_toxicity(content_text)
        spam = self._score_spam(content_text)
        bot = self._score_bot(content_text)

        overall = round(toxicity * 0.4 + spam * 0.3 + bot * 0.3, 4)

        if overall >= 0.8:
            action = "block"
            status = "blocked"
        elif overall >= 0.6:
            action = "shadow_ban"
            status = "flagged"
        elif overall >= 0.4:
            action = "warn"
            status = "flagged"
        else:
            action = "allow"
            status = "approved"

        mc = ModeratedContent(
            content_id=content_id, content_type=content_type,
            user_id=user_id, moderation_status=status,
            ai_score=overall, action=action,
        )
        async with db.get_session() as session:
            session.add(mc)
            await session.commit()

        logger.info(f"Moderation [{action}] {content_type}:{content_id} score={overall:.3f}")
        return {
            "toxicity_score": round(toxicity, 4),
            "spam_score": round(spam, 4),
            "bot_score": round(bot, 4),
            "overall_score": overall,
            "action": action,
            "status": status,
        }

    async def moderate_chat_message(self, text: str) -> dict[str, Any]:
        toxicity = self._score_toxicity(text)
        spam = self._score_spam(text)
        overall = max(toxicity, spam)

        return {
            "is_blocked": overall >= 0.7,
            "toxicity": round(toxicity, 3),
            "spam": round(spam, 3),
            "reason": "Toxic content detected" if toxicity >= 0.7 else "Spam detected" if spam >= 0.7 else None,
        }

    def _score_toxicity(self, text: str) -> float:
        if not text:
            return 0.0
        text_lower = text.lower()
        matches = sum(1 for p in self.TOXIC_PATTERNS if re.search(p, text_lower))
        if matches == 0:
            return 0.0
        score = min(matches * 0.25 + len(text) / 500 * 0.1, 1.0)
        return score

    def _score_spam(self, text: str) -> float:
        if not text:
            return 0.0
        text_lower = text.lower()
        matches = sum(1 for p in self.SPAM_PATTERNS if re.search(p, text_lower))
        link_count = len(re.findall(r"https?://", text_lower))
        caps_ratio = sum(1 for c in text if c.isupper()) / max(len(text), 1)

        score = matches * 0.2 + link_count * 0.15 + (caps_ratio if caps_ratio > 0.5 else 0) * 0.2
        return min(score, 1.0)

    def _score_bot(self, text: str) -> float:
        if not text:
            return 0.3
        text_lower = text.lower()
        matches = sum(1 for p in self.BOT_PATTERNS if re.search(p, text_lower))
        repetition = len(re.findall(r"(.)\1{4,}", text))
        entropy = len(set(text)) / max(len(text), 1)

        score = matches * 0.2 + repetition * 0.1 + (0.5 - entropy * 0.5 if entropy < 0.3 else 0)
        return min(score, 1.0)

    async def report_content(self, reporter_id: str, target_id: str, target_type: str,
                              target_user_id: Optional[str] = None,
                              report_type: str = "other", reason: Optional[str] = None) -> ModerationReport:
        report = ModerationReport(
            reporter_id=reporter_id, target_id=target_id,
            target_type=target_type, target_user_id=target_user_id,
            report_type=report_type, reason=reason,
        )
        async with db.get_session() as session:
            session.add(report)
            await session.commit()
            await session.refresh(report)
        return report

    async def get_moderation_queue(self, page: int = 1, page_size: int = 20) -> dict:
        q = select(ModeratedContent).where(
            ModeratedContent.moderation_status != "approved"
        ).order_by(desc(ModeratedContent.ai_score))
        total = await db.scalar(select(func.count()).select_from(q.subquery()))
        rows = await db.fetch_all(q.offset((page - 1) * page_size).limit(page_size))
        return {
            "data": [
                {
                    "id": str(r.id), "content_id": r.content_id,
                    "content_type": r.content_type,
                    "moderation_status": r.moderation_status,
                    "ai_score": r.ai_score, "action": r.action,
                    "flagged_at": r.flagged_at.isoformat() if r.flagged_at else None,
                }
                for r in rows
            ],
            "total": total or 0,
        }

    async def resolve_report(self, report_id: str, reviewer_id: str, action: str):
        async with db.get_session() as session:
            report = await session.get(ModerationReport, report_id)
            if report:
                report.reviewed_by = reviewer_id
                report.reviewed_at = func.now()
                report.action_taken = action
                report.is_resolved = True
                await session.commit()
                return True
        return False


moderation_engine = ModerationEngine()
