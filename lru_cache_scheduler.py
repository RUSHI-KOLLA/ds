import heapq


# ============ Problem 1: LRU Cache ============

class Node:
    def __init__(self, key=0, value=0):
        self.key = key
        self.value = value
        self.prev = None
        self.next = None


class LRUCache:
    def __init__(self, capacity: int):
        self.capacity = capacity
        self.cache = {}  # key -> Node

        # sentinel nodes so we don't have to deal with None checks
        self.head = Node()
        self.tail = Node()
        self.head.next = self.tail
        self.tail.prev = self.head

    def _remove(self, node):
        # unlink a node from the list
        node.prev.next = node.next
        node.next.prev = node.prev

    def _insert_at_front(self, node):
        # put node right after head (most recent spot)
        node.next = self.head.next
        node.prev = self.head
        self.head.next.prev = node
        self.head.next = node

    def get(self, key: int) -> int:
        if key not in self.cache:
            return -1

        node = self.cache[key]
        # move to front since we just used it
        self._remove(node)
        self._insert_at_front(node)
        return node.value

    def put(self, key: int, value: int) -> None:
        if key in self.cache:
            # update existing and move to front
            node = self.cache[key]
            node.value = value
            self._remove(node)
            self._insert_at_front(node)
            return

        # evict LRU if we're at capacity
        if len(self.cache) >= self.capacity:
            lru = self.tail.prev  # least recently used is right before tail
            self._remove(lru)
            del self.cache[lru.key]

        new_node = Node(key, value)
        self.cache[key] = new_node
        self._insert_at_front(new_node)


# ============ Problem 2: Event Scheduler ============

def can_attend_all(events):
    if not events:
        return True

    sorted_events = sorted(events, key=lambda x: x[0])

    for i in range(1, len(sorted_events)):
        # overlap if current starts before previous ends
        if sorted_events[i][0] < sorted_events[i - 1][1]:
            return False

    return True


def min_rooms_required(events):
    if not events:
        return 0

    sorted_events = sorted(events, key=lambda x: x[0])

    # heap tracks end times of ongoing meetings
    heap = []

    for start, end in sorted_events:
        # if the earliest finishing room is free, reuse it
        if heap and heap[0] <= start:
            heapq.heappop(heap)

        heapq.heappush(heap, end)

    return len(heap)
