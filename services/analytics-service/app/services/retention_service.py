import math
from typing import Any
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession
from app.models.analytics import VideoRetention


class RetentionService:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def get_retention_data(self, video_id: str) -> list[dict[str, Any]]:
        stmt = select(VideoRetention).where(VideoRetention.video_id == video_id)
        result = await self.session.execute(stmt)
        records = result.scalars().all()
        if not records:
            return []

        max_duration = max(r.watch_duration for r in records if r.watch_duration > 0)
        if max_duration == 0:
            max_duration = 1.0

        bucket_size = max(1.0, max_duration / 100)
        bucket_count = min(100, int(math.ceil(max_duration / bucket_size)))
        buckets: list[int] = [0] * bucket_count
        for r in records:
            if r.watch_duration > 0:
                idx = min(bucket_count - 1, int(r.watch_duration / bucket_size))
                buckets[idx] += 1

        total = len(records)
        graph: list[dict[str, Any]] = []
        for i, count in enumerate(buckets):
            second = round(i * bucket_size, 1)
            percent = round((count / max(total, 1)) * 100, 1)
            graph.append({"second": second, "viewers_percent": percent})
        return graph

    async def get_average_view_duration(self, video_id: str) -> float:
        stmt = select(func.avg(VideoRetention.watch_duration)).where(
            VideoRetention.video_id == video_id,
            VideoRetention.watch_duration > 0,
        )
        result = await self.session.execute(stmt)
        avg = result.scalar()
        return round(float(avg), 2) if avg else 0.0

    async def get_drop_off_points(self, video_id: str) -> list[dict[str, Any]]:
        retention = await self.get_retention_data(video_id)
        drop_offs: list[dict[str, Any]] = []
        for i in range(1, len(retention)):
            prev_pct = retention[i - 1]["viewers_percent"]
            curr_pct = retention[i]["viewers_percent"]
            if prev_pct > 0 and prev_pct - curr_pct > 5.0:
                drop_offs.append({
                    "second": retention[i]["second"],
                    "drop_percent": round(prev_pct - curr_pct, 2),
                    "viewers_before": prev_pct,
                    "viewers_after": curr_pct,
                })
        return drop_offs

    async def get_completion_rate(self, video_id: str) -> float:
        stmt = select(
            func.count().label("total"),
            func.sum(case((VideoRetention.completion_percentage >= 100, 1), else_=0)).label("completed"),
        ).where(VideoRetention.video_id == video_id)
        result = await self.session.execute(stmt)
        row = result.one()
        total = row.total or 0
        if total == 0:
            return 0.0
        return round((row.completed or 0) / total * 100, 2)

    async def get_comparison_retention(self, video_ids: list[str]) -> dict[str, list[dict[str, Any]]]:
        result: dict[str, list[dict[str, Any]]] = {}
        for vid in video_ids:
            result[vid] = await self.get_retention_data(vid)
        return result
