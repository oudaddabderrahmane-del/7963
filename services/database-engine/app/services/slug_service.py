import re
import unicodedata
from typing import Set


class SlugService:
    def generate_slug(self, name: str) -> str:
        name = unicodedata.normalize("NFKD", name).encode("ascii", "ignore").decode("ascii")
        name = name.lower().strip()
        name = re.sub(r"[^a-z0-9\s-]", "", name)
        name = re.sub(r"[\s_]+", "-", name)
        name = re.sub(r"-+", "-", name)
        return name.strip("-")

    def ensure_unique(self, slug: str, existing_slugs: Set[str]) -> str:
        candidate = slug
        counter = 1
        while candidate in existing_slugs:
            candidate = f"{slug}-{counter}"
            counter += 1
        return candidate

    def slug_to_name(self, slug: str) -> str:
        return slug.replace("-", " ").title()

    def is_valid_slug(self, slug: str) -> bool:
        return bool(re.fullmatch(r"^[a-z0-9]+(?:-[a-z0-9]+)*$", slug))
