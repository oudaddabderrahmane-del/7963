import uuid
from typing import Any, Dict, List, Optional

from sqlalchemy import or_, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.social_graph import Team, TeamMember


class TeamService:
    def __init__(self, db: AsyncSession):
        self.db = db

    def _to_slug(self, name: str) -> str:
        return name.lower().replace(" ", "-").replace("_", "-")[:255]

    async def create_team(
        self, name: str, description: str, owner_id: uuid.UUID,
        logo_url: Optional[str] = None,
    ) -> Team:
        slug = self._to_slug(name)
        existing = await self.db.execute(select(Team).where(Team.slug == slug))
        if existing.scalar_one_or_none():
            slug = f"{slug}-{uuid.uuid4().hex[:8]}"
        team = Team(
            name=name, slug=slug, description=description,
            owner_id=owner_id, logo_url=logo_url, member_count=1,
        )
        self.db.add(team)
        await self.db.flush()
        member = TeamMember(team_id=team.id, user_id=owner_id, role="owner")
        self.db.add(member)
        await self.db.commit()
        await self.db.refresh(team)
        return team

    async def get_team(self, slug: str) -> Optional[dict]:
        result = await self.db.execute(select(Team).where(Team.slug == slug))
        team = result.scalar_one_or_none()
        if not team:
            return None
        members_result = await self.db.execute(
            select(TeamMember).where(TeamMember.team_id == team.id)
        )
        members = members_result.scalars().all()
        return {
            "id": team.id, "name": team.name, "slug": team.slug,
            "description": team.description, "logo_url": team.logo_url,
            "cover_url": team.cover_url, "owner_id": team.owner_id,
            "member_count": team.member_count, "is_verified": team.is_verified,
            "created_at": team.created_at.isoformat() if team.created_at else None,
            "updated_at": team.updated_at.isoformat() if team.updated_at else None,
            "members": [
                {
                    "user_id": m.user_id, "role": m.role,
                    "joined_at": m.joined_at.isoformat() if m.joined_at else None,
                }
                for m in members
            ],
        }

    async def add_member(
        self, team_id: uuid.UUID, user_id: uuid.UUID,
        admin_id: uuid.UUID, role: str = "member",
    ) -> TeamMember:
        admin = await self.db.execute(
            select(TeamMember).where(
                TeamMember.team_id == team_id, TeamMember.user_id == admin_id
            )
        )
        admin_member = admin.scalar_one_or_none()
        if not admin_member or admin_member.role not in ("owner", "admin"):
            raise ValueError("Not authorized")
        existing = await self.db.execute(
            select(TeamMember).where(
                TeamMember.team_id == team_id, TeamMember.user_id == user_id
            )
        )
        if existing.scalar_one_or_none():
            raise ValueError("Already a member")
        member = TeamMember(team_id=team_id, user_id=user_id, role=role)
        self.db.add(member)
        team = await self.db.get(Team, team_id)
        if team:
            team.member_count = (team.member_count or 0) + 1
        await self.db.commit()
        await self.db.refresh(member)
        return member

    async def remove_member(self, team_id: uuid.UUID, user_id: uuid.UUID, admin_id: uuid.UUID) -> bool:
        admin = await self.db.execute(
            select(TeamMember).where(
                TeamMember.team_id == team_id, TeamMember.user_id == admin_id
            )
        )
        admin_member = admin.scalar_one_or_none()
        if not admin_member or admin_member.role not in ("owner", "admin"):
            raise ValueError("Not authorized")
        result = await self.db.execute(
            select(TeamMember).where(
                TeamMember.team_id == team_id, TeamMember.user_id == user_id
            )
        )
        member = result.scalar_one_or_none()
        if not member:
            return False
        await self.db.delete(member)
        team = await self.db.get(Team, team_id)
        if team:
            team.member_count = max(0, (team.member_count or 1) - 1)
        await self.db.commit()
        return True

    async def update_member_role(
        self, team_id: uuid.UUID, user_id: uuid.UUID,
        admin_id: uuid.UUID, new_role: str,
    ) -> bool:
        admin = await self.db.execute(
            select(TeamMember).where(
                TeamMember.team_id == team_id, TeamMember.user_id == admin_id
            )
        )
        admin_member = admin.scalar_one_or_none()
        if not admin_member or admin_member.role != "owner":
            raise ValueError("Only owner can change roles")
        result = await self.db.execute(
            select(TeamMember).where(
                TeamMember.team_id == team_id, TeamMember.user_id == user_id
            )
        )
        member = result.scalar_one_or_none()
        if not member:
            return False
        member.role = new_role
        await self.db.commit()
        return True

    async def get_teams(self, limit: int = 20, offset: int = 0) -> List[dict]:
        stmt = select(Team).order_by(Team.member_count.desc()).offset(offset).limit(limit)
        result = await self.db.execute(stmt)
        teams = result.scalars().all()
        return [
            {
                "id": t.id, "name": t.name, "slug": t.slug,
                "description": t.description, "logo_url": t.logo_url,
                "owner_id": t.owner_id, "member_count": t.member_count,
                "is_verified": t.is_verified,
                "created_at": t.created_at.isoformat() if t.created_at else None,
            }
            for t in teams
        ]

    async def get_my_teams(self, user_id: uuid.UUID) -> List[dict]:
        stmt = select(Team).where(Team.owner_id == user_id)
        result = await self.db.execute(stmt)
        teams = result.scalars().all()
        return [
            {
                "id": t.id, "name": t.name, "slug": t.slug,
                "member_count": t.member_count, "is_verified": t.is_verified,
                "created_at": t.created_at.isoformat() if t.created_at else None,
            }
            for t in teams
        ]

    async def search_teams(self, query: str) -> List[dict]:
        stmt = select(Team).where(
            Team.name.ilike(f"%{query}%")
        ).limit(20)
        result = await self.db.execute(stmt)
        teams = result.scalars().all()
        return [
            {
                "id": t.id, "name": t.name, "slug": t.slug,
                "member_count": t.member_count,
            }
            for t in teams
        ]
