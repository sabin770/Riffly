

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

    def parse_text(self, text, title="Unknown"):
        """
        Parse plain text tab format.
        Looks for lines like:
          e|--0--2--3--|
          B|--0--1--2--|
          G|--0--0--0--|
          D|--2--2--0--|
          A|--2--0--2--|
          E|--0--------|
        """
        lines = text.split("\n")
        song = {
            "title": title,
            "artist": "",
            "bpm": 120,
            "tuning": ["E2", "A2", "D3", "G3", "B3", "E4"],
            "notes": [],
            "measures": 0,
            "source": "text",
        }

        # Try to find title/artist in header
        for line in lines[:10]:
            if line.lower().startswith("title:") or line.lower().startswith("song:"):
                song["title"] = line.split(":", 1)[1].strip()
            elif line.lower().startswith("artist:") or line.lower().startswith("band:"):
                song["artist"] = line.split(":", 1)[1].strip()
            elif line.lower().startswith("bpm:") or line.lower().startswith("tempo:"):
                try:
                    song["bpm"] = int(re.findall(r"\d+", line)[0])
                except Exception:
                    pass

        # Find tab blocks: groups of 6 lines with string labels
        tab_blocks = self._find_tab_blocks(lines)
        beat_counter = 0.0

        for block in tab_blocks:
            events = self._parse_block(block)
            for ev in events:
                ev["beat"] = beat_counter
                beat_counter += ev["duration"]
                song["notes"].append(ev)

        song["measures"] = int(beat_counter / 4) + 1
        return song