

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

    def _find_tab_blocks(self, lines):
        """
        Find groups of 6 lines that look like tab staves.
        Returns list of (6-line lists).
        """
        blocks = []
        i = 0
        while i < len(lines):
            # Look for a line starting with e| or e:
            if re.match(r"^\s*e\s*[|\-:]", lines[i], re.IGNORECASE):
                block = []
                # Try to get all 6 strings starting from this line
                # Sometimes order is e B G D A E or reversed
                for j in range(6):
                    if i + j < len(lines):
                        block.append(lines[i + j])
                if len(block) == 6:
                    # Validate: all 6 lines have similar format
                    if all(re.search(r"[-|\d]", l) for l in block):
                        blocks.append(block)
                        i += 6
                        continue
            i += 1
        return blocks

    def _parse_block(self, block):
        """
        Parse a 6-line tab block into note events.
        block[0] = high e string (string index 5 on guitar)
        block[5] = low E string (string index 0 on guitar)
        """
        # Strip string labels
        string_data = []
        for line in block:
            # Remove label like "e|", "B|", "G|" etc.
            cleaned = re.sub(r"^\s*[eBGDAe]\s*[|\-:]\s*", "", line, flags=re.IGNORECASE)
            # Remove trailing |
            cleaned = cleaned.rstrip("|\n\r ")
            string_data.append(cleaned)

        # Find all positions (column-aligned fret numbers)
        max_len = max(len(s) for s in string_data) if string_data else 0

        # Pad all strings to same length
        padded = [s.ljust(max_len, "-") for s in string_data]

        events = []
        col = 0
        while col < max_len:
            frets = []
            width = 1

            for s_idx, s in enumerate(padded):
                c = s[col] if col < len(s) else "-"

                if c.isdigit():
                    # Check for 2-digit fret
                    if col + 1 < len(s) and s[col + 1].isdigit():
                        fret = int(s[col:col + 2])
                        width = max(width, 2)
                    else:
                        fret = int(c)
                    guitar_string = self.TAB_TO_GUITAR.get(s_idx, s_idx)
                    frets.append((guitar_string, fret))
                elif c in ["p", "h", "b", "/"]:
                    # Technique marker - skip
                    pass

            if frets:
                # Build label
                label_parts = []
                for gs, f in sorted(frets, key=lambda x: x[0]):
                    label_parts.append(f"s{gs+1}:{f}")
                label = " ".join(label_parts)

                events.append({
                    "type": "note",
                    "chord": None,
                    "strings": frets,
                    "duration": 0.5,  # eighth note default
                    "beat": 0.0,      # filled in later
                    "label": label,
                })

            col += max(width, 1)

        return events

    def _parse_guitarpro(self, filepath):
        """Parse Guitar Pro file using guitarpro library if available"""
        try:
            import guitarpro
            song_gp = guitarpro.parse(filepath)
            return self._convert_guitarpro(song_gp)
        except ImportError:
            return {
                "title": os.path.basename(filepath),
                "artist": "",
                "bpm": 120,
                "tuning": ["E2", "A2", "D3", "G3", "B3", "E4"],
                "notes": [],
                "measures": 0,
                "source": "gp_unavailable",
                "error": "guitarpro library not installed. Run: pip install PyGuitarPro",
            }
        except Exception as e:
            return {
                "title": os.path.basename(filepath),
                "error": str(e),
                "notes": [],
                "source": "gp_error",
            }

    def _convert_guitarpro(self, gp_song):
        """Convert guitarpro Song object to our format"""
        song = {
            "title": gp_song.title or "Unknown",
            "artist": gp_song.artist or "",
            "bpm": int(gp_song.tempo),
            "tuning": ["E2", "A2", "D3", "G3", "B3", "E4"],
            "notes": [],
            "measures": 0,
            "source": "guitarpro",
        }

        # Get first guitar track
        guitar_track = None
        for track in gp_song.tracks:
            if not track.isPercussionTrack:
                guitar_track = track
                break

        if guitar_track is None:
            return song

        beat_counter = 0.0
        for measure in guitar_track.measures:
            for voice in measure.voices[:1]:
                for beat in voice.beats:
                    duration = beat.duration.time / 960.0  # normalize to quarter notes
                    frets = []
                    for note in beat.notes:
                        string_idx = note.string - 1  # 1-indexed -> 0-indexed
                        guitar_string = 5 - string_idx  # flip: GP string 1 = high e
                        frets.append((guitar_string, note.value))

                    if frets:
                        label = " ".join(f"s{gs+1}:{f}" for gs, f in sorted(frets))
                        song["notes"].append({
                            "type": "note",
                            "chord": None,
                            "strings": frets,
                            "duration": duration,
                            "beat": beat_counter,
                            "label": label,
                        })
                    beat_counter += duration

        song["measures"] = int(beat_counter / 4) + 1
        return song

    def create_chord_progression(self, chords, bpm=120, beats_per_chord=4):
        """
    def parse_text(self, text, title="Unknown"):      Create a song from a list of chord names.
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
