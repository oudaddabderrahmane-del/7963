from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel

from common_pkg.database.session import get_db
from sqlalchemy.ext.asyncio import AsyncSession

from app.services.ai_core import AIService
from app.services.scoring_service import ScoringService
from app.services.recommendation_service import RecommendationService
from app.services.identity_graph import IdentityGraphService

try:
    from app.services.search_brain import SearchBrain
    search_brain = SearchBrain()
except ImportError:
    search_brain = None

try:
    from app.services.feed_brain import FeedBrain
    feed_brain = FeedBrain()
except ImportError:
    feed_brain = None

try:
    from app.services.virality_predictor import virality_predictor
except ImportError:
    virality_predictor = None

try:
    from app.services.chat_ai import chat_ai
except ImportError:
    chat_ai = None

router = APIRouter(prefix="/api/v1/ai")
ai_service = AIService()
scoring_service = ScoringService()
recommendation_service = RecommendationService()


class FeedRequest(BaseModel):
    user_id: str
    limit: int = 20


class RiderRecommendRequest(BaseModel):
    user_id: str
    filters: dict | None = None
    limit: int = 20


class TalentRequest(BaseModel):
    company_id: str
    filters: dict | None = None
    limit: int = 20


class SponsorshipRequest(BaseModel):
    rider_id: str | None = None
    company_id: str | None = None


class ScoreRiderRequest(BaseModel):
    rider_id: str


class ScoreContentRequest(BaseModel):
    content_id: str
    content_type: str


class EmbedRequest(BaseModel):
    text: str


class SimilarityRequest(BaseModel):
    text1: str
    text2: str


class ClassifyRequest(BaseModel):
    text: str
    categories: list[str]


class SemanticSearchRequest(BaseModel):
    query: str
    content_type: str | None = None
    limit: int = 20


class SearchUsersRequest(BaseModel):
    query: str
    role: str | None = None
    limit: int = 20


class RankFeedRequest(BaseModel):
    user_id: str
    items: list[dict]
    limit: int = 20


class FeedScoreRequest(BaseModel):
    engagement: float
    watch_time: float
    relevance: float
    user_affinity: float
    trend_boost: float
    is_viral: bool = False


class ViralityCheckRequest(BaseModel):
    engagement_rate: float
    watch_retention: float
    share_velocity: float
    view_growth_pct: float


class ChatSendRequest(BaseModel):
    user_id: str
    message: str
    mode: str = "general"


class TrackEventRequest(BaseModel):
    user_id: str
    event_type: str
    event_data: dict


@router.post("/recommendations/feed")
async def get_feed_recommendations(body: FeedRequest, db: AsyncSession = Depends(get_db)):
    results = await recommendation_service.get_feed_recommendations(db, body.user_id, body.limit)
    return {"results": results}


@router.post("/recommendations/riders")
async def get_rider_recommendations(body: RiderRecommendRequest, db: AsyncSession = Depends(get_db)):
    results = await recommendation_service.get_rider_recommendations(db, body.user_id, body.filters, body.limit)
    return {"results": results}


@router.post("/recommendations/talent")
async def get_talent_recommendations(body: TalentRequest, db: AsyncSession = Depends(get_db)):
    results = await recommendation_service.get_talent_recommendations(db, body.company_id, body.filters, body.limit)
    return {"results": results}


@router.post("/recommendations/sponsorship")
async def get_sponsorship_recommendations(body: SponsorshipRequest, db: AsyncSession = Depends(get_db)):
    rider_id = body.rider_id
    company_id = body.company_id
    if rider_id:
        results = await recommendation_service.get_sponsorship_matches(db, rider_id, 20)
    elif company_id:
        results = await recommendation_service.get_sponsorship_matches(db, company_id, 20)
    else:
        raise HTTPException(status_code=400, detail="Provide rider_id or company_id")
    return {"results": results}


@router.post("/score/rider")
async def score_rider(body: ScoreRiderRequest, db: AsyncSession = Depends(get_db)):
    from sqlalchemy import text as sa_text
    result = await db.execute(sa_text("SELECT * FROM rider_profiles WHERE id = :id"), {"id": body.rider_id})
    rider = result.fetchone()
    if not rider:
        raise HTTPException(status_code=404, detail="Rider not found")
    score = scoring_service.calculate_rider_score(dict(rider._mapping), {})
    return score


