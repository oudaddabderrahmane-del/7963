import uuid
from datetime import datetime
from typing import Any, Dict, List, Optional

from fastapi import APIRouter, Depends, HTTPException, Query, WebSocket, WebSocketDisconnect

from app.services.activity_service import ActivityService
from app.services.club_service import ClubService
from app.services.community_service import CommunityService
from app.services.event_service import EventService
from app.services.follow_service import FollowService
from app.services.presence_service import PresenceService
from app.services.reaction_service import ReactionService
from app.services.team_service import TeamService
from app.websocket.presence_ws import presence_manager

router = APIRouter(prefix="/api/v1/social")


async def get_db():
    from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine, async_sessionmaker
    from app.config import settings
    engine = create_async_engine(settings.DATABASE_URL, echo=False)
    async_session = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)
    async with async_session() as session:
        yield session


def follow_service(db=Depends(get_db)):
    return FollowService(db)


def community_service(db=Depends(get_db)):
    return CommunityService(db)


def club_service(db=Depends(get_db)):
    return ClubService(db)


def team_service(db=Depends(get_db)):
    return TeamService(db)


def event_service(db=Depends(get_db)):
    return EventService(db)


def reaction_service(db=Depends(get_db)):
    return ReactionService(db)


def presence_service(db=Depends(get_db)):
    return PresenceService(db)


def activity_service(db=Depends(get_db)):
    return ActivityService(db)


# --- Follow endpoints ---

@router.post("/follow/{user_id}")
async def follow_user(
    follower_id: uuid.UUID = Query(...),
    user_id: uuid.UUID = None,
    service: FollowService = Depends(follow_service),
):
    try:
        f = await service.follow(follower_id, user_id)
        return {"status": "following", "follow_id": str(f.id)}
    except ValueError as e:
        raise HTTPException(400, str(e))


@router.delete("/follow/{user_id}")
async def unfollow_user(
    follower_id: uuid.UUID = Query(...),
    user_id: uuid.UUID = None,
    service: FollowService = Depends(follow_service),
):
    success = await service.unfollow(follower_id, user_id)
    if not success:
        raise HTTPException(404, "Follow relationship not found")
    return {"status": "unfollowed"}


@router.get("/follow/{user_id}")
async def check_follow(
    follower_id: uuid.UUID = Query(...),
    user_id: uuid.UUID = None,
    service: FollowService = Depends(follow_service),
):
    is_following = await service.is_following(follower_id, user_id)
    return {"is_following": is_following}


@router.get("/followers/{user_id}")
async def get_followers(
    user_id: uuid.UUID,
    limit: int = Query(20, ge=1, le=100),
    offset: int = Query(0, ge=0),
    service: FollowService = Depends(follow_service),
):
    followers = await service.get_followers(user_id, limit, offset)
    count = await service.get_follower_count(user_id)
    return {"followers": followers, "total": count, "limit": limit, "offset": offset}


@router.get("/following/{user_id}")
async def get_following(
    user_id: uuid.UUID,
    limit: int = Query(20, ge=1, le=100),
    offset: int = Query(0, ge=0),
    service: FollowService = Depends(follow_service),
):
    following = await service.get_following(user_id, limit, offset)
    count = await service.get_following_count(user_id)
    return {"following": following, "total": count, "limit": limit, "offset": offset}


@router.get("/follow/suggestions/{user_id}")
async def get_suggestions(
    user_id: uuid.UUID,
    limit: int = Query(10, ge=1, le=50),
    service: FollowService = Depends(follow_service),
):
    suggestions = await service.get_follow_suggestions(user_id, limit)
    return {"suggestions": [str(s) for s in suggestions]}


# --- Friendship endpoints (simplified) ---

@router.get("/friendship/{user_id}")
async def get_friendship_status(
    user_id: uuid.UUID,
    current_user_id: uuid.UUID = Query(...),
    db=Depends(get_db),
):
    from app.models.social_graph import Friendship
    from sqlalchemy import or_, select
    result = await db.execute(
        select(Friendship).where(
            or_(
                (Friendship.user_id_1 == current_user_id) & (Friendship.user_id_2 == user_id),
                (Friendship.user_id_1 == user_id) & (Friendship.user_id_2 == current_user_id),
            )
        )
    )
    friendship = result.scalar_one_or_none()
    if not friendship:
        return {"status": "none"}
    return {"status": friendship.status, "friendship_id": str(friendship.id)}


