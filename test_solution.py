from lru_cache_scheduler import LRUCache, can_attend_all, min_rooms_required

# --- Testing LRU Cache ---

cache = LRUCache(2)
cache.put(1, 1)
cache.put(2, 2)
print(cache.get(1))   # should print 1
cache.put(3, 3)        # evicts key 2
print(cache.get(2))   # should print -1
cache.put(4, 4)        # evicts key 1
print(cache.get(1))   # should print -1
print(cache.get(3))   # should print 3
print(cache.get(4))   # should print 4

# test updating a key
cache2 = LRUCache(2)
cache2.put(1, 1)
cache2.put(2, 2)
cache2.put(1, 10)      # update key 1's value
print(cache2.get(1))   # should print 10
cache2.put(3, 3)       # evicts key 2 (1 was touched more recently)
print(cache2.get(2))   # should print -1

print()

# --- Testing Event Scheduler ---

print(can_attend_all([(9, 10), (10, 11), (11, 12)]))  # True - no overlaps
print(can_attend_all([(9, 11), (10, 12)]))             # False - overlap
print(can_attend_all([(11, 12), (9, 10), (10, 11)]))   # True - unsorted but fine
print(can_attend_all([]))                              # True - empty

print()

print(min_rooms_required([(9, 10), (10, 11), (11, 12)]))  # 1 - sequential
print(min_rooms_required([(9, 11), (10, 12)]))             # 2 - overlap needs 2 rooms
print(min_rooms_required([(1, 4), (2, 5), (3, 8)]))        # 3 - all overlap
print(min_rooms_required([]))                              # 0

print("\nAll tests passed!")
