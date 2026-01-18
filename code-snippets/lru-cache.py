"""
LRU (Least Recently Used) Cache Implementation

A cache with fixed capacity that evicts the least recently used items
when full. Used extensively in system design for:
- In-memory caches
- Database query caches
- HTTP response caches

Time complexity: O(1) for get and put
Space complexity: O(capacity)

Implementation uses:
- Hash map for O(1) lookups
- Doubly linked list for O(1) removal and insertion
"""

from collections import OrderedDict
from threading import Lock
from typing import Optional, TypeVar, Generic

K = TypeVar('K')
V = TypeVar('V')


class LRUCache(Generic[K, V]):
    """
    LRU Cache using Python's OrderedDict.

    OrderedDict maintains insertion order and supports move_to_end(),
    making it perfect for LRU implementation.

    Example:
        cache = LRUCache(capacity=3)
        cache.put("a", 1)
        cache.put("b", 2)
        cache.put("c", 3)

        cache.get("a")  # Returns 1, moves "a" to most recent

        cache.put("d", 4)  # Evicts "b" (least recently used)

        cache.get("b")  # Returns None (evicted)
    """

    def __init__(self, capacity: int):
        """
        Args:
            capacity: Maximum number of items to store
        """
        if capacity <= 0:
            raise ValueError("Capacity must be positive")
        self.capacity = capacity
        self.cache: OrderedDict[K, V] = OrderedDict()
        self.lock = Lock()

    def get(self, key: K) -> Optional[V]:
        """
        Get value for key. Returns None if not found.
        Marks key as most recently used.

        Time: O(1)
        """
        with self.lock:
            if key not in self.cache:
                return None

            # Move to end (most recently used)
            self.cache.move_to_end(key)
            return self.cache[key]

    def put(self, key: K, value: V) -> None:
        """
        Add or update key-value pair.
        Evicts least recently used if at capacity.

        Time: O(1)
        """
        with self.lock:
            if key in self.cache:
                # Update existing key
                self.cache[key] = value
                self.cache.move_to_end(key)
            else:
                # Add new key
                if len(self.cache) >= self.capacity:
                    # Evict least recently used (first item)
                    self.cache.popitem(last=False)
                self.cache[key] = value

    def delete(self, key: K) -> bool:
        """
        Delete key from cache.

        Returns True if key existed, False otherwise.
        Time: O(1)
        """
        with self.lock:
            if key in self.cache:
                del self.cache[key]
                return True
            return False

    def clear(self) -> None:
        """Clear all items from cache."""
        with self.lock:
            self.cache.clear()

    def __len__(self) -> int:
        return len(self.cache)

    def __contains__(self, key: K) -> bool:
        return key in self.cache


class Node:
    """Doubly linked list node for manual LRU implementation."""

    def __init__(self, key: K, value: V):
        self.key = key
        self.value = value
        self.prev: Optional[Node] = None
        self.next: Optional[Node] = None


class LRUCacheManual(Generic[K, V]):
    """
    LRU Cache with manual doubly linked list implementation.

    Demonstrates the underlying data structure without OrderedDict.
    Useful for understanding or when OrderedDict isn't available.

    Structure:
        HEAD <-> Node1 <-> Node2 <-> ... <-> NodeN <-> TAIL
        (LRU)                                          (MRU)
    """

    def __init__(self, capacity: int):
        if capacity <= 0:
            raise ValueError("Capacity must be positive")

        self.capacity = capacity
        self.cache: dict[K, Node] = {}

        # Dummy head and tail for easier operations
        self.head = Node(None, None)  # type: ignore
        self.tail = Node(None, None)  # type: ignore
        self.head.next = self.tail
        self.tail.prev = self.head

        self.lock = Lock()

    def _remove(self, node: Node) -> None:
        """Remove node from linked list."""
        prev_node = node.prev
        next_node = node.next
        prev_node.next = next_node  # type: ignore
        next_node.prev = prev_node  # type: ignore

    def _add_to_tail(self, node: Node) -> None:
        """Add node to tail (most recently used)."""
        prev_node = self.tail.prev
        prev_node.next = node  # type: ignore
        node.prev = prev_node
        node.next = self.tail
        self.tail.prev = node

    def get(self, key: K) -> Optional[V]:
        """Get value and mark as recently used."""
        with self.lock:
            if key not in self.cache:
                return None

            node = self.cache[key]
            self._remove(node)
            self._add_to_tail(node)
            return node.value

    def put(self, key: K, value: V) -> None:
        """Add or update key-value pair."""
        with self.lock:
            if key in self.cache:
                # Update existing
                node = self.cache[key]
                node.value = value
                self._remove(node)
                self._add_to_tail(node)
            else:
                # Add new
                if len(self.cache) >= self.capacity:
                    # Evict LRU (head.next)
                    lru_node = self.head.next
                    self._remove(lru_node)  # type: ignore
                    del self.cache[lru_node.key]  # type: ignore

                node = Node(key, value)
                self.cache[key] = node
                self._add_to_tail(node)

    def __len__(self) -> int:
        return len(self.cache)