@router.post("/score/content")
async def score_content(body: ScoreContentRequest, db: AsyncSession = Depends(get_db)):
    from sqlalchemy import text as sa_text
    result = await db.execute(
        sa_text("SELECT * FROM content WHERE id = :id AND content_type = :ctype"),
        {"id": body.content_id, "ctype": body.content_type},
    )
    content = result.fetchone()
    if not content:
        raise HTTPException(status_code=404, detail="Content not found")
    score = scoring_service.calculate_content_score(dict(content._mapping), {})
    return score


@router.post("/embed")
async def generate_embedding(body: EmbedRequest):
    embedding = ai_service.get_embedding(body.text)
    return {"embedding": embedding, "dimension": len(embedding)}


@router.post("/similarity")
async def compute_similarity(body: SimilarityRequest):
    emb1 = ai_service.get_embedding(body.text1)
    emb2 = ai_service.get_embedding(body.text2)
    score = ai_service.compute_similarity(emb1, emb2)
    return {"similarity": score}


@router.post("/classify")
async def classify_text(body: ClassifyRequest):
    scores = ai_service.classify_text(body.text, body.categories)
    return {"scores": scores}


@router.get("/models")
async def list_models():
    return ai_service.get_model_info()


@router.post("/search/semantic")
async def semantic_search(body: SemanticSearchRequest, db: AsyncSession = Depends(get_db)):
    if search_brain is None:
        raise HTTPException(status_code=503, detail="SearchBrain not available")
    results = await search_brain.semantic_search(db, body.query, body.content_type, body.limit)
    return {"results": results}


@router.post("/search/users")
async def search_users(body: SearchUsersRequest, db: AsyncSession = Depends(get_db)):
    if search_brain is None:
        raise HTTPException(status_code=503, detail="SearchBrain not available")
    results = await search_brain.search_users(db, body.query, body.role, body.limit)
    return {"results": results}


@router.get("/search/autocomplete")
async def autocomplete(q: str, db: AsyncSession = Depends(get_db)):
    if search_brain is None:
        raise HTTPException(status_code=503, detail="SearchBrain not available")
    results = await search_brain.autocomplete(db, q)
    return {"results": results}


@router.post("/feed/rank")
async def rank_feed(body: RankFeedRequest, db: AsyncSession = Depends(get_db)):
    if feed_brain is None:
        raise HTTPException(status_code=503, detail="FeedBrain not available")
    results = await feed_brain.rank_feed(db, body.user_id, body.items, body.limit)
    return {"results": results}


@router.post("/feed/score")
async def calculate_feed_score(body: FeedScoreRequest):
    if feed_brain is None:
        raise HTTPException(status_code=503, detail="FeedBrain not available")
    result = feed_brain.calculate_score(
        body.engagement, body.watch_time, body.relevance,
        body.user_affinity, body.trend_boost, body.is_viral,
    )
    return result


@router.get("/feed/trending")
async def get_trending_feed(db: AsyncSession = Depends(get_db)):
    if feed_brain is None:
        raise HTTPException(status_code=503, detail="FeedBrain not available")
    results = await feed_brain.get_trending_boost(db)
    return {"results": results}


@router.post("/virality/check")
async def check_virality(body: ViralityCheckRequest):
    if virality_predictor is None:
        raise HTTPException(status_code=503, detail="ViralityPredictor not available")
    result = virality_predictor.is_viral(
        body.engagement_rate, body.watch_retention,
        body.share_velocity, body.view_growth_pct,
    )
    return result


@router.post("/virality/analyze/{content_id}")
async def analyze_content_virality(content_id: str, db: AsyncSession = Depends(get_db)):
    if virality_predictor is None:
        raise HTTPException(status_code=503, detail="ViralityPredictor not available")
    result = await virality_predictor.analyze_content_virality(db, content_id)
    return result


@router.get("/virality/trending")
async def get_trending_viral(db: AsyncSession = Depends(get_db)):
    if virality_predictor is None:
        raise HTTPException(status_code=503, detail="ViralityPredictor not available")
    results = await virality_predictor.get_viral_content(db)
    return {"results": results}


