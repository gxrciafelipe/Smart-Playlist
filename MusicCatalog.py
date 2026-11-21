# =============================================================================
# MusicCatalog.py
# The complete music library, built from TWO HASH TABLES:
#
#   title_index:  normalized title  -> DoublyLinkedList of Songs
#   artist_index: normalized artist -> DoublyLinkedList of Songs
#
# A hash table can only use one key, so searching by artist needs its own
# table. Each value is a small linked list because two artists can release
# songs with the same title (e.g. "Hello"), and an artist has many songs.
#
# Search by exact title or artist: O(1) average to find the bucket, plus
# O(k) to list the k matching songs. A plain list of songs would be O(n).
# =============================================================================
import csv

from DoublyLinkedList import DoublyLinkedList
from HashTable import HashTable
from Song import Song


def normalize(text):
    """Lowercase and collapse spaces so ' Billie  JEAN ' matches 'Billie Jean'."""
    return " ".join(text.lower().split())


class MusicCatalog:
    def __init__(self):
        self.title_index = HashTable()
        self.artist_index = HashTable()
        self.song_count = 0

    def add_song(self, song):
        self._add_to_index(self.title_index, normalize(song.title), song)
        self._add_to_index(self.artist_index, normalize(song.artist), song)
        self.song_count += 1

    # Find the list for this key, creating it the first time, then append. O(1)
    def _add_to_index(self, table, key, song):
        songs = table.get(key)
        if songs == None:
            songs = DoublyLinkedList()
            table.insert(key, songs)
        songs.append(song)

    # Both searches return a DoublyLinkedList (empty if nothing matched)
    def search_by_title(self, title):
        songs = self.title_index.get(normalize(title))
        return songs if songs != None else DoublyLinkedList()

    def search_by_artist(self, artist):
        songs = self.artist_index.get(normalize(artist))
        return songs if songs != None else DoublyLinkedList()

    # Read songs from a CSV file with the columns:
    # title,artist,album,duration_seconds,play_count
    def load_csv(self, path):
        with open(path, newline="", encoding="utf-8") as file:
            for row in csv.DictReader(file):
                self.add_song(Song(row["title"], row["artist"], row["album"],
                                   row["duration_seconds"], row["play_count"]))
        return self.song_count
