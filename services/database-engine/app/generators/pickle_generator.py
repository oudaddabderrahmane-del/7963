import gzip
import logging
import os
import pickle
import time
from typing import Any

logger = logging.getLogger(__name__)


class PickleGenerator:
    def __init__(self, config, pickle_service, dedup_service, slug_service):
        self.config = config
        self.pickle_service = pickle_service
        self.dedup_service = dedup_service
        self.slug_service = slug_service
        self._importers = {}

    def register_importer(self, name: str, importer) -> None:
        self._importers[name] = importer

    def generate_all(self) -> dict[str, Any]:
        logger.info("=== Starting full pickle generation ===")
        results = {}
        results["vehicles"] = self.generate_vehicle_pickles()
        results["tracks"] = self.generate_tracks_pickle()
        results["games"] = self.generate_games_pickle()
        results["companies"] = self.generate_companies_pickle()
        results["search_index"] = self.generate_search_index()
        results["popular"] = self.generate_popular()
        results["trending"] = self.generate_trending()
        results["recommendations"] = self.generate_recommendations()
        logger.info("=== Finished full pickle generation ===")
        return results

    def generate_single(self, name: str) -> dict[str, Any]:
        mapping = {
            "vehicles": self.generate_vehicle_pickles,
            "tracks": self.generate_tracks_pickle,
            "games": self.generate_games_pickle,
            "companies": self.generate_companies_pickle,
            "search_index": self.generate_search_index,
            "popular": self.generate_popular,
            "trending": self.generate_trending,
            "recommendations": self.generate_recommendations,
        }
        generator = mapping.get(name)
        if generator is None:
            raise ValueError(f"Unknown dataset: {name}")
        result = generator()
        return {name: result}

    def generate_vehicle_pickles(self) -> list[dict]:
        logger.info("Generating vehicle pickles...")
        all_vehicles: list[dict] = []
        importer_names = ["cars", "motorcycles", "trucks", "cycling"]

        for imp_name in importer_names:
            importer = self._importers.get(imp_name)
            if importer is None:
                logger.warning("Importer '%s' not registered, skipping", imp_name)
                continue
            try:
                data = importer.get_landing_data()
                if data:
                    merged = self._merge_datasets(all_vehicles, data, "id")
                    all_vehicles = merged
                    logger.info("  + %s: %d records", imp_name, len(data))
            except Exception as exc:
                logger.error("Failed to import %s: %s", imp_name, exc)

        deduped = self.dedup_service.deduplicate(all_vehicles, ["name", "company"])
        deduped = sorted(deduped, key=lambda x: x.get("year", 0) or 0, reverse=True)
        self._save_generated_pickle(deduped, "vehicles", self.pickle_service)
        logger.info("Vehicles pickle saved: %d records", len(deduped))
        return deduped

    def generate_tracks_pickle(self) -> list[dict]:
        logger.info("Generating tracks pickle...")
        tracks: list[dict] = []
        importer = self._importers.get("tracks")
        if importer:
            try:
                tracks = importer.get_landing_data()
            except Exception as exc:
                logger.error("Failed to import tracks: %s", exc)
        else:
            logger.warning("Tracks importer not registered")
        tracks = sorted(tracks, key=lambda x: x.get("length_km", 0) or 0, reverse=True)
        self._save_generated_pickle(tracks, "tracks", self.pickle_service)
        return tracks

    def generate_games_pickle(self) -> list[dict]:
        logger.info("Generating games pickle...")
        games: list[dict] = []
        importer = self._importers.get("games")
        if importer:
            try:
                games = importer.get_landing_data()
            except Exception as exc:
                logger.error("Failed to import games: %s", exc)
        else:
            logger.warning("Games importer not registered")
        self._save_generated_pickle(games, "games", self.pickle_service)
        return games

    def generate_companies_pickle(self) -> list[dict]:
        logger.info("Generating companies pickle...")
        companies: list[dict] = []
        importer = self._importers.get("companies")
        if importer:
            try:
                companies = importer.get_landing_data()
            except Exception as exc:
                logger.error("Failed to import companies: %s", exc)
        else:
            logger.warning("Companies importer not registered")
        self._save_generated_pickle(companies, "companies", self.pickle_service)
        return companies

    def generate_search_index(self) -> dict[str, Any]:
        logger.info("Generating search index...")
        from app.generators.search_index_generator import SearchIndexGenerator
        datasets = self._load_all_datasets()
        gen = SearchIndexGenerator()
        index = gen.generate(datasets)
        self._save_generated_pickle(index, "search_index", self.pickle_service)
        return index

    def generate_popular(self) -> list[dict]:
        logger.info("Generating popular scores...")
        from app.generators.popular_generator import PopularGenerator
        datasets = self._load_all_datasets()
        gen = PopularGenerator()
        popular = gen.generate(datasets)
        self._save_generated_pickle(popular, "popular", self.pickle_service)
        return popular

    def generate_trending(self) -> list[dict]:
        logger.info("Generating trending scores...")
        from app.generators.trending_generator import TrendingGenerator
        datasets = self._load_all_datasets()
        gen = TrendingGenerator()
        trending = gen.generate(datasets)
        self._save_generated_pickle(trending, "trending", self.pickle_service)
        return trending

    def generate_recommendations(self) -> dict[str, Any]:
        logger.info("Generating recommendations...")
        from app.generators.recommendation_generator import RecommendationGenerator
        datasets = self._load_all_datasets()
        gen = RecommendationGenerator()
        recs = gen.generate(datasets)
        self._save_generated_pickle(recs, "recommendations", self.pickle_service)
        return recs

    def _load_all_datasets(self) -> dict[str, Any]:
        datasets: dict[str, Any] = {}
        for name in ("vehicles", "tracks", "games", "companies"):
            try:
                datasets[name] = self.pickle_service.load_pickle(name, use_cache=False)
            except (FileNotFoundError, Exception) as exc:
                logger.warning("Could not load dataset '%s': %s", name, exc)
                datasets[name] = []
        return datasets

    def _merge_datasets(self, main_dataset: list[dict], new_dataset: list[dict], merge_key: str) -> list[dict]:
        existing_keys: set = set()
        for item in main_dataset:
            key = item.get(merge_key)
            if key is not None:
                existing_keys.add(str(key))

        merged = list(main_dataset)
        for item in new_dataset:
            key = item.get(merge_key)
            if key is not None and str(key) not in existing_keys:
                merged.append(item)
                existing_keys.add(str(key))
        return merged

    def _save_generated_pickle(self, data: Any, name: str, psrv) -> None:
        psrv.save_pickle(name, data, compress=True)
        logger.info("Saved generated pickle: %s (%d items)", name,
                     len(data) if isinstance(data, list) else 0)
