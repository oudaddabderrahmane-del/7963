import math
from datetime import datetime, timezone, timedelta


class ViralityPredictor:
    def is_viral(self, engagement_rate: float, watch_retention: float, share_velocity: float, view_growth_pct: float) -> dict:
        is_viral_flag = (
            view_growth_pct > 200.0 and
            engagement_rate > 25.0 and
            watch_retention > 70.0 and
            share_velocity > 10.0
        )
        viral_score = 0.0
        if is_viral_flag:
            viral_score = min(100.0, (
                (view_growth_pct / 200) * 0.30 +
                (engagement_rate / 25) * 0.25 +
                (watch_retention / 70) * 0.25 +
                (share_velocity / 10) * 0.20
            ) * 100)
        return {
            "is_viral": is_viral_flag,
            "viral_score": round(viral_score, 2),
            "factors": {
                "view_growth_pct": round(view_growth_pct, 1),
                "engagement_rate": round(engagement_rate, 1),
                "watch_retention": round(watch_retention, 1),
                "share_velocity": round(share_velocity, 1),
            }
        }

    async def analyze_content_virality(self, db, content_id: str) -> dict:
        from sqlalchemy import text as sa_text
        one_hour_ago = datetime.now(timezone.utc) - timedelta(hours=1)
        two_hours_ago = datetime.now(timezone.utc) - timedelta(hours=2)
        rows = await db.execute(
            sa_text("""
                SELECT 
                    COUNT(*) FILTER (WHERE action = 'view' AND created_at > :t1) as recent_views,
                    COUNT(*) FILTER (WHERE action = 'view' AND created_at > :t2 AND created_at <= :t1) as prev_views,
                    COUNT(*) FILTER (WHERE action = 'like' AND created_at > :t1) as likes,
                    COUNT(*) FILTER (WHERE action = 'share' AND created_at > :t1) as shares,
                    COUNT(*) FILTER (WHERE action = 'comment' AND created_at > :t1) as comments
                FROM interaction_events
                WHERE content_id = :cid
            """),
            {"cid": content_id, "t1": one_hour_ago, "t2": two_hours_ago},
        )
        row = rows.fetchone()
        if not row or row.recent_views == 0:
            return {"is_viral": False, "viral_score": 0}
        view_growth = ((row.recent_views - row.prev_views) / max(row.prev_views, 1)) * 100
        total_engagement = row.likes + row.comments * 2 + row.shares * 3
        engagement_rate = (total_engagement / max(row.recent_views, 1)) * 100
        watch_retention = 75.0
        if row.recent_views > 0:
            from sqlalchemy import text as sa_text2
            rows2 = await db.execute(
                sa_text2("SELECT AVG(avg_watch_time_pct) FROM content_vectors WHERE content_id = :cid"),
                {"cid": content_id},
            )
            avg_watch = rows2.scalar()
            if avg_watch:
                watch_retention = float(avg_watch)
        share_velocity = row.shares / max(1, (datetime.now(timezone.utc) - one_hour_ago).total_seconds() / 3600)
        return self.is_viral(engagement_rate, watch_retention, share_velocity, view_growth)

    async def get_viral_content(self, db, limit: int = 20) -> list[dict]:
        from sqlalchemy import text as sa_text
        rows = await db.execute(
            sa_text("""
                SELECT cv.content_id, cv.content_type, cv.virality_score, c.title
                FROM content_vectors cv
                JOIN content c ON c.id = cv.content_id
                WHERE cv.virality_score > 50
                ORDER BY cv.virality_score DESC
                LIMIT :lim
            """),
            {"lim": limit},
        )
        return [dict(r._mapping) for r in rows.fetchall()]


virality_predictor = ViralityPredictor()
