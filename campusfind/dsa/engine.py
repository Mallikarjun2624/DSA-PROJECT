"""Unified CampusFindEngine combining custom LinkedList, HashTable, Queue, and Stack."""

from __future__ import annotations

from datetime import datetime
from typing import Any, Dict, List, Optional, Tuple
import uuid

from .algorithms import bubble_sort, insertion_sort, linear_search
from .hash_table import HashTable
from .linked_list import SinglyLinkedList
from .matcher import find_matches_for_lost_item
from .models import ClaimRequest, ItemRecord, normalize_text
from .stack_queue import LinkedQueue, LinkedStack


class CampusFindEngine:
    """
    Coordinates all seven CampusFind functional modules using custom DSA structures.
    Optionally syncs every mutation to a SQLite Database instance for persistence.
    """

    def __init__(self, db=None) -> None:
        self.db = db
        self.records_list = SinglyLinkedList()          # F1: Active items
        self.id_index = HashTable(capacity=67)          # F2: item_id -> ItemRecord
        self.name_index = HashTable(capacity=67)        # F2: normalized_name -> [ItemRecord]
        self.category_found_index = HashTable(31)       # F4: normalized_category -> [found ItemRecord]
        self.claim_queue = LinkedQueue()                # F5: Pending ClaimRequest (FIFO)
        self.processed_claims: List[ClaimRequest] = []  # Reviewed claims history
        self.undo_stack = LinkedStack()                 # F6: Deleted ItemRecord (LIFO)

    def load_from_db(self) -> None:
        """Rebuild all in-memory DSA structures from SQLite persistence."""
        if self.db is None:
            return

        self.records_list.clear()
        self.id_index.clear()
        self.name_index.clear()
        self.category_found_index.clear()
        self.claim_queue.clear()
        self.processed_claims.clear()
        self.undo_stack.clear()

        for record in self.db.fetch_all_items():
            self._index_item(record)

        for claim in self.db.fetch_all_claims():
            if claim.status == "pending":
                self.claim_queue.enqueue(claim)
            else:
                self.processed_claims.append(claim)

        # Deleted stack rows are returned oldest -> newest so push restores LIFO order
        for deleted in self.db.fetch_deleted_stack():
            self.undo_stack.push(deleted)

    def _index_item(self, record: ItemRecord) -> None:
        self.records_list.append(record)
        self.id_index.insert(record.item_id, record)
        self.name_index.append_to_bucket_list(record.normalized_name, record)
        if record.report_type == "found":
            self.category_found_index.append_to_bucket_list(record.normalized_category, record)

    def _remove_from_indexes(self, record: ItemRecord) -> None:
        self.id_index.delete(record.item_id)
        self.name_index.remove_from_bucket_list(
            record.normalized_name, lambda r: r.item_id == record.item_id
        )
        if record.report_type == "found":
            self.category_found_index.remove_from_bucket_list(
                record.normalized_category, lambda r: r.item_id == record.item_id
            )

    def _generate_item_id(self, report_type: str) -> str:
        prefix = "LST" if report_type == "lost" else "FND"
        num = 1001 + len(self.records_list) + len(self.undo_stack)
        candidate = f"{prefix}-{num}"
        while self.id_index.get(candidate) is not None:
            num += 1
            candidate = f"{prefix}-{num}"
        return candidate

    # ---- F1: CRUD on SinglyLinkedList ----
    def add_item(
        self,
        name: str,
        category: str,
        description: str,
        location: str,
        date: str,
        report_type: str,
        reporter_alias: str = "Campus User",
        item_id: Optional[str] = None,
        status: str = "active",
    ) -> ItemRecord:
        rtype = report_type.strip().lower()
        if rtype not in ("lost", "found"):
            raise ValueError("report_type must be 'lost' or 'found'")

        final_id = item_id or self._generate_item_id(rtype)
        record = ItemRecord(
            item_id=final_id,
            name=name.strip(),
            category=category.strip(),
            description=description.strip(),
            location=location.strip(),
            date=date.strip(),
            report_type=rtype,
            status=status.strip().lower(),
            reporter_alias=reporter_alias.strip() or "Campus User",
        )
        self._index_item(record)
        if self.db is not None:
            self.db.insert_item(record)
        return record

    def get_all_items(self) -> List[ItemRecord]:
        return self.records_list.to_list()

    def get_item(self, item_id: str) -> Optional[ItemRecord]:
        return self.id_index.get(item_id)

    def update_item(self, item_id: str, **updates) -> Optional[ItemRecord]:
        existing = self.id_index.get(item_id)
        if existing is None:
            return None

        # Remove old hash entries before mutating fields
        self._remove_from_indexes(existing)

        updated = ItemRecord(
            item_id=existing.item_id,
            name=str(updates.get("name", existing.name)).strip(),
            category=str(updates.get("category", existing.category)).strip(),
            description=str(updates.get("description", existing.description)).strip(),
            location=str(updates.get("location", existing.location)).strip(),
            date=str(updates.get("date", existing.date)).strip(),
            report_type=str(updates.get("report_type", existing.report_type)).strip().lower(),
            status=str(updates.get("status", existing.status)).strip().lower(),
            reporter_alias=str(updates.get("reporter_alias", existing.reporter_alias)).strip(),
            created_at=existing.created_at,
        )

        self.records_list.update(item_id, updated)
        self.id_index.insert(updated.item_id, updated)
        self.name_index.append_to_bucket_list(updated.normalized_name, updated)
        if updated.report_type == "found":
            self.category_found_index.append_to_bucket_list(updated.normalized_category, updated)

        if self.db is not None:
            self.db.update_item(updated)
        return updated

    def delete_item(self, item_id: str) -> Optional[ItemRecord]:
        removed = self.records_list.remove(item_id)
        if removed is None:
            return None

        self._remove_from_indexes(removed)
        self.undo_stack.push(removed)  # F6: Push to LIFO stack

        if self.db is not None:
            self.db.delete_item(item_id)
            self.db.push_deleted_stack(removed)
        return removed

    # ---- F2: Linear Search & Hash Table Exact Lookup ----
    def search_linear(self, query: str, field: str = "name") -> Tuple[List[ItemRecord], Dict[str, Any]]:
        return linear_search(self.get_all_items(), query=query, field=field)

    def lookup_hash(self, key: str, mode: str = "id") -> Tuple[List[ItemRecord], Dict[str, Any]]:
        cleaned = key.strip()
        if mode == "name":
            norm_key = normalize_text(cleaned)
            result, comparisons, bucket = self.name_index.get_with_stats(norm_key)
            items = list(result) if result else []
            stats = self.name_index.stats()
            lookup_key = norm_key
        else:
            result, comparisons, bucket = self.id_index.get_with_stats(cleaned)
            items = [result] if result is not None else []
            stats = self.id_index.stats()
            lookup_key = cleaned

        metrics = {
            "algorithm": "Hash Table Lookup",
            "mode": mode,
            "key": lookup_key,
            "bucket_index": bucket,
            "comparisons": comparisons,
            "matches_found": len(items),
            "collisions": stats["collisions"],
            "load_factor": stats["load_factor"],
            "time_complexity": "O(1) avg, O(n) worst",
            "space_complexity": "O(n + m)",
        }
        return items, metrics

    # ---- F3: Sorting Comparison ----
    def sort_items(
        self,
        sort_by: str = "name",
        algorithm: str = "compare",
        descending: bool = False,
    ) -> Dict[str, Any]:
        items = self.get_all_items()
        if algorithm == "bubble":
            sorted_items, b_metrics = bubble_sort(items, sort_by=sort_by, descending=descending)
            return {"items": sorted_items, "bubble": b_metrics, "insertion": None, "identical": True}
        if algorithm == "insertion":
            sorted_items, i_metrics = insertion_sort(items, sort_by=sort_by, descending=descending)
            return {"items": sorted_items, "bubble": None, "insertion": i_metrics, "identical": True}

        b_items, b_metrics = bubble_sort(items, sort_by=sort_by, descending=descending)
        i_items, i_metrics = insertion_sort(items, sort_by=sort_by, descending=descending)
        identical = [r.item_id for r in b_items] == [r.item_id for r in i_items]
        return {
            "items": i_items,
            "bubble": b_metrics,
            "insertion": i_metrics,
            "identical": identical,
        }

    # ---- F4: Category-Indexed Match Suggestions ----
    def get_matches_for_item(self, item_id: str) -> List[Dict[str, Any]]:
        item = self.id_index.get(item_id)
        if item is None or item.report_type != "lost":
            return []
        return find_matches_for_lost_item(item, self.category_found_index)

    def get_all_match_suggestions(self) -> List[Dict[str, Any]]:
        suggestions: List[Dict[str, Any]] = []
        for item in self.records_list:
            if item.report_type == "lost" and item.status != "returned":
                item_matches = find_matches_for_lost_item(item, self.category_found_index)
                suggestions.extend(item_matches)
        # Sort by score descending
        suggestions.sort(key=lambda m: m["score"], reverse=True)
        return suggestions

    # ---- F5: Claims Queue (FIFO) ----
    def submit_claim(self, item_id: str, claimant_alias: str, proof_note: str) -> ClaimRequest:
        item = self.id_index.get(item_id)
        if item is None:
            raise ValueError(f"Item '{item_id}' not found.")
        if item.report_type != "found":
            raise ValueError("Claims can only be submitted for found items.")
        if item.status == "returned":
            raise ValueError("This item has already been marked as returned.")

        claim = ClaimRequest(
            claim_id=f"CLM-{uuid.uuid4().hex[:6].upper()}",
            item_id=item.item_id,
            item_name=item.name,
            claimant_alias=claimant_alias.strip(),
            proof_note=proof_note.strip(),
            status="pending",
        )
        self.claim_queue.enqueue(claim)
        if self.db is not None:
            self.db.insert_claim(claim)
        return claim

    def get_pending_claims(self) -> List[ClaimRequest]:
        return self.claim_queue.to_list()

    def get_processed_claims(self) -> List[ClaimRequest]:
        return list(reversed(self.processed_claims))

    def process_next_claim(self, decision: str, reviewer_note: str = "") -> Optional[ClaimRequest]:
        """Dequeue oldest pending claim (FIFO) and mark approved or rejected."""
        decision = decision.strip().lower()
        if decision not in ("approved", "rejected"):
            raise ValueError("decision must be 'approved' or 'rejected'")

        claim = self.claim_queue.dequeue()
        if claim is None:
            return None

        claim.status = decision
        claim.reviewed_at = datetime.now().isoformat(timespec="seconds")
        claim.reviewer_note = reviewer_note.strip()
        self.processed_claims.append(claim)

        if self.db is not None:
            self.db.update_claim(claim)

        if decision == "approved":
            self.update_item(claim.item_id, status="returned")

        return claim

    # ---- F6: Undo Recently Deleted (LIFO Stack) ----
    def get_deleted_stack(self) -> List[ItemRecord]:
        return self.undo_stack.to_list()

    def undo_last_delete(self) -> Optional[ItemRecord]:
        restored = self.undo_stack.pop()
        if restored is None:
            return None

        self._index_item(restored)
        if self.db is not None:
            self.db.pop_deleted_stack(restored.item_id)
            self.db.insert_item(restored)
        return restored

    # ---- Summary Stats ----
    def dashboard_stats(self) -> Dict[str, Any]:
        items = self.get_all_items()
        lost_count = sum(1 for r in items if r.report_type == "lost")
        found_count = sum(1 for r in items if r.report_type == "found")
        returned_count = sum(1 for r in items if r.status == "returned")
        active_count = sum(1 for r in items if r.status == "active")

        return {
            "total_items": len(items),
            "lost_count": lost_count,
            "found_count": found_count,
            "active_count": active_count,
            "returned_count": returned_count,
            "pending_claims": len(self.claim_queue),
            "deleted_stack_size": len(self.undo_stack),
            "dsa_stats": {
                "linked_list": self.records_list.stats(),
                "id_hash": self.id_index.stats(),
                "name_hash": self.name_index.stats(),
                "category_hash": self.category_found_index.stats(),
            },
        }