@router.get("/friends/{user_id}")
async def get_friends(
    user_id: uuid.UUID,
    db=Depends(get_db),
):
    from app.models.social_graph import Friendship
    from sqlalchemy import or_, select
    result = await db.execute(
        select(Friendship).where(
            or_(
                Friendship.user_id_1 == user_id,
                Friendship.user_id_2 == user_id,
            ),
            Friendship.status == "accepted",
        )
    )
    friends = result.scalars().all()
    friend_ids = []
    for f in friends:
        friend_ids.append(str(f.user_id_2 if f.user_id_1 == user_id else f.user_id_1))
    return {"friends": friend_ids}


@router.post("/friendship/request/{user_id}")
async def send_friend_request(
    user_id: uuid.UUID,
    current_user_id: uuid.UUID = Query(...),
    db=Depends(get_db),
):
    from app.models.social_graph import Friendship
    from sqlalchemy import or_, select
    result = await db.execute(
        select(Friendship).where(
            or_(
                (Friendship.user_id_1 == current_user_id) & (Friendship.user_id_2 == user_id),
                (Friendship.user_id_1 == user_id) & (Friendship.user_id_2 == current_user_id),
            )
        )
    )
    if result.scalar_one_or_none():
        raise HTTPException(400, "Friendship already exists or pending")
    friendship = Friendship(user_id_1=current_user_id, user_id_2=user_id, status="pending")
    db.add(friendship)
    await db.commit()
    await db.refresh(friendship)
    return {"friendship_id": str(friendship.id), "status": "pending"}


@router.post("/friendship/accept/{friendship_id}")
async def accept_friend_request(
    friendship_id: uuid.UUID,
    db=Depends(get_db),
):
    from app.models.social_graph import Friendship
    friendship = await db.get(Friendship, friendship_id)
    if not friendship:
        raise HTTPException(404, "Friendship not found")
    friendship.status = "accepted"
    await db.commit()
    return {"status": "accepted"}


@router.post("/close-friend/{user_id}")
async def toggle_close_friend(
    user_id: uuid.UUID,
    current_user_id: uuid.UUID = Query(...),
    db=Depends(get_db),
):
    from app.models.social_graph import CloseFriend
    from sqlalchemy import select
    result = await db.execute(
        select(CloseFriend).where(
            CloseFriend.user_id == current_user_id,
            CloseFriend.friend_id == user_id,
        )
    )
    existing = result.scalar_one_or_none()
    if existing:
        await db.delete(existing)
        await db.commit()
        return {"status": "removed"}
    cf = CloseFriend(user_id=current_user_id, friend_id=user_id)
    db.add(cf)
    await db.commit()
    return {"status": "added"}


# --- Community endpoints ---

@router.post("/communities")
async def create_community(
    name: str = Query(...),
    description: str = Query(""),
    owner_id: uuid.UUID = Query(...),
    community_type: str = Query("open"),
    rules: Optional[str] = Query(None),
    service: CommunityService = Depends(community_service),
):
    import json
    rules_dict = json.loads(rules) if rules else None
    comm = await service.create_community(name, description, owner_id, community_type, rules_dict)
    return {"id": str(comm.id), "slug": comm.slug}


@router.get("/communities/{slug}")
async def get_community(
    slug: str,
    service: CommunityService = Depends(community_service),
):
    comm = await service.get_community(slug)
    if not comm:
        raise HTTPException(404, "Community not found")
    return {
        "id": str(comm.id), "name": comm.name, "slug": comm.slug,
        "description": comm.description, "type": comm.type,
        "member_count": comm.member_count, "post_count": comm.post_count,
        "created_at": comm.created_at.isoformat() if comm.created_at else None,
    }


@router.put("/communities/{id}")
async def update_community(
    id: uuid.UUID,
    data: dict,
    db=Depends(get_db),
):
    from app.models.social_graph import Community
    comm = await db.get(Community, id)
    if not comm:
        raise HTTPException(404, "Community not found")
    for key, value in data.items():
        if hasattr(comm, key) and key not in ("id", "slug", "created_at"):
            setattr(comm, key, value)
    await db.commit()
    return {"status": "updated"}


