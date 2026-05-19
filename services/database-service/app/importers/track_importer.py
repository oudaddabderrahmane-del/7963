import re
import logging
from typing import Any
from sqlalchemy import select, or_
from sqlalchemy.ext.asyncio import AsyncSession
from common_pkg.database.session import async_session_maker
from common_pkg.models.vehicles import Track
from app.importers.base_importer import BaseImporter, slugify

logger = logging.getLogger("importer.track")


HARDCODED_TRACKS = [
    {"name": "Autodromo Nazionale di Monza", "country": "Italy", "city": "Monza", "length_km": 5.793, "turns": 11, "track_type": "circuit", "difficulty_score": 7, "lap_record": "1:21.046", "record_holder": "Lewis Hamilton"},
    {"name": "Silverstone Circuit", "country": "UK", "city": "Silverstone", "length_km": 5.891, "turns": 18, "track_type": "circuit", "difficulty_score": 8, "lap_record": "1:27.097", "record_holder": "Max Verstappen"},
    {"name": "Circuit de Spa-Francorchamps", "country": "Belgium", "city": "Spa", "length_km": 7.004, "turns": 19, "track_type": "circuit", "difficulty_score": 9, "lap_record": "1:46.286", "record_holder": "Valtteri Bottas"},
    {"name": "Nürburgring Nordschleife", "country": "Germany", "city": "Nürburg", "length_km": 20.832, "turns": 154, "track_type": "circuit", "difficulty_score": 10, "lap_record": "6:35.183", "record_holder": "Porsche 919 Hybrid Evo"},
    {"name": "Circuit de Monaco", "country": "Monaco", "city": "Monte Carlo", "length_km": 3.337, "turns": 19, "track_type": "street", "difficulty_score": 9, "lap_record": "1:12.909", "record_holder": "Lewis Hamilton"},
    {"name": "Suzuka International Racing Course", "country": "Japan", "city": "Suzuka", "length_km": 5.807, "turns": 18, "track_type": "circuit", "difficulty_score": 8, "lap_record": "1:30.983", "record_holder": "Lewis Hamilton"},
    {"name": "Autodromo Enzo e Dino Ferrari (Imola)", "country": "Italy", "city": "Imola", "length_km": 4.909, "turns": 19, "track_type": "circuit", "difficulty_score": 8, "lap_record": "1:15.484", "record_holder": "Lewis Hamilton"},
    {"name": "Circuit de la Sarthe (Le Mans)", "country": "France", "city": "Le Mans", "length_km": 13.626, "turns": 38, "track_type": "circuit", "difficulty_score": 9, "lap_record": "3:17.297", "record_holder": "Mike Conway/Kamui Kobayashi/José María López"},
    {"name": "WeatherTech Raceway Laguna Seca", "country": "USA", "city": "Monterey", "length_km": 3.602, "turns": 11, "track_type": "circuit", "difficulty_score": 7, "lap_record": "1:07.722", "record_holder": "Colton Herta"},
    {"name": "Daytona International Speedway", "country": "USA", "city": "Daytona Beach", "length_km": 4.000, "turns": 4, "track_type": "oval", "difficulty_score": 6, "lap_record": "42.047", "record_holder": "Colin Braun"},
    {"name": "Fuji Speedway", "country": "Japan", "city": "Oyama", "length_km": 4.563, "turns": 16, "track_type": "circuit", "difficulty_score": 7, "lap_record": "1:18.426", "record_holder": "Felipe Massa"},
    {"name": "Yas Marina Circuit", "country": "UAE", "city": "Abu Dhabi", "length_km": 5.281, "turns": 16, "track_type": "circuit", "difficulty_score": 6, "lap_record": "1:26.103", "record_holder": "Max Verstappen"},
    {"name": "Mount Panorama Circuit (Bathurst)", "country": "Australia", "city": "Bathurst", "length_km": 6.213, "turns": 23, "track_type": "circuit", "difficulty_score": 9, "lap_record": "1:59.291", "record_holder": "Chaz Mostert"},
    {"name": "Sepang International Circuit", "country": "Malaysia", "city": "Sepang", "length_km": 5.543, "turns": 15, "track_type": "circuit", "difficulty_score": 7, "lap_record": "1:34.080", "record_holder": "Lewis Hamilton"},
    {"name": "Circuit of the Americas (COTA)", "country": "USA", "city": "Austin", "length_km": 5.513, "turns": 20, "track_type": "circuit", "difficulty_score": 8, "lap_record": "1:36.169", "record_holder": "Charles Leclerc"},
    {"name": "Red Bull Ring", "country": "Austria", "city": "Spielberg", "length_km": 4.318, "turns": 10, "track_type": "circuit", "difficulty_score": 6, "lap_record": "1:05.619", "record_holder": "Carlos Sainz Jr."},
    {"name": "Hungaroring", "country": "Hungary", "city": "Mogyoród", "length_km": 4.381, "turns": 14, "track_type": "circuit", "difficulty_score": 7, "lap_record": "1:16.627", "record_holder": "Lewis Hamilton"},
    {"name": "Bahrain International Circuit", "country": "Bahrain", "city": "Sakhir", "length_km": 5.412, "turns": 15, "track_type": "circuit", "difficulty_score": 7, "lap_record": "1:31.447", "record_holder": "Pedro de la Rosa"},
    {"name": "Albert Park Circuit (Melbourne)", "country": "Australia", "city": "Melbourne", "length_km": 5.279, "turns": 14, "track_type": "street", "difficulty_score": 7, "lap_record": "1:20.260", "record_holder": "Charles Leclerc"},
    {"name": "Singapore Street Circuit", "country": "Singapore", "city": "Singapore", "length_km": 4.940, "turns": 19, "track_type": "street", "difficulty_score": 8, "lap_record": "1:41.905", "record_holder": "Kevin Magnussen"},
    {"name": "Sochi Autodrom", "country": "Russia", "city": "Sochi", "length_km": 5.848, "turns": 18, "track_type": "circuit", "difficulty_score": 6, "lap_record": "1:35.761", "record_holder": "Lewis Hamilton"},
    {"name": "Baku City Circuit", "country": "Azerbaijan", "city": "Baku", "length_km": 6.003, "turns": 20, "track_type": "street", "difficulty_score": 7, "lap_record": "1:43.009", "record_holder": "Charles Leclerc"},
    {"name": "Miami International Autodrome", "country": "USA", "city": "Miami", "length_km": 5.412, "turns": 19, "track_type": "street", "difficulty_score": 7, "lap_record": "1:29.708", "record_holder": "Max Verstappen"},
    {"name": "Jeddah Corniche Circuit", "country": "Saudi Arabia", "city": "Jeddah", "length_km": 6.174, "turns": 27, "track_type": "street", "difficulty_score": 8, "lap_record": "1:30.734", "record_holder": "Lewis Hamilton"},
    {"name": "Losail International Circuit", "country": "Qatar", "city": "Lusail", "length_km": 5.380, "turns": 16, "track_type": "circuit", "difficulty_score": 7, "lap_record": "1:23.196", "record_holder": "Max Verstappen"},
    {"name": "Shanghai International Circuit", "country": "China", "city": "Shanghai", "length_km": 5.451, "turns": 16, "track_type": "circuit", "difficulty_score": 7, "lap_record": "1:32.238", "record_holder": "Michael Schumacher"},
    {"name": "Autódromo Hermanos Rodríguez", "country": "Mexico", "city": "Mexico City", "length_km": 4.304, "turns": 17, "track_type": "circuit", "difficulty_score": 7, "lap_record": "1:17.774", "record_holder": "Valtteri Bottas"},
    {"name": "Interlagos (Autódromo José Carlos Pace)", "country": "Brazil", "city": "São Paulo", "length_km": 4.309, "turns": 15, "track_type": "circuit", "difficulty_score": 8, "lap_record": "1:10.540", "record_holder": "Valtteri Bottas"},
    {"name": "Indianapolis Motor Speedway", "country": "USA", "city": "Indianapolis", "length_km": 4.192, "turns": 4, "track_type": "oval", "difficulty_score": 6, "lap_record": "39.600", "record_holder": "Arie Luyendyk"},
    {"name": "Goodwood Hillclimb", "country": "UK", "city": "Chichester", "length_km": 1.870, "turns": 11, "track_type": "hillclimb", "difficulty_score": 8, "lap_record": "41.600", "record_holder": "Max Chilton"},
    {"name": "Pikes Peak International Hill Climb", "country": "USA", "city": "Colorado Springs", "length_km": 19.990, "turns": 156, "track_type": "hillclimb", "difficulty_score": 10, "lap_record": "7:57.148", "record_holder": "Romain Dumas"},
    {"name": "Isle of Man TT Mountain Course", "country": "UK (Isle of Man)", "city": "Douglas", "length_km": 60.720, "turns": 0, "track_type": "street", "difficulty_score": 10, "lap_record": "16:42.778", "record_holder": "Peter Hickman"},
    {"name": "Tsukuba Circuit", "country": "Japan", "city": "Tsukuba", "length_km": 2.045, "turns": 11, "track_type": "circuit", "difficulty_score": 6, "lap_record": "51.182", "record_holder": "Kazuhiro Yamamoto"},
    {"name": "Virginia International Raceway", "country": "USA", "city": "Alton", "length_km": 5.727, "turns": 17, "track_type": "circuit", "difficulty_score": 7, "lap_record": "1:40.733", "record_holder": "Nick Longhi"},
    {"name": "Road Atlanta", "country": "USA", "city": "Braselton", "length_km": 4.088, "turns": 12, "track_type": "circuit", "difficulty_score": 8, "lap_record": "1:06.541", "record_holder": "Pipo Derani"},
    {"name": "Watkins Glen International", "country": "USA", "city": "Watkins Glen", "length_km": 5.430, "turns": 11, "track_type": "circuit", "difficulty_score": 7, "lap_record": "1:38.637", "record_holder": "Pato O'Ward"},
    {"name": "Mid-Ohio Sports Car Course", "country": "USA", "city": "Lexington", "length_km": 3.621, "turns": 13, "track_type": "circuit", "difficulty_score": 6, "lap_record": "1:05.110", "record_holder": "Colton Herta"},
    {"name": "Long Beach Street Circuit", "country": "USA", "city": "Long Beach", "length_km": 3.167, "turns": 11, "track_type": "street", "difficulty_score": 7, "lap_record": "1:05.676", "record_holder": "Josef Newgarden"},
    {"name": "Portland International Raceway", "country": "USA", "city": "Portland", "length_km": 3.160, "turns": 12, "track_type": "circuit", "difficulty_score": 6, "lap_record": "57.685", "record_holder": "Will Power"},
    {"name": "Sonoma Raceway", "country": "USA", "city": "Sonoma", "length_km": 4.080, "turns": 12, "track_type": "circuit", "difficulty_score": 7, "lap_record": "1:17.654", "record_holder": "Helio Castroneves"},
    {"name": "Barber Motorsports Park", "country": "USA", "city": "Birmingham", "length_km": 3.827, "turns": 16, "track_type": "circuit", "difficulty_score": 7, "lap_record": "1:07.464", "record_holder": "Simon Pagenaud"},
    {"name": "Road America", "country": "USA", "city": "Elkhart Lake", "length_km": 6.515, "turns": 14, "track_type": "circuit", "difficulty_score": 8, "lap_record": "1:39.866", "record_holder": "Pato O'Ward"},
    {"name": "Zandvoort Circuit", "country": "Netherlands", "city": "Zandvoort", "length_km": 4.259, "turns": 14, "track_type": "circuit", "difficulty_score": 7, "lap_record": "1:11.097", "record_holder": "Lewis Hamilton"},
    {"name": "Brands Hatch", "country": "UK", "city": "Kent", "length_km": 3.908, "turns": 9, "track_type": "circuit", "difficulty_score": 7, "lap_record": "1:14.466", "record_holder": "Nigel Mansell"},
    {"name": "Donington Park", "country": "UK", "city": "Leicestershire", "length_km": 4.020, "turns": 12, "track_type": "circuit", "difficulty_score": 7, "lap_record": "1:18.029", "record_holder": "Stoffel Vandoorne"},
]


