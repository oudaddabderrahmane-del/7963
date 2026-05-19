import math
import random
from datetime import datetime, timedelta
from typing import Any
from sqlalchemy import select, func, case
from sqlalchemy.ext.asyncio import AsyncSession
from app.models.analytics import AnalyticsEvent, VideoRetention, CreatorDailyMetrics


class AIAnalyticsService:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def predict_viral_score(self, video_id: str) -> dict[str, Any]:
        stmt = select(AnalyticsEvent).where(
            AnalyticsEvent.video_id == video_id,
            AnalyticsEvent.created_at >= datetime.utcnow() - timedelta(hours=24),
        )
        result = await self.session.execute(stmt)
        events = result.scalars().all()
        if not events:
            return {"video_id": video_id, "viral_score": 0.0, "confidence": "low", "factors": {}}

        views = sum(1 for e in events if e.event_type == "view")
        likes = sum(1 for e in events if e.event_type == "like")
        comments = sum(1 for e in events if e.event_type == "comment")
        shares = sum(1 for e in events if e.event_type == "share")
        engagement_velocity = (likes + comments + shares) / max(views, 1)
        share_rate = shares / max(views, 1)
        completion_stmt = select(func.avg(VideoRetention.completion_percentage)).where(
            VideoRetention.video_id == video_id,
            VideoRetention.completion_percentage > 0,
        )
        comp_result = await self.session.execute(completion_stmt)
        avg_completion = comp_result.scalar() or 0.0
        completion_factor = avg_completion / 100.0
        engagement_score = min(1.0, engagement_velocity * 5)
        share_score = min(1.0, share_rate * 10)
        velocity_score = min(1.0, views / 10000.0)
        viral_score = round((engagement_score * 0.35 + share_score * 0.3 + completion_factor * 0.2 + velocity_score * 0.15), 4)
        confidence = "high" if views > 1000 else "medium" if views > 100 else "low"
        return {
            "video_id": video_id,
            "viral_score": viral_score,
            "confidence": confidence,
            "factors": {
                "engagement_velocity": round(engagement_score, 4),
                "share_rate": round(share_score, 4),
                "completion_rate": round(completion_factor, 4),
                "view_velocity": round(velocity_score, 4),
            },
        }

    async def predict_thumbnail_effectiveness(self, video_id: str) -> dict[str, Any]:
        stmt = select(func.avg(case((AnalyticsEvent.event_type == "impression", 1), else_=0))).where(
            AnalyticsEvent.video_id == video_id,
        )
        result = await self.session.execute(stmt)
        video_ctr = result.scalar() or 0.0
        avg_stmt = select(func.avg(case((AnalyticsEvent.event_type == "impression", 1), else_=0))).where(
            AnalyticsEvent.event_type == "view",
        )
        avg_result = await self.session.execute(avg_stmt)
        platform_avg = avg_result.scalar() or 0.05
        if platform_avg == 0:
            platform_avg = 0.05
        relative_score = min(1.0, video_ctr / (platform_avg * 2))
        score = round(relative_score, 4)
        return {
            "video_id": video_id,
            "thumbnail_effectiveness": score,
            "video_ctr": round(video_ctr, 4),
            "platform_avg_ctr": round(platform_avg, 4),
            "rating": "excellent" if score > 0.8 else "good" if score > 0.6 else "average" if score > 0.4 else "poor",
        }

    async def predict_title_effectiveness(self, video_id: str) -> dict[str, Any]:
        stmt = select(
            func.sum(case((AnalyticsEvent.event_type == "impression", 1), else_=0)).label("impressions"),
            func.sum(case((AnalyticsEvent.event_type == "view", 1), else_=0)).label("views"),
        ).where(AnalyticsEvent.video_id == video_id)
        result = await self.session.execute(stmt)
        row = result.one()
        impressions = row.impressions or 0
        views = row.views or 0
        ctr = views / max(impressions, 1)
        watch_stmt = select(func.avg(VideoRetention.watch_duration)).where(
            VideoRetention.video_id == video_id,
            VideoRetention.watch_duration > 0,
        )
        watch_result = await self.session.execute(watch_stmt)
        avg_watch = watch_result.scalar() or 0.0
        ctr_score = min(1.0, ctr / 0.1)
        watch_score = min(1.0, avg_watch / 300.0)
        score = round((ctr_score * 0.5 + watch_score * 0.5), 4)
        return {
            "video_id": video_id,
            "title_effectiveness": score,
            "ctr": round(ctr, 4),
            "avg_watch_duration": round(avg_watch, 2),
            "rating": "excellent" if score > 0.8 else "good" if score > 0.6 else "average" if score > 0.4 else "poor",
        }

    async def predict_best_upload_time(self, user_id: str) -> dict[str, Any]:
        hour_scores: dict[int, float] = {}
        day_scores: dict[int, float] = {}
        stmt = select(AnalyticsEvent).where(
            AnalyticsEvent.user_id == user_id,
            AnalyticsEvent.event_type == "view",
            AnalyticsEvent.created_at >= datetime.utcnow() - timedelta(days=90),
        )
        result = await self.session.execute(stmt)
        events = result.scalars().all()
        for ev in events:
            hour = ev.created_at.hour
            day = ev.created_at.weekday()
            hour_scores[hour] = hour_scores.get(hour, 0) + 1
            day_scores[day] = day_scores.get(day, 0) + 1
        best_hour = max(hour_scores, key=hour_scores.get) if hour_scores else 14
        best_day = max(day_scores, key=day_scores.get) if day_scores else 1
        days = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
        return {
            "user_id": user_id,
            "best_hour": best_hour,
            "best_day": days[best_day % 7],
            "hour_distribution": {str(k): v for k, v in sorted(hour_scores.items())},
            "day_distribution": {days[k % 7]: v for k, v in sorted(day_scores.items())},
            "recommendation": f"Upload on {days[best_day % 7]} around {best_hour}:00 UTC for maximum engagement",
        }

    async def cluster_audience(self, user_id: str) -> list[dict[str, Any]]:
        stmt = select(AnalyticsEvent).where(
            AnalyticsEvent.user_id == user_id,
            AnalyticsEvent.event_type == "view",
        )
        result = await self.session.execute(stmt)
        events = result.scalars().all()
        if not events:
            return []
        device_map: dict[str, int] = {}
        country_map: dict[str, int] = {}
        for ev in events:
            dev = ev.device_type or "unknown"
            device_map[dev] = device_map.get(dev, 0) + 1
            cty = ev.country or "unknown"
            country_map[cty] = country_map.get(cty, 0) + 1
        total = len(events)
        clusters: list[dict[str, Any]] = []
        if country_map:
            top_country = max(country_map, key=country_map.get)
            pct = country_map[top_country] / total * 100
            if pct > 20:
                clusters.append({
                    "name": f"{top_country} Viewers",
                    "percentage": round(pct, 1),
                    "characteristics": f"Primarily from {top_country}, likely interested in localized content",
                })
        mobile_viewers = sum(v for k, v in device_map.items() if k in ("mobile", "phone", "tablet"))
        if mobile_viewers > 0:
            pct = mobile_viewers / total * 100
            clusters.append({
                "name": "Mobile Viewers",
                "percentage": round(pct, 1),
                "characteristics": "Watch on mobile devices, prefer shorter content, likely on-the-go",
            })
        desktop_viewers = sum(v for k, v in device_map.items() if k in ("desktop", "laptop", "computer"))
        if desktop_viewers > 0:
            pct = desktop_viewers / total * 100
            clusters.append({
                "name": "Desktop Viewers",
                "percentage": round(pct, 1),
                "characteristics": "Watch on desktop, longer sessions, more likely to engage deeply",
            })
        return clusters

    async def predict_creator_growth(self, user_id: str) -> dict[str, Any]:
        stmt = select(CreatorDailyMetrics).where(
            CreatorDailyMetrics.user_id == user_id,
            CreatorDailyMetrics.date >= datetime.utcnow() - timedelta(days=180),
        ).order_by(CreatorDailyMetrics.date)
        result = await self.session.execute(stmt)
        daily_metrics = result.scalars().all()
        if not daily_metrics:
            return {
                "user_id": user_id,
                "current_subscribers": 0,
                "projections": {"30_days": 0, "90_days": 0, "180_days": 0},
                "growth_rate": 0.0,
                "confidence": "low",
            }
        total_gained = sum(m.subscribers_gained for m in daily_metrics)
        total_lost = sum(m.subscribers_lost for m in daily_metrics)
        net = total_gained - total_lost
        days = len(daily_metrics)
        daily_net_rate = net / max(days, 1)
        current_subs = net
        projections = {
            "30_days": max(0, current_subs + int(daily_net_rate * 30)),
            "90_days": max(0, current_subs + int(daily_net_rate * 90)),
            "180_days": max(0, current_subs + int(daily_net_rate * 180)),
        }
        growth_rate = round(daily_net_rate / max(current_subs, 1) * 100, 4)
        return {
            "user_id": user_id,
            "current_subscribers": max(0, current_subs),
            "projections": projections,
            "growth_rate": growth_rate,
            "daily_net_rate": round(daily_net_rate, 2),
            "confidence": "high" if days > 60 else "medium" if days > 14 else "low",
        }

    async def get_content_gaps(self, user_id: str) -> list[dict[str, Any]]:
        stmt = select(
            AnalyticsEvent.event_type,
            func.count().label("count"),
        ).where(
            AnalyticsEvent.user_id == user_id,
            AnalyticsEvent.created_at >= datetime.utcnow() - timedelta(days=90),
        ).group_by(AnalyticsEvent.event_type)
        result = await self.session.execute(stmt)
        rows = result.all()
        event_counts = {r.event_type: r.count for r in rows}
        views = event_counts.get("view", 0)
        if views == 0:
            return []
        gaps: list[dict[str, Any]] = []
        share_rate = event_counts.get("share", 0) / views
        if share_rate < 0.02:
            gaps.append({
                "gap": "shareable_content",
                "description": "Low share rate indicates content may not be compelling enough to share",
                "suggestion": "Create more highlight clips, tutorials, or emotionally engaging moments",
                "current_rate": round(share_rate, 4),
            })
        comment_rate = event_counts.get("comment", 0) / views
        if comment_rate < 0.01:
            gaps.append({
                "gap": "comment_engagement",
                "description": "Viewers are not commenting, missing community interaction",
                "suggestion": "Ask questions, run polls, create discussion-worthy content",
                "current_rate": round(comment_rate, 4),
            })
        return gaps
