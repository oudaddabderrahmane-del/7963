#!/usr/bin/env python3
"""Quick seed script to generate minimal viable pickle files for development."""

import logging
import random
import string
import uuid

from app.config import settings
from app.generators.pickle_generator import PickleGenerator
from app.generators.popular_generator import PopularGenerator
from app.generators.recommendation_generator import RecommendationGenerator
from app.generators.search_index_generator import SearchIndexGenerator
from app.generators.trending_generator import TrendingGenerator
from app.services.deduplication_service import DeduplicationService
from app.services.pickle_service import PickleService
from app.services.slug_service import SlugService

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
)
logger = logging.getLogger("seed_data")


def _gen_id() -> str:
    return uuid.uuid4().hex[:12]


def _slug(name: str) -> str:
    return name.lower().replace(" ", "-").replace("'", "")


def _generate_vehicles(count: int = 50) -> list[dict]:
    companies = [
        ("Ferrari", "Italy"), ("Porsche", "Germany"), ("Lamborghini", "Italy"),
        ("McLaren", "United Kingdom"), ("Bugatti", "France"), ("Koenigsegg", "Sweden"),
        ("BMW", "Germany"), ("Mercedes-Benz", "Germany"), ("Audi", "Germany"),
        ("Toyota", "Japan"), ("Honda", "Japan"), ("Ford", "United States"),
        ("Chevrolet", "United States"), ("Nissan", "Japan"), ("Volkswagen", "Germany"),
        ("Mazda", "Japan"), ("Subaru", "Japan"), ("Mitsubishi", "Japan"),
        ("Dodge", "United States"), ("Pagani", "Italy"),
    ]
    categories = ["Supercar", "Hypercar", "Sports Car", "Muscle Car", "Sedan",
                   "SUV", "Hatchback", "Coupe", "Convertible", "Truck"]
    rarities = ["common", "uncommon", "rare", "epic", "legendary"]
    drivetrains = ["FWD", "RWD", "AWD", "4WD"]
    fuel_types = ["gasoline", "diesel", "electric", "hybrid"]
    transmissions = ["Manual", "Automatic", "DCT", "CVT"]

    vehicles = []
    for i in range(count):
        company, country = random.choice(companies)
        cat = random.choice(categories)
        year = random.randint(1980, 2026)
        hp = random.randint(100, 1800)
        name = f"{company} {cat} {random.choice(['GT', 'Turbo', 'S', 'R', 'Spyder', 'Coupé', 'Evolution', 'Stradale', 'SV', 'GTS'])} {random.randint(1, 999)}"
        slug = _slug(name)
        vehicles.append({
            "id": _gen_id(),
            "name": name,
            "slug": slug,
            "company": company,
            "company_id": _gen_id(),
            "country": country,
            "year": year,
            "hp": float(hp),
            "torque_nm": float(random.randint(150, 1600)),
            "top_speed_kmh": float(random.randint(150, 500)),
            "zero_to_hundred": round(random.uniform(1.5, 8.0), 1),
            "weight_kg": float(random.randint(800, 2500)),
            "engine": random.choice(["V6", "V8", "V10", "V12", "W16", "Electric", "Inline-4", "Inline-6"]),
            "transmission": random.choice(transmissions),
            "drivetrain": random.choice(drivetrains),
            "category": cat,
            "body_type": cat,
            "fuel_type": random.choice(fuel_types),
            "image_url": f"https://images.example.com/{slug}.jpg",
            "gallery": [],
            "description": f"The {name} is a {cat.lower()} produced by {company} since {year}.",
            "rarity": random.choice(rarities),
            "tags": [cat.lower(), company.lower(), str(year)],
            "search_text": f"{name} {company} {cat} {hp}hp",
            "is_electric": random.random() < 0.1,
            "msrp_usd": float(random.randint(20000, 3000000)),
            "created_at": f"{year}-01-01T00:00:00Z",
            "type": "vehicle",
            "vehicle_type": "car",
            "variants": [],
            "metadata": {},
        })
    return vehicles


