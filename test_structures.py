# =============================================================================
# test_structures.py
# Unit tests for each data structure. Run with:  python -m unittest -v
# =============================================================================
import os
import unittest

from DoublyLinkedList import DoublyLinkedList
from HashTable import HashTable
from ListADT import ListADT
from MusicCatalog import MusicCatalog
from PlaybackQueue import PlaybackQueue
from Song import Song


def song(title, artist="Artist"):
    return Song(title, artist, "Album", 200)


class TestDoublyLinkedList(unittest.TestCase):
    def test_append_prepend_and_length(self):
        dll = DoublyLinkedList()
        self.assertTrue(dll.is_empty())
        dll.append(2)
        dll.append(3)
        dll.prepend(1)
        self.assertEqual(list(dll), [1, 2, 3])
        self.assertEqual(dll.get_length(), 3)
        self.assertEqual(dll.head.data, 1)
        self.assertEqual(dll.tail.data, 3)

    def test_insert_after_and_remove(self):
        dll = DoublyLinkedList()
        for n in [1, 3]:
            dll.append(n)
        self.assertTrue(dll.insert_after(1, 2))
        self.assertFalse(dll.insert_after(99, 5))
        self.assertEqual(list(dll), [1, 2, 3])
        self.assertTrue(dll.remove(1))        # remove head
        self.assertTrue(dll.remove(3))        # remove tail
        self.assertEqual(list(dll), [2])
        self.assertEqual(dll.head, dll.tail)
        self.assertFalse(dll.remove(42))
        self.assertTrue(dll.remove(2))
        self.assertTrue(dll.is_empty())
        self.assertEqual(dll.get_length(), 0)

    def test_backward_links(self):
        dll = DoublyLinkedList()
        for n in [1, 2, 3]:
            dll.append(n)
        backward = []
        node = dll.tail
        while node is not None:
            backward.append(node.data)
            node = node.previous
        self.assertEqual(backward, [3, 2, 1])

    def test_sort(self):
        dll = DoublyLinkedList()
        for n in [5, 1, 4, 2, 3]:
            dll.append(n)
        dll.sort()
        self.assertEqual(list(dll), [1, 2, 3, 4, 5])
        dll.sort(key=lambda n: -n)
        self.assertEqual(list(dll), [5, 4, 3, 2, 1])

    def test_adt_cannot_be_created(self):
        with self.assertRaises(TypeError):
            ListADT()


class TestHashTable(unittest.TestCase):
    def test_insert_get_replace_remove(self):
        table = HashTable()
        table.insert("queen", 1)
        table.insert("adele", 2)
        self.assertEqual(table.get("queen"), 1)
        self.assertIsNone(table.get("nobody"))
        table.insert("queen", 10)              # replace, size unchanged
        self.assertEqual(table.get("queen"), 10)
        self.assertEqual(table.get_size(), 2)
        self.assertTrue(table.remove("queen"))
        self.assertFalse(table.contains("queen"))
        self.assertFalse(table.remove("queen"))
        self.assertEqual(table.get_size(), 1)

    def test_collisions_share_a_bucket(self):
        table = HashTable(initial_capacity=1000)
        table.capacity = 1          # force every key into one bucket
        table.buckets = [None]
        for i in range(5):
            table.MAX_LOAD_FACTOR = 100       # stop resizing for this test
            table.insert(f"key{i}", i)
        for i in range(5):
            self.assertEqual(table.get(f"key{i}"), i)
        self.assertTrue(table.remove("key2"))
        self.assertIsNone(table.get("key2"))
        self.assertEqual(table.get("key4"), 4)

    def test_resize_keeps_every_item(self):
        table = HashTable(initial_capacity=3)
        for i in range(100):
            table.insert(f"song {i}", i)
        self.assertGreater(table.capacity, 3)
        self.assertLessEqual(table.load_factor(), HashTable.MAX_LOAD_FACTOR)
        for i in range(100):
            self.assertEqual(table.get(f"song {i}"), i)
        self.assertEqual(len(list(table.keys())), 100)


class TestMusicCatalog(unittest.TestCase):
    def setUp(self):
        self.catalog = MusicCatalog()
        path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "songs.csv")
        self.count = self.catalog.load_csv(path)

    def test_loads_all_songs(self):
        self.assertEqual(self.count, 49)

    def test_title_search_ignores_case_and_spaces(self):
        matches = self.catalog.search_by_title("  billie   JEAN ")
        self.assertEqual(matches.get_length(), 1)
        self.assertEqual(matches.head.data.artist, "Michael Jackson")

    def test_duplicate_titles(self):
        artists = [s.artist for s in self.catalog.search_by_title("Hello")]
        self.assertEqual(sorted(artists), ["Adele", "Lionel Richie"])

    def test_artist_search(self):
        titles = [s.title for s in self.catalog.search_by_artist("queen")]
        self.assertEqual(len(titles), 3)
        self.assertIn("Bohemian Rhapsody", titles)

    def test_no_match(self):
        self.assertTrue(self.catalog.search_by_title("Not A Song").is_empty())

    def test_song_shared_between_tables(self):
        by_title = self.catalog.search_by_title("Yellow").head.data
        by_artist = [s for s in self.catalog.search_by_artist("Coldplay")
                     if s.title == "Yellow"][0]
        self.assertIs(by_title, by_artist)


class TestPlaybackQueue(unittest.TestCase):
    def setUp(self):
        self.a, self.b, self.c = song("A"), song("B"), song("C")
        self.queue = PlaybackQueue()
        for s in [self.a, self.b, self.c]:
            self.queue.add(s)

    def test_next_and_previous(self):
        self.assertIsNone(self.queue.now_playing())
        self.assertIs(self.queue.next_track(), self.a)
        self.assertIs(self.queue.next_track(), self.b)
        self.assertIs(self.queue.previous_track(), self.a)
        self.assertIsNone(self.queue.previous_track())    # at start
        self.queue.next_track()
        self.queue.next_track()
        self.assertIsNone(self.queue.next_track())        # at end
        self.assertIs(self.queue.now_playing(), self.c)

    def test_play_counts_go_up(self):
        self.queue.next_track()
        self.queue.next_track()
        self.queue.previous_track()
        self.assertEqual(self.a.play_count, 2)
        self.assertEqual(self.b.play_count, 1)

    def test_play_next_inserts_after_current(self):
        d = song("D")
        self.queue.next_track()                 # playing A
        self.queue.play_next(d)
        self.assertEqual([s.title for s in self.queue], ["A", "D", "B", "C"])
        self.assertIs(self.queue.next_track(), d)

    def test_play_next_with_nothing_playing(self):
        d = song("D")
        self.queue.play_next(d)
        self.assertIs(self.queue.next_track(), d)

    def test_remove_current_song(self):
        self.queue.next_track()
        self.queue.next_track()                 # playing B
        self.assertIs(self.queue.remove_at(2), self.b)
        self.assertIs(self.queue.now_playing(), self.a)
        self.assertIs(self.queue.next_track(), self.c)

    def test_remove_duplicate_by_position(self):
        self.queue.add(self.a)                  # A queued twice
        self.assertIs(self.queue.remove_at(4), self.a)
        self.assertEqual([s.title for s in self.queue], ["A", "B", "C"])
        self.assertIsNone(self.queue.remove_at(9))


if __name__ == "__main__":
    unittest.main()
