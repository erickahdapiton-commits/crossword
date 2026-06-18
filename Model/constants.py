"""
constants.py — Shared constants and classes for the crossword model
"""

from typing import List, Tuple

# Grid constants
GRID_SIZE = 7
MIN_WORDS = 5
MAX_WORDS = 7

# Scoring constants
SCORE_CORRECT = 20
SCORE_WRONG = -5
SCORE_HINT = -50


class Placement:
    """Represents a word placement in the crossword"""

    def __init__(
            self,
            word: str,
            clue: str,
            row: int,
            col: int,
            direction: str,  # 'H' or 'V'
            number: int = 0,
    ) -> None:
        self.word = word
        self.clue = clue
        self.row = row
        self.col = col
        self.direction = direction
        self.number = number

    def cells(self) -> List[Tuple[int, int]]:
        """Return list of all cell coordinates in this word"""
        result = []
        for i in range(len(self.word)):
            r = self.row + (i if self.direction == "V" else 0)
            c = self.col + (i if self.direction == "H" else 0)
            result.append((r, c))
        return result