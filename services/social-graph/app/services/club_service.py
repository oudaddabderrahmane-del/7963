import uuid
from typing import List, Optional

from sqlalchemy import or_, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.social_graph import Club, ClubMember


class ClubService:
    def __init__(self, db: AsyncSession):
        self.db = db

    def _to_slug(self, name: str) -> str:
        return name.lower().replace(" ", "-").replace("_", "-")[:255]

    async def create_club(
        self, name: str, description: str, owner_id: uuid.UUID,
        category: str = "riders", is_private: bool = False,
    ) -> Club:
        slug = self._to_slug(name)
        existing = await self.db.execute(select(Club).where(Club.slug == slug))
        if existing.scalar_one_or_none():
            slug = f"{slug}-{uuid.uuid4().hex[:8]}"
        club = Club(
            name=name, slug=slug, description=description,
            owner_id=owner_id, category=category, is_private=is_private,
            member_count=1,
        )
        self.db.add(club)
        await self.db.flush()
        member = ClubMember(club_id=club.id, user_id=owner_id, role="owner")
        self.db.add(member)
        await self.db.commit()
        await self.db.refresh(club)
        return club

    async def get_club(self, slug: str) -> Optional[dict]:
        result = await self.db.execute(select(Club).where(Club.slug == slug))
        club = result.scalar_one_or_none()
        if not club:
            return None
        members_result = await self.db.execute(
            select(ClubMember).where(ClubMember.club_id == club.id)
        )
        members = members_result.scalars().all()
        return {
            "id": club.id, "name": club.name, "slug": club.slug,
            "description": club.description, "cover_url": club.cover_url,
            "owner_id": club.owner_id, "category": club.category,
            "is_private": club.is_private, "member_count": club.member_count,
            "created_at": club.created_at.isoformat() if club.created_at else None,
            "members": [
                {"user_id": m.user_id, "role": m.role, "joined_at": m.joined_at.isoformat() if m.joined_at else None}
                for m in members
            ],
        }

    async def join_club(self, club_id: uuid.UUID, user_id: uuid.UUID) -> bool:
        club = await self.db.get(Club, club_id)
        if not club:
            raise ValueError("Club not found")
        existing = await self.db.execute(
            select(ClubMember).where(
                ClubMember.club_id == club_id, ClubMember.user_id == user_id
            )
        )
        if existing.scalar_one_or_none():
            raise ValueError("Already a member")
        if club.is_private:
            raise ValueError("Club is private, join request required")
        member = ClubMember(club_id=club_id, user_id=user_id, role="member")
        self.db.add(member)
        club.member_count = (club.member_count or 0) + 1
        await self.db.commit()
        return True

    async def leave_club(self, club_id: uuid.UUID, user_id: uuid.UUID) -> bool:
        result = await self.db.execute(
            select(ClubMember).where(
                ClubMember.club_id == club_id, ClubMember.user_id == user_id
            )
        )
        member = result.scalar_one_or_none()
        if not member:
            return False
        await self.db.delete(member)
        club = await self.db.get(Club, club_id)
        if club:
            club.member_count = max(0, (club.member_count or 1) - 1)
        await self.db.commit()
        return True

    async def approve_member(self, club_id: uuid.UUID, user_id: uuid.UUID, admin_id: uuid.UUID) -> bool:
        admin = await self.db.execute(
            select(ClubMember).where(
                ClubMember.club_id == club_id, ClubMember.user_id == admin_id
            )
        )
        admin_member = admin.scalar_one_or_none()
        if not admin_member or admin_member.role not in ("owner", "admin"):
            raise ValueError("Not authorized")
        existing = await self.db.execute(
            select(ClubMember).where(
                ClubMember.club_id == club_id, ClubMember.user_id == user_id
            )
        )
        member = existing.scalar_one_or_none()
        if member:
            member.role = "member"
        else:
            self.db.add(ClubMember(club_id=club_id, user_id=user_id, role="member"))
        club = await self.db.get(Club, club_id)
        if club:
            club.member_count = (club.member_count or 0) + 1
        await self.db.commit()
        return True

    async def remove_member(self, club_id: uuid.UUID, user_id: uuid.UUID, admin_id: uuid.UUID) -> bool:
        admin = await self.db.execute(
            select(ClubMember).where(
                ClubMember.club_id == club_id, ClubMember.user_id == admin_id
            )
        )
        admin_member = admin.scalar_one_or_none()
        if not admin_member or admin_member.role not in ("owner", "admin"):
            raise ValueError("Not authorized")
        result = await self.db.execute(
            select(ClubMember).where(
                ClubMember.club_id == club_id, ClubMember.user_id == user_id
            )
        )
        member = result.scalar_one_or_none()
        if not member:
            return False
        await self.db.delete(member)
        club = await self.db.get(Club, club_id)
        if club:
            club.member_count = max(0, (club.member_count or 1) - 1)
        await self.db.commit()
        return True

    async def get_clubs(self, category: Optional[str] = None, limit: int = 20, offset: int = 0) -> List[dict]:
        stmt = select(Club)
        if category:
            stmt = stmt.where(Club.category == category)
        stmt = stmt.order_by(Club.member_count.desc()).offset(offset).limit(limit)
        result = await self.db.execute(stmt)
        clubs = result.scalars().all()
        return [
            {
                "id": c.id, "name": c.name, "slug": c.slug,
                "description": c.description, "category": c.category,
                "is_private": c.is_private, "member_count": c.member_count,
                "created_at": c.created_at.isoformat() if c.created_at else None,
            }
            for c in clubs
        ]

    async def get_my_clubs(self, user_id: uuid.UUID) -> List[dict]:
        stmt = select(Club).where(Club.owner_id == user_id)
        result = await self.db.execute(stmt)
        clubs = result.scalars().all()
        return [
            {
                "id": c.id, "name": c.name, "slug": c.slug,
                "category": c.category, "member_count": c.member_count,
                "created_at": c.created_at.isoformat() if c.created_at else None,
            }
            for c in clubs
        ]

    async def search_clubs(self, query: str) -> List[dict]:
        stmt = select(Club).where(
            or_(
                Club.name.ilike(f"%{query}%"),
                Club.description.ilike(f"%{query}%"),
            )
        ).limit(20)
        result = await self.db.execute(stmt)
        clubs = result.scalars().all()
        return [
            {
                "id": c.id, "name": c.name, "slug": c.slug,
                "category": c.category, "member_count": c.member_count,
            }
            for c in clubs
        ]