@router.delete("/communities/{id}")
async def delete_community(
    id: uuid.UUID,
    db=Depends(get_db),
):
    from app.models.social_graph import Community
    comm = await db.get(Community, id)
    if not comm:
        raise HTTPException(404, "Community not found")
    await db.delete(comm)
    await db.commit()
    return {"status": "deleted"}


@router.get("/communities")
async def discover_communities(
    category: Optional[str] = Query(None),
    limit: int = Query(20, ge=1, le=100),
    offset: int = Query(0, ge=0),
    service: CommunityService = Depends(community_service),
):
    communities = await service.get_communities(category, limit, offset)
    return {"communities": communities, "limit": limit, "offset": offset}


@router.post("/communities/{id}/join")
async def join_community(
    id: uuid.UUID,
    user_id: uuid.UUID = Query(...),
    service: CommunityService = Depends(community_service),
):
    try:
        await service.join_community(id, user_id)
        return {"status": "joined"}
    except ValueError as e:
        raise HTTPException(400, str(e))


@router.post("/communities/{id}/leave")
async def leave_community(
    id: uuid.UUID,
    user_id: uuid.UUID = Query(...),
    service: CommunityService = Depends(community_service),
):
    await service.leave_community(id, user_id)
    return {"status": "left"}


@router.post("/communities/{id}/posts")
async def create_community_post(
    id: uuid.UUID,
    user_id: uuid.UUID = Query(...),
    content: str = Query(...),
    media_urls: Optional[str] = Query(None),
    service: CommunityService = Depends(community_service),
):
    import json
    urls = json.loads(media_urls) if media_urls else None
    post = await service.create_post(id, user_id, content, urls)
    return {"id": str(post.id), "created_at": post.created_at.isoformat() if post.created_at else None}


@router.get("/communities/{id}/posts")
async def get_community_posts(
    id: uuid.UUID,
    limit: int = Query(20, ge=1, le=100),
    offset: int = Query(0, ge=0),
    service: CommunityService = Depends(community_service),
):
    posts = await service.get_posts(id, limit, offset)
    return {"posts": posts, "limit": limit, "offset": offset}


@router.post("/communities/posts/{post_id}/comments")
async def create_comment(
    post_id: uuid.UUID,
    user_id: uuid.UUID = Query(...),
    content: str = Query(...),
    service: CommunityService = Depends(community_service),
):
    comment = await service.create_comment(post_id, user_id, content)
    return {"id": str(comment.id), "created_at": comment.created_at.isoformat() if comment.created_at else None}


@router.get("/communities/posts/{post_id}/comments")
async def get_post_comments(
    post_id: uuid.UUID,
    limit: int = Query(20, ge=1, le=100),
    offset: int = Query(0, ge=0),
    service: CommunityService = Depends(community_service),
):
    comments = await service.get_comments(post_id, limit, offset)
    return {"comments": comments, "limit": limit, "offset": offset}


# --- Club endpoints ---

@router.post("/clubs")
async def create_club(
    name: str = Query(...),
    description: str = Query(""),
    owner_id: uuid.UUID = Query(...),
    category: str = Query("riders"),
    is_private: bool = Query(False),
    service: ClubService = Depends(club_service),
):
    club = await service.create_club(name, description, owner_id, category, is_private)
    return {"id": str(club.id), "slug": club.slug}


@router.get("/clubs/{slug}")
async def get_club(
    slug: str,
    service: ClubService = Depends(club_service),
):
    club = await service.get_club(slug)
    if not club:
        raise HTTPException(404, "Club not found")
    return club


@router.put("/clubs/{id}")
async def update_club(
    id: uuid.UUID,
    data: dict,
    db=Depends(get_db),
):
    from app.models.social_graph import Club
    club = await db.get(Club, id)
    if not club:
        raise HTTPException(404, "Club not found")
    for key, value in data.items():
        if hasattr(club, key) and key not in ("id", "slug", "created_at"):
            setattr(club, key, value)
    await db.commit()
    return {"status": "updated"}


@router.delete("/clubs/{id}")
async def delete_club(
    id: uuid.UUID,
    db=Depends(get_db),
):
    from app.models.social_graph import Club
    club = await db.get(Club, id)
    if not club:
        raise HTTPException(404, "Club not found")
    await db.delete(club)
    await db.commit()
    return {"status": "deleted"}


