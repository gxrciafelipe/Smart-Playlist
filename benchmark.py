# =============================================================================
# benchmark.py
# Measures the structures used in Smart Playlist against the simpler
# alternative each one replaced, on a generated catalog of N songs.
# Run:  python benchmark.py          (N = 20,000)
#       python benchmark.py 50000
# Times vary by computer; the ratios are what matter.
# =============================================================================
import random
import sys
import time

from MaxHeap import MaxHeap
from MusicCatalog import MusicCatalog
from PlaybackQueue import PlaybackQueue
from Song import Song


def timed(function, repeats):
    start = time.perf_counter()
    for _ in range(repeats):
        function()
    return (time.perf_counter() - start) / repeats * 1_000_000   # microseconds


def main():
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 20_000
    rng = random.Random(42)
    songs = [Song(f"Song {i}", f"Artist {i % 2000}", "Album", 200,
                  rng.randint(0, 1000), song_id=i + 1) for i in range(n)]
    catalog = MusicCatalog()
    for s in songs:
        catalog.add_song(s)
    plain_list = list(songs)                 # the "no data structure" baseline
    targets = [f"Song {rng.randrange(n)}" for _ in range(200)]
    print(f"Catalog of {n:,} songs (times are averages per operation)\n")

    # 1. Find a song by exact title
    t_hash = timed(lambda: [catalog.search_by_title(t) for t in targets], 5) / len(targets)
    t_scan = timed(lambda: [[s for s in plain_list if s.title == t] for t in targets[:20]], 1) / 20
    print(f"Find by title     hash table: {t_hash:9.1f} us   list scan: {t_scan:9.1f} us"
          f"   ({t_scan / t_hash:,.0f}x faster)")

    # 2. Update the ranking after one play
    heap = MaxHeap()
    heap.build_from(songs)

    def heap_play():
        s = songs[rng.randrange(n)]
        s.play()
        heap.increase_key(s)

    def resort_play():
        s = songs[rng.randrange(n)]
        s.play()
        plain_list.sort(key=lambda x: -x.play_count)

    t_heap = timed(heap_play, 2000)
    t_sort = timed(resort_play, 20)
    print(f"Ranking update    max-heap:   {t_heap:9.1f} us   re-sort:   {t_sort:9.1f} us"
          f"   ({t_sort / t_heap:,.0f}x faster)")

    # 3. Top 10 report
    t_top = timed(lambda: heap.top_n(10), 50)
    t_sorted = timed(lambda: sorted(plain_list, key=lambda x: -x.play_count)[:10], 20)
    print(f"Top 10 report     max-heap:   {t_top:9.1f} us   sort all:  {t_sorted:9.1f} us"
          f"   ({t_sorted / t_top:,.1f}x faster)")

    # 4. Build the ranking from scratch
    t_build = timed(lambda: MaxHeap().build_from(songs), 3)

    def insert_each():
        h = MaxHeap()
        for s in songs:
            h.insert(s)

    t_insert = timed(insert_each, 3)
    print(f"Build ranking     heapify:    {t_build / 1000:9.1f} ms   n inserts: {t_insert / 1000:9.1f} ms"
          f"   ({t_insert / t_build:,.1f}x faster)")

    # 5. "Play next": insert after the current song, which is near the front
    #    of a long queue (the case where an array must shift the most items)
    queue = PlaybackQueue()
    for s in songs:
        queue.add(s)
    queue.next_track()                       # current = first song
    extra = songs[0]
    t_dll = timed(lambda: queue.play_next(extra), 5000)
    array_queue = list(songs)
    t_arr = timed(lambda: array_queue.insert(1, extra), 5000)
    print(f"Play next         linked list:{t_dll:9.2f} us   list insert:{t_arr:8.2f} us"
          f"   ({t_arr / t_dll:,.1f}x faster)")


if __name__ == "__main__":
    main()
