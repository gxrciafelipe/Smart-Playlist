# =============================================================================
# main.py
# Smart Playlist - Final Project (Milestone 3)
# Menu-driven console program that ties the data structures together:
#   MusicCatalog  -> two HASH TABLES (search by title / by artist)
#   PlaybackQueue -> DOUBLY LINKED LIST (queue, next / previous track)
#   MaxHeap       -> BINARY MAX-HEAP (most-played songs)
#   LinkedStack   -> STACK (recently played history)
#
# How the pieces connect: every Song object is created once and shared.
# Playing a song from the queue raises its play count and calls on_play(),
# which updates the heap ranking and pushes the song onto the history stack.
# Play counts can be saved back to the CSV file (option 14, or when quitting).
#
# Run:  python main.py            (uses songs.csv in this folder)
#       python main.py other.csv  (uses another catalog file)
# =============================================================================
import os
import sys

from LinkedStack import LinkedStack
from MaxHeap import MaxHeap
from MusicCatalog import MusicCatalog
from PlaybackQueue import PlaybackQueue

MENU = """
============== SMART PLAYLIST ==============
 1. Search by title      8. Remove from queue
 2. Search by artist     9. Now playing
 3. Add to queue        10. Top N most played
 4. Play next           11. Catalog stats
 5. Show queue          12. Recently played
 6. Next track          13. Shuffle on/off
 7. Previous track      14. Save play counts
                         0. Quit
============================================"""


def ask(prompt):
    """Read one line. When input comes from a file, echo it so a saved
    sample run shows what was typed. Returns None at end of input."""
    try:
        line = input(prompt)
    except EOFError:
        print()
        return None
    if not sys.stdin.isatty():
        print(line)
    return line.strip()


def print_songs(songs):
    number = 1
    for song in songs:
        print(f"  {number:>2}. {song}  [album: {song.album}, plays: {song.play_count}]")
        number += 1


def song_at(songs, number):
    """Return the song at a 1-based position in a DoublyLinkedList."""
    node = songs.head
    for _ in range(number - 1):
        node = node.next
    return node.data


def search(catalog, text, exact_search):
    """Exact hash table lookup first (O(1) average). If that finds nothing,
    fall back to a partial-match scan (O(n)) and say so."""
    matches = exact_search(text)
    if matches.is_empty():
        matches = catalog.search_partial(text)
        if not matches.is_empty():
            print(f"  No exact match. Songs containing '{text}':")
    return matches


def choose_song(catalog):
    """Ask for a title; if more than one song matches, ask which one."""
    title = ask("Song title: ")
    if not title:
        return None
    matches = search(catalog, title, catalog.search_by_title)
    if matches.is_empty():
        print(f"  No song matching '{title}' in the catalog.")
        return None
    if matches.get_length() == 1:
        return matches.head.data
    print_songs(matches)
    choice = ask("Pick a number: ")
    if choice and choice.isdigit() and 1 <= int(choice) <= matches.get_length():
        return song_at(matches, int(choice))
    print("  Invalid choice.")
    return None


def save(catalog, csv_path, state):
    try:
        count = catalog.save_csv(csv_path)
    except OSError as error:
        print(f"  Could not save: {error}")
        return
    state["unsaved_plays"] = 0
    print(f"  Saved play counts for {count} songs to {os.path.basename(csv_path)}.")
    if not catalog.skipped_rows.is_empty():
        print(f"  Note: {catalog.skipped_rows.get_length()} bad row(s) skipped at load "
              "were not written back.")


def show_stats(catalog, ranking, queue):
    print(f"  Songs in catalog: {catalog.song_count}")
    for name, table in [("Title", catalog.title_index), ("Artist", catalog.artist_index)]:
        print(f"  {name} hash table: {table.get_size()} keys, {table.capacity} buckets, "
              f"load factor {table.load_factor():.2f}, longest chain {table.longest_chain()}")
    top = ranking.peek_max()
    print(f"  Max-heap: {ranking.get_size()} songs, top = {top.title} ({top.play_count} plays)"
          if top else "  Max-heap: empty")
    print(f"  Queue: {queue.get_length()} songs")


