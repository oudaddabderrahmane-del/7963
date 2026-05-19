from datetime import datetime, timedelta
from typing import Any
from sqlalchemy import select, func, case
from sqlalchemy.ext.asyncio import AsyncSession
from app.models.analytics import AnalyticsEvent, AudienceDemographic


class AudienceService:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def get_demographics(self, user_id: str, period: str = "all") -> dict[str, Any]:
        stmt = select(
            AnalyticsEvent.country,
            AnalyticsEvent.city,
            AnalyticsEvent.device_type,
            AnalyticsEvent.browser,
            AnalyticsEvent.os,
            func.count().label("count"),
        ).where(AnalyticsEvent.user_id == user_id)
        stmt = self._apply_period_filter(stmt, AnalyticsEvent.created_at, period)
        stmt = stmt.group_by(AnalyticsEvent.country, AnalyticsEvent.city, AnalyticsEvent.device_type, AnalyticsEvent.browser, AnalyticsEvent.os)
        result = await self.session.execute(stmt)
        rows = result.all()
        total = sum(r.count for r in rows) or 1
        age_genders: dict[str, int] = {}
        countries: dict[str, int] = {}
        devices: dict[str, int] = {}
        browsers: dict[str, int] = {}
        oss: dict[str, int] = {}

        for r in rows:
            if r.country:
                countries[r.country] = countries.get(r.country, 0) + r.count
            if r.device_type:
                devices[r.device_type] = devices.get(r.device_type, 0) + r.count
            if r.browser:
                browsers[r.browser] = browsers.get(r.browser, 0) + r.count
            if r.os:
                oss[r.os] = oss.get(r.os, 0) + r.count

        return {
            "total_audience": total,
            "countries": {k: {"count": v, "percentage": round(v / total * 100, 2)} for k, v in sorted(countries.items(), key=lambda x: -x[1])},
            "devices": {k: {"count": v, "percentage": round(v / total * 100, 2)} for k, v in sorted(devices.items(), key=lambda x: -x[1])},
            "browsers": {k: {"count": v, "percentage": round(v / total * 100, 2)} for k, v in sorted(browsers.items(), key=lambda x: -x[1])},
            "operating_systems": {k: {"count": v, "percentage": round(v / total * 100, 2)} for k, v in sorted(oss.items(), key=lambda x: -x[1])},
        }

    async def get_geo_distribution(self, user_id: str, period: str = "all") -> dict[str, int]:
        stmt = select(
            AnalyticsEvent.country,
            func.count().label("count"),
        ).where(
            AnalyticsEvent.user_id == user_id,
            AnalyticsEvent.event_type == "view",
        )
        stmt = self._apply_period_filter(stmt, AnalyticsEvent.created_at, period)
        stmt = stmt.group_by(AnalyticsEvent.country)
        result = await self.session.execute(stmt)
        rows = result.all()
        return {row.country or "unknown": row.count for row in rows}

    async def get_device_breakdown(self, user_id: str, period: str = "all") -> dict[str, int]:
        stmt = select(
            AnalyticsEvent.device_type,
            func.count().label("count"),
        ).where(
            AnalyticsEvent.user_id == user_id,
            AnalyticsEvent.event_type == "view",
        )
        stmt = self._apply_period_filter(stmt, AnalyticsEvent.created_at, period)
        stmt = stmt.group_by(AnalyticsEvent.device_type)
        result = await self.session.execute(stmt)
        rows = result.all()
        return {row.device_type or "unknown": row.count for row in rows}

    async def get_traffic_sources(self, user_id: str, period: str = "all") -> dict[str, int]:
        stmt = select(
            AnalyticsEvent.referrer,
            func.count().label("count"),
        ).where(
            AnalyticsEvent.user_id == user_id,
            AnalyticsEvent.event_type == "view",
        )
        stmt = self._apply_period_filter(stmt, AnalyticsEvent.created_at, period)
        stmt = stmt.group_by(AnalyticsEvent.referrer)
        result = await self.session.execute(stmt)
        rows = result.all()
        sources: dict[str, int] = {}
        for row in rows:
            ref = row.referrer or "direct"
            sources[ref] = row.count
        return sources

    async def get_audience_insights(self, user_id: str) -> list[dict[str, Any]]:
        demographics = await self.get_demographics(user_id)
        top_country = next(iter(demographics.get("countries", {})), None)
        top_device = next(iter(demographics.get("devices", {})), None)
        insights: list[dict[str, Any]] = []
        if top_country:
            insights.append({
                "insight": "primary_market",
                "label": f"Audience primarily from {top_country}",
                "value": top_country,
                "percentage": demographics["countries"][top_country]["percentage"],
            })
        if top_device:
            insights.append({
                "insight": "primary_device",
                "label": f"Most viewers use {top_device}",
                "value": top_device,
                "percentage": demographics["devices"][top_device]["percentage"],
            })
        geo = await self.get_geo_distribution(user_id, "month")
        if len(geo) > 5:
            insights.append({
                "insight": "global_reach",
                "label": "Audience is distributed across many countries",
                "value": len(geo),
            })
        return insights

    async def get_overlapping_audiences(self, user_id_1: str, user_id_2: str) -> dict[str, Any]:
        stmt1 = select(func.count(func.distinct(AnalyticsEvent.session_id))).where(
            AnalyticsEvent.user_id == user_id_1,
            AnalyticsEvent.event_type == "view",
        )
        stmt2 = select(func.count(func.distinct(AnalyticsEvent.session_id))).where(
            AnalyticsEvent.user_id == user_id_2,
            AnalyticsEvent.event_type == "view",
        )
        stmt_overlap = select(func.count(func.distinct(AnalyticsEvent.session_id))).where(
            AnalyticsEvent.user_id == user_id_1,
            AnalyticsEvent.event_type == "view",
            AnalyticsEvent.session_id.in_(
                select(AnalyticsEvent.session_id).where(
                    AnalyticsEvent.user_id == user_id_2,
                    AnalyticsEvent.event_type == "view",
                    AnalyticsEvent.session_id.isnot(None),
                )
            ),
        )
        r1 = await self.session.execute(stmt1)
        r2 = await self.session.execute(stmt2)
        r3 = await self.session.execute(stmt_overlap)
        total_1 = r1.scalar() or 0
        total_2 = r2.scalar() or 0
        overlap = r3.scalar() or 0
        return {
            "user_id_1": user_id_1,
            "user_id_2": user_id_2,
            "audience_1_count": total_1,
            "audience_2_count": total_2,
            "overlapping_count": overlap,
            "overlap_percentage_of_1": round(overlap / max(total_1, 1) * 100, 2),
            "overlap_percentage_of_2": round(overlap / max(total_2, 1) * 100, 2),
        }

    def _apply_period_filter(self, stmt, column, period: str):
        now = datetime.utcnow()
        if period == "day":
            return stmt.where(column >= now - timedelta(days=1))
        if period == "week":
            return stmt.where(column >= now - timedelta(weeks=1))
        if period == "month":
            return stmt.where(column >= now - timedelta(days=30))
        if period == "year":
            return stmt.where(column >= now - timedelta(days=365))
        return stmt
