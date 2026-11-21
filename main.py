# =============================================================================
# main.py
# Smart Playlist - Milestone 2
# Menu-driven console program that ties the data structures together:
#   MusicCatalog  -> two HASH TABLES (search by title / by artist)
#   PlaybackQueue -> DOUBLY LINKED LIST (queue, next / previous track)
#
# Run:  python main.py            (uses songs.csv in this folder)
#       python main.py other.csv  (uses another catalog file)
# =============================================================================
import os
import sys

from MusicCatalog import MusicCatalog
from PlaybackQueue import PlaybackQueue

MENU = """
========== SMART PLAYLIST ==========
 1. Search by title
 2. Search by artist
 3. Add song to end of queue
 4. Play next (after current song)
 5. Show queue
 6. Next track
 7. Previous track
 8. Remove song from queue
 9. Now playing
 0. Quit
===================================="""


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
        print(f"  {number}. {song}  [album: {song.album}, plays: {song.play_count}]")
        number += 1


def choose_song(catalog):
    """Ask for a title; if several songs share it, ask which one."""
    title = ask("Song title: ")
    if not title:
        return None
    matches = catalog.search_by_title(title)
    if matches.is_empty():
        print(f"  No song titled '{title}' in the catalog.")
        return None
    if matches.get_length() == 1:
        return matches.head.data
    print(f"  {matches.get_length()} songs are titled '{title}':")
    print_songs(matches)
    choice = ask("Pick a number: ")
    if choice and choice.isdigit() and 1 <= int(choice) <= matches.get_length():
        node = matches.head
        for _ in range(int(choice) - 1):
            node = node.next
        return node.data
    print("  Invalid choice.")
    return None


def main():
    folder = os.path.dirname(os.path.abspath(__file__))
    csv_path = sys.argv[1] if len(sys.argv) > 1 else os.path.join(folder, "songs.csv")

    catalog = MusicCatalog()
    count = catalog.load_csv(csv_path)
    print(f"Loaded {count} songs into the catalog hash tables.")
    queue = PlaybackQueue()

    while True:
        print(MENU)
        choice = ask("Choose an option: ")
        if choice is None or choice == "0":
            print("Goodbye!")
            break

        elif choice == "1":
            title = ask("Title to search: ")
            matches = catalog.search_by_title(title or "")
            if matches.is_empty():
                print("  No matches.")
            else:
                print_songs(matches)

        elif choice == "2":
            artist = ask("Artist to search: ")
            matches = catalog.search_by_artist(artist or "")
            if matches.is_empty():
                print("  No matches.")
            else:
                print_songs(matches)

        elif choice == "3":
            song = choose_song(catalog)
            if song:
                queue.add(song)
                print(f"  Added to end of queue: {song}")

        elif choice == "4":
            song = choose_song(catalog)
            if song:
                queue.play_next(song)
                print(f"  Will play next: {song}")

        elif choice == "5":
            print(f"Queue ({queue.get_length()} songs):")
            queue.display()

        elif choice == "6":
            song = queue.next_track()
            if song:
                print(f"  Now playing: {song}  (plays: {song.play_count})")
            elif queue.is_empty():
                print("  The queue is empty.")
            else:
                print("  Already at the end of the queue.")

        elif choice == "7":
            song = queue.previous_track()
            if song:
                print(f"  Now playing: {song}  (plays: {song.play_count})")
            else:
                print("  Already at the start of the queue.")

        elif choice == "8":
            queue.display()
            position = ask("Position to remove: ")
            song = queue.remove_at(int(position)) if position and position.isdigit() else None
            if song:
                print(f"  Removed: {song}")
            else:
                print("  Invalid position.")

        elif choice == "9":
            song = queue.now_playing()
            print(f"  Now playing: {song}" if song else "  Nothing is playing yet.")

        else:
            print("  Please choose a number from the menu.")


if __name__ == "__main__":
    main()
