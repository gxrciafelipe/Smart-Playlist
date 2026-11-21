# =============================================================================
# MapADT.py
# Abstract data type for a MAP (also called a dictionary): a collection of
# key -> value pairs where each key appears at most once.
# HashTable.py implements this ADT.
# =============================================================================
from abc import ABC, abstractmethod


class MapADT(ABC):
    # ----- Methods that may change the map -----
    @abstractmethod
    def insert(self, key, value):
        """Add key -> value, or replace the value if the key already exists."""
        pass

    @abstractmethod
    def remove(self, key):
        """Remove the key. Return True if it was there, False if not."""
        pass

    # ----- Methods that do not change the map -----
    @abstractmethod
    def get(self, key):
        """Return the value stored for key, or None if the key is missing."""
        pass

    @abstractmethod
    def contains(self, key):
        pass

    @abstractmethod
    def is_empty(self):
        pass

    @abstractmethod
    def get_size(self):
        pass
