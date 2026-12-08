from collections import OrderedDict


class LRUCache:
    def __init__(self, capacity):
        self.capacity = capacity
        self.store = OrderedDict()
        self.hits = 0
        self.misses = 0

    def get(self, key):
        if key not in self.store:
            self.misses += 1
            return -1
        self.store.move_to_end(key)
        self.hits += 1
        return self.store[key]

    def put(self, key, value):
        if key in self.store:
            del self.store[key]
        elif len(self.store) >= self.capacity:
            oldest = next(iter(self.store))
            del self.store[oldest]
        self.store[key] = value


if __name__ == "__main__":
    cache = LRUCache(2)
    cache.put(1, 1)
    cache.put(2, 2)
    print(cache.get(1))
    cache.put(3, 3)
    print(cache.get(2))
