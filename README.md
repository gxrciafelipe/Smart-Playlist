# Smart Playlist

A console music player simulation built for a Data Structures term project.
It searches a song catalog, manages a playback queue with next and previous
track and a shuffle mode, ranks the most-played songs as they are played,
keeps a recently played history, and saves play counts between runs.
No audio is played: "playing" a song makes it the current track and adds one
to its play count.

Every data structure is written from scratch behind an abstract data type
(ADT). Python's `dict`, `collections.deque` and `heapq` are not used.

## Run it

Requires Python 3.8 or later. No packages to install.

```
python main.py              # start the program (uses songs.csv)
python main.py my_songs.csv # another catalog with the same columns
python -m unittest -v       # run the 44 unit tests
python benchmark.py         # time each structure against its alternative
```

The CSV columns are `title,artist,album,duration_seconds,play_count`.
Rows with a blank title or artist, or a bad number, are skipped with a message.
Saving (menu option 14, or answering `y` when quitting) writes the new play
counts back into the same file. Keep a copy of `songs.csv` if you want to
start again from the original counts.

## Data structures

| Structure | Files | Used for | Key costs |
| --- | --- | --- | --- |
| Hash table (separate chaining) | `HashTable.py`, `MapADT.py` | Search by title and by artist; heap position map | O(1) average lookup |
| Doubly linked list | `DoublyLinkedList.py`, `DoublyLinkedNode.py`, `ListADT.py` | Songs under one title or artist | O(1) insert/remove at a node |
| Playback queue (doubly linked list) | `PlaybackQueue.py` | Listening queue with next / previous | O(1) next, previous, play next |
| Binary max-heap | `MaxHeap.py`, `PriorityQueueADT.py` | Most-played ranking | O(log n) per play |
| Stack (singly linked) | `LinkedStack.py`, `StackADT.py` | Recently played history | O(1) per play |

How they connect: each `Song` object is created once and shared by every
structure. Playing a song from the queue raises its play count, calls
`MaxHeap.increase_key` so the ranking is always current, and pushes the
song onto the history stack. Shuffle mode reorders only the songs after
the current one in the queue.

## Other files

| File | What it is |
| --- | --- |
| `Song.py`, `MusicCatalog.py` | Song record; catalog built from two hash tables |
| `main.py` | Menu program |
| `songs.csv` | 49-song sample catalog |
| `test_structures.py` | Unit tests |
| `sample_run.txt` | Full example run |
| `benchmark.py`, `benchmark_results.txt` | Timing against simpler alternatives |

## Project status

- [x] Milestone 1: proposal and data structure plan
- [x] Milestone 2: hash table catalog and doubly linked list queue
- [x] Milestone 3: max-heap ranking, partial search, input checks, benchmark
- [x] Stretch goals: shuffle mode, recently played history (stack), saving play counts
