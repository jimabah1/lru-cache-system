from src.lru_cache import LRUCache

print("=== LRU Cache Demo ===\n")

# Create cache
cache = LRUCache(capacity=3)

# Add items
print("Adding: 1->Apple, 2->Banana, 3->Cherry")
cache.put(1, 'Apple')
cache.put(2, 'Banana')
cache.put(3, 'Cherry')

# Access items
print(f"Get 1: {cache.get(1)}")
print(f"Get 2: {cache.get(2)}")

# Add one more (should evict least recently used)
print("\nAdding 4->Date (should evict 3-Cherry)")
cache.put(4, 'Date')

print(f"Get 3: {cache.get(3)}")  # Should return -1
print(f"Get 4: {cache.get(4)}")

print(f"\nCache stats:")
print(f"Hit rate: {cache.hit_rate():.1f}%")
print(f"Size: {cache.size()}/{cache.capacity}")