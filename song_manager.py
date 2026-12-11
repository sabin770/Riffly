"""
SongManager - Manages built-in songs and user-imported tabs
"""

from Fun.Riffly.tab_parser import TabParser


class SongManager:
    """
    Provides access to built-in songs and handles file import.
    Built-in songs include common chord progressions and famous riffs.
    """

    def __init__(self):
        self.parser = TabParser()
        self.builtin_songs = self._build_library()
        self.user_songs = {}

    def get_all_songs(self):
        """Returns dict of all songs (built-in + user)"""
        all_songs = {}
        all_songs.update(self.builtin_songs)
        all_songs.update(self.user_songs)
        return all_songs

    def get_song(self, key):
        return self.builtin_songs.get(key) or self.user_songs.get(key)

    def load_file(self, filepath):
        """Load a tab file and add to user songs"""
        song = self.parser.parse_file(filepath)
        key = song["title"]
        self.user_songs[key] = song
        return key, song

    def get_categories(self):
        return ["Beginner", "Intermediate", "Chord Practice", "Classic Riffs", "User Songs"]

    def _build_library(self):
        songs = {}

        # ── BEGINNER CHORD PROGRESSIONS ──
        songs["Am-F-C-G (Pop Progression)"] = self.parser.create_chord_progression(
            ["Am", "F", "C", "G"], bpm=80, beats_per_chord=4
        )
        songs["Am-F-C-G (Pop Progression)"]["category"] = "Beginner"
        songs["Am-F-C-G (Pop Progression)"]["difficulty"] = 1

        songs["G-Em-C-D (Classic Rock)"] = self.parser.create_chord_progression(
            ["G", "Em", "C", "D"], bpm=90, beats_per_chord=4
        )
        songs["G-Em-C-D (Classic Rock)"]["category"] = "Beginner"
        songs["G-Em-C-D (Classic Rock)"]["difficulty"] = 1

        songs["C-Am-F-G (50s Progression)"] = self.parser.create_chord_progression(
            ["C", "Am", "F", "G"], bpm=100, beats_per_chord=4
        )
        songs["C-Am-F-G (50s Progression)"]["category"] = "Beginner"
        songs["C-Am-F-G (50s Progression)"]["difficulty"] = 1

        songs["E-A-D-A (Blues Shuffle)"] = self.parser.create_chord_progression(
            ["E", "A", "D", "A", "E", "B7", "E", "E"], bpm=100, beats_per_chord=4
        )
        songs["E-A-D-A (Blues Shuffle)"]["category"] = "Beginner"
        songs["E-A-D-A (Blues Shuffle)"]["difficulty"] = 1

        # ── CHORD PRACTICE ──
        songs["All Open Chords (E A D G C Em Am Dm)"] = self.parser.create_chord_progression(
            ["E", "A", "D", "G", "C", "Em", "Am", "Dm"], bpm=60, beats_per_chord=4
        )
        songs["All Open Chords (E A D G C Em Am Dm)"]["category"] = "Chord Practice"
        songs["All Open Chords (E A D G C Em Am Dm)"]["difficulty"] = 1

        songs["Barre Chords (F Bb Bm F#m)"] = self.parser.create_chord_progression(
            ["F", "Bb", "Bm", "F#m", "C#m", "G#m"], bpm=60, beats_per_chord=4
        )
        songs["Barre Chords (F Bb Bm F#m)"]["category"] = "Chord Practice"
        songs["Barre Chords (F Bb Bm F#m)"]["difficulty"] = 3

        songs["Power Chords (E5 A5 D5 G5)"] = self.parser.create_chord_progression(
            ["E5", "A5", "D5", "G5", "A5", "E5"], bpm=120, beats_per_chord=2
        )
        songs["Power Chords (E5 A5 D5 G5)"]["category"] = "Chord Practice"
        songs["Power Chords (E5 A5 D5 G5)"]["difficulty"] = 2

        # ── CLASSIC RIFFS (text tabs) ──
        songs["Smoke on the Water (Main Riff)"] = self._smoke_on_water()
        songs["Smoke on the Water (Main Riff)"]["category"] = "Classic Riffs"
        songs["Smoke on the Water (Main Riff)"]["difficulty"] = 2

        songs["Seven Nation Army (Bass Riff)"] = self._seven_nation_army()
        songs["Seven Nation Army (Bass Riff)"]["category"] = "Classic Riffs"
        songs["Seven Nation Army (Bass Riff)"]["difficulty"] = 2

        songs["Iron Man (Intro Riff)"] = self._iron_man()
        songs["Iron Man (Intro Riff)"]["category"] = "Classic Riffs"
        songs["Iron Man (Intro Riff)"]["difficulty"] = 2

        songs["Wonderful Tonight (Intro)"] = self.parser.create_chord_progression(
            ["G", "D", "C", "D", "G", "D", "C", "D"], bpm=96, beats_per_chord=4
        )
        songs["Wonderful Tonight (Intro)"]["category"] = "Classic Riffs"
        songs["Wonderful Tonight (Intro)"]["difficulty"] = 1

        songs["Hotel California (Intro)"] = self.parser.create_chord_progression(
            ["Bm", "F#m", "A", "E", "G", "D", "Em", "F#m"], bpm=74, beats_per_chord=4
        )
        songs["Hotel California (Intro)"]["category"] = "Classic Riffs"
        songs["Hotel California (Intro)"]["difficulty"] = 3

        return songs

    def _smoke_on_water(self):
        """Smoke on the Water main riff as tab"""
        tab_text = """
Title: Smoke on the Water
Artist: Deep Purple
BPM: 112

e|-------------------------------------|
B|-------------------------------------|
G|-0--3--5---0--3-6-5---0--3--5-3------|
D|-0--3--5---0--3-6-5---0--3--5-3------|
A|-------------------------------------|
E|-------------------------------------|
"""
        song = self.parser.parse_text(tab_text, title="Smoke on the Water (Main Riff)")
        song["artist"] = "Deep Purple"
        song["bpm"] = 112
        return song

    def _seven_nation_army(self):
        """Seven Nation Army intro riff"""
        tab_text = """
Title: Seven Nation Army
Artist: The White Stripes
BPM: 124

e|----------------------------------------|
B|----------------------------------------|
G|----------------------------------------|
D|----------------------------------------|
A|-7--7-10-7--5--3--2---------------------|
E|----------------------------------------|
"""
        song = self.parser.parse_text(tab_text, title="Seven Nation Army (Bass Riff)")
        song["artist"] = "The White Stripes"
        song["bpm"] = 124
        return song

    def _iron_man(self):
        """Iron Man intro riff"""
        tab_text = """
Title: Iron Man
Artist: Black Sabbath
BPM: 75

e|------------------------------|
B|------------------------------|
G|------------------------------|
D|---5-7-7-7-5-5-7-7-0-0-3-4---|
A|---5-7-7-7-5-5-7-7-0-0-3-4---|
E|---3-5-5-5-3-3-5-5-0-0-1-2---|
"""
        song = self.parser.parse_text(tab_text, title="Iron Man (Intro Riff)")
        song["artist"] = "Black Sabbath"
        song["bpm"] = 75
        return song
