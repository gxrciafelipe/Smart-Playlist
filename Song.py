# =============================================================================
# Song.py
# The record stored by every data structure in Smart Playlist.
#
# Each song exists ONCE in memory. The hash tables and the playback queue all
# hold references to the same Song object, so when play() raises play_count,
# every structure sees the new count right away.
#
# Song does not define __eq__, so `==` compares identity (is it the same
# object?). That way two different songs that share a title are never mixed up.
#
# song_id is a unique number given by MusicCatalog when the song is loaded.
# The max-heap's position map uses it as its key.
# =============================================================================


class Song:
    def __init__(self, title, artist, album, duration_seconds, play_count=0, song_id=None):
        self.song_id = song_id
        self.title = title
        self.artist = artist
        self.album = album
        self.duration_seconds = int(duration_seconds)
        self.play_count = int(play_count)

    def play(self):
        self.play_count += 1

    def duration_text(self):
        minutes, seconds = divmod(self.duration_seconds, 60)
        return f"{minutes}:{seconds:02d}"

    def __str__(self):
        return f"{self.title} - {self.artist} ({self.duration_text()})"
