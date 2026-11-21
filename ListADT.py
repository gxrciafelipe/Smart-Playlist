# =============================================================================
# ListADT.py
# Abstract data type for a LIST.
# =============================================================================
from abc import ABC, abstractmethod


class ListADT(ABC):
    # ----- Methods that may change the list -----
    @abstractmethod
    def append(self, item):
        pass

    @abstractmethod
    def insert_after(self, existing_item, new_item):
        pass

    @abstractmethod
    def prepend(self, item):
        pass

    @abstractmethod
    def remove(self, item):
        pass

    @abstractmethod
    def sort(self, key=None):
        pass

    # ----- Methods that do not change the list -----
    @abstractmethod
    def contains(self, item):
        pass

    @abstractmethod
    def print(self, separator=", "):
        pass

    @abstractmethod
    def is_empty(self):
        pass

    @abstractmethod
    def get_length(self):
        pass
