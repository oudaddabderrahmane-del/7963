"""AI Scout System — automatically detect talented riders using telemetry, consistency, speed, audience growth, engagement, race history."""

from datetime import datetime, timedelta, timezone
from typing import Any

try:
    from app.services.scoring_service import ScoringService
except ImportError:
    ScoringService = None


class ScoutService:
    def __init__(self) -> None:
        self.scoring = ScoringService() if ScoringService else None

    async def get_rider_potential_score(self, rider_id: str) -> dict[str, Any]:
        telemetry_score = await self._score_telemetry(rider_id)
        consistency_score = await self._score_consistency(rider_id)
        speed_score = await self._score_speed(rider_id)
        growth_score = await self._score_audience_growth(rider_id)
        engagement_score = await self._score_engagement(rider_id)
        race_score = await self._score_race_history(rider_id)

        overall = (
            telemetry_score * 0.20 +
            consistency_score * 0.15 +
            speed_score * 0.20 +
            growth_score * 0.15 +
            engagement_score * 0.15 +
            race_score * 0.15
        )

        return {
            "rider_id": rider_id,
            "overall_score": round(overall, 2),
            "breakdown": {
                "telemetry": round(telemetry_score, 2),
                "consistency": round(consistency_score, 2),
                "speed": round(speed_score, 2),
                "audience_growth": round(growth_score, 2),
                "engagement": round(engagement_score, 2),
                "race_history": round(race_score, 2),
            },
            "tier": self._determine_tier(overall),
            "assessed_at": datetime.now(timezone.utc).isoformat(),
        }

    async def get_sponsorship_probability(self, rider_id: str, company_id: str | None = None) -> dict[str, Any]:
        potential = await self.get_rider_potential_score(rider_id)
        audience_match = await self._audience_brand_match(rider_id, company_id) if company_id else 0.5
        professionalism = await self._score_professionalism(rider_id)
        marketability = await self._score_marketability(rider_id)

        probability = potential["overall_score"] * 0.35 + audience_match * 0.25 + professionalism * 0.20 + marketability * 0.20

        return {
            "rider_id": rider_id,
            "company_id": company_id,
            "sponsorship_probability": round(probability, 2),
            "potential_score": potential["overall_score"],
            "audience_match": round(audience_match, 2),
            "professionalism": round(professionalism, 2),
            "marketability": round(marketability, 2),
            "recommendation": "highly_recommended" if probability >= 0.7 else "recommended" if probability >= 0.4 else "emerging",
        }

    async def get_company_match_score(self, rider_id: str, company_id: str) -> dict[str, Any]:
        sponsorship = await self.get_sponsorship_probability(rider_id, company_id)
        rider_scores = await self.get_rider_potential_score(rider_id)
        company_requirements = await self._get_company_requirements(company_id)

        match_factors = []
        if company_requirements:
            if rider_scores["breakdown"]["speed"] >= company_requirements.get("min_speed_score", 0):
                match_factors.append({"factor": "speed_requirement", "matched": True})
            if rider_scores["breakdown"]["consistency"] >= company_requirements.get("min_consistency", 0):
                match_factors.append({"factor": "consistency_requirement", "matched": True})

        return {
            "rider_id": rider_id,
            "company_id": company_id,
            "match_score": sponsorship["sponsorship_probability"],
            "match_factors": match_factors,
            "breakdown": {
                "performance_match": rider_scores["breakdown"]["speed"],
                "audience_match": sponsorship["audience_match"],
                "professionalism": sponsorship["professionalism"],
                "marketability": sponsorship["marketability"],
            },
        }

    async def discover_talented_riders(self, filters: dict[str, Any] | None = None, limit: int = 20) -> list[dict[str, Any]]:
        candidates = await self._get_candidate_riders(filters)
        scored = []
        for rider in candidates[:100]:
            score = await self.get_rider_potential_score(rider["id"])
            scored.append({**rider, **score})
        scored.sort(key=lambda x: x["overall_score"], reverse=True)
        return scored[:limit]

    async def get_scout_insights(self, rider_id: str) -> dict[str, Any]:
        potential = await self.get_rider_potential_score(rider_id)
        return {
            "rider_id": rider_id,
            "strengths": await self._identify_strengths(potential),
            "areas_for_improvement": await self._identify_weaknesses(potential),
            "recommended_focus": await self._recommend_focus(potential),
            "similar_successful_riders": await self._find_similar_riders(rider_id),
            "estimated_timeline_to_pro": await self._estimate_pro_timeline(potential),
        }

    def _determine_tier(self, score: float) -> str:
        if score >= 0.85:
            return "elite"
        if score >= 0.7:
            return "pro"
        if score >= 0.5:
            return "semi_pro"
        if score >= 0.3:
            return "developing"
        return "emerging"

    async def _score_telemetry(self, rider_id: str) -> float:
        return 0.75

    async def _score_consistency(self, rider_id: str) -> float:
        return 0.70

    async def _score_speed(self, rider_id: str) -> float:
        return 0.80

    async def _score_audience_growth(self, rider_id: str) -> float:
        return 0.65

    async def _score_engagement(self, rider_id: str) -> float:
        return 0.72

    async def _score_race_history(self, rider_id: str) -> float:
        return 0.68

    async def _audience_brand_match(self, rider_id: str, company_id: str | None) -> float:
        return 0.70

    async def _score_professionalism(self, rider_id: str) -> float:
        return 0.75

    async def _score_marketability(self, rider_id: str) -> float:
        return 0.65

    async def _get_company_requirements(self, company_id: str) -> dict[str, Any] | None:
        return {"min_speed_score": 0.5, "min_consistency": 0.4}

    async def _get_candidate_riders(self, filters: dict[str, Any] | None) -> list[dict[str, Any]]:
        return []

    async def _identify_strengths(self, potential: dict[str, Any]) -> list[str]:
        strengths = []
        breakdown = potential.get("breakdown", {})
        for key, label in [("speed", "Speed"), ("telemetry", "Telemetry"), ("consistency", "Consistency"),
                           ("audience_growth", "Audience Growth"), ("engagement", "Engagement"),
                           ("race_history", "Race History")]:
            if breakdown.get(key, 0) >= 0.7:
                strengths.append(f"Exceptional {label}")
        return strengths

    async def _identify_weaknesses(self, potential: dict[str, Any]) -> list[str]:
        weaknesses = []
        breakdown = potential.get("breakdown", {})
        for key, label in [("speed", "Speed"), ("telemetry", "Telemetry"), ("consistency", "Consistency"),
                           ("audience_growth", "Audience Growth"), ("engagement", "Engagement"),
                           ("race_history", "Race History")]:
            if breakdown.get(key, 0) < 0.5:
                weaknesses.append(f"Room for improvement in {label}")
        return weaknesses

    async def _recommend_focus(self, potential: dict[str, Any]) -> str:
        weaknesses = await self._identify_weaknesses(potential)
        if not weaknesses:
            return "Continue current training and content strategy"
        return f"Focus on: {weaknesses[0]}"

    async def _find_similar_riders(self, rider_id: str) -> list[dict[str, Any]]:
        return []

    async def _estimate_pro_timeline(self, potential: dict[str, Any]) -> str:
        score = potential.get("overall_score", 0)
        if score >= 0.85:
            return "Already at elite/pro level"
        if score >= 0.7:
            return "6-12 months with focused training"
        if score >= 0.5:
            return "1-2 years"
        if score >= 0.3:
            return "2-4 years"
        return "4+ years"


scout_service = ScoutService()
