# =============================================================================
# DoublyLinkedNode.py
# One node of a DOUBLY LINKED LIST (same as the textbook).
# Each node holds a piece of data plus links to the node before and after it.
# =============================================================================


class DoublyLinkedNode:
    def __init__(self, initial_data):
        self.data = initial_data
        self.next = None
        self.previous = None