@router.post("/clubs/{id}/join")
async def join_club(
    id: uuid.UUID,
    user_id: uuid.UUID = Query(...),
    service: ClubService = Depends(club_service),
):
    try:
        await service.join_club(id, user_id)
        return {"status": "joined"}
    except ValueError as e:
        raise HTTPException(400, str(e))


@router.post("/clubs/{id}/leave")
async def leave_club(
    id: uuid.UUID,
    user_id: uuid.UUID = Query(...),
    service: ClubService = Depends(club_service),
):
    await service.leave_club(id, user_id)
    return {"status": "left"}


@router.post("/clubs/{id}/approve/{user_id}")
async def approve_member(
    id: uuid.UUID,
    user_id: uuid.UUID,
    admin_id: uuid.UUID = Query(...),
    service: ClubService = Depends(club_service),
):
    try:
        await service.approve_member(id, user_id, admin_id)
        return {"status": "approved"}
    except ValueError as e:
        raise HTTPException(403, str(e))


# --- Team endpoints ---

@router.post("/teams")
async def create_team(
    name: str = Query(...),
    description: str = Query(""),
    owner_id: uuid.UUID = Query(...),
    logo_url: Optional[str] = Query(None),
    service: TeamService = Depends(team_service),
):
    team = await service.create_team(name, description, owner_id, logo_url)
    return {"id": str(team.id), "slug": team.slug}


@router.get("/teams/{slug}")
async def get_team(
    slug: str,
    service: TeamService = Depends(team_service),
):
    team = await service.get_team(slug)
    if not team:
        raise HTTPException(404, "Team not found")
    return team


@router.put("/teams/{id}")
async def update_team(
    id: uuid.UUID,
    data: dict,
    db=Depends(get_db),
):
    from app.models.social_graph import Team
    team = await db.get(Team, id)
    if not team:
        raise HTTPException(404, "Team not found")
    for key, value in data.items():
        if hasattr(team, key) and key not in ("id", "slug", "created_at"):
            setattr(team, key, value)
    await db.commit()
    return {"status": "updated"}


@router.delete("/teams/{id}")
async def delete_team(
    id: uuid.UUID,
    db=Depends(get_db),
):
    from app.models.social_graph import Team
    team = await db.get(Team, id)
    if not team:
        raise HTTPException(404, "Team not found")
    await db.delete(team)
    await db.commit()
    return {"status": "deleted"}


@router.post("/teams/{id}/members")
async def add_team_member(
    id: uuid.UUID,
    user_id: uuid.UUID = Query(...),
    admin_id: uuid.UUID = Query(...),
    role: str = Query("member"),
    service: TeamService = Depends(team_service),
):
    try:
        member = await service.add_member(id, user_id, admin_id, role)
        return {"status": "added", "user_id": str(member.user_id), "role": member.role}
    except ValueError as e:
        raise HTTPException(400, str(e))


@router.delete("/teams/{id}/members/{user_id}")
async def remove_team_member(
    id: uuid.UUID,
    user_id: uuid.UUID,
    admin_id: uuid.UUID = Query(...),
    service: TeamService = Depends(team_service),
):
    try:
        await service.remove_member(id, user_id, admin_id)
        return {"status": "removed"}
    except ValueError as e:
        raise HTTPException(403, str(e))


# --- Event endpoints ---

@router.post("/events")
async def create_event(
    data: dict,
    db=Depends(get_db),
    service: EventService = Depends(event_service),
):
    event = await service.create_event(data)
    return {"id": str(event.id), "title": event.title}


@router.get("/events/{id}")
async def get_event(
    id: uuid.UUID,
    service: EventService = Depends(event_service),
):
    event = await service.get_event(id)
    if not event:
        raise HTTPException(404, "Event not found")
    return event


@router.put("/events/{id}")
async def update_event(
    id: uuid.UUID,
    data: dict,
    service: EventService = Depends(event_service),
):
    event = await service.update_event(id, data)
    if not event:
        raise HTTPException(404, "Event not found")
    return {"status": "updated"}


@router.delete("/events/{id}")
async def delete_event(
    id: uuid.UUID,
    db=Depends(get_db),
):
    from app.models.social_graph import Event
    event = await db.get(Event, id)
    if not event:
        raise HTTPException(404, "Event not found")
    await db.delete(event)
    await db.commit()
    return {"status": "deleted"}


