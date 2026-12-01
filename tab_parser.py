

import re
import os


class TabParser:
    """
    Parses guitar tablature into a song data structure:
    {
      "title": str,
      "artist": str,
      "bpm": int,
      "tuning": list of 6 str,
      "notes": [  <- ordered list of events
        {
          "type": "chord" | "note" | "rest",
          "chord": str or None,         <- e.g. "Am"
          "strings": [(string_idx, fret), ...],  <- 0=low E
          "duration": float,            <- beats
          "beat": float,                <- beat position
          "label": str,                 <- display text e.g. "Am" or "e--3--"
        }, ...
      ],
      "measures": int,
      "source": str,
    }
    """

    STRING_ORDER = ["e", "B", "G", "D", "A", "E"]  # high to low (tab display order)
    # Maps tab string index (0=high e) to guitar string index (0=low E, 5=high e)
    TAB_TO_GUITAR = {0: 5, 1: 4, 2: 3, 3: 2, 4: 1, 5: 0}

    def __init__(self):
        pass

    def parse_file(self, filepath):
        """Auto-detect format and parse file"""
        ext = os.path.splitext(filepath)[1].lower()
        if ext in [".gp", ".gp3", ".gp4", ".gp5", ".gpx"]:
            return self._parse_guitarpro(filepath)
        else:
            with open(filepath, "r", encoding="utf-8", errors="ignore") as f:
                text = f.read()
            return self.parse_text(text, title=os.path.basename(filepath))


        """
        Create a song from a list of chord names.
        e.g. create_chord_progression(["Am", "F", "C", "G"])
        """
        song = {
            "title": " - ".join(chords[:4]) + "...",
            "artist": "",
            "bpm": bpm,
            "tuning": ["E2", "A2", "D3", "G3", "B3", "E4"],
            "notes": [],
            "measures": len(chords),
            "source": "progression",
        }

        beat = 0.0
        for chord_name in chords:
            song["notes"].append({
                "type": "chord",
                "chord": chord_name,
                "strings": [],
                "duration": float(beats_per_chord),
                "beat": beat,
                "label": chord_name,
            })
            beat += beats_per_chord

        return song
