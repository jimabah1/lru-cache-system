"""
LRU Cache Implementation using Hash Map + Doubly Linked List
Time Complexity: O(1) for get() and put()
Space Complexity: O(capacity)

Author: Jimmah Abah
"""

from typing import Optional, Any
from threading import Lock


class Node:
    """
    Doubly linked list node for LRU cache.
    Each node stores a key-value pair and pointers to prev/next nodes.
    """
    def __init__(self, key: int = 0, value: Any = 0):
        self.key = key
        self.value = value
        self.prev: Optional[Node] = None
        self.next: Optional[Node] = None


class LRUCache:
    """
    LRU (Least Recently Used) Cache implementation.
    
    Uses a hash map for O(1) access and a doubly linked list for O(1) updates.
    Most recently used items are at the head, least recently used at the tail.
    
    Design Decisions:
    - Hash map provides O(1) lookup by key
    - Doubly linked list allows O(1) insertion/deletion
    - Dummy head/tail nodes simplify edge case handling
    
    Example:
        >>> cache = LRUCache(capacity=2)
        >>> cache.put(1, 1)
        >>> cache.put(2, 2)
        >>> cache.get(1)  # returns 1
        >>> cache.put(3, 3)  # evicts key 2
        >>> cache.get(2)  # returns -1 (not found)
    """
    
    def __init__(self, capacity: int):
        """
        Initialize LRU cache with given capacity.
        
        Args:
            capacity: Maximum number of items the cache can hold
            
        Raises:
            ValueError: If capacity is less than 1
        """
        if capacity < 1:
            raise ValueError("Capacity must be at least 1")
            
        self.capacity = capacity
        self.cache = {}  # Hash map: key -> Node
        
        # Dummy head and tail for easier list manipulation
        self.head = Node()
        self.tail = Node()
        self.head.next = self.tail
        self.tail.prev = self.head
        
        # Statistics for analysis
        self.hits = 0
        self.misses = 0
    
    def _add_to_head(self, node: Node) -> None:
        """
        Add node right after head (most recently used position).
        
        Time Complexity: O(1)
        """
        node.prev = self.head
        node.next = self.head.next
        self.head.next.prev = node
        self.head.next = node
    
    def _remove_node(self, node: Node) -> None:
        """
        Remove node from its current position in the list.
        
        Time Complexity: O(1)
        """
        prev_node = node.prev
        next_node = node.next
        prev_node.next = next_node
        next_node.prev = prev_node
    
    def _move_to_head(self, node: Node) -> None:
        """
        Move existing node to head (mark as most recently used).
        
        Time Complexity: O(1)
        """
        self._remove_node(node)
        self._add_to_head(node)
    
    def _remove_tail(self) -> Node:
        """
        Remove and return the least recently used node (before tail).
        
        Time Complexity: O(1)
        Returns:
            The removed node
        """
        lru_node = self.tail.prev
        self._remove_node(lru_node)
        return lru_node
    
    def get(self, key: int) -> Any:
        """
        Get value for given key. Marks item as recently used.
        
        Args:
            key: Key to look up
            
        Returns:
            Value if key exists, -1 otherwise
            
        Time Complexity: O(1)
        """
        if key not in self.cache:
            self.misses += 1
            return -1
        
        node = self.cache[key]
        self._move_to_head(node)  # Mark as recently used
        self.hits += 1
        return node.value
    
    def put(self, key: int, value: Any) -> None:
        """
        Insert or update key-value pair. Evicts LRU item if at capacity.
        
        Args:
            key: Key to insert/update
            value: Value to store
            
        Time Complexity: O(1)
        """
        if key in self.cache:
            # Update existing key
            node = self.cache[key]
            node.value = value
            self._move_to_head(node)
        else:
            # Insert new key
            new_node = Node(key, value)
            self.cache[key] = new_node
            self._add_to_head(new_node)
            
            # Check capacity and evict if necessary
            if len(self.cache) > self.capacity:
                lru_node = self._remove_tail()
                del self.cache[lru_node.key]
    
    def delete(self, key: int) -> bool:
        """
        Delete key from cache if it exists.
        
        Args:
            key: Key to delete
            
        Returns:
            True if key was deleted, False if key didn't exist
            
        Time Complexity: O(1)
        """
        if key not in self.cache:
            return False
        
        node = self.cache[key]
        self._remove_node(node)
        del self.cache[key]
        return True
    
    def size(self) -> int:
        """Return current number of items in cache."""
        return len(self.cache)
    
    def hit_rate(self) -> float:
        """
        Calculate cache hit rate for performance analysis.
        
        Returns:
            Hit rate as a percentage (0-100)
        """
        total = self.hits + self.misses
        return (self.hits / total * 100) if total > 0 else 0.0
    
    def clear(self) -> None:
        """Remove all items from cache."""
        self.cache.clear()
        self.head.next = self.tail
        self.tail.prev = self.head
        self.hits = 0
        self.misses = 0


