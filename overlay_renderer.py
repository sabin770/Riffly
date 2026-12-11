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
