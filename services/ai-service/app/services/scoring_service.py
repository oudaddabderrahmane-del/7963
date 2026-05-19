import math


class ScoringService:
    def calculate_rider_score(self, rider_data: dict, stats: dict) -> dict:
        consistency = min(100, max(0, int(rider_data.get("consistency", 70))))
        speed = min(100, max(0, int(rider_data.get("speed", 70))))
        smoothness = min(100, max(0, int(rider_data.get("smoothness", 70))))
        precision = min(100, max(0, int(rider_data.get("precision", 70))))
        overall = int(round((consistency + speed + smoothness + precision) / 4))

        if overall >= 90:
            classification = "elite"
        elif overall >= 75:
            classification = "professional"
        elif overall >= 50:
            classification = "intermediate"
        else:
            classification = "beginner"

        return {
            "consistency": consistency,
            "speed": speed,
            "smoothness": smoothness,
            "precision": precision,
            "overall": overall,
            "classification": classification,
        }

    def calculate_content_score(self, content_data: dict, engagement_data: dict) -> dict:
        views = content_data.get("views", 0)
        likes = content_data.get("likes", 0)
        comments = content_data.get("comments", 0)
        shares = content_data.get("shares", 0)

        engagement = likes + comments * 2 + shares * 3
        engagement_rate = min(100, engagement / max(views, 1) * 100) if views > 0 else 0
        watch_time_score = min(100, content_data.get("avg_watch_time_pct", 50))
        relevance = min(100, content_data.get("relevance_score", 50))
        trending = min(100, content_data.get("trending_score", 0))

        return {
            "engagement": round(engagement_rate, 2),
            "watch_time": watch_time_score,
            "relevance": relevance,
            "trending": trending,
        }

    def calculate_viral_probability(self, content_data: dict) -> float:
        engagement_rate = content_data.get("engagement_rate", 0.05)
        share_velocity = content_data.get("share_velocity", 0)
        watch_time = content_data.get("avg_watch_time_pct", 50) / 100
        recency_factor = content_data.get("recency_factor", 1.0)

        probability = (engagement_rate * 0.3 + share_velocity * 0.3 + watch_time * 0.3 + recency_factor * 0.1)
        return max(0.0, min(1.0, probability))

    def calculate_talent_score(self, rider_data: dict, company_requirements: dict) -> dict:
        dimensions = {}
        for key, weight in company_requirements.items():
            rider_val = rider_data.get(key, 50)
            req_val = weight if isinstance(weight, (int, float)) else 50
            match = 100 - abs(rider_val - req_val)
            dimensions[key] = max(0, min(100, int(match)))

        if dimensions:
            overall = int(sum(dimensions.values()) / len(dimensions))
        else:
            overall = 50

        return {"overall": overall, "dimensions": dimensions}

    def calculate_sponsorship_match(self, rider_data: dict, company_data: dict) -> dict:
        rider_followers = rider_data.get("followers", 0)
        company_budget = company_data.get("budget", 10000)
        rider_category = rider_data.get("category", "")
        company_focus = company_data.get("focus_areas", [])

        audience_reach = min(100, math.log10(max(rider_followers, 1)) * 10)
        budget_compat = min(100, company_budget / 100)
        category_match = 100 if rider_category in company_focus else 30

        compatibility = int(round((audience_reach * 0.4 + budget_compat * 0.3 + category_match * 0.3)))

        reasons = []
        if audience_reach >= 70:
            reasons.append("Strong audience reach")
        if budget_compat >= 70:
            reasons.append("Budget aligned")
        if category_match >= 70:
            reasons.append("Category alignment")
        if compatibility < 50:
            reasons.append("Low overall compatibility")

        return {
            "compatibility": compatibility,
            "audience_reach": round(audience_reach, 1),
            "budget_compatibility": round(budget_compat, 1),
            "category_match": category_match,
            "reasons": reasons,
        }
