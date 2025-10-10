"""
Comprehensive test suite for LRU Cache implementation.
Tests cover: basic operations, edge cases, concurrency, and performance.
"""

import pytest
import threading
import time
from src.lru_cache import LRUCache, ThreadSafeLRUCache, LFUCache


class TestBasicLRUCache:
    """Test basic LRU cache functionality."""
    
    def test_initialization(self):
        """Test cache initialization with valid capacity."""
        cache = LRUCache(capacity=5)
        assert cache.capacity == 5
        assert cache.size() == 0
    
    def test_invalid_capacity(self):
        """Test that invalid capacity raises error."""
        with pytest.raises(ValueError):
            LRUCache(capacity=0)
        
        with pytest.raises(ValueError):
            LRUCache(capacity=-1)
    
    def test_put_and_get(self):
        """Test basic put and get operations."""
        cache = LRUCache(capacity=2)
        
        cache.put(1, 'one')
        cache.put(2, 'two')
        
        assert cache.get(1) == 'one'
        assert cache.get(2) == 'two'
        assert cache.size() == 2
    
    def test_get_nonexistent_key(self):
        """Test that getting non-existent key returns -1."""
        cache = LRUCache(capacity=2)
        assert cache.get(999) == -1
    
    def test_update_existing_key(self):
        """Test updating value for existing key."""
        cache = LRUCache(capacity=2)
        
        cache.put(1, 'old_value')
        cache.put(1, 'new_value')
        
        assert cache.get(1) == 'new_value'
        assert cache.size() == 1  # Should not increase size
    
    def test_eviction_at_capacity(self):
        """Test that LRU item is evicted when at capacity."""
        cache = LRUCache(capacity=2)
        
        cache.put(1, 'one')
        cache.put(2, 'two')
        cache.put(3, 'three')  # Should evict key 1
        
        assert cache.get(1) == -1  # Evicted
        assert cache.get(2) == 'two'
        assert cache.get(3) == 'three'
        assert cache.size() == 2
    
    def test_lru_ordering(self):
        """Test that least recently used item is evicted."""
        cache = LRUCache(capacity=2)
        
        cache.put(1, 'one')
        cache.put(2, 'two')
        cache.get(1)  # Access key 1, making key 2 LRU
        cache.put(3, 'three')  # Should evict key 2
        
        assert cache.get(1) == 'one'
        assert cache.get(2) == -1  # Evicted
        assert cache.get(3) == 'three'
    
    def test_delete_operation(self):
        """Test delete operation."""
        cache = LRUCache(capacity=3)
        
        cache.put(1, 'one')
        cache.put(2, 'two')
        
        assert cache.delete(1) == True
        assert cache.get(1) == -1
        assert cache.size() == 1
        
        assert cache.delete(999) == False  # Non-existent key
    
    def test_clear_operation(self):
        """Test clearing the cache."""
        cache = LRUCache(capacity=3)
        
        cache.put(1, 'one')
        cache.put(2, 'two')
        cache.put(3, 'three')
        
        cache.clear()
        
        assert cache.size() == 0
        assert cache.get(1) == -1
        assert cache.get(2) == -1
        assert cache.get(3) == -1


class TestLRUCacheEdgeCases:
    """Test edge cases and boundary conditions."""
    
    def test_capacity_one(self):
        """Test cache with capacity of 1."""
        cache = LRUCache(capacity=1)
        
        cache.put(1, 'one')
        assert cache.get(1) == 'one'
        
        cache.put(2, 'two')  # Should evict key 1
        assert cache.get(1) == -1
        assert cache.get(2) == 'two'
    
    def test_large_capacity(self):
        """Test cache with large capacity."""
        cache = LRUCache(capacity=1000)
        
        for i in range(1000):
            cache.put(i, f'value_{i}')
        
        assert cache.size() == 1000
        
        # All items should be accessible
        for i in range(1000):
            assert cache.get(i) == f'value_{i}'
    
    def test_duplicate_puts(self):
        """Test multiple puts with same key."""
        cache = LRUCache(capacity=2)
        
        for i in range(10):
            cache.put(1, f'value_{i}')
        
        assert cache.get(1) == 'value_9'
        assert cache.size() == 1
    
    def test_various_value_types(self):
        """Test cache with different value types."""
        cache = LRUCache(capacity=5)
        
        cache.put(1, 'string')
        cache.put(2, 42)
        cache.put(3, [1, 2, 3])
        cache.put(4, {'key': 'value'})
        cache.put(5, None)
        
        assert cache.get(1) == 'string'
        assert cache.get(2) == 42
        assert cache.get(3) == [1, 2, 3]
        assert cache.get(4) == {'key': 'value'}
        assert cache.get(5) is None


