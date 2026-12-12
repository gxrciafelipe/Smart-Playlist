# =============================================================================
# PlaybackQueue.py
# DATA STRUCTURE: DOUBLY LINKED LIST used as the PLAYBACK QUEUE
#
# A subclass of DoublyLinkedList that adds a `current` pointer to the node
# that is playing now. Because every node links to both neighbors:
#   next_track() and previous_track() just move `current` one step: O(1)
#   play_next() links a new node right after `current`:                O(1)
#   remove_at(position) walks to the position (O(n)), then unlinks
#     that exact node with remove_node (O(1)). Removing by node instead
#     of by value matters because the same song can be queued twice.
#
# Songs are compared by identity (the same Song object), never by title.
#
# on_play is an optional function called every time a song is played.
# main.py passes the max-heap's increase_key, so the most-played ranking
# updates the moment a play count goes up.
# =============================================================================
from DoublyLinkedList import DoublyLinkedList
from DoublyLinkedNode import DoublyLinkedNode


class PlaybackQueue(DoublyLinkedList):
    def __init__(self, on_play=None):
        super().__init__()
        self.current = None   # node that is playing now (None = nothing yet)
        self.on_play = on_play

    # Count one play and tell the ranking about it
    def _play(self, song):
        song.play()
        if self.on_play != None:
            self.on_play(song)

    # Add a song to the end of the queue. O(1)
    def add(self, song):
        self.append(song)

    # Queue a song to play right after the current one. O(1)
    def play_next(self, song):
        new_node = DoublyLinkedNode(song)
        if self.current == None:
            # Nothing playing yet, so it goes to the very front
            self.prepend_node(new_node)
        else:
            self.insert_node_after(self.current, new_node)

    # Move forward one song and play it. Returns the song, or None at the end.
    def next_track(self):
        if self.is_empty():
            return None
        if self.current == None:
            self.current = self.head          # start from the beginning
        elif self.current.next == None:
            return None                       # already on the last song
        else:
            self.current = self.current.next
        self._play(self.current.data)
        return self.current.data

    # Move back one song and play it. Returns the song, or None at the start.
    def previous_track(self):
        if self.current == None or self.current.previous == None:
            return None
        self.current = self.current.previous
        self._play(self.current.data)
        return self.current.data

    def now_playing(self):
        return self.current.data if self.current != None else None

    # The song that "Next track" would play, without playing it
    def up_next(self):
        if self.current == None:
            return self.head.data if self.head != None else None
        return self.current.next.data if self.current.next != None else None

    # Remove the song at a 1-based position in the queue.
    # Returns the removed song, or None if the position is out of range.
    # If the removed song was playing, playback stops on the song before it,
    # so "Next track" plays the song that came after the removed one.
    def remove_at(self, position):
        if position < 1 or position > self.length:
            return None
        node = self.head
        for _ in range(position - 1):
            node = node.next
        if node == self.current:
            # Step back so that "next" still plays the song after this one
            self.current = node.previous
        self.remove_node(node)
        return node.data

    # Print the queue with an arrow on the current song.
    def display(self):
        if self.is_empty():
            print("  (queue is empty)")
            return
        position = 1
        for node in self.nodes():
            marker = "->" if node == self.current else "  "
            print(f"  {marker} {position:>2}. {node.data}")
            position += 1
