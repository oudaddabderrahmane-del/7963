import asyncio
import json
import logging
from datetime import datetime
from typing import Any
from fastapi import APIRouter, Depends, HTTPException, WebSocket, WebSocketDisconnect, Query
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.analytics import AnalyticsEvent, RevenueAnalytics, LiveAnalytics, CreatorDailyMetrics
from app.services.aggregation_service import AnalyticsAggregationService
from app.services.retention_service import RetentionService
from app.services.audience_service import AudienceService
from app.services.ai_analytics import AIAnalyticsService
from app.websocket.manager import AnalyticsWebSocketManager

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/v1/analytics", tags=["analytics"])


async def get_db() -> AsyncSession:
    from app.main import get_async_session
    async for session in get_async_session():
        yield session


ws_manager = AnalyticsWebSocketManager()


def _parse_period(period: str) -> str:
    if period not in ("day", "week", "month", "year", "all"):
        return "all"
    return period


@router.get("/overview/{user_id}")
async def get_overview(user_id: str, period: str = Query("month"), db: AsyncSession = Depends(get_db)):
    period = _parse_period(period)
    agg = AnalyticsAggregationService(db)
    total_views = await agg.get_total_views(user_id, period)
    unique_viewers = await agg.get_unique_viewers(user_id, period)
    watch_time = await agg.get_watch_time(user_id, period)
    engagement_rate = await agg.get_engagement_rate(user_id, period)
    ctr = await agg.get_ctr(user_id, period)
    metrics_stmt = select(
        func.sum(CreatorDailyMetrics.subscribers_gained).label("gained"),
        func.sum(CreatorDailyMetrics.revenue).label("revenue"),
    ).where(CreatorDailyMetrics.user_id == user_id)
    metrics_result = await db.execute(metrics_stmt)
    metrics_row = metrics_result.one()
    subscribers_gained = metrics_row.gained or 0
    revenue = float(metrics_row.revenue or 0.0)
    prev_period = await _get_previous_period_views(agg, user_id, period)
    current_views = total_views
    views_change = _calc_change(current_views, prev_period)
    prev_watch = await _get_previous_period_watch(agg, user_id, period)
    watch_time_change = _calc_change(watch_time, prev_watch)
    return {
        "user_id": user_id,
        "period": period,
        "total_views": total_views,
        "unique_viewers": unique_viewers,
        "watch_time": round(watch_time, 2),
        "subscribers_gained": subscribers_gained,
        "engagement_rate": round(engagement_rate, 2),
        "ctr": round(ctr, 2),
        "revenue": revenue,
        "views_change": views_change,
        "watch_time_change": watch_time_change,
    }


@router.get("/views/{user_id}")
async def get_views(
    user_id: str,
    period: str = Query("month"),
    interval: str = Query("daily"),
    db: AsyncSession = Depends(get_db),
):
    period = _parse_period(period)
    agg = AnalyticsAggregationService(db)
    if interval == "hourly":
        from datetime import timedelta
        now = datetime.utcnow()
        results = []
        for h in range(24):
            hour_start = now.replace(hour=h, minute=0, second=0, microsecond=0)
            hour_end = hour_start + timedelta(hours=1)
            stmt = select(func.count()).where(
                AnalyticsEvent.user_id == user_id,
                AnalyticsEvent.event_type == "view",
                AnalyticsEvent.created_at >= hour_start,
                AnalyticsEvent.created_at < hour_end,
            )
            result = await db.execute(stmt)
            results.append({"hour": h, "views": result.scalar() or 0})
        return {"user_id": user_id, "interval": "hourly", "data": results}
    data = await agg.get_views_over_time(user_id, period)
    return {"user_id": user_id, "interval": "daily", "data": data}


@router.get("/watch-time/{user_id}")
async def get_watch_time(user_id: str, period: str = Query("month"), db: AsyncSession = Depends(get_db)):
    period = _parse_period(period)
    agg = AnalyticsAggregationService(db)
    data = await agg.get_watch_time_over_time(user_id, period)
    return {"user_id": user_id, "period": period, "data": data}


@router.get("/retention/{video_id}")
async def get_retention(video_id: str, db: AsyncSession = Depends(get_db)):
    svc = RetentionService(db)
    data = await svc.get_retention_data(video_id)
    avg_duration = await svc.get_average_view_duration(video_id)
    completion_rate = await svc.get_completion_rate(video_id)
    drop_offs = await svc.get_drop_off_points(video_id)
    return {
        "video_id": video_id,
        "retention_graph": data,
        "average_view_duration": avg_duration,
        "completion_rate": completion_rate,
        "drop_off_points": drop_offs,
    }


