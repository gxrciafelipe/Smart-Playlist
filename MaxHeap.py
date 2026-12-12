# =============================================================================
# MaxHeap.py
# DATA STRUCTURE: BINARY MAX-HEAP (implements PriorityQueueADT)
#
# Keeps the most-played song at the root so the "Top N most played" report
# never has to sort the whole catalog. Written from scratch: Python's heapq
# is NOT used.
#
#   self.heap       A Python list used only as the heap's array.
#                   For the song at index i:
#                       parent = (i - 1) // 2
#                       left child = 2 * i + 1, right child = 2 * i + 2
#   self.positions  Our own HashTable: song_id -> index in self.heap.
#                   When a song is played its count goes up while it is
#                   already inside the heap. The position map finds it in
#                   O(1) average, so we can sift it up in O(log n) instead
#                   of searching the array in O(n) or rebuilding the heap.
#
# Ordering: more plays = higher. Ties go to the title that comes first
# alphabetically, so the report is the same every time it runs.
#
# Big-O (n = songs in the heap, N = how many songs the report asks for):
#   insert, extract_max, increase_key ... O(log n)
#   peek_max, get_size, is_empty ........ O(1)
#   top_n(N) ............................ O(n + N log n): copy, then N extracts
# =============================================================================
from DoublyLinkedList import DoublyLinkedList
from HashTable import HashTable
from PriorityQueueADT import PriorityQueueADT


class MaxHeap(PriorityQueueADT):
    def __init__(self, track_positions=True):
        self.heap = []
        # top_n() works on a throwaway copy that never needs increase_key,
        # so that copy skips the position map to save time and memory.
        self.positions = HashTable() if track_positions else None

    # True if song a belongs above song b in the heap
    @staticmethod
    def _higher(a, b):
        if a.play_count != b.play_count:
            return a.play_count > b.play_count
        return (a.title.lower(), a.artist.lower()) < (b.title.lower(), b.artist.lower())

    # Swap two array slots and keep the position map in step. O(1)
    def _swap(self, i, j):
        self.heap[i], self.heap[j] = self.heap[j], self.heap[i]
        if self.positions != None:
            self.positions.insert(self.heap[i].song_id, i)
            self.positions.insert(self.heap[j].song_id, j)

    # Move the song at index i up while it outranks its parent. O(log n)
    def _sift_up(self, i):
        while i > 0:
            parent = (i - 1) // 2
            if not self._higher(self.heap[i], self.heap[parent]):
                break
            self._swap(i, parent)
            i = parent

    # Move the song at index i down while a child outranks it. O(log n)
    def _sift_down(self, i):
        size = len(self.heap)
        while True:
            left, right = 2 * i + 1, 2 * i + 2
            largest = i
            if left < size and self._higher(self.heap[left], self.heap[largest]):
                largest = left
            if right < size and self._higher(self.heap[right], self.heap[largest]):
                largest = right
            if largest == i:
                break
            self._swap(i, largest)
            i = largest

    # Build the heap from many songs at once ("heapify"). Placing every song
    # first and then sifting down from the last parent is O(n), faster than
    # n separate inserts at O(log n) each, which would be O(n log n) in total.
    def build_from(self, songs):
        for song in songs:
            self.heap.append(song)
            if self.positions != None:
                self.positions.insert(song.song_id, len(self.heap) - 1)
        for i in range(len(self.heap) // 2 - 1, -1, -1):
            self._sift_down(i)

    def insert(self, song):
        # A song is in the heap at most once; inserting it again is an update
        if self.positions != None and self.positions.contains(song.song_id):
            self.increase_key(song)
            return
        self.heap.append(song)
        if self.positions != None:
            self.positions.insert(song.song_id, len(self.heap) - 1)
        self._sift_up(len(self.heap) - 1)

    def extract_max(self):
        if self.is_empty():
            return None
        self._swap(0, len(self.heap) - 1)     # move the root to the end
        top = self.heap.pop()
        if self.positions != None:
            self.positions.remove(top.song_id)
        if not self.is_empty():
            self._sift_down(0)                # restore order from the root
        return top

    # Called each time a song is played (its play_count went up by one).
    # Counts only ever go up, so the song can only move toward the root.
    def increase_key(self, song):
        index = self.positions.get(song.song_id)
        if index == None:
            self.insert(song)
        else:
            self._sift_up(index)

    def peek_max(self):
        return self.heap[0] if not self.is_empty() else None

    def is_empty(self):
        return len(self.heap) == 0

    def get_size(self):
        return len(self.heap)

    # Return the N most-played songs, highest first, as a DoublyLinkedList.
    # Extracts from a COPY, so the real heap is left unchanged.
    def top_n(self, n):
        copy = MaxHeap(track_positions=False)
        copy.heap = self.heap[:]              # already a valid heap: O(n)
        result = DoublyLinkedList()
        while result.get_length() < n and not copy.is_empty():
            result.append(copy.extract_max())
        return result

    # Checks the heap rule and the position map (used by the unit tests)
    def is_valid(self):
        for i in range(1, len(self.heap)):
            if self._higher(self.heap[i], self.heap[(i - 1) // 2]):
                return False
        if self.positions != None:
            if self.positions.get_size() != len(self.heap):
                return False
            for i in range(len(self.heap)):
                if self.positions.get(self.heap[i].song_id) != i:
                    return False
        return True
