import json
from datetime import datetime, timezone


class ChatAIBrain:
    def __init__(self):
        self._redis = None

    async def _get_redis(self):
        if self._redis is None:
            import redis.asyncio as aioredis
            from app.config import settings
            self._redis = aioredis.from_url(settings.REDIS_URL, decode_responses=True)
        return self._redis

    async def get_response(self, user_id: str, message: str, mode: str = "general", db=None) -> dict:
        context = await self._get_context(user_id)
        mode_behavior = self._get_mode_behavior(mode)
        lower = message.lower()
        if mode == "rider_assistant":
            reply = self._rider_mode(message, lower, context)
        elif mode == "recruiter_mode":
            reply = self._recruiter_mode(message, lower, context, db)
        elif mode == "engineering_mode":
            reply = self._engineering_mode(message, lower, context)
        elif mode == "scout_mode":
            reply = self._scout_mode(message, lower, context, db)
        else:
            reply = self._general_mode(message, lower, context)
        await self._update_context(user_id, message, reply, mode)
        suggestions = await self._get_smart_replies(reply, mode)
        return {
            "reply": reply,
            "mode": mode,
            "suggestions": suggestions,
            "context_length": len(context.get("history", [])),
        }

    def _general_mode(self, message: str, lower: str, context: dict) -> str:
        if "scout" in lower or "rider" in lower or "recruit" in lower:
            return ("I can help you discover talented riders on 7963. Use scout mode to find riders by category, "
                    "view their stats, and manage your recruitment pipeline. Switch to recruiter mode for more.")
        if "upload" in lower or "video" in lower or "content" in lower:
            return ("Ready to share your content? Upload videos, photos, and race highlights to 7963. "
                    "Make sure your files meet the format requirements and use the upload tool.")
        if "telemetry" in lower or "data" in lower or "lap" in lower:
            return ("Telemetry data helps you improve! View lap times, sector splits, throttle/brake traces, "
                    "and compare sessions. Head to the telemetry dashboard.")
        if "help" in lower or "what" in lower:
            return ("Welcome to 7963! I'm your AI assistant. I can help with: "
                    "rider scouting, content creation, telemetry analysis, recruitment, "
                    "and platform navigation. What would you like to know?")
        return ("I'm here to help you make the most of 7963. Ask me about riders, content, "
                "telemetry, or just say hi. What are you working on today?")

    def _rider_mode(self, message: str, lower: str, context: dict) -> str:
        if "improve" in lower or "training" in lower or "practice" in lower:
            return ("To improve your performance: 1) Review your telemetry data after each session, "
                    "2) Compare with top riders in your category, 3) Focus on sector-specific drills, "
                    "4) Set measurable goals for each track.")
        if "sponsor" in lower or "brand" in lower or "partner" in lower:
            return ("Building your brand is key! Keep posting content, engage with your audience, "
                    "and use the sponsorship marketplace to connect with brands. Your stats and "
                    "follower count help attract sponsors.")
        if "content" in lower or "post" in lower or "video" in lower:
            return ("Great content strategy tip: Mix racing clips with behind-the-scenes content. "
                    "Use high-quality thumbnails, add telemetry overlays, and post consistently. "
                    "The AI feed rewards engaging content!")
        return ("As a rider, focus on: consistent content creation, engaging with fans, "
                "uploading telemetry data, and building your profile. What aspect would you like help with?")

    def _recruiter_mode(self, message: str, lower: str, context: dict, db=None) -> str:
        if "search" in lower or "find" in lower or "looking" in lower:
            return ("Use the talent search to find riders by category, skill level, location, "
                    "or engagement metrics. You can filter by sport discipline and view detailed "
                    "performance analytics before reaching out.")
        if "scout" in lower or "evaluate" in lower:
            return ("When scouting, look at: 1) Engagement rate and follower growth, "
                    "2) Content quality and consistency, 3) Telemetry data and performance scores, "
                    "4) Audience demographics alignment with your brand.")
        if "budget" in lower or "cost" in lower or "price" in lower:
            return ("Sponsorship budgets vary widely. For micro-influencers (1-10K followers): $500-2000/mo, "
                    "Mid-tier (10-100K): $2000-10000/mo, Top riders (100K+): $10000-50000+/mo. "
                    "Our platform handles the contracts and payments.")
        return ("In recruiter mode, I can help you: find and evaluate riders, manage sponsorship deals, "
                "track recruitment pipeline, and analyze talent metrics. What would you like to do?")

    def _scout_mode(self, message: str, lower: str, context: dict, db=None) -> str:
        return ("In scout mode, I help identify rising talent. I analyze engagement velocity, "
                "content quality trends, and performance improvements to find riders who are "
                "poised for growth. Try searching for riders in a specific category or region.")

    def _engineering_mode(self, message: str, lower: str, context: dict) -> str:
        if "cad" in lower or "design" in lower or "3d" in lower:
            return ("The Engineering Hub has a CAD library with thousands of parts. "
                    "Upload your designs, get feedback from the community, and collaborate "
                    "on projects. Use the simulation tools to test before building.")
        if "simulation" in lower or "cfd" in lower or "aero" in lower:
            return ("Run simulations using our cloud-based tools. CFD analysis, FEA stress tests, "
                    "and flow visualization are available. Share your results and get peer reviews.")
        return ("Engineering mode: Access CAD libraries, simulation tools, telemetry analysis, "
                "and technical discussions. What engineering challenge are you working on?")

    async def _get_context(self, user_id: str, max_history: int = 10) -> dict:
        try:
            r = await self._get_redis()
            data = await r.get(f"chat_context:{user_id}")
            if data:
                ctx = json.loads(data)
                ctx["history"] = ctx.get("history", [])[-max_history:]
                return ctx
        except Exception:
            pass
        return {"history": [], "mode": "general"}

    async def _update_context(self, user_id: str, message: str, reply: str, mode: str):
        try:
            r = await self._get_redis()
            ctx = await self._get_context(user_id)
            ctx["history"].append({
                "user": message[:200],
                "assistant": reply[:200],
                "timestamp": datetime.now(timezone.utc).isoformat(),
            })
            ctx["mode"] = mode
            ctx["last_interaction"] = datetime.now(timezone.utc).isoformat()
            await r.setex(f"chat_context:{user_id}", 86400, json.dumps(ctx))
        except Exception:
            pass

    async def _get_smart_replies(self, last_reply: str, mode: str) -> list[str]:
        default_suggestions = {
            "general": ["Help me find riders", "How do I upload content?", "Show me telemetry features", "Tell me about the platform"],
            "rider_assistant": ["How to improve my lap times?", "Find sponsors", "Content tips", "Training advice"],
            "recruiter_mode": ["Search for riders", "Evaluate talent", "Sponsorship costs", "Start recruitment"],
            "scout_mode": ["Find rising talent", "Analyze engagement", "Category scouting", "Top performers"],
            "engineering_mode": ["Access CAD library", "Run simulation", "Telemetry analysis", "Collaborate on project"],
        }
        return default_suggestions.get(mode, default_suggestions["general"])

    def _get_mode_behavior(self, mode: str) -> str:
        return mode


chat_ai = ChatAIBrain()
