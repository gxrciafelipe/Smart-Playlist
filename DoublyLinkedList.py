# =============================================================================
# DoublyLinkedList.py
# DATA STRUCTURE: DOUBLY LINKED LIST (implements ListADT)
#
# Follows the textbook's DoublyLinkedList. Additions for this project:
#   - self.length is kept up to date, so get_length() is O(1) instead of O(n).
#   - sort() is implemented (the ADT requires it) using insertion sort.
#   - __iter__ and nodes() let other code loop over the list with `for`.
#
# Used in two places in Smart Playlist:
#   1. PlaybackQueue (a subclass) is the listening queue.
#   2. Each hash table entry in MusicCatalog stores a small list of songs,
#      because two songs can share a title, and one artist has many songs.
#
# Big-O summary:
#   append, prepend, insert_node_after, remove_node ..... O(1)
#   search, contains, insert_after, remove(item) ........ O(n)  (must walk list)
#   get_length, is_empty ................................. O(1)
#   sort ................................................. O(n^2) insertion sort
# =============================================================================
from DoublyLinkedNode import DoublyLinkedNode
from ListADT import ListADT


class DoublyLinkedList(ListADT):
    def __init__(self):
        self.head = None
        self.tail = None
        self.length = 0

    def append(self, item):
        self.append_node(DoublyLinkedNode(item))

    def append_node(self, new_node):
        if self.head == None:
            self.head = new_node
            self.tail = new_node
        else:
            self.tail.next = new_node
            new_node.previous = self.tail
            self.tail = new_node
        self.length += 1

    def contains(self, item):
        return self.search(item) != None

    def get_length(self):
        return self.length

    def insert_after(self, current_item, new_item):
        current_node = self.search(current_item)
        if current_node != None:
            new_node = DoublyLinkedNode(new_item)
            self.insert_node_after(current_node, new_node)
            return True
        return False  # current_item not found

    def insert_node_after(self, current_node, new_node):
        if self.head == None:
            self.head = new_node
            self.tail = new_node
        elif current_node == self.tail:
            self.tail.next = new_node
            new_node.previous = self.tail
            self.tail = new_node
        else:
            successor = current_node.next
            new_node.next = successor
            new_node.previous = current_node
            current_node.next = new_node
            successor.previous = new_node
        self.length += 1

    def is_empty(self):
        return self.head == None

    def prepend(self, item):
        self.prepend_node(DoublyLinkedNode(item))

    def prepend_node(self, new_node):
        if self.head == None:
            self.head = new_node
            self.tail = new_node
        else:
            new_node.next = self.head
            self.head.previous = new_node
            self.head = new_node
        self.length += 1

    def print(self, separator=", "):
        node = self.head
        if node != None:
            # Head node is not preceded by separator
            print(str(node.data), end="")
            node = node.next
        while node != None:
            print(f"{separator}{node.data}", end="")
            node = node.next
        print()

    def remove(self, item_to_remove):
        node_to_remove = self.search(item_to_remove)
        if node_to_remove != None:
            self.remove_node(node_to_remove)
            return True
        return False  # not found

    def remove_node(self, current_node):
        successor = current_node.next
        predecessor = current_node.previous
        if successor != None:
            successor.previous = predecessor
        if predecessor != None:
            predecessor.next = successor
        if current_node == self.head:
            self.head = successor
        if current_node == self.tail:
            self.tail = predecessor
        # Unlink the removed node so it no longer points into the list
        current_node.next = None
        current_node.previous = None
        self.length -= 1

    # Returns the first node in the list with the specified data value, or None
    # if no such node exists.
    def search(self, data_value):
        # Start the search at the list's head
        current_node = self.head
        while current_node != None:
            # Compare the node's data with data_value
            if current_node.data == data_value:
                return current_node
            # Advance to next node
            current_node = current_node.next
        # Not found
        return None

    # Insertion sort. Swaps the data stored in nodes rather than relinking
    # them. `key` is an optional function, e.g. key=lambda s: s.title
    def sort(self, key=None):
        if key == None:
            key = lambda value: value
        node = self.head.next if self.head != None else None
        while node != None:
            value = node.data
            back = node.previous
            # Shift larger values one node to the right
            while back != None and key(back.data) > key(value):
                back.next.data = back.data
                back = back.previous
            # Drop the saved value into the gap
            if back == None:
                self.head.data = value
            else:
                back.next.data = value
            node = node.next

    # ----- Iteration helpers (not in the textbook) -----
    # Lets code write `for song in some_list:`
    def __iter__(self):
        node = self.head
        while node != None:
            yield node.data
            node = node.next

    # Lets code loop over the nodes themselves, e.g. to remove one
    def nodes(self):
        node = self.head
        while node != None:
            yield node
            node = node.next
