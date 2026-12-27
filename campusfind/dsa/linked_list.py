"""F1: Singly Linked List implemented from scratch for managing active records."""

from __future__ import annotations

from typing import Callable, Iterator, List, Optional

from .models import ItemRecord


class ListNode:
    """A single node in the SinglyLinkedList."""

    __slots__ = ("data", "next")

    def __init__(self, data: ItemRecord, next_node: Optional["ListNode"] = None) -> None:
        self.data: ItemRecord = data
        self.next: Optional["ListNode"] = next_node


class SinglyLinkedList:
    """
    Singly Linked List storing active lost and found ItemRecord objects.

    Time Complexity:
        - append (insert at tail): O(1) using tail pointer
        - prepend (insert at head): O(1)
        - find_by_id / update / remove: O(n)
        - traverse / to_list: O(n)
    Space Complexity: O(n) for n stored records.
    """

    def __init__(self) -> None:
        self._head: Optional[ListNode] = None
        self._tail: Optional[ListNode] = None
        self._size: int = 0

    def __len__(self) -> int:
        return self._size

    def __iter__(self) -> Iterator[ItemRecord]:
        current = self._head
        while current is not None:
            yield current.data
            current = current.next

    def is_empty(self) -> bool:
        return self._size == 0

    def clear(self) -> None:
        self._head = None
        self._tail = None
        self._size = 0

    def prepend(self, record: ItemRecord) -> None:
        """Insert a record at the head of the list in O(1)."""
        node = ListNode(record, self._head)
        self._head = node
        if self._tail is None:
            self._tail = node
        self._size += 1

    def append(self, record: ItemRecord) -> None:
        """Insert a record at the tail of the list in O(1)."""
        node = ListNode(record)
        if self._tail is None:
            self._head = node
            self._tail = node
        else:
            self._tail.next = node
            self._tail = node
        self._size += 1

    def find_by_id(self, item_id: str) -> Optional[ItemRecord]:
        """Linearly scan the linked list for a matching item_id. Time: O(n)."""
        current = self._head
        while current is not None:
            if current.data.item_id == item_id:
                return current.data
            current = current.next
        return None

    def update(self, item_id: str, updated: ItemRecord) -> bool:
        """Replace record payload matching item_id in place. Time: O(n)."""
        current = self._head
        while current is not None:
            if current.data.item_id == item_id:
                current.data = updated
                return True
            current = current.next
        return False

    def remove(self, item_id: str) -> Optional[ItemRecord]:
        """Remove and return the node matching item_id, or None. Time: O(n)."""
        prev: Optional[ListNode] = None
        current = self._head

        while current is not None:
            if current.data.item_id == item_id:
                removed = current.data
                if prev is None:
                    self._head = current.next
                else:
                    prev.next = current.next
                if current is self._tail:
                    self._tail = prev
                self._size -= 1
                return removed
            prev = current
            current = current.next

        return None

    def filter(self, predicate: Callable[[ItemRecord], bool]) -> List[ItemRecord]:
        """Return all records matching a predicate via traversal. Time: O(n)."""
        results: List[ItemRecord] = []
        current = self._head
        while current is not None:
            if predicate(current.data):
                results.append(current.data)
            current = current.next
        return results

    def to_list(self) -> List[ItemRecord]:
        """Export linked list records in order to a Python list. Time: O(n)."""
        items: List[ItemRecord] = []
        current = self._head
        while current is not None:
            items.append(current.data)
            current = current.next
        return items

    def stats(self) -> dict:
        return {
            "structure": "SinglyLinkedList",
            "size": self._size,
            "has_head": self._head is not None,
            "has_tail": self._tail is not None,
        }
