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
# Big-O:
#   search_by_title / search_by_artist (exact) ... O(1) average + O(k) to list
#                                                  the k matching songs
#   search_partial ("bohemian" finds "Bohemian Rhapsody") ... O(n): a hash
#       table cannot answer "contains this text", so every title is checked.
#   load_csv ..................................... O(n) for n rows
#   save_csv ..................................... O(n log n): sorts songs
#                                                  back into file order
# A plain list of songs would make EVERY search O(n).
# =============================================================================
import csv
import os

from DoublyLinkedList import DoublyLinkedList
from HashTable import HashTable
from Song import Song

REQUIRED_COLUMNS = ["title", "artist", "album", "duration_seconds", "play_count"]


def normalize(text):
    """Lowercase and collapse spaces so ' Billie  JEAN ' matches 'Billie Jean'."""
    return " ".join(text.lower().split())


class MusicCatalog:
    def __init__(self):
        self.title_index = HashTable()
        self.artist_index = HashTable()
        self.song_count = 0
        self.skipped_rows = DoublyLinkedList()   # messages about bad CSV rows

    def add_song(self, song):
        if song.song_id == None:
            song.song_id = self.song_count + 1   # unique id, used by the heap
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

    # Both exact searches return a DoublyLinkedList (empty if nothing matched)
    def search_by_title(self, title):
        songs = self.title_index.get(normalize(title))
        return songs if songs != None else DoublyLinkedList()

    def search_by_artist(self, artist):
        songs = self.artist_index.get(normalize(artist))
        return songs if songs != None else DoublyLinkedList()

    # Songs whose title or artist CONTAINS the text. O(n) scan of the catalog.
    def search_partial(self, text):
        text = normalize(text)
        matches = DoublyLinkedList()
        if text == "":
            return matches
        for song in self.all_songs():
            if text in normalize(song.title) or text in normalize(song.artist):
                matches.append(song)
        matches.sort(key=lambda s: (s.title.lower(), s.artist.lower()))
        return matches

    # Every song once, by walking the title table's lists. O(n + capacity)
    def all_songs(self):
        for songs in self.title_index.values():
            for song in songs:
                yield song

    # Read songs from a CSV file with the columns:
    # title,artist,album,duration_seconds,play_count
    # Bad rows (blank title/artist, or a non-number where a number belongs)
    # are skipped and recorded in skipped_rows instead of crashing.
    # Raises FileNotFoundError or ValueError (missing columns) for main.py.
    def load_csv(self, path):
        with open(path, newline="", encoding="utf-8") as file:
            reader = csv.DictReader(file)
            missing = [c for c in REQUIRED_COLUMNS
                       if reader.fieldnames == None or c not in reader.fieldnames]
            if missing:
                raise ValueError(f"CSV file is missing column(s): {', '.join(missing)}")
            line = 1
            for row in reader:
                line += 1
                title = (row["title"] or "").strip()
                artist = (row["artist"] or "").strip()
                if title == "" or artist == "":
                    self.skipped_rows.append(f"line {line}: missing title or artist")
                    continue
                try:
                    duration = int(row["duration_seconds"])
                    plays = int(row["play_count"] or 0)
                    if duration < 0 or plays < 0:
                        raise ValueError
                except (TypeError, ValueError):
                    self.skipped_rows.append(f"line {line}: bad number in '{title}'")
                    continue
                self.add_song(Song(title, artist, (row["album"] or "").strip(),
                                   duration, plays))
        return self.song_count

    # Write every song, with its current play count, back to a CSV file.
    # The hash tables hold songs in no particular order, so they are sorted
    # by song_id to keep the file in its original order.
    # Writes a temporary file first and then swaps it in, so a crash while
    # saving cannot leave a half-written catalog. Returns the songs written.
    def save_csv(self, path):
        songs = sorted(self.all_songs(), key=lambda s: s.song_id)
        temp_path = path + ".tmp"
        with open(temp_path, "w", newline="", encoding="utf-8") as file:
            writer = csv.writer(file, lineterminator="\n")  # keep the file's \n endings
            writer.writerow(REQUIRED_COLUMNS)
            for s in songs:
                writer.writerow([s.title, s.artist, s.album, s.duration_seconds, s.play_count])
        os.replace(temp_path, path)
        return len(songs)
