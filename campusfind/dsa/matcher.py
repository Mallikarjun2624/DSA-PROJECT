"""F4: Category-indexed rule-based item matcher using our custom HashTable."""

from __future__ import annotations

from typing import Any, Dict, List

from .hash_table import HashTable
from .models import ItemRecord, normalize_text, parse_date, tokenize


DISCLAIMER = (
    "Match suggestions are rule-based hints ranked from category, name, location, and date similarity. "
    "A suggestion is NOT proof of ownership; verification by a campus reviewer is required."
)


def _compute_match(lost: ItemRecord, found: ItemRecord) -> Dict[str, Any] | None:
    """
    Score a candidate (found) item against a lost item using transparent rules.
    Returns None if the candidate does not meet minimum similarity criteria.
    """
    reasons: List[str] = [f"Same category ({found.category})"]
    score = 30  # Base score for matching category bucket

    # Name similarity (exact or token overlap)
    lost_norm = lost.normalized_name
    found_norm = found.normalized_name
    lost_tokens = set(tokenize(lost.name + " " + lost.description))
    found_tokens = set(tokenize(found.name + " " + found.description))
    name_overlap = set(tokenize(lost.name)) & set(tokenize(found.name))
    desc_overlap = lost_tokens & found_tokens

    if lost_norm == found_norm:
        score += 40
        reasons.append(f"Exact normalized name match ('{found.name}')")
    elif name_overlap:
        bonus = min(35, 15 * len(name_overlap))
        score += bonus
        reasons.append(f"Shared name keywords: {', '.join(sorted(name_overlap))}")
    elif desc_overlap:
        bonus = min(15, 5 * len(desc_overlap))
        score += bonus
        reasons.append(f"Shared description words: {', '.join(sorted(list(desc_overlap)[:4]))}")

    # Location match
    if normalize_text(lost.location) == normalize_text(found.location):
        score += 20
        reasons.append(f"Same campus location ({found.location})")
    else:
        lost_loc_tokens = set(tokenize(lost.location))
        found_loc_tokens = set(tokenize(found.location))
        if lost_loc_tokens & found_loc_tokens:
            score += 10
            reasons.append(f"Nearby/similar location ({found.location})")

    # Date proximity (found date on or close to lost date)
    lost_dt = parse_date(lost.date)
    found_dt = parse_date(found.date)
    day_diff = (found_dt - lost_dt).days

    if 0 <= day_diff <= 2:
        score += 15
        reasons.append(f"Found {day_diff} day(s) after reported lost date")
    elif -1 <= day_diff <= 7:
        score += 10
        reasons.append(f"Dates within {abs(day_diff)} day(s) of each other")
    elif abs(day_diff) <= 14:
        score += 5
        reasons.append(f"Dates within {abs(day_diff)} days")

    # Require at least one semantic signal (name/description overlap or location match)
    has_text_match = (lost_norm == found_norm) or bool(name_overlap) or bool(desc_overlap)
    has_loc_match = (normalize_text(lost.location) == normalize_text(found.location)) or bool(
        set(tokenize(lost.location)) & set(tokenize(found.location))
    )
    if not (has_text_match or has_loc_match):
        return None

    return {
        "lost_item": lost.to_dict(),
        "found_item": found.to_dict(),
        "score": min(100, score),
        "confidence": "High" if score >= 75 else ("Medium" if score >= 55 else "Low"),
        "reasons": reasons,
    }


def find_matches_for_lost_item(
    lost_item: ItemRecord,
    category_hash: HashTable,
) -> List[Dict[str, Any]]:
    """
    Retrieve candidate found items via O(1) avg category hash lookup,
    apply rule-based filtering, and sort suggestions by score descending
    using insertion sort logic.
    """
    candidates = category_hash.get(lost_item.normalized_category)
    if not candidates:
        return []

    suggestions: List[Dict[str, Any]] = []
    for found_item in candidates:
        if found_item.status == "returned":
            continue
        match = _compute_match(lost_item, found_item)
        if match is not None:
            suggestions.append(match)

    # Sort suggestions by score descending (simple insertion sort)
    for i in range(1, len(suggestions)):
        current = suggestions[i]
        j = i - 1
        while j >= 0 and suggestions[j]["score"] < current["score"]:
            suggestions[j + 1] = suggestions[j]
            j -= 1
        suggestions[j + 1] = current

    return suggestions
