"""AI Studio Assistant — generate titles, hashtags, thumbnails, clips, highlights, descriptions, captions."""

from datetime import datetime, timezone
from typing import Any


class StudioAssistant:
    def __init__(self) -> None:
        self.title_templates: dict[str, list[str]] = {
            "race": [
                "{rider} CRUSHES {track} with INSANE {vehicle} | {event}",
                "UNBELIEVABLE: {rider} at {track} - You Won't Believe What Happens Next",
                "{rider} DOMINATES {track} - New Lap Record?",
            ],
            "review": [
                "{vehicle} Review After {months} Months: Honest Thoughts",
                "Is The {vehicle} Worth It? Full Review",
                "{vehicle} Long-Term Review: Everything You Need To Know",
            ],
            "build": [
                "Building The ULTIMATE {vehicle} - Full Build Series",
                "{vehicle} Transformation: From Stock to {style}",
                "How I Built My Dream {vehicle} for Under ${budget}",
            ],
            "vlog": [
                "A Day in The Life of a Motorsport {role}",
                "Behind The Scenes at {event} - Motorsport Vlog",
                "My Weekend at {track} - Everything You Missed",
            ],
            "tutorial": [
                "How To {skill} Like a Pro - Step By Step Guide",
                "Master {skill} in 5 Minutes | Motorsport Tutorial",
                "Beginner's Guide to {skill} - What Nobody Tells You",
            ],
            "shorts": [
                "{rider}'s INSANE {vehicle} Moments #Shorts",
                "Watch This {vehicle} Do The Impossible #Shorts",
                "{seconds} Seconds of Pure {vehicle} Action #Shorts",
            ],
        }

        self.hashtag_sets: dict[str, list[str]] = {
            "motogp": ["MotoGP", "Racing", "Motorcycle", "Motorsport", "GP", "Speed", "TrackDay"],
            "f1": ["Formula1", "F1", "Racing", "Motorsport", "GrandPrix", "Speed", "Car"],
            "rally": ["Rally", "RallyRacing", "DirtFlying", "Motorsport", "AWD", "Drift", "OffRoad"],
            "drift": ["Drift", "Drifting", "Slide", "RearWheelDrive", "Tandem", "Touge", "Motorsport"],
            "superbike": ["Superbike", "Motorcycle", "SportBike", "Racing", "Speed", "Track", "Moto"],
            "custom": ["CustomBuild", "CafeRacer", "Chopper", "Bobber", "CustomMotorcycle", "UniqueRide", "GarageBuild"],
            "general": ["Motorsport", "Racing", "Speed", "Adrenaline", "TrackDay", "Performance", "Automotive"],
        }

        self.description_templates: list[str] = [
            "Full {category} action from {event} featuring {rider} at {track}.\n\n"
            "Watch the full session and don't forget to subscribe for more motorsport content!",
            "Welcome back to the channel! Today we're at {track} with the {vehicle}. "
            "Here's everything you need to see from this insane session.\n\n"
            "If you enjoyed, hit that like button and subscribe!",
            "Another day at the track! Massive thanks to {rider} for this incredible session. "
            "The {vehicle} performed flawlessly as always.\n\n"
            "#Motorsport #Racing #{category}",
        ]

    async def generate_titles(self, content_type: str, params: dict[str, Any], count: int = 5) -> list[dict[str, Any]]:
        templates = self.title_templates.get(content_type, self.title_templates["vlog"])
        titles = []
        for template in templates[:count]:
            title = template
            for key, value in params.items():
                placeholder = "{" + key + "}"
                title = title.replace(placeholder, str(value))
            titles.append({
                "title": title,
                "type": content_type,
                "estimated_ctr": await self._estimate_ctr(title, content_type),
            })
        return titles

    async def generate_hashtags(self, category: str, content_type: str | None = None, count: int = 8) -> list[str]:
        tags = list(self.hashtag_sets.get(category, self.hashtag_sets["general"]))
        if content_type == "shorts":
            tags.insert(0, "Shorts")
        return tags[:count]

    async def generate_description(self, category: str, params: dict[str, Any]) -> str:
        import random
        template = random.choice(self.description_templates)
        result = template
        for key, value in params.items():
            placeholder = "{" + key + "}"
            result = result.replace(placeholder, str(value))
        result = result.replace("{category}", category)
        return result

    async def suggest_thumbnail_strategy(self, video_type: str, content_analysis: dict[str, Any] | None = None) -> dict[str, Any]:
        strategies: dict[str, Any] = {
            "race": {
                "style": "Action shot with motion blur",
                "composition": "Vehicle in frame, track background, rider visible",
                "text_overlay": True,
                "suggested_text": ["NEW RECORD", "INSANE", "UNREAL"],
                "colors": ["#EAEAEA", "#8F8F8F", "#090909"],
                "contrast": "High contrast with dramatic lighting",
            },
            "review": {
                "style": "Clean product shot, vehicle centered",
                "composition": "Vehicle on neutral background, 3/4 angle",
                "text_overlay": True,
                "suggested_text": ["REVIEW", "HONEST", "WORTH IT?"],
                "colors": ["#EAEAEA", "#090909", "#8F8F8F"],
                "contrast": "Clean, well-lit, studio quality",
            },
            "build": {
                "style": "Before/after or transformation shot",
                "composition": "Split screen or dramatic reveal",
                "text_overlay": True,
                "suggested_text": ["BUILD", "TRANSFORMATION", "CUSTOM"],
                "colors": ["#EAEAEA", "#8F8F8F", "#090909"],
                "contrast": "High contrast showing details",
            },
            "shorts": {
                "style": "Vertical, action-packed, face visible",
                "composition": "Center frame, close action, rider expression",
                "text_overlay": True,
                "suggested_text": ["WOW", "INSANE", "😱"],
                "colors": ["#EAEAEA", "#090909", "#8F8F8F"],
                "contrast": "Maximum pop, bright highlights",
            },
        }
        return strategies.get(video_type, strategies["review"])

    async def generate_clip_highlights(self, video_transcript: str | None = None) -> list[dict[str, Any]]:
        return [
            {
                "type": "best_moment",
                "description": "Peak action sequence",
                "suggested_duration_ms": 15000,
                "priority": 1,
            },
            {
                "type": "reaction",
                "description": "Best reaction or commentary moment",
                "suggested_duration_ms": 10000,
                "priority": 2,
            },
            {
                "type": "slow_motion",
                "description": "Slow-motion replay of key moment",
                "suggested_duration_ms": 8000,
                "priority": 3,
            },
            {
                "type": "finish",
                "description": "Finish or climax of the video",
                "suggested_duration_ms": 12000,
                "priority": 4,
            },
        ]

    async def optimize_title(self, title: str) -> dict[str, Any]:
        word_count = len(title.split())
        has_number = any(c.isdigit() for c in title)
        has_power_words = any(w in title.lower() for w in ["insane", "unbelievable", "ultimate", "best", "crazy", "amazing", "incredible", "pro", "guide", "how to", "review", "vs"])
        has_emotion = any(w in title.lower() for w in ["you won't believe", "must see", "shocking", "epic"])

        score = 0.5
        if 8 <= word_count <= 15:
            score += 0.2
        if has_number:
            score += 0.1
        if has_power_words:
            score += 0.1
        if has_emotion:
            score += 0.1

        return {
            "original": title,
            "score": round(min(score, 1.0), 2),
            "word_count": word_count,
            "has_number": has_number,
            "has_power_words": has_power_words,
            "has_emotion": has_emotion,
            "suggestions": [
                f"{title} | Motorsport",
                f"{title} - Must Watch!",
                f"INSANE: {title}",
            ] if score < 0.7 else [],
        }

    async def generate_hashtag_analysis(self, existing_hashtags: list[str]) -> dict[str, Any]:
        return {
            "existing_tags": existing_hashtags,
            "suggested_additions": list(set(self.hashtag_sets["general"]) - set(existing_hashtags))[:5],
            "relevance_score": round(len([t for t in existing_hashtags if t.lower() in [x.lower() for x in sum(self.hashtag_sets.values(), [])]]) / max(len(existing_hashtags), 1), 2),
            "recommended_count": min(len(existing_hashtags) + 2, 10),
        }

    async def generate_captions(self, video_content: str | None = None) -> str:
        return ""

    async def score_viral_potential(self, title: str, description: str, hashtags: list[str], content_type: str) -> dict[str, Any]:
        title_score = (await self.optimize_title(title))["score"]
        hashtag_relevance = await self.generate_hashtag_analysis(hashtags)

        viral_score = title_score * 0.40 + hashtag_relevance["relevance_score"] * 0.30 + 0.30

        return {
            "viral_score": round(min(viral_score, 1.0), 2),
            "title_effectiveness": title_score,
            "hashtag_effectiveness": hashtag_relevance["relevance_score"],
            "content_type": content_type,
            "estimated_reach": "high" if viral_score >= 0.7 else "medium" if viral_score >= 0.4 else "low",
        }


studio_assistant = StudioAssistant()