def _generate_tracks(count: int = 20) -> list[dict]:
    countries = ["Germany", "Italy", "United Kingdom", "Japan", "United States",
                  "France", "Belgium", "Monaco", "Australia", "Bahrain"]
    types = ["road", "oval", "street", "rally", "drag", "off-road"]
    surfaces = ["asphalt", "concrete", "gravel", "mixed"]

    tracks = []
    for i in range(count):
        country = random.choice(countries)
        ttype = random.choice(types)
        length = round(random.uniform(1.5, 25.0), 2)
        name = f"{country} {random.choice(['Grand Prix', 'International Circuit', 'Speedway', 'Raceway', 'Ring', 'Park', 'Autodrome'])}"
        slug = _slug(name)
        tracks.append({
            "id": _gen_id(),
            "name": name,
            "slug": slug,
            "country": country,
            "city": random.choice(["Monte Carlo", "Silverstone", "Suzuka", "Monza", "Spa", "Nürburg", "Indianapolis", "Yas Marina"]),
            "type": ttype,
            "length_km": length,
            "turns": random.randint(5, 25),
            "elevation_change": random.randint(0, 100),
            "surface_type": random.choice(surfaces),
            "description": f"The {name} is a {length}km {ttype} track in {country}.",
            "image_url": f"https://images.example.com/{slug}.jpg",
            "lap_record": round(random.uniform(60.0, 600.0), 2),
            "lap_record_vehicle": "Ferrari F2004" if random.random() > 0.5 else "McLaren MP4/4",
            "lap_record_driver": random.choice(["Lewis Hamilton", "Michael Schumacher", "Ayrton Senna", "Max Verstappen"]),
            "lap_record_year": random.randint(2000, 2024),
            "tags": [ttype, country.lower(), "racing"],
            "search_text": f"{name} {country} {ttype} {length}km track",
            "major_events": [f"{random.randint(2000, 2024)} Grand Prix"],
            "created_at": "2024-01-01T00:00:00Z",
        })
    return tracks


def _generate_games(count: int = 15) -> list[dict]:
    developers = ["Polyphony Digital", "Turn 10 Studios", "Codemasters",
                   "Kunos Simulazioni", "Electronic Arts", "Milestone",
                   "Slightly Mad Studios", "iRacing"]
    genres = ["racing", "simulation", "arcade", "open-world", "rally"]
    platforms_list = [
        ["PC", "PlayStation 5", "Xbox Series X"],
        ["PC"],
        ["PlayStation 5", "PlayStation 4"],
        ["PC", "PlayStation 5", "Xbox Series X", "Nintendo Switch"],
        ["PC", "Xbox Series X"],
        ["PlayStation 4", "Xbox One", "PC"],
    ]
    games = []
    for i in range(count):
        dev = random.choice(developers)
        genre = random.choice(genres)
        year = random.randint(1995, 2026)
        name = f"{random.choice(['Gran', 'Forza', 'Project', 'Assetto', 'F1', 'MotoGP', 'Rally', 'Track', 'Speed', 'Turbo'])} {random.choice(['Racing', 'Simulator', 'Championship', 'Cars', 'Legends', 'Evolution', 'Unleashed', 'Showdown'])} {random.randint(1, 25)}"
        slug = _slug(name)
        games.append({
            "id": _gen_id(),
            "name": name,
            "slug": slug,
            "developer": dev,
            "publisher": dev,
            "release_year": year,
            "genre": genre,
            "platform": random.choice(platforms_list),
            "engine": random.choice(["Unreal Engine 5", "Unity", "Custom Engine", "Ego Engine", "PhyreEngine"]),
            "description": f"{name} is a {genre} game developed by {dev}.",
            "cover_url": f"https://images.example.com/{slug}.jpg",
            "rating": round(random.uniform(5.0, 10.0), 1),
            "vehicle_count": random.randint(30, 800),
            "track_count": random.randint(10, 100),
            "has_vr": random.random() < 0.3,
            "has_multiplayer": random.random() < 0.8,
            "has_crossplay": random.random() < 0.4,
            "tags": [genre, "racing", str(year)],
            "search_text": f"{name} {dev} {genre} racing game {year}",
            "created_at": f"{year}-06-01T00:00:00Z",
        })
    return games


