# Smart Playlist

A console music player simulation built for a Data Structures term project.
It searches a song catalog, manages a playback queue, and (in Milestone 3)
ranks the most-played songs. No audio is played: "playing" a song makes it
the current track and adds one to its play count.

Every data structure is written from scratch as an abstract data type (ADT).
Python's `dict`, `collections.deque` and `heapq` are not used.

## Data structures

| Structure | File | Used for | Key costs |
| --- | --- | --- | --- |
| Hash table (separate chaining) | `HashTable.py` | Catalog search by title and by artist | O(1) average lookup |
| Doubly linked list | `DoublyLinkedList.py` | Songs under one title or artist | O(1) insert/remove at a node |
| Playback queue | `PlaybackQueue.py` | Listening queue with next / previous | O(1) next, previous, play next |
| Max-heap *(Milestone 3)* | — | Most-played songs | O(log n) per play |

ADTs: `ListADT.py`, `MapADT.py`.

## Run it

Requires Python 3.8 or later. No packages to install.

```
python main.py              # uses songs.csv
python main.py my_songs.csv # another catalog with the same columns
python -m unittest -v       # run the 20 unit tests
```

The CSV columns are `title,artist,album,duration_seconds,play_count`.

## Project status

- [x] Milestone 1: proposal and data structure plan
- [x] Milestone 2: hash table catalog and doubly linked list queue
- [ ] Milestone 3: max-heap ranking, full integration and testing
