"""
OverlayRenderer - Draws guitar learning overlays on camera frames
- Fretboard grid overlay
- Next-note highlight dots
- Chord diagrams
- Falling notes (Guitar Hero mode)
- Detected chord display
"""

import cv2
import numpy as np
import time


# Color palette (BGR)
COL_FRET       = (180, 180, 180)   # fret lines
COL_STRING     = (120, 220, 255)   # string lines
COL_NEXT_NOTE  = (0, 255, 100)     # next note to play (bright green)
COL_FUTURE     = (0, 180, 255)     # upcoming notes (orange)
COL_PAST       = (80, 80, 80)      # played notes (gray)
COL_CORRECT    = (0, 255, 0)       # correct note played
COL_WRONG      = (0, 0, 255)       # wrong note played
COL_CHORD_BG   = (20, 20, 40)      # chord diagram background
COL_TEXT       = (255, 255, 255)
COL_ACCENT     = (0, 200, 255)
COL_GUITAR_BOX = (0, 255, 180)     # guitar detection box


# Finger colors (1=index, 2=middle, 3=ring, 4=pinky)
FINGER_COLORS = {
    0: (150, 150, 150),
    1: (0, 120, 255),     # index - blue
    2: (0, 255, 100),     # middle - green
    3: (0, 200, 255),     # ring - yellow
    4: (150, 0, 255),     # pinky - purple
}

class OverlayRenderer:
    """Renders all visual guides onto camera frames"""

    def __init__(self):
        self.current_song = None
        self.falling_notes = []  # for Guitar Hero mode
        self._last_render_time = time.time()
        self._animation_phase = 0.0
        self._correct_flash = 0.0

    def set_song(self, song_data):
        self.current_song = song_data
        self.falling_notes = []

    def render(self, frame, guitar_result, song, position, detected_chord,
                   detected_notes, mode="tab"):
            """
            Main render pass. Composites all overlays onto frame.
            Returns annotated frame.
            """
            out = frame.copy()
            now = time.time()
            dt = now - self._last_render_time
            self._last_render_time = now
            self._animation_phase = (self._animation_phase + dt * 2) % (2 * np.pi)
    
            detected = guitar_result.get("detected", False)
            bounds = guitar_result.get("bounds")
            strings = guitar_result.get("strings", [])
            frets = guitar_result.get("frets", [])
    
            # 1. Draw guitar detection box
            if detected and bounds:
                self._draw_detection_box(out, bounds)
    
            # 2. Draw fretboard grid overlay
            if detected and strings and frets:
                self._draw_fretboard_grid(out, strings, frets)
    
            # 3. Draw note positions for current + upcoming notes
            if song and detected and bounds:
                if mode == "tab":
                    self._draw_tab_overlay(out, song, position, bounds, guitar_result)
                elif mode == "falling":
                    self._draw_falling_notes(out, song, position, bounds, guitar_result, dt)
    
            # 4. Draw chord diagram (top-right)
            if song and position < len(song.get("notes", [])):
                current_note = song["notes"][position]
                chord_name = current_note.get("chord")
                if chord_name:
                    self._draw_chord_diagram(out, chord_name, frame.shape)
    
            # 5. Draw detected chord / note info (top-left HUD)
            self._draw_hud(out, detected_chord, detected_notes, detected, song, position)
    
            # 6. Draw progress bar (bottom)
            if song:
                self._draw_progress_bar(out, song, position, frame.shape)
    
            return out
    
    def _draw_detection_box(self, frame, bounds):
        """Draw animated corner brackets around detected guitar"""
        x, y, w, h = bounds
        color = COL_GUITAR_BOX
        t = 20  # bracket tick length
        thickness = 2

        # Corners
        for cx, cy, dx, dy in [(x, y, 1, 1), (x+w, y, -1, 1),
                                 (x, y+h, 1, -1), (x+w, y+h, -1, -1)]:
            cv2.line(frame, (cx, cy), (cx + dx*t, cy), color, thickness)
            cv2.line(frame, (cx, cy), (cx, cy + dy*t), color, thickness)

        # Label
        cv2.putText(frame, "GUITAR DETECTED", (x, y - 8),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.5, color, 1, cv2.LINE_AA)