"""
Core ritual guidance engine for Poojaghar.

Given a ritual name and an optional region, this engine returns:
- Step-by-step ritual instructions
- A personalized samagri (item) checklist
- The primary mantra for the ritual

This is a rule-based / retrieval engine designed to be swappable with an
LLM-backed generator later (see `generate_with_llm_stub` for the extension point).
"""

import json
import os
from datetime import datetime, date
from difflib import get_close_matches
from typing import Optional


DATA_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data")


class RitualNotFoundError(Exception):
    """Raised when a requested ritual isn't in the knowledge base."""


class RitualEngine:
    def __init__(self, data_dir: str = DATA_DIR):
        self.data_dir = data_dir
        self.rituals = self._load_json("rituals.json")
        self.festivals = self._load_json("festivals.json")

    def _load_json(self, filename: str):
        path = os.path.join(self.data_dir, filename)
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)

    # ------------------------------------------------------------------
    # Ritual lookup
    # ------------------------------------------------------------------
    def list_rituals(self) -> list:
        """Return all available ritual keys and display names."""
        return [{"key": k, "name": v["name"]} for k, v in self.rituals.items()]

    def _resolve_key(self, ritual_query: str) -> str:
        """Fuzzy-match a user's free-text ritual name to a known key."""
        query = ritual_query.strip().lower().replace(" ", "_")
        if query in self.rituals:
            return query

        # try matching against display names too
        name_map = {v["name"].lower(): k for k, v in self.rituals.items()}
        if ritual_query.strip().lower() in name_map:
            return name_map[ritual_query.strip().lower()]

        candidates = list(self.rituals.keys()) + list(name_map.keys())
        matches = get_close_matches(query, candidates, n=1, cutoff=0.5)
        if matches:
            return name_map.get(matches[0], matches[0])

        raise RitualNotFoundError(f"No ritual found matching '{ritual_query}'.")

    def get_ritual_guide(self, ritual_query: str, region: Optional[str] = None) -> dict:
        """
        Return a full ritual guide: steps, samagri list, and mantra.

        Falls back to the 'default' region variant if the requested region
        isn't specifically defined for that ritual.
        """
        key = self._resolve_key(ritual_query)
        ritual = self.rituals[key]

        region_key = (region or "default").strip().lower()
        region_data = ritual["regions"].get(region_key, ritual["regions"]["default"])

        return {
            "ritual": ritual["name"],
            "region": region_key if region_key in ritual["regions"] else "default",
            "requested_region": region_key,
            "samagri": region_data["samagri"],
            "steps": region_data["steps"],
            "mantra": region_data["mantra"],
        }

    def get_samagri_list(self, ritual_query: str, region: Optional[str] = None) -> list:
        """Convenience method: just the samagri (items) list."""
        return self.get_ritual_guide(ritual_query, region)["samagri"]

    # ------------------------------------------------------------------
    # Festival calendar
    # ------------------------------------------------------------------
    def upcoming_festivals(self, from_date: Optional[date] = None, limit: int = 5) -> list:
        """Return the next N upcoming festivals from a given date."""
        from_date = from_date or date.today()
        parsed = []
        for f in self.festivals:
            f_date = datetime.strptime(f["date"], "%Y-%m-%d").date()
            if f_date >= from_date:
                parsed.append({**f, "parsed_date": f_date})
        parsed.sort(key=lambda x: x["parsed_date"])
        return [
            {"name": p["name"], "date": p["date"], "ritual_key": p["ritual_key"]}
            for p in parsed[:limit]
        ]

    def festival_with_ritual(self, festival_name: str, region: Optional[str] = None) -> dict:
        """Look up a festival and, if it maps to a known ritual, attach the full guide."""
        match = next(
            (f for f in self.festivals if f["name"].lower() == festival_name.strip().lower()),
            None,
        )
        if not match:
            candidates = [f["name"] for f in self.festivals]
            close = get_close_matches(festival_name, candidates, n=1, cutoff=0.4)
            if close:
                match = next(f for f in self.festivals if f["name"] == close[0])

        if not match:
            raise RitualNotFoundError(f"No festival found matching '{festival_name}'.")

        result = {"festival": match["name"], "date": match["date"]}
        if match["ritual_key"]:
            result["ritual_guide"] = self.get_ritual_guide(match["ritual_key"], region)
        else:
            result["ritual_guide"] = None
        return result

    # ------------------------------------------------------------------
    # Extension point for future LLM integration
    # ------------------------------------------------------------------
    def generate_with_llm_stub(self, ritual_query: str, region: str, custom_notes: str = "") -> str:
        """
        Placeholder showing how this engine would be extended with an LLM call
        (e.g. Anthropic API) for rituals not covered by the static knowledge base,
        or to personalize wording/tone based on custom_notes.

        In production this would call out to an LLM with a prompt built from
        the ritual_query, region, and custom_notes, and return generated text.
        """
        return (
            f"[LLM STUB] Would generate a personalized '{ritual_query}' guide "
            f"for region '{region}' with notes: '{custom_notes}'. "
            f"Wire this method to an LLM API call for full generative coverage."
        )