@router.post("/chat/send")
async def chat_send(body: ChatSendRequest, db: AsyncSession = Depends(get_db)):
    if chat_ai is None:
        raise HTTPException(status_code=503, detail="ChatAIBrain not available")
    result = await chat_ai.get_response(body.user_id, body.message, body.mode, db)
    return result


@router.post("/identity/profile/{user_id}")
async def build_user_profile(user_id: str, db: AsyncSession = Depends(get_db)):
    identity = IdentityGraphService()
    profile = await identity.build_user_profile(db, user_id)
    await db.commit()
    return profile


@router.get("/identity/skills/{user_id}")
async def get_user_skills(user_id: str, db: AsyncSession = Depends(get_db)):
    identity = IdentityGraphService()
    skills = await identity.get_user_skills(db, user_id)
    return skills


@router.get("/identity/similar/{user_id}")
async def get_similar_users(user_id: str, db: AsyncSession = Depends(get_db)):
    identity = IdentityGraphService()
    results = await identity.get_similar_users(db, user_id)
    return {"results": results}


@router.post("/events/track")
async def track_event(body: TrackEventRequest, db: AsyncSession = Depends(get_db)):
    identity = IdentityGraphService()
    await identity.track_event(db, body.user_id, body.event_type, body.event_data)
    await db.commit()
    try:
        from app.config import settings
        import redis.asyncio as aioredis
        r = await aioredis.from_url(settings.REDIS_URL, decode_responses=True)
        await r.publish("ai:events", body.model_dump_json())
        from app.tasks.event_tasks import process_interaction_event
        process_interaction_event.delay(body.model_dump_json())
        await r.close()
    except Exception:
        pass
    return {"success": True, "message": "Event tracked"}


# ---------------------------------------------------------------------------
# AI SCOUT SYSTEM
# ---------------------------------------------------------------------------

try:
    from app.services.scout_service import scout_service
except ImportError:
    scout_service = None

try:
    from app.services.studio_assistant import studio_assistant
except ImportError:
    studio_assistant = None

try:
    from app.services.moderation_ai import moderation_ai
except ImportError:
    moderation_ai = None


class ScoutRequest(BaseModel):
    rider_id: str
    company_id: str | None = None


class TalentDiscoveryRequest(BaseModel):
    filters: dict | None = None
    limit: int = 20


class ScoutInsightRequest(BaseModel):
    rider_id: str


class CompanyMatchRequest(BaseModel):
    rider_id: str
    company_id: str


class TitleGenerationRequest(BaseModel):
    content_type: str
    params: dict
    count: int = 5


class HashtagRequest(BaseModel):
    category: str
    content_type: str | None = None
    count: int = 8


class DescriptionRequest(BaseModel):
    category: str
    params: dict


class ThumbnailRequest(BaseModel):
    video_type: str
    content_analysis: dict | None = None


class TitleOptimizeRequest(BaseModel):
    title: str


class ModerationTextRequest(BaseModel):
    text: str
    context: str = "comment"


class ModerationVideoRequest(BaseModel):
    title: str
    description: str
    tags: list[str] = []


class BulkModerationRequest(BaseModel):
    items: list[dict]


@router.post("/scout/potential")
async def scout_rider_potential(body: ScoutRequest):
    if scout_service is None:
        raise HTTPException(status_code=503, detail="ScoutService not available")
    score = await scout_service.get_rider_potential_score(body.rider_id)
    return score


@router.post("/scout/sponsorship")
async def scout_sponsorship_probability(body: ScoutRequest):
    if scout_service is None:
        raise HTTPException(status_code=503, detail="ScoutService not available")
    result = await scout_service.get_sponsorship_probability(body.rider_id, body.company_id)
    return result


@router.post("/scout/company-match")
async def scout_company_match(body: CompanyMatchRequest):
    if scout_service is None:
        raise HTTPException(status_code=503, detail="ScoutService not available")
    result = await scout_service.get_company_match_score(body.rider_id, body.company_id)
    return result


