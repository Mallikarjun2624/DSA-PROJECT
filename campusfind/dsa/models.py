"""Data models and normalization helpers for CampusFind."""

from __future__ import annotations

from dataclasses import asdict, dataclass, field
from datetime import datetime
import re
from typing import Any, Dict, List


VALID_CATEGORIES = [
    "ID Card",
    "Book",
    "Keys",
    "Water Bottle",
    "Electronics",
    "Bag",
    "Wallet",
    "Clothing",
    "Eyewear",
    "Accessories",
]

VALID_LOCATIONS = [
    "Central Library",
    "Main Canteen",
    "Engineering Block A",
    "Engineering Block B",
    "Innovation Lab",
    "Auditorium",
    "Sports Complex",
    "Parking Lot",
    "Admin Block",
    "Hostel Corridor",
    "Bus Bay",
    "Lecture Hall 204",
]

VALID_STATUSES = ["active", "claimed", "returned"]
VALID_TYPES = ["lost", "found"]


def normalize_text(value: str) -> str:
    """Lowercase, trim, and collapse repeated whitespace/punctuation."""
    if not value:
        return ""
    cleaned = re.sub(r"[^a-z0-9\s]", " ", value.strip().lower())
    return re.sub(r"\s+", " ", cleaned).strip()


def tokenize(value: str) -> List[str]:
    """Return meaningful lowercase tokens (length >= 2) from a text value."""
    normalized = normalize_text(value)
    stop_words = {"the", "and", "for", "with", "from", "near", "in", "on", "at", "of", "to"}
    return [tok for tok in normalized.split() if len(tok) >= 2 and tok not in stop_words]


def parse_date(date_str: str) -> datetime:
    """Parse YYYY-MM-DD safely, falling back to epoch for invalid inputs."""
    try:
        return datetime.strptime(date_str.strip(), "%Y-%m-%d")
    except (ValueError, AttributeError):
        return datetime(1970, 1, 1)


@dataclass
class ItemRecord:
    """Represents a lost or found campus item record (Module F1)."""

    item_id: str
    name: str
    category: str
    description: str
    location: str
    date: str  # YYYY-MM-DD
    report_type: str  # "lost" or "found"
    status: str = "active"  # "active", "claimed", "returned"
    reporter_alias: str = "Campus User"
    created_at: str = field(default_factory=lambda: datetime.now().isoformat(timespec="seconds"))

    @property
    def normalized_name(self) -> str:
        return normalize_text(self.name)

    @property
    def normalized_category(self) -> str:
        return normalize_text(self.category)

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "ItemRecord":
        return cls(
            item_id=str(data["item_id"]),
            name=str(data["name"]),
            category=str(data["category"]),
            description=str(data.get("description", "")),
            location=str(data["location"]),
            date=str(data["date"]),
            report_type=str(data["report_type"]).lower(),
            status=str(data.get("status", "active")).lower(),
            reporter_alias=str(data.get("reporter_alias", "Campus User")),
            created_at=str(data.get("created_at", datetime.now().isoformat(timespec="seconds"))),
        )


@dataclass
class ClaimRequest:
    """Represents a user claim submitted for a found item (Module F5)."""

    claim_id: str
    item_id: str
    item_name: str
    claimant_alias: str
    proof_note: str
    status: str = "pending"  # "pending", "approved", "rejected"
    submitted_at: str = field(default_factory=lambda: datetime.now().isoformat(timespec="seconds"))
    reviewed_at: str = ""
    reviewer_note: str = ""

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "ClaimRequest":
        return cls(
            claim_id=str(data["claim_id"]),
            item_id=str(data["item_id"]),
            item_name=str(data.get("item_name", "")),
            claimant_alias=str(data["claimant_alias"]),
            proof_note=str(data.get("proof_note", "")),
            status=str(data.get("status", "pending")).lower(),
            submitted_at=str(data.get("submitted_at", datetime.now().isoformat(timespec="seconds"))),
            reviewed_at=str(data.get("reviewed_at", "")),
            reviewer_note=str(data.get("reviewer_note", "")),
        )
