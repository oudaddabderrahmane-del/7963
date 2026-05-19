import uuid
from typing import Any, Dict, List, Optional

from sqlalchemy import func, or_, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.social_graph import (
    Community,
    CommunityComment,
    CommunityPost,
)


class CommunityService:
    def __init__(self, db: AsyncSession):
        self.db = db

    def _to_slug(self, name: str) -> str:
        return name.lower().replace(" ", "-").replace("_", "-")[:255]

    async def create_community(
        self, name: str, description: str, owner_id: uuid.UUID,
        community_type: str = "open", rules: Optional[Dict] = None,
    ) -> Community:
        slug = self._to_slug(name)
        existing = await self.db.execute(
            select(Community).where(Community.slug == slug)
        )
        if existing.scalar_one_or_none():
            slug = f"{slug}-{uuid.uuid4().hex[:8]}"
        community = Community(
            name=name, slug=slug, description=description,
            owner_id=owner_id, type=community_type, rules=rules,
        )
        self.db.add(community)
        await self.db.commit()
        await self.db.refresh(community)
        return community

    async def get_community(self, slug: str) -> Optional[Community]:
        result = await self.db.execute(
            select(Community).where(Community.slug == slug)
        )
        return result.scalar_one_or_none()

    async def join_community(self, community_id: uuid.UUID, user_id: uuid.UUID) -> bool:
        comm = await self.db.get(Community, community_id)
        if not comm:
            raise ValueError("Community not found")
        if comm.type == "closed":
            raise ValueError("This community is closed")
        comm.member_count = (comm.member_count or 0) + 1
        await self.db.commit()
        return True

    async def leave_community(self, community_id: uuid.UUID, user_id: uuid.UUID) -> bool:
        comm = await self.db.get(Community, community_id)
        if not comm:
            raise ValueError("Community not found")
        comm.member_count = max(0, (comm.member_count or 1) - 1)
        await self.db.commit()
        return True

    async def create_post(
        self, community_id: uuid.UUID, user_id: uuid.UUID,
        content: str, media_urls: Optional[List[str]] = None,
    ) -> CommunityPost:
        comm = await self.db.get(Community, community_id)
        if not comm:
            raise ValueError("Community not found")
        post = CommunityPost(
            community_id=community_id, user_id=user_id,
            content=content, media_urls=media_urls,
        )
        self.db.add(post)
        comm.post_count = (comm.post_count or 0) + 1
        await self.db.commit()
        await self.db.refresh(post)
        return post

    async def get_posts(self, community_id: uuid.UUID, limit: int = 20, offset: int = 0) -> List[dict]:
        stmt = (
            select(CommunityPost)
            .where(CommunityPost.community_id == community_id)
            .order_by(CommunityPost.is_pinned.desc(), CommunityPost.created_at.desc())
            .offset(offset).limit(limit)
        )
        result = await self.db.execute(stmt)
        posts = result.scalars().all()
        return [
            {
                "id": p.id, "community_id": p.community_id, "user_id": p.user_id,
                "content": p.content, "media_urls": p.media_urls,
                "like_count": p.like_count, "comment_count": p.comment_count,
                "is_pinned": p.is_pinned, "is_announcement": p.is_announcement,
                "created_at": p.created_at.isoformat() if p.created_at else None,
                "updated_at": p.updated_at.isoformat() if p.updated_at else None,
            }
            for p in posts
        ]

    async def create_comment(self, post_id: uuid.UUID, user_id: uuid.UUID, content: str) -> CommunityComment:
        post = await self.db.get(CommunityPost, post_id)
        if not post:
            raise ValueError("Post not found")
        comment = CommunityComment(post_id=post_id, user_id=user_id, content=content)
        self.db.add(comment)
        post.comment_count = (post.comment_count or 0) + 1
        await self.db.commit()
        await self.db.refresh(comment)
        return comment

    async def get_comments(self, post_id: uuid.UUID, limit: int = 20, offset: int = 0) -> List[dict]:
        stmt = (
            select(CommunityComment)
            .where(CommunityComment.post_id == post_id)
            .order_by(CommunityComment.created_at.asc())
            .offset(offset).limit(limit)
        )
        result = await self.db.execute(stmt)
        comments = result.scalars().all()
        return [
            {
                "id": c.id, "post_id": c.post_id, "user_id": c.user_id,
                "content": c.content, "like_count": c.like_count,
                "created_at": c.created_at.isoformat() if c.created_at else None,
            }
            for c in comments
        ]

    async def get_communities(self, category: Optional[str] = None, limit: int = 20, offset: int = 0) -> List[dict]:
        stmt = select(Community)
        if category:
            stmt = stmt.where(Community.type == category)
        stmt = stmt.order_by(Community.member_count.desc()).offset(offset).limit(limit)
        result = await self.db.execute(stmt)
        communities = result.scalars().all()
        return [
            {
                "id": c.id, "name": c.name, "slug": c.slug,
                "description": c.description, "cover_url": c.cover_url,
                "owner_id": c.owner_id, "type": c.type,
                "member_count": c.member_count, "post_count": c.post_count,
                "created_at": c.created_at.isoformat() if c.created_at else None,
            }
            for c in communities
        ]

    async def get_my_communities(self, user_id: uuid.UUID) -> List[dict]:
        stmt = select(Community).where(Community.owner_id == user_id)
        result = await self.db.execute(stmt)
        communities = result.scalars().all()
        return [
            {
                "id": c.id, "name": c.name, "slug": c.slug,
                "description": c.description, "type": c.type,
                "member_count": c.member_count,
                "created_at": c.created_at.isoformat() if c.created_at else None,
            }
            for c in communities
        ]

    async def search_communities(self, query: str) -> List[dict]:
        stmt = select(Community).where(
            or_(
                Community.name.ilike(f"%{query}%"),
                Community.description.ilike(f"%{query}%"),
            )
        ).limit(20)
        result = await self.db.execute(stmt)
        communities = result.scalars().all()
        return [
            {
                "id": c.id, "name": c.name, "slug": c.slug,
                "description": c.description, "type": c.type,
                "member_count": c.member_count,
            }
            for c in communities
        ]
