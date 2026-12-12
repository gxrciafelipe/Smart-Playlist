# =============================================================================
# StackADT.py
# Abstract data type for a STACK: last in, first out (LIFO).
# The item pushed most recently is the first one you see and remove.
# LinkedStack.py implements this ADT.
# =============================================================================
from abc import ABC, abstractmethod


class StackADT(ABC):
    # ----- Methods that may change the stack -----
    @abstractmethod
    def push(self, item):
        pass

    @abstractmethod
    def pop(self):
        """Remove and return the top item (None if the stack is empty)."""
        pass

    # ----- Methods that do not change the stack -----
    @abstractmethod
    def peek(self):
        """Return the top item without removing it (None if empty)."""
        pass

    @abstractmethod
    def is_empty(self):
        pass

    @abstractmethod
    def get_size(self):
        pass
