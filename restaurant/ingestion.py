from __future__ import annotations

import io
import re
from collections import defaultdict

from pypdf import PdfReader

from restaurant.constants import DEFAULT_SERVINGS, DISH_ALIASES, KNOWN_DISHES
from restaurant.schemas import MenuDish


class MenuIngestionService:
    def extract_menu_text(
        self,
        menu_text: str | None = None,
        file_bytes: bytes | None = None,
        filename: str | None = None,
    ) -> str:
        if menu_text and menu_text.strip():
            return menu_text.strip()

        if not file_bytes:
            raise ValueError("Provide menu_text or upload a menu file.")

        if filename and filename.lower().endswith(".pdf"):
            reader = PdfReader(io.BytesIO(file_bytes))
            text = "\n".join((page.extract_text() or "") for page in reader.pages)
            return text.strip()

        return file_bytes.decode("utf-8", errors="ignore").strip()

    def parse_dishes(self, menu_text: str) -> list[MenuDish]:
        lines = self._split_candidates(menu_text)
        dish_counts: defaultdict[str, int] = defaultdict(int)

        for line in lines:
            canonical_name = self._match_dish(line)
            if not canonical_name:
                continue
            dish_counts[canonical_name] += self._extract_servings(line)

        if not dish_counts:
            lowered_text = menu_text.lower()
            for alias, canonical_name in DISH_ALIASES.items():
                if alias in lowered_text:
                    dish_counts[canonical_name] += DEFAULT_SERVINGS

        if not dish_counts:
            raise ValueError("Could not identify known dishes from the uploaded menu.")

        return [
            MenuDish(dish_name=dish_name, servings=servings)
            for dish_name, servings in sorted(dish_counts.items())
        ]

    def _split_candidates(self, menu_text: str) -> list[str]:
        chunks: list[str] = []
        for raw_line in menu_text.splitlines():
            stripped = raw_line.strip(" -*\t")
            if not stripped:
                continue
            parts = [part.strip() for part in re.split(r"\s{2,}|\|", stripped) if part.strip()]
            if len(parts) == 1 and "," in stripped and len(stripped.split(",")) <= 4:
                parts = [part.strip() for part in stripped.split(",") if part.strip()]
            chunks.extend(parts)
        return chunks or [menu_text.strip()]

    def _match_dish(self, line: str) -> str | None:
        normalized = re.sub(r"[^a-z0-9 ]+", " ", line.lower())
        normalized = re.sub(r"\s+", " ", normalized).strip()

        candidates: list[tuple[int, str]] = []
        for alias, canonical_name in DISH_ALIASES.items():
            if alias in normalized:
                candidates.append((len(alias), canonical_name))
        for dish_name in KNOWN_DISHES:
            lowered = dish_name.lower()
            if lowered in normalized:
                candidates.append((len(lowered), dish_name))

        if not candidates:
            return None
        candidates.sort(reverse=True)
        return candidates[0][1]

    def _extract_servings(self, line: str) -> int:
        match = re.search(
            r"(?:x|serves?|plates?|qty|quantity)\s*[:=-]?\s*(\d+)|(\d+)\s*(?:plates?|servings?)",
            line,
            flags=re.IGNORECASE,
        )
        if not match:
            trailing = re.search(r"[-:]\s*(\d+)\s*$", line)
            if trailing:
                return max(int(trailing.group(1)), 1)
            return DEFAULT_SERVINGS

        groups = [group for group in match.groups() if group]
        return max(int(groups[0]), 1) if groups else DEFAULT_SERVINGS
