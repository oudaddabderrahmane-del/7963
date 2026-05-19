import uuid
from datetime import datetime
from typing import Any, Dict, List, Optional

from sqlalchemy import and_, func, or_, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.social_graph import Event, EventParticipant


class EventService:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def create_event(self, data: Dict[str, Any]) -> Event:
        event = Event(
            title=data["title"],
            description=data.get("description"),
            event_type=data["event_type"],
            start_date=data["start_date"],
            end_date=data.get("end_date"),
            location=data.get("location"),
            venue=data.get("venue"),
            city=data.get("city"),
            country=data.get("country"),
            max_participants=data.get("max_participants"),
            cover_url=data.get("cover_url"),
            organizer_id=data["organizer_id"],
            is_published=data.get("is_published", False),
        )
        self.db.add(event)
        await self.db.commit()
        await self.db.refresh(event)
        return event

    async def get_event(self, event_id: uuid.UUID) -> Optional[dict]:
        event = await self.db.get(Event, event_id)
        if not event:
            return None
        participants = await self.db.execute(
            select(EventParticipant).where(EventParticipant.event_id == event_id)
        )
        parts = participants.scalars().all()
        return {
            "id": event.id, "title": event.title, "description": event.description,
            "event_type": event.event_type, "start_date": event.start_date.isoformat() if event.start_date else None,
            "end_date": event.end_date.isoformat() if event.end_date else None,
            "location": event.location, "venue": event.venue, "city": event.city,
            "country": event.country, "max_participants": event.max_participants,
            "cover_url": event.cover_url, "organizer_id": event.organizer_id,
            "is_published": event.is_published,
            "created_at": event.created_at.isoformat() if event.created_at else None,
            "participants": [
                {"user_id": p.user_id, "status": p.status}
                for p in parts
            ],
        }

    async def update_event(self, event_id: uuid.UUID, data: Dict[str, Any]) -> Optional[Event]:
        event = await self.db.get(Event, event_id)
        if not event:
            return None
        for key, value in data.items():
            if hasattr(event, key) and key != "id":
                setattr(event, key, value)
        await self.db.commit()
        await self.db.refresh(event)
        return event

    async def rsvp(self, event_id: uuid.UUID, user_id: uuid.UUID, status: str) -> EventParticipant:
        result = await self.db.execute(
            select(EventParticipant).where(
                EventParticipant.event_id == event_id,
                EventParticipant.user_id == user_id,
            )
        )
        participant = result.scalar_one_or_none()
        if participant:
            participant.status = status
        else:
            participant = EventParticipant(event_id=event_id, user_id=user_id, status=status)
            self.db.add(participant)
        await self.db.commit()
        await self.db.refresh(participant)
        return participant

    async def get_events(
        self, event_type: Optional[str] = None, upcoming: bool = False,
        limit: int = 20, offset: int = 0,
    ) -> List[dict]:
        stmt = select(Event)
        if event_type:
            stmt = stmt.where(Event.event_type == event_type)
        if upcoming:
            stmt = stmt.where(Event.start_date >= datetime.utcnow())
        stmt = stmt.order_by(Event.start_date.asc()).offset(offset).limit(limit)
        result = await self.db.execute(stmt)
        events = result.scalars().all()
        return [
            {
                "id": e.id, "title": e.title, "event_type": e.event_type,
                "start_date": e.start_date.isoformat() if e.start_date else None,
                "location": e.location, "city": e.city, "country": e.country,
                "organizer_id": e.organizer_id, "is_published": e.is_published,
                "created_at": e.created_at.isoformat() if e.created_at else None,
            }
            for e in events
        ]

    async def get_my_events(self, user_id: uuid.UUID) -> List[dict]:
        stmt = select(Event).where(Event.organizer_id == user_id)
        result = await self.db.execute(stmt)
        events = result.scalars().all()
        return [
            {
                "id": e.id, "title": e.title, "event_type": e.event_type,
                "start_date": e.start_date.isoformat() if e.start_date else None,
                "location": e.location,
            }
            for e in events
        ]

    async def get_calendar(self, user_id: uuid.UUID, start_date: datetime, end_date: datetime) -> List[dict]:
        stmt = (
            select(Event)
            .join(EventParticipant, EventParticipant.event_id == Event.id)
            .where(
                EventParticipant.user_id == user_id,
                Event.start_date >= start_date,
                Event.start_date <= end_date,
            )
            .order_by(Event.start_date.asc())
        )
        result = await self.db.execute(stmt)
        events = result.scalars().all()
        return [
            {
                "id": e.id, "title": e.title, "event_type": e.event_type,
                "start_date": e.start_date.isoformat() if e.start_date else None,
                "end_date": e.end_date.isoformat() if e.end_date else None,
                "location": e.location,
            }
            for e in events
        ]

    async def get_event_participants(self, event_id: uuid.UUID) -> Dict[str, list]:
        result = await self.db.execute(
            select(EventParticipant).where(EventParticipant.event_id == event_id)
        )
        participants = result.scalars().all()
        grouped: Dict[str, list] = {"going": [], "interested": [], "not_going": []}
        for p in participants:
            grouped.setdefault(p.status, []).append({
                "user_id": p.user_id, "created_at": p.created_at.isoformat() if p.created_at else None,
            })
        return grouped

    async def get_upcoming_events(self, user_id: uuid.UUID, limit: int = 10) -> List[dict]:
        stmt = (
            select(Event)
            .where(
                Event.start_date >= datetime.utcnow(),
                Event.is_published == True,
            )
            .order_by(Event.start_date.asc())
            .limit(limit)
        )
        result = await self.db.execute(stmt)
        events = result.scalars().all()
        return [
            {
                "id": e.id, "title": e.title, "event_type": e.event_type,
                "start_date": e.start_date.isoformat() if e.start_date else None,
                "location": e.location,
            }
            for e in events
        ]