@router.get("/demographics/{user_id}")
async def get_demographics(user_id: str, period: str = Query("month"), db: AsyncSession = Depends(get_db)):
    period = _parse_period(period)
    svc = AudienceService(db)
    data = await svc.get_demographics(user_id, period)
    return {"user_id": user_id, "period": period, **data}


@router.get("/traffic-sources/{user_id}")
async def get_traffic_sources(user_id: str, period: str = Query("month"), db: AsyncSession = Depends(get_db)):
    period = _parse_period(period)
    svc = AudienceService(db)
    sources = await svc.get_traffic_sources(user_id, period)
    total = sum(sources.values())
    data = [
        {"source": k, "views": v, "percentage": round(v / max(total, 1) * 100, 2)}
        for k, v in sorted(sources.items(), key=lambda x: -x[1])
    ]
    return {"user_id": user_id, "period": period, "sources": data}


@router.get("/revenue/{user_id}")
async def get_revenue(user_id: str, period: str = Query("month"), db: AsyncSession = Depends(get_db)):
    period = _parse_period(period)
    stmt = select(RevenueAnalytics).where(RevenueAnalytics.user_id == user_id)
    from datetime import timedelta
    now = datetime.utcnow()
    if period == "day":
        stmt = stmt.where(RevenueAnalytics.date >= now - timedelta(days=1))
    elif period == "week":
        stmt = stmt.where(RevenueAnalytics.date >= now - timedelta(weeks=1))
    elif period == "month":
        stmt = stmt.where(RevenueAnalytics.date >= now - timedelta(days=30))
    elif period == "year":
        stmt = stmt.where(RevenueAnalytics.date >= now - timedelta(days=365))
    stmt = stmt.order_by(RevenueAnalytics.date)
    result = await db.execute(stmt)
    records = result.scalars().all()
    totals = {
        "total_revenue": 0.0,
        "ad_revenue": 0.0,
        "subscription_revenue": 0.0,
        "donation_revenue": 0.0,
        "sponsorship_revenue": 0.0,
        "affiliate_revenue": 0.0,
        "views": 0,
        "monetized_views": 0,
    }
    for r in records:
        totals["total_revenue"] += r.total_revenue
        totals["ad_revenue"] += r.ad_revenue
        totals["subscription_revenue"] += r.subscription_revenue
        totals["donation_revenue"] += r.donation_revenue
        totals["sponsorship_revenue"] += r.sponsorship_revenue
        totals["affiliate_revenue"] += r.affiliate_revenue
        totals["views"] += r.views
        totals["monetized_views"] += r.monetized_views
    daily = [
        {
            "date": str(r.date),
            "total_revenue": r.total_revenue,
            "ad_revenue": r.ad_revenue,
            "subscription_revenue": r.subscription_revenue,
            "donation_revenue": r.donation_revenue,
            "sponsorship_revenue": r.sponsorship_revenue,
            "affiliate_revenue": r.affiliate_revenue,
            "rpm": r.rpm,
            "cpm": r.cpm,
            "views": r.views,
        }
        for r in records
    ]
    return {"user_id": user_id, "period": period, "totals": totals, "daily": daily}


@router.get("/live/{stream_id}")
async def get_live_analytics(stream_id: str, db: AsyncSession = Depends(get_db)):
    stmt = select(LiveAnalytics).where(
        LiveAnalytics.stream_id == stream_id
    ).order_by(LiveAnalytics.created_at.desc()).limit(1)
    result = await db.execute(stmt)
    record = result.scalar_one_or_none()
    if not record:
        return {
            "stream_id": stream_id,
            "viewer_count_peak": 0,
            "viewer_count_avg": 0,
            "watch_time_total": 0,
            "likes": 0,
            "comments": 0,
            "shares": 0,
            "duration_seconds": 0,
            "dropped_frames": 0,
            "bitrate_avg": 0,
            "stream_health_score": 1.0,
        }
    return {
        "stream_id": stream_id,
        "viewer_count_peak": record.viewer_count_peak,
        "viewer_count_avg": record.viewer_count_avg,
        "watch_time_total": record.watch_time_total,
        "likes": record.likes,
        "comments": record.comments,
        "shares": record.shares,
        "duration_seconds": record.duration_seconds,
        "dropped_frames": record.dropped_frames,
        "bitrate_avg": record.bitrate_avg,
        "stream_health_score": record.stream_health_score,
    }