class ThreadSafeLRUCache(LRUCache):
    """
    Thread-safe version of LRU Cache using locks.
    
    Extends LRUCache with thread synchronization for concurrent access.
    Uses a single lock for simplicity - could be optimized with read-write locks.
    """
    
    def __init__(self, capacity: int):
        super().__init__(capacity)
        self.lock = Lock()
    
    def get(self, key: int) -> Any:
        """Thread-safe get operation."""
        with self.lock:
            return super().get(key)
    
    def put(self, key: int, value: Any) -> None:
        """Thread-safe put operation."""
        with self.lock:
            super().put(key, value)
    
    def delete(self, key: int) -> bool:
        """Thread-safe delete operation."""
        with self.lock:
            return super().delete(key)


class LFUCache:
    """
    LFU (Least Frequently Used) Cache for comparison.
    
    Evicts the least frequently used item when at capacity.
    Ties are broken by LRU (least recently used among least frequent).
    """
    
    def __init__(self, capacity: int):
        if capacity < 1:
            raise ValueError("Capacity must be at least 1")
            
        self.capacity = capacity
        self.cache = {}  # key -> (value, frequency, timestamp)
        self.time = 0
    
    def get(self, key: int) -> Any:
        """Get value and increment frequency."""
        if key not in self.cache:
            return -1
        
        value, freq, _ = self.cache[key]
        self.time += 1
        self.cache[key] = (value, freq + 1, self.time)
        return value
    
    def put(self, key: int, value: Any) -> None:
        """Insert or update, evicting least frequent item if needed."""
        self.time += 1
        
        if key in self.cache:
            _, freq, _ = self.cache[key]
            self.cache[key] = (value, freq + 1, self.time)
        else:
            if len(self.cache) >= self.capacity:
                # Find least frequent, then least recent
                lfu_key = min(self.cache.keys(), 
                            key=lambda k: (self.cache[k][1], self.cache[k][2]))
                del self.cache[lfu_key]
            
            self.cache[key] = (value, 1, self.time)


# Example usage and comparison
if __name__ == "__main__":
    print("=== LRU Cache Demo ===\n")
    
    # Basic LRU Cache
    cache = LRUCache(capacity=3)
    
    print("Adding items: 1->A, 2->B, 3->C")
    cache.put(1, 'A')
    cache.put(2, 'B')
    cache.put(3, 'C')
    
    print(f"Get key 1: {cache.get(1)}")  # A
    print(f"Get key 2: {cache.get(2)}")  # B
    
    print("\nAdding item 4->D (should evict key 3)")
    cache.put(4, 'D')
    
    print(f"Get key 3: {cache.get(3)}")  # -1 (evicted)
    print(f"Get key 4: {cache.get(4)}")  # D
    
    print(f"\nCache hit rate: {cache.hit_rate():.1f}%")
    print(f"Cache size: {cache.size()}/{cache.capacity}")