# =============================================================================
# test_structures.py
# Unit tests for each data structure. Run with:  python -m unittest -v
# =============================================================================
import os
import random
import tempfile
import unittest

from DoublyLinkedList import DoublyLinkedList
from HashTable import HashTable
from LinkedStack import LinkedStack
from ListADT import ListADT
from MaxHeap import MaxHeap
from StackADT import StackADT
from MusicCatalog import MusicCatalog
from PlaybackQueue import PlaybackQueue
from PriorityQueueADT import PriorityQueueADT
from Song import Song

_next_id = [0]


def song(title, artist="Artist", plays=0):
    _next_id[0] += 1
    return Song(title, artist, "Album", 200, plays, song_id=_next_id[0])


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

    def test_up_next(self):
        self.assertIs(self.queue.up_next(), self.a)
        self.queue.next_track()
        self.assertIs(self.queue.up_next(), self.b)
        self.queue.next_track()
        self.queue.next_track()
        self.assertIsNone(self.queue.up_next())

    def test_on_play_callback(self):
        played = []
        queue = PlaybackQueue(on_play=played.append)
        queue.add(self.a)
        queue.add(self.b)
        queue.next_track()
        queue.next_track()
        queue.previous_track()
        self.assertEqual(played, [self.a, self.b, self.a])


class TestMaxHeap(unittest.TestCase):
    def test_adt_cannot_be_created(self):
        with self.assertRaises(TypeError):
            PriorityQueueADT()

    def test_extracts_in_play_count_order(self):
        heap = MaxHeap()
        counts = [5, 1, 9, 3, 7, 2, 8]
        for n in counts:
            heap.insert(song(f"S{n}", plays=n))
            self.assertTrue(heap.is_valid())
        self.assertEqual(heap.peek_max().play_count, 9)
        out = []
        while not heap.is_empty():
            out.append(heap.extract_max().play_count)
            self.assertTrue(heap.is_valid())
        self.assertEqual(out, sorted(counts, reverse=True))
        self.assertIsNone(heap.extract_max())
        self.assertIsNone(heap.peek_max())

    def test_build_from_matches_inserts(self):
        rng = random.Random(1)
        songs = [song(f"T{i}", plays=rng.randint(0, 50)) for i in range(200)]
        heap = MaxHeap()
        heap.build_from(songs)
        self.assertTrue(heap.is_valid())
        self.assertEqual(heap.get_size(), 200)
        top = [s.play_count for s in heap.top_n(10)]
        self.assertEqual(top, sorted((s.play_count for s in songs), reverse=True)[:10])

    def test_increase_key_moves_song_up(self):
        low, mid, high = song("Low", plays=1), song("Mid", plays=5), song("High", plays=10)
        heap = MaxHeap()
        heap.build_from([low, mid, high])
        for _ in range(12):                     # Low is played 12 times
            low.play()
            heap.increase_key(low)
            self.assertTrue(heap.is_valid())
        self.assertIs(heap.peek_max(), low)
        self.assertEqual(heap.get_size(), 3)

    def test_ties_are_alphabetical(self):
        heap = MaxHeap()
        heap.build_from([song("Bravo", plays=4), song("Alpha", plays=4), song("Charlie", plays=4)])
        self.assertEqual([s.title for s in heap.top_n(3)], ["Alpha", "Bravo", "Charlie"])

    def test_top_n_leaves_heap_unchanged(self):
        heap = MaxHeap()
        heap.build_from([song(f"U{i}", plays=i) for i in range(20)])
        first = [s.title for s in heap.top_n(5)]
        self.assertEqual(heap.get_size(), 20)
        self.assertTrue(heap.is_valid())
        self.assertEqual([s.title for s in heap.top_n(5)], first)
        self.assertEqual(heap.top_n(100).get_length(), 20)   # asks for more than exist

    def test_random_plays_stay_valid(self):
        rng = random.Random(7)
        songs = [song(f"R{i}", plays=rng.randint(0, 20)) for i in range(100)]
        heap = MaxHeap()
        heap.build_from(songs)
        for _ in range(500):
            s = rng.choice(songs)
            s.play()
            heap.increase_key(s)
        self.assertTrue(heap.is_valid())
        best = max(songs, key=lambda s: (s.play_count, [-ord(c) for c in s.title.lower()]))
        self.assertEqual(heap.peek_max().play_count, best.play_count)

    def test_queue_updates_heap(self):
        a, b = song("A", plays=0), song("B", plays=3)
        heap = MaxHeap()
        heap.build_from([a, b])
        queue = PlaybackQueue(on_play=heap.increase_key)
        queue.add(a)
        queue.add(a)
        for _ in range(4):
            queue.next_track()
            queue.previous_track()      # the first one is at the start: no play
        self.assertEqual(a.play_count, 7)
        self.assertIs(heap.peek_max(), a)
        self.assertTrue(heap.is_valid())


