# Assignment: Data Structures & Systems Design

## Problem 1 - LRU Cache Implementation

### Explanation

For this I needed O(1) for both get and put. I used a dictionary and a doubly linked list together.

Dictionary gives me fast lookups by key. But it cant track which item was used recently or least recently, thats where the linked list comes in. I keep the most recently used node near the head and the least recently used near the tail. So when I need to evict, I just remove tail.prev - thats always the LRU item.

Why doubly linked list and not single? Because when removing a node from the middle I need to update the node before it too. In a singly linked list theres no way to go backwards, so I'd have to search from the head which makes it O(N). With doubly linked list I already have node.prev so removal is O(1).

I used dummy head and tail nodes as well to avoid dealing with edge cases like empty list or removing the last node.

### Code

```python
class Node:
    def __init__(self, key=0, value=0):
        self.key = key
        self.value = value
        self.prev = None
        self.next = None


class LRUCache:
    def __init__(self, capacity: int):
        self.capacity = capacity
        self.cache = {}

        # Dummy head and tail nodes
        self.head = Node()
        self.tail = Node()

        self.head.next = self.tail
        self.tail.prev = self.head

    def _remove(self, node):
        prev_node = node.prev
        next_node = node.next

        prev_node.next = next_node
        next_node.prev = prev_node

    def _insert_at_front(self, node):
        node.next = self.head.next
        node.prev = self.head

        self.head.next.prev = node
        self.head.next = node

    def get(self, key: int) -> int:
        if key not in self.cache:
            return -1

        node = self.cache[key]

        # Move to front (most recently used)
        self._remove(node)
        self._insert_at_front(node)

        return node.value

    def put(self, key: int, value: int) -> None:
        if key in self.cache:
            node = self.cache[key]
            node.value = value

            self._remove(node)
            self._insert_at_front(node)
            return

        if len(self.cache) >= self.capacity:
            # Remove least recently used node
            lru = self.tail.prev

            self._remove(lru)
            del self.cache[lru.key]

        new_node = Node(key, value)

        self.cache[key] = new_node
        self._insert_at_front(new_node)
```


## Problem 2 - Event Scheduler

### Explanation

For can_attend_all - I sort events by start time and then go through them checking if any event starts before the previous one ends. If it does thats an overlap. End time equal to start time is fine according to the problem so I used strict less than.

For min_rooms_required - I had to find the max number of meetings running at the same time. I used a min-heap for this. After sorting by start time, I go through each meeting and check if the room that finishes earliest (top of heap) is free by now. If its end time <= current meetings start time then I can reuse that room so I pop it. If not, all rooms are occupied and I need one more. Then I push the current meetings end time into the heap.

After going through everything, the heap size tells me how many rooms were needed at the busiest point.

### Code

```python
import heapq


def can_attend_all(events):
    if not events:
        return True

    events.sort(key=lambda x: x[0])

    for i in range(1, len(events)):
        prev_end = events[i - 1][1]
        curr_start = events[i][0]

        if curr_start < prev_end:
            return False

    return True


def min_rooms_required(events):
    if not events:
        return 0

    events.sort(key=lambda x: x[0])

    min_heap = []

    for start, end in events:
        if min_heap and min_heap[0] <= start:
            heapq.heappop(min_heap)

        heapq.heappush(min_heap, end)

    return len(min_heap)
```


## Final Discussion & Analysis

### Time & Space Complexity

LRU Cache:
- get(key) - O(1) time and O(1) space. Dict lookup is constant and moving a node is just changing some pointers.
- put(key, value) - O(1) time and O(1) space. Same as get, dict operations and linked list operations are all constant.
- Total space used by cache is O(C) where C is capacity.

Event Scheduler:
- can_attend_all - O(N log N) time because of sorting, the for loop is just O(N). Space is O(N) for the sorted copy.
- min_rooms_required - O(N log N) time, sorting is O(N log N) and each heap operation is O(log N) done N times so thats O(N log N) too. Space is O(N) worst case when all meetings overlap and heap has all N elements.

### Trade-offs

Hash map alone doesnt have any ordering so it cant tell which element was least recently used. Linked list alone can insert and remove in O(1) but to find a specific key I'd have to go through the whole list which is O(N).

When we combine them the hash map stores references to the linked list nodes directly. So finding a node is O(1) through the dict, and then reordering it in the list is also O(1) since its doubly linked. We use more memory because of the extra pointers and dict entries but thats an acceptable trade for O(1) operations.

### Future Proofing

To assign room names like Room A Room B etc, I would change the heap to store tuples of (end_time, room_name) instead of just end times. And I'd keep a separate list of available/free rooms.

When a meeting finishes I add its room back to the free pool. For a new meeting I check if theres a free room first, if yes reuse it, if not create a new one. I also need to track original indices so output stays in the same order as input.

```python
def assign_rooms(events):
    if not events:
        return []

    indexed = sorted(enumerate(events), key=lambda x: x[1][0])

    heap = []
    free_rooms = []
    room_count = 0
    result = [None] * len(events)

    for orig_idx, (start, end) in indexed:
        while heap and heap[0][0] <= start:
            _, room = heapq.heappop(heap)
            heapq.heappush(free_rooms, room)

        if free_rooms:
            room = heapq.heappop(free_rooms)
        else:
            room_count += 1
            room = f"Room {chr(64 + room_count)}"

        result[orig_idx] = room
        heapq.heappush(heap, (end, room))

    return result
```

### Concurrency

Both get and put modify the linked list internally so if two threads call them at the same time the pointers can get corrupted.

Simplest way is to use a lock from threading module -

```python
import threading

class ThreadSafeLRUCache(LRUCache):
    def __init__(self, capacity):
        super().__init__(capacity)
        self._lock = threading.Lock()

    def get(self, key):
        with self._lock:
            return super().get(key)

    def put(self, key, value):
        with self._lock:
            super().put(key, value)
```

The downside is only one thread can access the cache at a time. If we need better performance under high load we could split the cache into segments where each segment has its own lock - threads accessing different segments wont block each other.

Also read-write lock wont help much here because even get() modifies the list internally (moves the node to front) so its basically a write operation too.
