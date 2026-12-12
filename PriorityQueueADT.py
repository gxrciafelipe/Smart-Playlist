# =============================================================================
# PriorityQueueADT.py
# Abstract data type for a (max) PRIORITY QUEUE: a collection where the item
# with the highest priority is always the one you can see and remove first.
# MaxHeap.py implements this ADT. In Smart Playlist, priority = play count.
# =============================================================================
from abc import ABC, abstractmethod


class PriorityQueueADT(ABC):
    # ----- Methods that may change the priority queue -----
    @abstractmethod
    def insert(self, item):
        pass

    @abstractmethod
    def extract_max(self):
        """Remove and return the highest-priority item (None if empty)."""
        pass

    @abstractmethod
    def increase_key(self, item):
        """Tell the queue that item's priority has gone up."""
        pass

    # ----- Methods that do not change the priority queue -----
    @abstractmethod
    def peek_max(self):
        """Return the highest-priority item without removing it."""
        pass

    @abstractmethod
    def is_empty(self):
        pass

    @abstractmethod
    def get_size(self):
        pass