@router.post("/scout/discover")
async def scout_discover_talent(body: TalentDiscoveryRequest):
    if scout_service is None:
        raise HTTPException(status_code=503, detail="ScoutService not available")
    riders = await scout_service.discover_talented_riders(body.filters, body.limit)
    return {"results": riders}


@router.post("/scout/insights")
async def scout_insights(body: ScoutInsightRequest):
    if scout_service is None:
        raise HTTPException(status_code=503, detail="ScoutService not available")
    insights = await scout_service.get_scout_insights(body.rider_id)
    return insights


# ---------------------------------------------------------------------------
# AI STUDIO ASSISTANT
# ---------------------------------------------------------------------------


@router.post("/studio/titles")
async def generate_titles(body: TitleGenerationRequest):
    if studio_assistant is None:
        raise HTTPException(status_code=503, detail="StudioAssistant not available")
    titles = await studio_assistant.generate_titles(body.content_type, body.params, body.count)
    return {"results": titles}


@router.post("/studio/hashtags")
async def generate_hashtags(body: HashtagRequest):
    if studio_assistant is None:
        raise HTTPException(status_code=503, detail="StudioAssistant not available")
    hashtags = await studio_assistant.generate_hashtags(body.category, body.content_type, body.count)
    return {"hashtags": hashtags}


@router.post("/studio/description")
async def generate_description(body: DescriptionRequest):
    if studio_assistant is None:
        raise HTTPException(status_code=503, detail="StudioAssistant not available")
    description = await studio_assistant.generate_description(body.category, body.params)
    return {"description": description}


@router.post("/studio/thumbnail-strategy")
async def thumbnail_strategy(body: ThumbnailRequest):
    if studio_assistant is None:
        raise HTTPException(status_code=503, detail="StudioAssistant not available")
    strategy = await studio_assistant.suggest_thumbnail_strategy(body.video_type, body.content_analysis)
    return strategy


@router.post("/studio/clip-highlights")
async def clip_highlights():
    if studio_assistant is None:
        raise HTTPException(status_code=503, detail="StudioAssistant not available")
    clips = await studio_assistant.generate_clip_highlights()
    return {"results": clips}


@router.post("/studio/optimize-title")
async def optimize_title(body: TitleOptimizeRequest):
    if studio_assistant is None:
        raise HTTPException(status_code=503, detail="StudioAssistant not available")
    result = await studio_assistant.optimize_title(body.title)
    return result


@router.post("/studio/viral-score")
async def viral_potential(body: TitleGenerationRequest):
    if studio_assistant is None:
        raise HTTPException(status_code=503, detail="StudioAssistant not available")
    result = await studio_assistant.score_viral_potential(
        body.params.get("title", ""),
        body.params.get("description", ""),
        body.params.get("hashtags", []),
        body.content_type,
    )
    return result


# ---------------------------------------------------------------------------
# AI MODERATION
# ---------------------------------------------------------------------------


@router.post("/moderate/text")
async def moderate_text(body: ModerationTextRequest):
    if moderation_ai is None:
        raise HTTPException(status_code=503, detail="ModerationAI not available")
    result = await moderation_ai.moderate_text(body.text, body.context)
    return result


@router.post("/moderate/video")
async def moderate_video_metadata(body: ModerationVideoRequest):
    if moderation_ai is None:
        raise HTTPException(status_code=503, detail="ModerationAI not available")
    result = await moderation_ai.moderate_video_metadata(body.title, body.description, body.tags)
    return result


@router.post("/moderate/bulk")
async def bulk_moderate(body: BulkModerationRequest):
    if moderation_ai is None:
        raise HTTPException(status_code=503, detail="ModerationAI not available")
    results = await moderation_ai.bulk_moderate(body.items)
    return {"results": results}


@router.post("/moderate/live-chat")
async def moderate_live_chat(body: BulkModerationRequest):
    if moderation_ai is None:
        raise HTTPException(status_code=503, detail="ModerationAI not available")
    results = await moderation_ai.moderate_livestream_chat(body.items)
    return {"results": results}


@router.post("/moderate/fake-engagement/{video_id}")
async def detect_fake_engagement(video_id: str):
    if moderation_ai is None:
        raise HTTPException(status_code=503, detail="ModerationAI not available")
    result = await moderation_ai.detect_fake_engagement(video_id)
    return result