class TestCacheStatistics:
    """Test cache statistics and performance metrics."""
    
    def test_hit_rate_calculation(self):
        """Test hit rate calculation."""
        cache = LRUCache(capacity=2)
        
        cache.put(1, 'one')
        cache.put(2, 'two')
        
        cache.get(1)  # Hit
        cache.get(1)  # Hit
        cache.get(3)  # Miss
        cache.get(2)  # Hit
        
        # 3 hits, 1 miss = 75% hit rate
        assert cache.hit_rate() == 75.0
    
    def test_hit_rate_empty_cache(self):
        """Test hit rate on empty cache."""
        cache = LRUCache(capacity=2)
        assert cache.hit_rate() == 0.0


class TestThreadSafeCache:
    """Test thread-safe LRU cache."""
    
    def test_concurrent_puts(self):
        """Test concurrent put operations."""
        cache = ThreadSafeLRUCache(capacity=100)
        
        def worker(start, end):
            for i in range(start, end):
                cache.put(i, f'value_{i}')
        
        threads = []
        for i in range(10):
            t = threading.Thread(target=worker, args=(i*10, (i+1)*10))
            threads.append(t)
            t.start()
        
        for t in threads:
            t.join()
        
        assert cache.size() == 100
    
    def test_concurrent_gets(self):
        """Test concurrent get operations."""
        cache = ThreadSafeLRUCache(capacity=10)
        
        # Pre-populate cache
        for i in range(10):
            cache.put(i, f'value_{i}')
        
        results = []
        
        def worker():
            for i in range(10):
                result = cache.get(i)
                results.append(result)
        
        threads = []
        for _ in range(5):
            t = threading.Thread(target=worker)
            threads.append(t)
            t.start()
        
        for t in threads:
            t.join()
        
        # All reads should be successful
        assert all(r != -1 for r in results)


class TestLFUCache:
    """Test LFU cache implementation for comparison."""
    
    def test_lfu_basic_operations(self):
        """Test basic LFU operations."""
        cache = LFUCache(capacity=2)
        
        cache.put(1, 'one')
        cache.put(2, 'two')
        
        assert cache.get(1) == 'one'
        assert cache.get(2) == 'two'
    
    def test_lfu_eviction(self):
        """Test that least frequently used item is evicted."""
        cache = LFUCache(capacity=2)
        
        cache.put(1, 'one')
        cache.put(2, 'two')
        cache.get(1)  # Increase frequency of key 1
        cache.get(1)  # Increase frequency of key 1 again
        cache.put(3, 'three')  # Should evict key 2 (lower frequency)
        
        assert cache.get(1) == 'one'
        assert cache.get(2) == -1  # Evicted
        assert cache.get(3) == 'three'


class TestPerformance:
    """Performance and scalability tests."""
    
    def test_operation_time_complexity(self):
        """Test that operations remain O(1) with large cache."""
        cache = LRUCache(capacity=10000)
        
        # Populate cache
        start = time.time()
        for i in range(10000):
            cache.put(i, f'value_{i}')
        put_time = time.time() - start
        
        # Test get operations
        start = time.time()
        for i in range(10000):
            cache.get(i)
        get_time = time.time() - start
        
        print(f"\nPerformance metrics:")
        print(f"10000 puts: {put_time:.4f}s ({10000/put_time:.0f} ops/sec)")
        print(f"10000 gets: {get_time:.4f}s ({10000/get_time:.0f} ops/sec)")
        
        # Operations should be fast (not strict timing assertion)
        assert put_time < 1.0  # Should take less than 1 second
        assert get_time < 1.0


# Run tests with: pytest tests/test_lru_cache.py -v
if __name__ == "__main__":
    pytest.main([__file__, "-v", "--tb=short"])