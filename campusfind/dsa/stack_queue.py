"""F5 & F6: Linked-List Queue (FIFO) and Stack (LIFO) implemented from scratch."""

from __future__ import annotations

from typing import Any, Iterator, List, Optional


class _Node:
    __slots__ = ("data", "next")

    def __init__(self, data: Any, next_node: Optional["_Node"] = None) -> None:
        self.data = data
        self.next = next_node


class LinkedQueue:
    """
    First-In, First-Out (FIFO) Queue for claim verification requests (Module F5).

    Time Complexity:
        - enqueue: O(1)
        - dequeue: O(1)
        - peek: O(1)
    Space Complexity: O(n)
    """

    def __init__(self) -> None:
        self._front: Optional[_Node] = None
        self._rear: Optional[_Node] = None
        self._size: int = 0

    def __len__(self) -> int:
        return self._size

    def __iter__(self) -> Iterator[Any]:
        cur = self._front
        while cur is not None:
            yield cur.data
            cur = cur.next

    def is_empty(self) -> bool:
        return self._size == 0

    def clear(self) -> None:
        self._front = None
        self._rear = None
        self._size = 0

    def enqueue(self, item: Any) -> None:
        """Add an item to the rear of the queue in O(1)."""
        node = _Node(item)
        if self._rear is None:
            self._front = node
            self._rear = node
        else:
            self._rear.next = node
            self._rear = node
        self._size += 1

    def dequeue(self) -> Optional[Any]:
        """Remove and return the front item in O(1), or None if empty."""
        if self._front is None:
            return None
        data = self._front.data
        self._front = self._front.next
        if self._front is None:
            self._rear = None
        self._size -= 1
        return data

    def peek(self) -> Optional[Any]:
        """Inspect the front item without removing it in O(1)."""
        return None if self._front is None else self._front.data

    def to_list(self) -> List[Any]:
        """Return queue elements from front to rear (FIFO order)."""
        return list(self)


class LinkedStack:
    """
    Last-In, First-Out (LIFO) Stack for undoing deleted records (Module F6).

    Time Complexity:
        - push: O(1)
        - pop: O(1)
        - peek: O(1)
    Space Complexity: O(n)
    """

    def __init__(self) -> None:
        self._top: Optional[_Node] = None
        self._size: int = 0

    def __len__(self) -> int:
        return self._size

    def __iter__(self) -> Iterator[Any]:
        cur = self._top
        while cur is not None:
            yield cur.data
            cur = cur.next

    def is_empty(self) -> bool:
        return self._size == 0

    def clear(self) -> None:
        self._top = None
        self._size = 0

    def push(self, item: Any) -> None:
        """Push an item onto the top of the stack in O(1)."""
        self._top = _Node(item, self._top)
        self._size += 1

    def pop(self) -> Optional[Any]:
        """Pop and return the most recently pushed item in O(1), or None if empty."""
        if self._top is None:
            return None
        data = self._top.data
        self._top = self._top.next
        self._size -= 1
        return data

    def peek(self) -> Optional[Any]:
        """Inspect the top item without popping it in O(1)."""
        return None if self._top is None else self._top.data

    def to_list(self) -> List[Any]:
        """Return stack elements from top to bottom (LIFO order)."""
        return list(self)
