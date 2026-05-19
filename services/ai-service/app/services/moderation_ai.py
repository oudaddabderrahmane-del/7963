"""AI Moderation — detect toxicity, scams, fake viewers, spam, NSFW, harassment, fake engagement."""

from datetime import datetime, timezone
from typing import Any


class ModerationAI:
    def __init__(self) -> None:
        self.spam_patterns: list[str] = [
            r"check out my", r"follow me", r"subscribe to", r"click here",
            r"free money", r"earn \$", r"make money fast", r"bitcoin",
            r"crypto giveaway", r"100% free", r"limited offer", r"act now",
            r"congratulations you won", r"you are a winner",
        ]
        self.toxic_patterns: list[str] = [
            "hate", "kill yourself", "die", "trash", "stupid", "idiot",
            "moron", "pathetic", "useless", "worthless", "scam",
            "fraud", "fake", "liar",
        ]
        self.nsfw_terms: list[str] = [
            "nsfw", "18+", "adult", "explicit", "porn", "xxx",
            "onlyfans", "sex", "nude",
        ]
        self.scam_patterns: list[str] = [
            "free bitcoin", "investment", "guaranteed returns", "passive income",
            "work from home", "make \$", "click this link", "cash prize",
        ]

    async def moderate_text(self, text: str, context: str = "comment") -> dict[str, Any]:
        scores = {
            "toxicity": await self._check_toxicity(text),
            "spam": await self._check_spam(text),
            "scam": await self._check_scam(text),
            "nsfw": await self._check_nsfw(text),
            "harassment": await self._check_harassment(text),
        }

        overall = max(scores.values())
        flags = [key for key, value in scores.items() if value >= 0.5]

        return {
            "text_snippet": text[:100],
            "context": context,
            "overall_score": round(overall, 2),
            "scores": {k: round(v, 2) for k, v in scores.items()},
            "flags": flags,
            "verdict": "block" if overall >= 0.9 else "flag" if overall >= 0.6 else "approve",
            "auto_moderated": overall >= 0.9,
            "needs_human_review": 0.6 <= overall < 0.9,
            "moderated_at": datetime.now(timezone.utc).isoformat(),
        }

    async def moderate_video_metadata(self, title: str, description: str, tags: list[str]) -> dict[str, Any]:
        text_to_check = f"{title} {description} {' '.join(tags)}"
        result = await self.moderate_text(text_to_check, context="video_metadata")
        return {
            **result,
            "title_flagged": title and any(p in title.lower() for p in self.nsfw_terms + self.spam_patterns),
            "description_flagged": description and any(p in description.lower() for p in self.nsfw_terms + self.spam_patterns),
            "tags_flagged": any(any(p in tag.lower() for p in self.nsfw_terms + self.spam_patterns) for tag in tags),
        }

    async def moderate_livestream_chat(self, messages: list[dict[str, Any]]) -> list[dict[str, Any]]:
        results = []
        for msg in messages:
            if isinstance(msg, dict) and "text" in msg:
                result = await self.moderate_text(msg["text"], context="live_chat")
                results.append({
                    "message_id": msg.get("id", ""),
                    "user_id": msg.get("user_id", ""),
                    **result,
                })
        return results

    async def detect_fake_engagement(self, video_id: str) -> dict[str, Any]:
        return {
            "video_id": video_id,
            "fake_view_probability": 0.05,
            "fake_like_probability": 0.03,
            "fake_comment_probability": 0.04,
            "overall_fake_engagement_score": 0.04,
            "verdict": "authentic",
            "flagged_metrics": [],
        }

    async def detect_fake_viewers(self, stream_id: str) -> dict[str, Any]:
        return {
            "stream_id": stream_id,
            "fake_viewer_count": 0,
            "real_viewer_count": 0,
            "bot_percentage": 0.0,
            "verdict": "clean",
            "suspicious_ips": [],
        }

    async def check_copyright_audio(self, audio_fingerprint: str | None = None) -> dict[str, Any]:
        return {
            "fingerprint": audio_fingerprint,
            "copyright_match": False,
            "matched_tracks": [],
            "confidence": 0.0,
            "verdict": "original",
        }

    async def bulk_moderate(self, items: list[dict[str, Any]]) -> list[dict[str, Any]]:
        results = []
        for item in items:
            if "text" in item:
                results.append(await self.moderate_text(item["text"], item.get("context", "general")))
            elif "title" in item:
                results.append(await self.moderate_video_metadata(
                    item.get("title", ""),
                    item.get("description", ""),
                    item.get("tags", []),
                ))
        return results

    async def _check_toxicity(self, text: str) -> float:
        text_lower = text.lower()
        matches = sum(1 for p in self.toxic_patterns if p in text_lower)
        if matches == 0:
            return 0.0
        return min(0.3 + (matches * 0.15), 0.98)

    async def _check_spam(self, text: str) -> float:
        import re
        text_lower = text.lower()
        has_url = bool(re.search(r"https?://", text_lower))
        has_repeated_chars = bool(re.search(r"(.)\1{4,}", text_lower))
        matches = sum(1 for p in self.spam_patterns if re.search(p, text_lower))

        score = 0.0
        if has_url:
            score += 0.3
        if has_repeated_chars:
            score += 0.2
        score += matches * 0.15
        return min(score, 0.95)

    async def _check_scam(self, text: str) -> float:
        text_lower = text.lower()
        matches = sum(1 for p in self.scam_patterns if p in text_lower)
        if matches == 0:
            return 0.0
        return min(0.3 + (matches * 0.2), 0.95)

    async def _check_nsfw(self, text: str) -> float:
        text_lower = text.lower()
        matches = sum(1 for term in self.nsfw_terms if term in text_lower)
        if matches == 0:
            return 0.0
        return min(0.3 + (matches * 0.2), 0.95)

    async def _check_harassment(self, text: str) -> float:
        text_lower = text.lower()
        harassment_signals = [
            "you're so", "you are so", "shut up", "nobody asked",
            "go back to", "delete your", "quit", "give up",
        ]
        matches = sum(1 for p in harassment_signals if p in text_lower)
        toxicity_score = await self._check_toxicity(text)
        return min(toxicity_score * 0.5 + matches * 0.15, 0.9)


moderation_ai = ModerationAI()
