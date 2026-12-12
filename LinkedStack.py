# =============================================================================
# LinkedStack.py
# DATA STRUCTURE: STACK built on a singly linked list (implements StackADT)
#
# Used for the RECENTLY PLAYED history. Every play pushes the song, so the
# most recent play is always on top, exactly the order the history shows.
#
#   self.top  -> newest node -> older node -> ... -> oldest node -> None
#
# Only the top is ever touched, so one link per node is enough (a doubly
# linked list would waste a pointer per play).
#
# Big-O:
#   push, pop, peek, is_empty, get_size ... O(1)
#   items_from_top(k) ..................... O(k): walks only k nodes
# =============================================================================
from StackADT import StackADT


class StackNode:
    def __init__(self, data, below):
        self.data = data
        self.next = below      # the node under this one


class LinkedStack(StackADT):
    def __init__(self):
        self.top = None
        self.size = 0

    def push(self, item):
        self.top = StackNode(item, self.top)
        self.size += 1

    def pop(self):
        if self.top == None:
            return None
        item = self.top.data
        self.top = self.top.next
        self.size -= 1
        return item

    def peek(self):
        return self.top.data if self.top != None else None

    def is_empty(self):
        return self.top == None

    def get_size(self):
        return self.size

    # Look at up to k items, newest first, without popping anything
    def items_from_top(self, k):
        node = self.top
        while node != None and k > 0:
            yield node.data
            node = node.next
            k -= 1