@router.get("/ai/viral-score/{video_id}")
async def get_viral_score(video_id: str, db: AsyncSession = Depends(get_db)):
    svc = AIAnalyticsService(db)
    result = await svc.predict_viral_score(video_id)
    return result


@router.get("/ai/thumbnail-score/{video_id}")
async def get_thumbnail_score(video_id: str, db: AsyncSession = Depends(get_db)):
    svc = AIAnalyticsService(db)
    result = await svc.predict_thumbnail_effectiveness(video_id)
    return result


@router.get("/ai/upload-time/{user_id}")
async def get_upload_time(user_id: str, db: AsyncSession = Depends(get_db)):
    svc = AIAnalyticsService(db)
    result = await svc.predict_best_upload_time(user_id)
    return result


@router.get("/ai/audience-clusters/{user_id}")
async def get_audience_clusters(user_id: str, db: AsyncSession = Depends(get_db)):
    svc = AIAnalyticsService(db)
    clusters = await svc.cluster_audience(user_id)
    return {"user_id": user_id, "clusters": clusters}


@router.get("/ai/growth-prediction/{user_id}")
async def get_growth_prediction(user_id: str, db: AsyncSession = Depends(get_db)):
    svc = AIAnalyticsService(db)
    result = await svc.predict_creator_growth(user_id)
    return result


@router.websocket("/ws/analytics/{user_id}")
async def analytics_websocket(websocket: WebSocket, user_id: str):
    await ws_manager.connect(websocket, user_id)
    ping_task = asyncio.create_task(ws_manager.start_ping_pong(websocket))
    try:
        while True:
            data = await websocket.receive_text()
            try:
                msg = json.loads(data)
                msg_type = msg.get("type", "")
                if msg_type == "subscribe_stream":
                    stream_id = msg.get("stream_id")
                    if stream_id:
                        await ws_manager.subscribe_stream(websocket, stream_id)
                        await websocket.send_json({"type": "subscribed", "stream_id": stream_id})
                elif msg_type == "ping":
                    await websocket.send_json({"type": "pong"})
            except json.JSONDecodeError:
                pass
    except WebSocketDisconnect:
        pass
    except Exception as e:
        logger.error(f"WebSocket error for {user_id}: {e}")
    finally:
        ping_task.cancel()
        ws_manager.disconnect(websocket, user_id)


@router.post("/track")
async def track_event(payload: dict[str, Any], db: AsyncSession = Depends(get_db)):
    event_type = payload.get("event_type")
    if not event_type:
        raise HTTPException(status_code=422, detail="event_type is required")
    event = AnalyticsEvent(
        user_id=payload.get("user_id"),
        video_id=payload.get("video_id"),
        event_type=event_type,
        metadata=payload.get("metadata", {}),
        device_type=payload.get("device_type"),
        browser=payload.get("browser"),
        os=payload.get("os"),
        country=payload.get("country"),
        city=payload.get("city"),
        ip_address=payload.get("ip_address"),
        user_agent=payload.get("user_agent"),
        referrer=payload.get("referrer"),
        session_id=payload.get("session_id"),
    )
    db.add(event)
    await db.commit()
    await db.refresh(event)
    return {"status": "tracked", "event_id": str(event.id)}


async def _get_previous_period_views(agg: AnalyticsAggregationService, user_id: str, period: str) -> int:
    if period == "day":
        return await agg.get_total_views(user_id, "day")
    elif period == "week":
        return await agg.get_total_views(user_id, "week")
    elif period == "month":
        return await agg.get_total_views(user_id, "month")
    return 0


async def _get_previous_period_watch(agg: AnalyticsAggregationService, user_id: str, period: str) -> float:
    if period == "day":
        return await agg.get_watch_time(user_id, "day")
    elif period == "week":
        return await agg.get_watch_time(user_id, "week")
    elif period == "month":
        return await agg.get_watch_time(user_id, "month")
    return 0.0


def _calc_change(current: float, previous: float) -> float:
    if previous == 0:
        return 0.0
    return round((current - previous) / previous * 100, 2)



