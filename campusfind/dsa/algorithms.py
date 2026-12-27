"""F2 & F3: Searching and Sorting algorithms implemented from scratch."""

from __future__ import annotations

import time
from typing import Any, Callable, Dict, List, Tuple

from .models import ItemRecord, normalize_text, parse_date


def linear_search(
    items: List[ItemRecord],
    query: str,
    field: str = "name",
) -> Tuple[List[ItemRecord], Dict[str, Any]]:
    """
    Search records sequentially by name, category, or both.

    Time Complexity: O(n) best/avg/worst (scans every element to find duplicates).
    Space Complexity: O(k) for k matching results.
    """
    norm_query = normalize_text(query)
    matches: List[ItemRecord] = []
    comparisons = 0

    start = time.perf_counter()
    for record in items:
        comparisons += 1
        if not norm_query:
            matches.append(record)
            continue

        if field == "category":
            if norm_query in record.normalized_category:
                matches.append(record)
        elif field == "all":
            if norm_query in record.normalized_name or norm_query in record.normalized_category:
                matches.append(record)
        else:  # default: "name"
            if norm_query in record.normalized_name:
                matches.append(record)
    elapsed_ms = (time.perf_counter() - start) * 1000.0

    metrics = {
        "algorithm": "Linear Search",
        "field": field,
        "query": query,
        "input_size": len(items),
        "matches_found": len(matches),
        "comparisons": comparisons,
        "time_ms": round(elapsed_ms, 4),
        "time_complexity": "O(n)",
        "space_complexity": "O(1) auxiliary",
    }
    return matches, metrics


def _get_sort_key(sort_by: str) -> Callable[[ItemRecord], Any]:
    if sort_by == "date":
        return lambda r: (parse_date(r.date), r.normalized_name, r.item_id)
    return lambda r: (r.normalized_name, parse_date(r.date), r.item_id)


def bubble_sort(
    items: List[ItemRecord],
    sort_by: str = "name",
    descending: bool = False,
) -> Tuple[List[ItemRecord], Dict[str, Any]]:
    """
    Bubble Sort implemented from scratch with early-exit optimization.

    Time Complexity: O(n) best (already sorted), O(n^2) average & worst.
    Space Complexity: O(n) for copying the input list; O(1) extra working space.
    """
    arr = list(items)
    n = len(arr)
    key_fn = _get_sort_key(sort_by)
    comparisons = 0
    swaps = 0

    start = time.perf_counter()
    for i in range(n):
        swapped = False
        for j in range(0, n - i - 1):
            comparisons += 1
            left_key = key_fn(arr[j])
            right_key = key_fn(arr[j + 1])
            should_swap = left_key < right_key if descending else left_key > right_key
            if should_swap:
                arr[j], arr[j + 1] = arr[j + 1], arr[j]
                swaps += 1
                swapped = True
        if not swapped:
            break
    elapsed_ms = (time.perf_counter() - start) * 1000.0

    metrics = {
        "algorithm": "Bubble Sort",
        "sort_by": sort_by,
        "order": "desc" if descending else "asc",
        "input_size": n,
        "comparisons": comparisons,
        "swaps": swaps,
        "time_ms": round(elapsed_ms, 4),
        "time_complexity": "O(n²) avg/worst, O(n) best",
        "space_complexity": "O(1) auxiliary",
    }
    return arr, metrics


def insertion_sort(
    items: List[ItemRecord],
    sort_by: str = "name",
    descending: bool = False,
) -> Tuple[List[ItemRecord], Dict[str, Any]]:
    """
    Insertion Sort implemented from scratch.

    Time Complexity: O(n) best (already sorted), O(n^2) average & worst.
    Space Complexity: O(n) for copying the input list; O(1) extra working space.
    """
    arr = list(items)
    n = len(arr)
    key_fn = _get_sort_key(sort_by)
    comparisons = 0
    shifts = 0

    start = time.perf_counter()
    for i in range(1, n):
        current_item = arr[i]
        current_key = key_fn(current_item)
        j = i - 1

        while j >= 0:
            comparisons += 1
            other_key = key_fn(arr[j])
            should_shift = other_key < current_key if descending else other_key > current_key
            if should_shift:
                arr[j + 1] = arr[j]
                shifts += 1
                j -= 1
            else:
                break
        arr[j + 1] = current_item
    elapsed_ms = (time.perf_counter() - start) * 1000.0

    metrics = {
        "algorithm": "Insertion Sort",
        "sort_by": sort_by,
        "order": "desc" if descending else "asc",
        "input_size": n,
        "comparisons": comparisons,
        "swaps": shifts,
        "time_ms": round(elapsed_ms, 4),
        "time_complexity": "O(n²) avg/worst, O(n) best",
        "space_complexity": "O(1) auxiliary",
    }
    return arr, metrics