@router.post("/events/{id}/rsvp")
async def rsvp_event(
    id: uuid.UUID,
    user_id: uuid.UUID = Query(...),
    status: str = Query("going"),
    service: EventService = Depends(event_service),
):
    participant = await service.rsvp(id, user_id, status)
    return {"status": participant.status}


@router.get("/events")
async def get_events(
    event_type: Optional[str] = Query(None),
    upcoming: bool = Query(False),
    limit: int = Query(20, ge=1, le=100),
    offset: int = Query(0, ge=0),
    service: EventService = Depends(event_service),
):
    events = await service.get_events(event_type, upcoming, limit, offset)
    return {"events": events, "limit": limit, "offset": offset}


# --- Reaction endpoints ---

@router.post("/reactions")
async def add_reaction(
    user_id: uuid.UUID = Query(...),
    target_type: str = Query(...),
    target_id: uuid.UUID = Query(...),
    reaction_type: str = Query(...),
    service: ReactionService = Depends(reaction_service),
):
    try:
        reaction = await service.react(user_id, target_type, target_id, reaction_type)
        return {"id": str(reaction.id), "reaction_type": reaction.reaction_type}
    except ValueError as e:
        raise HTTPException(400, str(e))


@router.delete("/reactions")
async def remove_reaction(
    user_id: uuid.UUID = Query(...),
    target_type: str = Query(...),
    target_id: uuid.UUID = Query(...),
    service: ReactionService = Depends(reaction_service),
):
    success = await service.remove_reaction(user_id, target_type, target_id)
    if not success:
        raise HTTPException(404, "Reaction not found")
    return {"status": "removed"}


@router.get("/reactions/{target_type}/{target_id}")
async def get_reactions(
    target_type: str,
    target_id: uuid.UUID,
    service: ReactionService = Depends(reaction_service),
):
    grouped = await service.get_reactions(target_type, target_id)
    counts = await service.get_reaction_counts(target_type, target_id)
    return {"reactions": grouped, "counts": counts}


# --- Presence endpoints ---

@router.get("/presence/{user_id}")
async def get_presence(
    user_id: uuid.UUID,
    service: PresenceService = Depends(presence_service),
):
    presence = await service.get_presence(user_id)
    if not presence:
        raise HTTPException(404, "Presence not found")
    return presence


@router.get("/presence/friends/{user_id}")
async def get_friends_presence(
    user_id: uuid.UUID,
    service: PresenceService = Depends(presence_service),
):
    friends = await service.get_friends_presence(user_id)
    return {"friends": friends}


@router.post("/presence/update")
async def update_presence(
    user_id: uuid.UUID = Query(...),
    status: str = Query("online"),
    device: Optional[str] = Query(None),
    custom_status: Optional[str] = Query(None),
    is_live: bool = Query(False),
    service: PresenceService = Depends(presence_service),
):
    data = await service.update_presence(user_id, status, device, custom_status, is_live)
    return data


# --- Activity / Feed endpoints ---

@router.get("/feed/{user_id}")
async def get_activity_feed(
    user_id: uuid.UUID,
    limit: int = Query(20, ge=1, le=100),
    offset: int = Query(0, ge=0),
    service: ActivityService = Depends(activity_service),
):
    activities = await service.get_activity_feed(user_id, limit, offset)
    return {"activities": activities, "limit": limit, "offset": offset}


@router.get("/activity/{user_id}")
async def get_user_activity(
    user_id: uuid.UUID,
    limit: int = Query(20, ge=1, le=100),
    offset: int = Query(0, ge=0),
    service: ActivityService = Depends(activity_service),
):
    activities = await service.get_user_activity(user_id, limit, offset)
    return {"activities": activities, "limit": limit, "offset": offset}


# --- WebSocket presence ---

@router.websocket("/ws/presence")
async def websocket_presence(websocket: WebSocket, user_id: uuid.UUID = Query(...)):
    await presence_manager.connect(websocket, user_id)
    try:
        while True:
            data = await websocket.receive_text()
            msg = json.loads(data)
            if msg.get("type") == "ping":
                await websocket.send_json({"type": "pong"})
    except WebSocketDisconnect:
        await presence_manager.disconnect(user_id, websocket)
    except Exception:
        await presence_manager.disconnect(user_id, websocket)
