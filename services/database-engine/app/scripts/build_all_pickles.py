#!/usr/bin/env python3
"""CLI script to build all pickle files."""

import argparse
import logging
import sys
import time

from app.config import settings
from app.generators.pickle_generator import PickleGenerator
from app.services.deduplication_service import DeduplicationService
from app.services.pickle_service import PickleService
from app.services.slug_service import SlugService

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
)
logger = logging.getLogger("build_all_pickles")


def _fmt_bytes(n: float) -> str:
    if n < 1024:
        return f"{n:.1f} B"
    elif n < 1024 * 1024:
        return f"{n / 1024:.1f} KB"
    else:
        return f"{n / (1024 * 1024):.1f} MB"


def print_stats(results: dict) -> None:
    print("\n=== Generation Statistics ===\n")
    total_records = 0
    for key, value in results.items():
        if isinstance(value, list):
            count = len(value)
            total_records += count
            print(f"  {key:20s}: {count:6d} records")
        elif isinstance(value, dict):
            print(f"  {key:20s}: dict with {len(value)} keys")
        else:
            print(f"  {key:20s}: {value}")
    print(f"\n  {'TOTAL':20s}: {total_records:6d} records")


def validate_pickles() -> dict:
    print("\n=== Validating Pickles ===\n")
    psrv = PickleService()
    pickles = psrv.list_pickles()
    valid_count = 0
    invalid_count = 0
    results: dict = {}
    for p in pickles:
        try:
            data = psrv.load_pickle(p.name, use_cache=False)
            is_valid = psrv.validate_pickle(data, list)
            if is_valid:
                valid_count += 1
                results[p.name] = {"valid": True, "records": len(data) if isinstance(data, list) else 0}
                print(f"  ✓ {p.name:20s} - {len(data) if isinstance(data, list) else 0} records")
            else:
                invalid_count += 1
                results[p.name] = {"valid": False}
                print(f"  ✗ {p.name:20s} - INVALID")
        except Exception as exc:
            invalid_count += 1
            results[p.name] = {"valid": False, "error": str(exc)}
            print(f"  ✗ {p.name:20s} - ERROR: {exc}")
    print(f"\n  Valid: {valid_count}, Invalid: {invalid_count}")
    return results


def main() -> None:
    parser = argparse.ArgumentParser(description="Build all pickle files")
    parser.add_argument("--type", "-t",
                        help="Build single dataset type (vehicles, tracks, games, companies, etc.)")
    parser.add_argument("--rebuild", action="store_true",
                        help="Rebuild existing pickles (overwrite)")
    parser.add_argument("--validate", action="store_true",
                        help="Validate all pickle files")
    args = parser.parse_args()

    if args.validate:
        validate_pickles()
        return

    psrv = PickleService()
    dedup = DeduplicationService()
    slug = SlugService()
    gen = PickleGenerator(settings, psrv, dedup, slug)

    start = time.time()

    if args.type:
        logger.info("Building single dataset: %s", args.type)
        result = gen.generate_single(args.type)
        print_stats(result)
    else:
        logger.info("Building all datasets...")
        results = gen.generate_all()
        print_stats(results)

    elapsed = time.time() - start
    print(f"\nCompleted in {elapsed:.2f}s")


if __name__ == "__main__":
    main()
