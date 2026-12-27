"""F7: Benchmark module measuring search, hash lookup, and sorting across n = 50, 100, 500."""

from __future__ import annotations

import random
import time
from typing import Any, Dict, List

from .algorithms import bubble_sort, insertion_sort, linear_search
from .hash_table import HashTable
from .models import ItemRecord, VALID_CATEGORIES, VALID_LOCATIONS


_SAMPLE_NAMES = [
    "Black Hydro Flask",
    "Student ID Card",
    "Casio Scientific Calculator",
    "USB-C Charger",
    "Data Structures Textbook",
    "Honda Bike Keys",
    "Blue Denim Jacket",
    "Wireless Earbuds Case",
    "Leather Wallet",
    "Silver Watch",
    "Reading Glasses",
    "Red Spiral Notebook",
    "Steel Water Bottle",
    "Laptop Sleeve",
    "Lab Coat",
]


def generate_synthetic_records(count: int, seed: int = 42) -> List[ItemRecord]:
    """Generate deterministic synthetic records (including duplicate names)."""
    rng = random.Random(seed)
    records: List[ItemRecord] = []
    for i in range(1, count + 1):
        name = rng.choice(_SAMPLE_NAMES)
        category = rng.choice(VALID_CATEGORIES)
        location = rng.choice(VALID_LOCATIONS)
        month = rng.randint(10, 12)
        day = rng.randint(1, 26)
        report_type = "lost" if i % 2 == 0 else "found"
        records.append(
            ItemRecord(
                item_id=f"BM-{i:04d}",
                name=name,
                category=category,
                description=f"Synthetic benchmark item {i} ({name.lower()}).",
                location=location,
                date=f"2026-{month:02d}-{day:02d}",
                report_type=report_type,
                status="active",
                reporter_alias=f"User-{rng.randint(100, 999)}",
            )
        )
    return records


def run_benchmarks(sizes: List[int] | None = None) -> Dict[str, Any]:
    """Run all F7 benchmarks across input sizes (default: [50, 100, 500])."""
    if sizes is None:
        sizes = [50, 100, 500]

    rows: List[Dict[str, Any]] = []

    for n in sizes:
        dataset = generate_synthetic_records(n, seed=100 + n)
        target_id = dataset[n // 2].item_id
        target_name = dataset[n // 2].name

        # Build Hash Table for exact ID lookup
        ht = HashTable(capacity=max(31, int(n * 1.5)))
        t0 = time.perf_counter()
        for rec in dataset:
            ht.insert(rec.item_id, rec)
        ht_build_ms = (time.perf_counter() - t0) * 1000.0

        # 1. Hash lookup (hit)
        t0 = time.perf_counter()
        _, ht_hit_cmp, _ = ht.get_with_stats(target_id)
        ht_hit_ms = (time.perf_counter() - t0) * 1000.0

        # 2. Hash lookup (miss)
        t0 = time.perf_counter()
        _, ht_miss_cmp, _ = ht.get_with_stats("MISSING-9999")
        ht_miss_ms = (time.perf_counter() - t0) * 1000.0

        # 3. Linear search (by name - found duplicates)
        _, ls_hit = linear_search(dataset, target_name, field="name")

        # 4. Linear search (unsuccessful)
        _, ls_miss = linear_search(dataset, "Quantum Jetpack", field="name")

        # 5. Bubble Sort (by name)
        bs_sorted, bs_name = bubble_sort(dataset, sort_by="name")

        # 6. Insertion Sort (by name)
        ins_sorted, ins_name = insertion_sort(dataset, sort_by="name")

        # 7. Bubble Sort & Insertion Sort (by date)
        _, bs_date = bubble_sort(dataset, sort_by="date")
        _, ins_date = insertion_sort(dataset, sort_by="date")

        same_order = [r.item_id for r in bs_sorted] == [r.item_id for r in ins_sorted]

        rows.append(
            {
                "n": n,
                "hash_build_ms": round(ht_build_ms, 4),
                "hash_collisions": ht.stats()["collisions"],
                "hash_hit_ms": round(ht_hit_ms, 5),
                "hash_hit_comparisons": ht_hit_cmp,
                "hash_miss_ms": round(ht_miss_ms, 5),
                "hash_miss_comparisons": ht_miss_cmp,
                "linear_hit_ms": ls_hit["time_ms"],
                "linear_hit_comparisons": ls_hit["comparisons"],
                "linear_miss_ms": ls_miss["time_ms"],
                "linear_miss_comparisons": ls_miss["comparisons"],
                "bubble_name_ms": bs_name["time_ms"],
                "bubble_name_comparisons": bs_name["comparisons"],
                "bubble_name_swaps": bs_name["swaps"],
                "insertion_name_ms": ins_name["time_ms"],
                "insertion_name_comparisons": ins_name["comparisons"],
                "insertion_name_shifts": ins_name["swaps"],
                "bubble_date_ms": bs_date["time_ms"],
                "bubble_date_comparisons": bs_date["comparisons"],
                "insertion_date_ms": ins_date["time_ms"],
                "insertion_date_comparisons": ins_date["comparisons"],
                "sort_outputs_identical": same_order,
            }
        )

    complexity_summary = [
        {
            "operation": "Linked List Insert (tail)",
            "data_structure": "Singly Linked List",
            "best": "O(1)",
            "average": "O(1)",
            "worst": "O(1)",
            "space": "O(n)",
        },
        {
            "operation": "Linked List Find / Delete",
            "data_structure": "Singly Linked List",
            "best": "O(1)",
            "average": "O(n)",
            "worst": "O(n)",
            "space": "O(1) aux",
        },
        {
            "operation": "Linear Search (name / category)",
            "data_structure": "Array / List",
            "best": "O(n)*",
            "average": "O(n)",
            "worst": "O(n)",
            "space": "O(1) aux",
        },
        {
            "operation": "Hash Table Lookup (ID / name / cat.)",
            "data_structure": "Hash Table (Chaining)",
            "best": "O(1)",
            "average": "O(1)",
            "worst": "O(n)",
            "space": "O(n + m)",
        },
        {
            "operation": "Bubble Sort (early exit)",
            "data_structure": "Array / List",
            "best": "O(n)",
            "average": "O(n²)",
            "worst": "O(n²)",
            "space": "O(1) aux",
        },
        {
            "operation": "Insertion Sort",
            "data_structure": "Array / List",
            "best": "O(n)",
            "average": "O(n²)",
            "worst": "O(n²)",
            "space": "O(1) aux",
        },
        {
            "operation": "Claim Queue Enqueue / Dequeue",
            "data_structure": "Linked Queue (FIFO)",
            "best": "O(1)",
            "average": "O(1)",
            "worst": "O(1)",
            "space": "O(n)",
        },
        {
            "operation": "Undo Stack Push / Pop",
            "data_structure": "Linked Stack (LIFO)",
            "best": "O(1)",
            "average": "O(1)",
            "worst": "O(1)",
            "space": "O(n)",
        },
    ]

    return {
        "sizes": sizes,
        "rows": rows,
        "complexity_summary": complexity_summary,
    }