def main():
    folder = os.path.dirname(os.path.abspath(__file__))
    csv_path = sys.argv[1] if len(sys.argv) > 1 else os.path.join(folder, "songs.csv")

    # ---- HASH TABLES: load the catalog ----
    catalog = MusicCatalog()
    try:
        count = catalog.load_csv(csv_path)
    except FileNotFoundError:
        print(f"Could not find the catalog file: {csv_path}")
        return
    except ValueError as error:
        print(f"Could not read {csv_path}: {error}")
        return
    print(f"Loaded {count} songs into the catalog hash tables.")
    for message in catalog.skipped_rows:
        print(f"  Skipped {message}")

    # ---- MAX-HEAP: rank every song by play count (O(n) heapify) ----
    ranking = MaxHeap()
    ranking.build_from(catalog.all_songs())

    # ---- STACK: recently played history (newest on top) ----
    history = LinkedStack()
    state = {"unsaved_plays": 0}

    # Runs every time the queue plays a song
    def on_play(song):
        ranking.increase_key(song)    # heap: O(log n)
        history.push(song)            # stack: O(1)
        state["unsaved_plays"] += 1

    # ---- DOUBLY LINKED LIST: the playback queue, wired to on_play ----
    queue = PlaybackQueue(on_play=on_play)

    while True:
        print(MENU)
        choice = ask("Choose an option: ")
        if choice is None or choice == "0":
            if state["unsaved_plays"] > 0 and choice is not None:
                answer = ask(f"Save {state['unsaved_plays']} new play(s) before quitting? (y/n): ")
                if answer and answer.lower().startswith("y"):
                    save(catalog, csv_path, state)
            print("Goodbye!")
            break

        elif choice == "1":
            title = ask("Title to search: ") or ""
            matches = search(catalog, title, catalog.search_by_title)
            if matches.is_empty():
                print("  No matches.")
            else:
                print_songs(matches)

        elif choice == "2":
            artist = ask("Artist to search: ") or ""
            matches = search(catalog, artist, catalog.search_by_artist)
            if matches.is_empty():
                print("  No matches.")
            else:
                print_songs(matches)

        elif choice == "3":
            song = choose_song(catalog)
            if song:
                queue.add(song)
                where = "a random upcoming spot" if queue.shuffle_on else "end of queue"
                print(f"  Added to {where}: {song}")

        elif choice == "4":
            song = choose_song(catalog)
            if song:
                queue.play_next(song)
                print(f"  Will play next: {song}")

        elif choice == "5":
            mode = ", shuffle on" if queue.shuffle_on else ""
            print(f"Queue ({queue.get_length()} songs{mode}):")
            queue.display()

        elif choice == "6":
            song = queue.next_track()
            if song:
                print(f"  Now playing: {song}  (plays: {song.play_count})")
            elif queue.is_empty():
                print("  The queue is empty. Add songs with option 3.")
            else:
                print("  Already at the end of the queue.")

        elif choice == "7":
            song = queue.previous_track()
            if song:
                print(f"  Now playing: {song}  (plays: {song.play_count})")
            else:
                print("  Already at the start of the queue.")

        elif choice == "8":
            if queue.is_empty():
                print("  The queue is empty.")
                continue
            queue.display()
            position = ask("Position to remove: ")
            was_playing = queue.now_playing()
            song = queue.remove_at(int(position)) if position and position.isdigit() else None
            if not song:
                print("  Invalid position.")
            elif song is was_playing:
                up_next = queue.up_next()
                print(f"  Removed the song that was playing: {song}")
                print(f"  Next track will play: {up_next}" if up_next
                      else "  No more songs after it in the queue.")
            else:
                print(f"  Removed: {song}")

        elif choice == "9":
            song = queue.now_playing()
            print(f"  Now playing: {song}" if song else "  Nothing is playing yet.")

        elif choice == "10":
            answer = ask("How many songs? ")
            if not answer or not answer.isdigit() or int(answer) < 1:
                print("  Please enter a positive whole number.")
                continue
            top = ranking.top_n(int(answer))
            print(f"Top {top.get_length()} most played:")
            number = 1
            for song in top:
                print(f"  {number:>2}. {song.play_count:>3} plays  {song.title} - {song.artist}")
                number += 1

        elif choice == "11":
            show_stats(catalog, ranking, queue)
            print(f"  History stack: {history.get_size()} plays this session")

        elif choice == "12":
            if history.is_empty():
                print("  Nothing played yet this session.")
                continue
            print(f"Recently played (newest first, {history.get_size()} plays this session):")
            number = 1
            for song in history.items_from_top(10):
                print(f"  {number:>2}. {song.title} - {song.artist}")
                number += 1

        elif choice == "13":
            queue.set_shuffle(not queue.shuffle_on)
            if queue.shuffle_on:
                print(f"  Shuffle ON: {queue.count_upcoming()} upcoming song(s) shuffled. "
                      "New songs will go to a random spot.")
            else:
                print("  Shuffle OFF: the queue keeps its current order.")

        elif choice == "14":
            save(catalog, csv_path, state)

        else:
            print("  Please choose a number from the menu.")


if __name__ == "__main__":
    main()
