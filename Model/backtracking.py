"""
backtracking.py — Crossword Generation Algorithm
Contains the backtracking logic for placing words in the grid.
"""

import random
from typing import List, Tuple

# Import from constants instead of model
from Model.constants import Placement, GRID_SIZE, MAX_WORDS, MIN_WORDS


class CrosswordGenerator:
    """Handles the backtracking algorithm for crossword generation"""

    def __init__(self):
        self.grid: List[List[str]] = []
        self.placements: List[Placement] = []

    def generate(self, words: List[Tuple[str, str]]) -> bool:
        """
        Generate a crossword using backtracking algorithm.
        Returns True if successful, False otherwise.
        """
        # Filter valid words
        valid = [(w, c) for w, c in words if 2 <= len(w) <= GRID_SIZE]
        random.shuffle(valid)

        self.grid = [[""] * GRID_SIZE for _ in range(GRID_SIZE)]
        self.placements = []

        if self._backtrack(valid, 0):
            return True

        # Try once more with a fresh shuffle
        random.shuffle(valid)
        self.grid = [[""] * GRID_SIZE for _ in range(GRID_SIZE)]
        self.placements = []

        return self._backtrack(valid, 0)

    def _backtrack(self, words: List[Tuple[str, str]], idx: int) -> bool:
        """
        Recursive backtracking algorithm to place words.
        """
        if len(self.placements) >= MAX_WORDS:
            return True
        if idx >= len(words):
            return len(self.placements) >= MIN_WORDS

        word, clue = words[idx]
        candidates = self._get_candidates(word)
        random.shuffle(candidates)

        for row, col, direction in candidates:
            if self._can_place(word, row, col, direction):
                self._place_word(word, row, col, direction)
                self.placements.append(
                    Placement(word, clue, row, col, direction)
                )

                if len(self.placements) >= MAX_WORDS:
                    return True

                if self._backtrack(words, idx + 1):
                    return True

                # Undo placement
                self.placements.pop()
                self._rebuild_grid()

        return self._backtrack(words, idx + 1)

    def _get_candidates(self, word: str) -> List[Tuple[int, int, str]]:
        """
        Find possible positions for a word based on existing placements.
        """
        wlen = len(word)
        candidates: List[Tuple[int, int, str]] = []

        if not self.placements:
            # First word: try center placements
            mid = GRID_SIZE // 2
            col_start = max(0, mid - wlen // 2)
            row_start = max(0, mid - wlen // 2)

            if col_start + wlen <= GRID_SIZE:
                candidates.append((mid, col_start, "H"))
            if row_start + wlen <= GRID_SIZE:
                candidates.append((row_start, mid, "V"))
            return candidates

        # Look for intersections with existing words
        for p in self.placements:
            for pi, p_letter in enumerate(p.word):
                for wi, w_letter in enumerate(word):
                    if w_letter != p_letter:
                        continue

                    if p.direction == "H":
                        # Place vertical word crossing at horizontal word
                        new_row = p.row - wi
                        new_col = p.col + pi
                        if (0 <= new_row and new_row + wlen <= GRID_SIZE
                                and 0 <= new_col < GRID_SIZE):
                            candidates.append((new_row, new_col, "V"))
                    else:
                        # Place horizontal word crossing at vertical word
                        new_row = p.row + pi
                        new_col = p.col - wi
                        if (0 <= new_row < GRID_SIZE
                                and 0 <= new_col and new_col + wlen <= GRID_SIZE):
                            candidates.append((new_row, new_col, "H"))
        return candidates

    def _can_place(self, word: str, row: int, col: int, direction: str) -> bool:
        """
        Check if a word can be placed at the given position.
        """
        wlen = len(word)

        # Check boundaries
        if direction == "H":
            if not (0 <= row < GRID_SIZE and 0 <= col and col + wlen <= GRID_SIZE):
                return False
        else:
            if not (0 <= col < GRID_SIZE and 0 <= row and row + wlen <= GRID_SIZE):
                return False

        # Check cells before and after the word
        if direction == "H":
            if col > 0 and self.grid[row][col - 1]:
                return False
            if col + wlen < GRID_SIZE and self.grid[row][col + wlen]:
                return False
        else:
            if row > 0 and self.grid[row - 1][col]:
                return False
            if row + wlen < GRID_SIZE and self.grid[row + wlen][col]:
                return False

        intersections = 0

        # Check each cell of the word
        for i, letter in enumerate(word):
            r = row + (i if direction == "V" else 0)
            c = col + (i if direction == "H" else 0)
            existing = self.grid[r][c]

            if existing:
                if existing != letter:
                    return False  # Letter conflict
                intersections += 1
            else:
                # Disallow adjacent parallel cells
                if direction == "H":
                    if (r > 0 and self.grid[r - 1][c]) or (
                            r < GRID_SIZE - 1 and self.grid[r + 1][c]):
                        return False
                else:
                    if (c > 0 and self.grid[r][c - 1]) or (
                            c < GRID_SIZE - 1 and self.grid[r][c + 1]):
                        return False

        # Non-first words must share at least one cell
        if self.placements and intersections == 0:
            return False

        return True

    def _place_word(self, word: str, row: int, col: int, direction: str) -> None:
        """
        Place a word in the grid.
        """
        for i, letter in enumerate(word):
            r = row + (i if direction == "V" else 0)
            c = col + (i if direction == "H" else 0)
            self.grid[r][c] = letter

    def _rebuild_grid(self) -> None:
        """
        Rebuild the grid from current placements.
        """
        self.grid = [[""] * GRID_SIZE for _ in range(GRID_SIZE)]
        for p in self.placements:
            self._place_word(p.word, p.row, p.col, p.direction)

    def get_results(self) -> Tuple[List[List[str]], List[Placement]]:
        """
        Return the generated grid and placements.
        """
        return self.grid, self.placements