class TestCatalogExtras(unittest.TestCase):
    def setUp(self):
        self.catalog = MusicCatalog()
        path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "songs.csv")
        self.catalog.load_csv(path)

    def test_partial_search(self):
        titles = [s.title for s in self.catalog.search_partial("bohemian")]
        self.assertEqual(titles, ["Bohemian Rhapsody"])
        by_artist = [s.title for s in self.catalog.search_partial("swift")]
        self.assertEqual(len(by_artist), 3)
        self.assertTrue(self.catalog.search_partial("").is_empty())

    def test_all_songs_once_with_unique_ids(self):
        ids = [s.song_id for s in self.catalog.all_songs()]
        self.assertEqual(len(ids), 49)
        self.assertEqual(len(set(ids)), 49)

    def _load_text(self, text):
        with tempfile.NamedTemporaryFile("w", suffix=".csv", delete=False,
                                         encoding="utf-8") as f:
            f.write(text)
            path = f.name
        try:
            catalog = MusicCatalog()
            return catalog, catalog.load_csv(path)
        finally:
            os.remove(path)

    def test_bad_rows_are_skipped(self):
        catalog, count = self._load_text(
            "title,artist,album,duration_seconds,play_count\n"
            "Good Song,Band,Album,200,3\n"
            ",No Title,Album,200,3\n"
            "Bad Number,Band,Album,abc,3\n"
            "Negative,Band,Album,200,-1\n")
        self.assertEqual(count, 1)
        self.assertEqual(catalog.skipped_rows.get_length(), 3)

    def test_missing_column_raises(self):
        with self.assertRaises(ValueError):
            self._load_text("title,artist\nA,B\n")

    def test_missing_file_raises(self):
        with self.assertRaises(FileNotFoundError):
            MusicCatalog().load_csv("does_not_exist.csv")

    def test_save_and_reload_keeps_counts_and_order(self):
        yellow = self.catalog.search_by_title("Yellow").head.data
        yellow.play()
        yellow.play()
        folder = tempfile.mkdtemp()
        path = os.path.join(folder, "saved.csv")
        try:
            self.assertEqual(self.catalog.save_csv(path), 49)
            self.assertFalse(os.path.exists(path + ".tmp"))
            reloaded = MusicCatalog()
            self.assertEqual(reloaded.load_csv(path), 49)
            self.assertEqual(reloaded.search_by_title("Yellow").head.data.play_count,
                             yellow.play_count)
            hello = [s.artist for s in reloaded.search_by_title("Hello")]
            self.assertEqual(sorted(hello), ["Adele", "Lionel Richie"])
            with open(path, encoding="utf-8") as f:
                lines = f.read().splitlines()
            original = os.path.join(os.path.dirname(os.path.abspath(__file__)), "songs.csv")
            with open(original, encoding="utf-8") as f:
                original_lines = f.read().splitlines()
            # Same songs in the same order; only Yellow's count changed
            self.assertEqual(len(lines), len(original_lines))
            self.assertEqual([l.split(",")[0] for l in lines[:5]],
                             [l.split(",")[0] for l in original_lines[:5]])
        finally:
            for name in os.listdir(folder):
                os.remove(os.path.join(folder, name))
            os.rmdir(folder)


class TestLinkedStack(unittest.TestCase):
    def test_adt_cannot_be_created(self):
        with self.assertRaises(TypeError):
            StackADT()

    def test_last_in_first_out(self):
        stack = LinkedStack()
        self.assertTrue(stack.is_empty())
        self.assertIsNone(stack.pop())
        self.assertIsNone(stack.peek())
        for n in [1, 2, 3]:
            stack.push(n)
        self.assertEqual(stack.get_size(), 3)
        self.assertEqual(stack.peek(), 3)
        self.assertEqual(list(stack.items_from_top(2)), [3, 2])
        self.assertEqual(stack.get_size(), 3)          # looking does not pop
        self.assertEqual([stack.pop(), stack.pop(), stack.pop()], [3, 2, 1])
        self.assertTrue(stack.is_empty())

    def test_items_from_top_more_than_size(self):
        stack = LinkedStack()
        stack.push("a")
        self.assertEqual(list(stack.items_from_top(10)), ["a"])


class TestShuffle(unittest.TestCase):
    def make_queue(self, seed=3):
        songs = [song(f"Q{i}") for i in range(10)]
        queue = PlaybackQueue(rng=random.Random(seed))
        for s in songs:
            queue.add(s)
        return queue, songs

    def test_shuffle_only_moves_upcoming_songs(self):
        queue, songs = self.make_queue()
        queue.next_track()
        queue.next_track()                       # playing Q1
        queue.set_shuffle(True)
        order = list(queue)
        self.assertEqual(order[:2], songs[:2])   # played songs stay put
        self.assertIs(queue.now_playing(), songs[1])
        self.assertCountEqual(order[2:], songs[2:])
        self.assertNotEqual(order[2:], songs[2:])
        self.assertEqual(queue.get_length(), 10)
        # links still work in both directions after shuffling
        backward = []
        node = queue.tail
        while node is not None:
            backward.append(node.data)
            node = node.previous
        self.assertEqual(backward, order[::-1])

    def test_shuffle_with_nothing_playing(self):
        queue, songs = self.make_queue()
        self.assertEqual(queue.shuffle_upcoming(), 10)
        self.assertCountEqual(list(queue), songs)

    def test_add_in_shuffle_mode_goes_after_current(self):
        queue, songs = self.make_queue(seed=11)
        queue.next_track()
        queue.set_shuffle(True)
        for i in range(20):
            new = song(f"N{i}")
            queue.add(new)
            titles = list(queue)
            self.assertIs(titles[0], songs[0])   # never before the current song
            self.assertIn(new, titles)
        self.assertEqual(queue.get_length(), 30)
        self.assertIs(queue.tail, queue.tail.previous.next)

    def test_shuffle_off_keeps_order(self):
        queue, _ = self.make_queue()
        queue.set_shuffle(True)
        order = list(queue)
        queue.set_shuffle(False)
        self.assertEqual(list(queue), order)
        extra = song("Last")
        queue.add(extra)
        self.assertIs(queue.tail.data, extra)

    def test_empty_queue_shuffle(self):
        queue = PlaybackQueue()
        queue.set_shuffle(True)
        self.assertTrue(queue.is_empty())
        queue.add(song("Only"))
        self.assertEqual(queue.get_length(), 1)


if __name__ == "__main__":
    unittest.main()
