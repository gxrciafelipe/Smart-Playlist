# =============================================================================
# HashTable.py
# DATA STRUCTURE: HASH TABLE with SEPARATE CHAINING (implements MapADT)
#
# Written from scratch: Python's dict is NOT used.
#   - The table is a fixed-size Python list used only as a plain array of
#     "buckets".
#   - Each bucket is the head of a singly linked chain of HashNode objects.
#     Keys that hash to the same bucket (a collision) share that chain.
#   - The hash function is our own polynomial string hash, not Python's hash().
#   - When the load factor (items / buckets) goes above 0.75, the table grows
#     to about twice its size and every item is re-inserted (rehashing).
#
# Big-O:
#   insert, get, remove, contains ... O(1) average, O(n) worst case
#                                     (worst case = every key in one bucket)
#   resize .......................... O(n), but rare, so O(1) amortized per insert
# Compare: finding a song by title in an unsorted list is O(n).
# =============================================================================
from MapADT import MapADT


class HashNode:
    """One key/value pair in a bucket's chain."""

    def __init__(self, key, value):
        self.key = key
        self.value = value
        self.next = None


class HashTable(MapADT):
    MAX_LOAD_FACTOR = 0.75

    def __init__(self, initial_capacity=11):
        self.capacity = initial_capacity
        self.buckets = [None] * self.capacity   # plain array of chain heads
        self.size = 0

    # Polynomial rolling hash: h = (h * 31 + character code) for each character
    def _hash(self, key):
        h = 0
        for ch in str(key):
            h = (h * 31 + ord(ch)) % 1_000_000_007
        return h % self.capacity

    def insert(self, key, value):
        index = self._hash(key)
        node = self.buckets[index]
        # If the key is already in the chain, replace its value
        while node != None:
            if node.key == key:
                node.value = value
                return
            node = node.next
        # Otherwise add a new node at the front of the chain: O(1)
        new_node = HashNode(key, value)
        new_node.next = self.buckets[index]
        self.buckets[index] = new_node
        self.size += 1
        if self.size / self.capacity > self.MAX_LOAD_FACTOR:
            self._resize(self.capacity * 2 + 1)

    def get(self, key):
        node = self.buckets[self._hash(key)]
        while node != None:
            if node.key == key:
                return node.value
            node = node.next
        return None

    def contains(self, key):
        node = self.buckets[self._hash(key)]
        while node != None:
            if node.key == key:
                return True
            node = node.next
        return False

    def remove(self, key):
        index = self._hash(key)
        node = self.buckets[index]
        previous = None
        while node != None:
            if node.key == key:
                if previous == None:
                    self.buckets[index] = node.next
                else:
                    previous.next = node.next
                self.size -= 1
                return True
            previous = node
            node = node.next
        return False

    def is_empty(self):
        return self.size == 0

    def get_size(self):
        return self.size

    def load_factor(self):
        return self.size / self.capacity

    # Returns every key (in no particular order). O(n + capacity)
    def keys(self):
        for head in self.buckets:
            node = head
            while node != None:
                yield node.key
                node = node.next

    # Returns every value (in no particular order). O(n + capacity)
    def values(self):
        for head in self.buckets:
            node = head
            while node != None:
                yield node.value
                node = node.next

    # Length of the longest collision chain (shown in the catalog stats).
    # A short longest chain means lookups really are close to O(1).
    def longest_chain(self):
        longest = 0
        for head in self.buckets:
            length = 0
            node = head
            while node != None:
                length += 1
                node = node.next
            longest = max(longest, length)
        return longest

    # Grow the bucket array and re-insert every pair into its new bucket
    def _resize(self, new_capacity):
        old_buckets = self.buckets
        self.capacity = new_capacity
        self.buckets = [None] * self.capacity
        self.size = 0
        for head in old_buckets:
            node = head
            while node != None:
                self.insert(node.key, node.value)
                node = node.next
