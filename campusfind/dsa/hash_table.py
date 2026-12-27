"""F2 & F4: Hash Table implemented from scratch using separate chaining."""

from __future__ import annotations

from typing import Any, List, Optional, Tuple


class HashNode:
    """Node stored inside a separate-chaining bucket linked list."""

    __slots__ = ("key", "value", "next")

    def __init__(self, key: str, value: Any, next_node: Optional["HashNode"] = None) -> None:
        self.key: str = key
        self.value: Any = value
        self.next: Optional["HashNode"] = next_node


class HashTable:
    """
    Separate-chaining Hash Table built from scratch without Python dict storage.

    Features:
        - Polynomial rolling hash function over normalized string keys.
        - Collision handling via per-bucket singly linked lists.
        - Automatic resizing (rehashing) when load factor > 0.75.
        - Tracks lookup comparisons, collision count, and max chain length for F7.

    Time Complexity:
        - insert / search / delete: O(1) average, O(n) worst case.
    Space Complexity: O(n + m) where m is bucket capacity.
    """

    def __init__(self, capacity: int = 31) -> None:
        if capacity < 5:
            capacity = 5
        self._capacity: int = capacity
        self._buckets: List[Optional[HashNode]] = [None] * self._capacity
        self._size: int = 0
        self._collisions: int = 0

    def __len__(self) -> int:
        return self._size

    @property
    def capacity(self) -> int:
        return self._capacity

    @property
    def load_factor(self) -> float:
        return round(self._size / self._capacity, 3) if self._capacity else 0.0

    def _hash(self, key: str) -> int:
        """Polynomial rolling hash (base 31) mapped into [0, capacity - 1]."""
        h = 0
        for ch in key:
            h = (h * 31 + ord(ch)) % self._capacity
        return h

    def _resize(self, new_capacity: int) -> None:
        """Rehash all key-value pairs into a larger bucket array."""
        old_buckets = self._buckets
        self._capacity = new_capacity
        self._buckets = [None] * self._capacity
        self._size = 0
        self._collisions = 0

        for head in old_buckets:
            current = head
            while current is not None:
                self.insert(current.key, current.value)
                current = current.next

    def clear(self) -> None:
        self._buckets = [None] * self._capacity
        self._size = 0
        self._collisions = 0

    def insert(self, key: str, value: Any) -> int:
        """
        Insert or update a key-value pair.
        Returns the bucket index used.
        """
        if (self._size + 1) / self._capacity > 0.75:
            self._resize(self._capacity * 2 + 1)

        index = self._hash(key)
        head = self._buckets[index]

        # Check if key already exists in the chain
        current = head
        while current is not None:
            if current.key == key:
                current.value = value
                return index
            current = current.next

        # New key: record collision if bucket already occupied
        if head is not None:
            self._collisions += 1

        self._buckets[index] = HashNode(key, value, head)
        self._size += 1
        return index

    def get_with_stats(self, key: str) -> Tuple[Optional[Any], int, int]:
        """
        Look up a key.
        Returns (value_or_None, comparisons_count, bucket_index).
        """
        index = self._hash(key)
        current = self._buckets[index]
        comparisons = 0

        while current is not None:
            comparisons += 1
            if current.key == key:
                return current.value, comparisons, index
            current = current.next

        return None, comparisons, index

    def get(self, key: str, default: Any = None) -> Any:
        value, _, _ = self.get_with_stats(key)
        return default if value is None else value

    def delete(self, key: str) -> bool:
        """Remove a key from the hash table. Returns True if deleted."""
        index = self._hash(key)
        prev: Optional[HashNode] = None
        current = self._buckets[index]

        while current is not None:
            if current.key == key:
                if prev is None:
                    self._buckets[index] = current.next
                else:
                    prev.next = current.next
                self._size -= 1
                return True
            prev = current
            current = current.next

        return False

    def append_to_bucket_list(self, key: str, item: Any) -> None:
        """
        Helper for multi-value indexes (e.g., normalized name -> list of ItemRecords,
        or category -> list of found ItemRecords). Handles duplicate keys cleanly.
        """
        existing = self.get(key)
        if existing is None:
            self.insert(key, [item])
        else:
            existing.append(item)

    def remove_from_bucket_list(self, key: str, predicate) -> bool:
        """Remove matching element(s) from a multi-value entry list."""
        existing = self.get(key)
        if existing is None:
            return False
        original_len = len(existing)
        remaining = [elem for elem in existing if not predicate(elem)]
        if len(remaining) == original_len:
            return False
        if remaining:
            self.insert(key, remaining)
        else:
            self.delete(key)
        return True

    def stats(self) -> dict:
        max_chain = 0
        used_buckets = 0
        for head in self._buckets:
            length = 0
            cur = head
            while cur is not None:
                length += 1
                cur = cur.next
            if length > 0:
                used_buckets += 1
            if length > max_chain:
                max_chain = length

        return {
            "structure": "HashTable (Separate Chaining)",
            "size": self._size,
            "capacity": self._capacity,
            "used_buckets": used_buckets,
            "load_factor": self.load_factor,
            "collisions": self._collisions,
            "max_chain_length": max_chain,
        }