def _generate_companies(count: int = 20) -> list[dict]:
    names = [
        ("Ferrari", "Italy", 1947, True), ("Porsche", "Germany", 1931, True),
        ("Lamborghini", "Italy", 1963, True), ("McLaren", "United Kingdom", 1963, True),
        ("Bugatti", "France", 1909, True), ("Koenigsegg", "Sweden", 1994, True),
        ("BMW", "Germany", 1916, True), ("Mercedes-Benz", "Germany", 1926, True),
        ("Audi", "Germany", 1909, True), ("Toyota", "Japan", 1937, True),
        ("Honda", "Japan", 1948, True), ("Ford", "United States", 1903, True),
        ("Chevrolet", "United States", 1911, True), ("Nissan", "Japan", 1933, True),
        ("Volkswagen", "Germany", 1937, True), ("Pagani", "Italy", 1992, True),
        ("Mazda", "Japan", 1920, True), ("Subaru", "Japan", 1953, True),
        ("Dodge", "United States", 1914, True), ("Vauxhall", "United Kingdom", 1857, True),
    ]
    vtypes = [["car"], ["car", "motorcycle"], ["car", "truck"], ["car", "motorcycle", "truck"]]
    companies = []
    for name, country, founded, is_manu in names:
        slug = _slug(name)
        companies.append({
            "id": _gen_id(),
            "name": name,
            "slug": slug,
            "country": country,
            "founded_year": founded,
            "website": f"https://{slug}.com",
            "description": f"{name} is a legendary automotive manufacturer from {country}, founded in {founded}.",
            "logo_url": f"https://images.example.com/logos/{slug}.png",
            "cover_url": f"https://images.example.com/covers/{slug}.png",
            "vehicle_types": random.choice(vtypes),
            "is_manufacturer": is_manu,
            "is_team": not is_manu,
            "is_verified": True,
            "tags": [country.lower(), "automotive"],
            "search_text": f"{name} {country} automotive manufacturer founded {founded}",
            "created_at": "2024-01-01T00:00:00Z",
        })
    return companies


def main():
    import time
    start = time.time()

    psrv = PickleService()
    dedup = DeduplicationService()
    slug = SlugService()

    print("Generating seed data...")

    vehicles = _generate_vehicles(50)
    psrv.save_pickle("vehicles", vehicles)
    print(f"  ✓ vehicles: {len(vehicles)} records")

    tracks = _generate_tracks(20)
    psrv.save_pickle("tracks", tracks)
    print(f"  ✓ tracks: {len(tracks)} records")

    games = _generate_games(15)
    psrv.save_pickle("games", games)
    print(f"  ✓ games: {len(games)} records")

    companies = _generate_companies(20)
    psrv.save_pickle("companies", companies)
    print(f"  ✓ companies: {len(companies)} records")

    datasets = {
        "vehicles": vehicles,
        "tracks": tracks,
        "games": games,
        "companies": companies,
    }

    print("\nGenerating search index...")
    search_gen = SearchIndexGenerator()
    search_index = search_gen.generate(datasets)
    psrv.save_pickle("search_index", search_index)
    print(f"  ✓ search_index: {len(search_index.get('inverted_index', {}))} tokens")

    print("Generating popular scores...")
    pop_gen = PopularGenerator()
    popular = pop_gen.generate(datasets)
    psrv.save_pickle("popular", popular)
    print(f"  ✓ popular: {len(popular)} items")

    print("Generating trending scores...")
    trend_gen = TrendingGenerator()
    trending = trend_gen.generate(datasets)
    psrv.save_pickle("trending", trending)
    print(f"  ✓ trending: {len(trending)} items")

    print("Generating recommendations...")
    rec_gen = RecommendationGenerator()
    recommendations = rec_gen.generate(datasets)
    psrv.save_pickle("recommendations", recommendations)
    print(f"  ✓ recommendations: {len(recommendations.get('similar_vehicles', {}))} similar sets")

    elapsed = time.time() - start
    print(f"\nSeed data complete in {elapsed:.2f}s")


if __name__ == "__main__":
    main()