class TrackImporter(BaseImporter):
    source = "wikipedia_tracks"

    async def fetch(self, **kwargs) -> list[dict]:
        source = kwargs.get("source", "hardcoded")
        if source == "wikipedia":
            return await self._fetch_wikipedia_tracks()
        return HARDCODED_TRACKS

    async def _fetch_wikipedia_tracks(self) -> list[dict]:
        import httpx
        pages = [
            "List_of_Formula_One_circuits",
            "List_of_motor_racing_tracks",
            "List_of_NASCAR_tracks",
            "List_of_MotoGP_circuits",
        ]
        url = "https://en.wikipedia.org/w/api.php"
        tracks = []
        async with httpx.AsyncClient(timeout=30) as client:
            for page in pages:
                try:
                    params = {"action": "parse", "page": page, "format": "json", "prop": "text", "section": "0"}
                    resp = await client.get(url, params=params)
                    data = resp.json()
                    html = data.get("parse", {}).get("text", {}).get("*", "")
                    tables = re.findall(r'<table[^>]*class="[^"]*wikitable[^"]*"[^>]*>(.*?)</table>', html, re.DOTALL | re.IGNORECASE)
                    for table_html in tables:
                        rows = re.findall(r'<tr>(.*?)</tr>', table_html, re.DOTALL)
                        headers = []
                        for i, row_text in enumerate(rows):
                            cells = re.findall(r'<(?:th|td)[^>]*>(.*?)</(?:th|td)>', row_text, re.DOTALL)
                            cells = [re.sub(r'<[^>]+>', '', c).strip() for c in cells]
                            if i == 0:
                                headers = [c.lower() for c in cells]
                                continue
                            if not cells:
                                continue
                            item = {}
                            for j, cell in enumerate(cells):
                                if j < len(headers):
                                    item[headers[j]] = cell
                            name = item.get("circuit") or item.get("name") or item.get("track") or item.get("col_0") or ""
                            if not name.strip():
                                continue
                            track = {"name": name.strip()}
                            loc = item.get("location") or item.get("country") or ""
                            if loc:
                                parts = loc.split(",")
                                parts = [p.strip() for p in parts if p.strip()]
                                if len(parts) >= 2:
                                    track["country"] = parts[-1]
                                    track["city"] = ", ".join(parts[:-1])
                                else:
                                    track["country"] = loc
                            length_str = item.get("length") or item.get("track length") or ""
                            m = re.search(r'(\d+\.?\d*)', length_str.replace(",", "."))
                            if m:
                                track["length_km"] = float(m.group(1))
                            turns_str = item.get("turns") or item.get("corners") or ""
                            m = re.search(r'(\d+)', str(turns_str))
                            if m:
                                track["turns"] = int(m.group(1))
                            ttype = item.get("type") or ""
                            if "street" in ttype.lower():
                                track["track_type"] = "street"
                            elif "oval" in ttype.lower():
                                track["track_type"] = "oval"
                            else:
                                track["track_type"] = "circuit"
                            track["import_source"] = "wikipedia"
                            tracks.append(track)
                    logger.info("Fetched %d tracks from %s", len(tracks), page)
                except Exception as e:
                    logger.warning("Failed to fetch tracks from %s: %s", page, e)
        return tracks

    def normalize(self, raw: dict) -> dict | None:
        name = raw.get("name", "").strip()
        if not name:
            return None
        cleaned = self.clean(raw)
        cleaned["name"] = name
        cleaned["slug"] = slugify(name)
        if not cleaned.get("difficulty_score"):
            if cleaned.get("turns"):
                turns = int(cleaned["turns"])
                if turns > 100:
                    cleaned["difficulty_score"] = 10
                elif turns > 50:
                    cleaned["difficulty_score"] = 9
                elif turns > 20:
                    cleaned["difficulty_score"] = 8
                elif turns > 15:
                    cleaned["difficulty_score"] = 7
                elif turns > 10:
                    cleaned["difficulty_score"] = 6
                else:
                    cleaned["difficulty_score"] = 5
            else:
                cleaned["difficulty_score"] = 5
        cleaned["track_type"] = cleaned.get("track_type") or "circuit"
        return cleaned

    async def find_existing(self, item: dict, session: AsyncSession) -> Any | None:
        slug = item.get("slug", "")
        if slug:
            result = await session.execute(
                select(Track).where(Track.slug == slug, Track.is_active == True)
            )
            return result.scalar_one_or_none()
        result = await session.execute(
            select(Track).where(Track.name == item.get("name"), Track.is_active == True)
        )
        return result.scalar_one_or_none()

    async def save(self, item: dict, session: AsyncSession) -> Any:
        track = Track(**item)
        session.add(track)
        await session.flush()
        return track

    async def update(self, existing: Track, item: dict, session: AsyncSession) -> Any:
        for key, val in item.items():
            if val is not None and key not in ("id", "created_at", "slug"):
                setattr(existing, key, val)
        await session.flush()
        return existing