class LRUCacheWithTTL(Generic[K, V]):
    """
    LRU Cache with Time-To-Live (TTL) support.

    Items expire after a specified duration. Useful for:
    - Session caches
    - API response caches
    - Rate limiting windows

    Example:
        cache = LRUCacheWithTTL(capacity=100, default_ttl=300)  # 5 min TTL
        cache.put("session:123", user_data)

        # After 5 minutes, get returns None
    """

    def __init__(self, capacity: int, default_ttl: int):
        """
        Args:
            capacity: Maximum items
            default_ttl: Default TTL in seconds
        """
        import time
        self._time = time
        self.capacity = capacity
        self.default_ttl = default_ttl
        self.cache: OrderedDict[K, tuple[V, float]] = OrderedDict()
        self.lock = Lock()

    def get(self, key: K) -> Optional[V]:
        """Get value if exists and not expired."""
        with self.lock:
            if key not in self.cache:
                return None

            value, expiry = self.cache[key]

            if self._time.time() > expiry:
                # Expired
                del self.cache[key]
                return None

            self.cache.move_to_end(key)
            return value

    def put(self, key: K, value: V, ttl: Optional[int] = None) -> None:
        """Add item with optional custom TTL."""
        with self.lock:
            ttl = ttl if ttl is not None else self.default_ttl
            expiry = self._time.time() + ttl

            if key in self.cache:
                self.cache[key] = (value, expiry)
                self.cache.move_to_end(key)
            else:
                if len(self.cache) >= self.capacity:
                    self.cache.popitem(last=False)
                self.cache[key] = (value, expiry)

    def cleanup_expired(self) -> int:
        """Remove all expired items. Returns count removed."""
        with self.lock:
            now = self._time.time()
            expired = [k for k, (_, exp) in self.cache.items() if now > exp]
            for key in expired:
                del self.cache[key]
            return len(expired)


# Example usage and demonstration
if __name__ == "__main__":
    print("=== LRU Cache Demo ===\n")

    cache = LRUCache[str, int](capacity=3)

    # Fill cache
    print("Adding a=1, b=2, c=3:")
    cache.put("a", 1)
    cache.put("b", 2)
    cache.put("c", 3)
    print(f"  Cache contents: {list(cache.cache.items())}")

    # Access 'a' to make it recently used
    print("\nAccessing 'a':")
    cache.get("a")
    print(f"  Cache contents: {list(cache.cache.items())}")
    print("  Note: 'a' moved to end (most recent)")

    # Add 'd', should evict 'b' (least recently used)
    print("\nAdding d=4 (triggers eviction):")
    cache.put("d", 4)
    print(f"  Cache contents: {list(cache.cache.items())}")
    print("  Note: 'b' was evicted (least recently used)")

    # Verify 'b' is gone
    print(f"\nGet 'b': {cache.get('b')}")
    print(f"Get 'a': {cache.get('a')}")

    print("\n=== LRU Cache with TTL Demo ===\n")
    import time

    ttl_cache = LRUCacheWithTTL[str, str](capacity=10, default_ttl=2)

    print("Adding item with 2 second TTL...")
    ttl_cache.put("temp", "this will expire")
    print(f"  Get 'temp': {ttl_cache.get('temp')}")

    print("\nWaiting 3 seconds...")
    time.sleep(3)

    print(f"  Get 'temp' after TTL: {ttl_cache.get('temp')}")
