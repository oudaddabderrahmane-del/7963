import uuid
from typing import Dict, List, Optional

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.social_graph import Reaction


class ReactionService:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def react(
        self, user_id: uuid.UUID, target_type: str,
        target_id: uuid.UUID, reaction_type: str,
    ) -> Reaction:
        result = await self.db.execute(
            select(Reaction).where(
                Reaction.user_id == user_id,
                Reaction.target_type == target_type,
                Reaction.target_id == target_id,
            )
        )
        existing = result.scalar_one_or_none()
        if existing:
            if existing.reaction_type == reaction_type:
                await self.db.delete(existing)
                await self.db.commit()
                raise ValueError("Reaction toggled off")
            existing.reaction_type = reaction_type
            await self.db.commit()
            await self.db.refresh(existing)
            return existing
        reaction = Reaction(
            user_id=user_id, target_type=target_type,
            target_id=target_id, reaction_type=reaction_type,
        )
        self.db.add(reaction)
        await self.db.commit()
        await self.db.refresh(reaction)
        return reaction

    async def remove_reaction(self, user_id: uuid.UUID, target_type: str, target_id: uuid.UUID) -> bool:
        result = await self.db.execute(
            select(Reaction).where(
                Reaction.user_id == user_id,
                Reaction.target_type == target_type,
                Reaction.target_id == target_id,
            )
        )
        reaction = result.scalar_one_or_none()
        if not reaction:
            return False
        await self.db.delete(reaction)
        await self.db.commit()
        return True

    async def get_reactions(self, target_type: str, target_id: uuid.UUID) -> Dict[str, list]:
        result = await self.db.execute(
            select(Reaction).where(
                Reaction.target_type == target_type,
                Reaction.target_id == target_id,
            )
        )
        reactions = result.scalars().all()
        grouped: Dict[str, list] = {}
        for r in reactions:
            grouped.setdefault(r.reaction_type, []).append({
                "user_id": r.user_id,
                "created_at": r.created_at.isoformat() if r.created_at else None,
            })
        return grouped

    async def get_reaction_counts(self, target_type: str, target_id: uuid.UUID) -> Dict[str, int]:
        result = await self.db.execute(
            select(
                Reaction.reaction_type,
                func.count().label("count"),
            )
            .where(
                Reaction.target_type == target_type,
                Reaction.target_id == target_id,
            )
            .group_by(Reaction.reaction_type)
        )
        return {row.reaction_type: row.count for row in result.fetchall()}

    async def has_reacted(self, user_id: uuid.UUID, target_type: str, target_id: uuid.UUID) -> Optional[str]:
        result = await self.db.execute(
            select(Reaction).where(
                Reaction.user_id == user_id,
                Reaction.target_type == target_type,
                Reaction.target_id == target_id,
            )
        )
        reaction = result.scalar_one_or_none()
        return reaction.reaction_type if reaction else None

    async def get_user_reactions(self, user_id: uuid.UUID, target_type: str) -> List[dict]:
        result = await self.db.execute(
            select(Reaction)
            .where(Reaction.user_id == user_id, Reaction.target_type == target_type)
            .order_by(Reaction.created_at.desc())
            .limit(50)
        )
        reactions = result.scalars().all()
        return [
            {
                "id": r.id, "target_type": r.target_type,
                "target_id": str(r.target_id), "reaction_type": r.reaction_type,
                "created_at": r.created_at.isoformat() if r.created_at else None,
            }
            for r in reactions
        ]
