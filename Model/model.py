"""
model.py — MVC Model Layer
Handles: MySQL database access, crossword generation,
         and all mutable game-state data.
"""

from __future__ import annotations
import random
from typing import Dict, List, Optional, Tuple

try:
    import mysql.connector
    from mysql.connector import Error as MySQLError
    HAS_MYSQL = True
except ImportError:
    HAS_MYSQL = False

# Import from constants
from Model.constants import Placement, GRID_SIZE, MAX_WORDS, MIN_WORDS
from Model.constants import SCORE_CORRECT, SCORE_WRONG, SCORE_HINT

# Import the backtracking generator
from Model.backtracking import CrosswordGenerator


DB_CONFIG = {
    "host": "localhost",
    "port": 3306,
    "user": "root",
    "password": "",
    "database": "crossword_db",
}


class CrosswordModel:
    """Main model class for crossword game state"""

    def __init__(self) -> None:
        self.grid: List[List[str]] = []
        self.placements: List[Placement] = []
        self.score: int = 0
        self.revealed: set[Tuple[int, int]] = set()   # hint-revealed cells
        self.correct_cells: set[Tuple[int, int]] = set()   # user-confirmed correct

    def fetch_words(self) -> List[Tuple[str, str]]:
        """Fetch words from database or use fallback"""
        if HAS_MYSQL:
            try:
                conn = mysql.connector.connect(**DB_CONFIG)
                cursor = conn.cursor(dictionary=True)
                cursor.execute(
                    "SELECT word, clue FROM words ORDER BY RAND() LIMIT 20"
                )
                rows = cursor.fetchall()
                cursor.close()
                conn.close()
                if rows:
                    return [(r["word"].upper().strip(), r["clue"]) for r in rows]
            except MySQLError as exc:
                print(f"[Model] DB error: {exc} — using built-in words.")
        return self._fallback_words()

    @staticmethod
    def _fallback_words() -> List[Tuple[str, str]]:
        """Fallback word list when database is unavailable"""
        return [
            ("PYTHON", "A popular snake-named language"),
            ("FLET", "Python UI framework using Flutter"),
            ("LOOP", "Repeated block of code"),
            ("DATA", "Raw information"),
            ("CODE", "Computer instructions"),
            ("GRID", "Matrix of rows and columns"),
            ("GAME", "An interactive activity"),
            ("CLUE", "A hint for a puzzle"),
            ("WORD", "A unit of language"),
            ("SCORE", "Points earned in a game"),
            ("LOGIC", "Reasoning to solve problems"),
            ("PIXEL", "Smallest unit of a digital image"),
            ("INPUT", "Data entered into a system"),
            ("DEBUG", "Finding and fixing code errors"),
            ("ARRAY", "Ordered collection of items"),
        ]

    # ── Crossword Generation ───────────────────────────────────────────

    def generate_crossword(self, word_pool: List[Tuple[str, str]]) -> bool:
        """
        Generate a crossword using the backtracking algorithm.
        Returns True when at least MIN_WORDS are placed.
        """
        # Use the separate generator class
        generator = CrosswordGenerator()
        success = generator.generate(word_pool)

        if success and len(generator.placements) >= MIN_WORDS:
            self.grid, self.placements = generator.get_results()
            self._assign_numbers()
            self.revealed = set()
            self.correct_cells = set()
            return True

        return False

    def _assign_numbers(self) -> None:
        """Assign across/down numbers sorted top-left to bottom-right."""
        seen: Dict[Tuple[int, int], int] = {}
        n = 1
        for p in sorted(self.placements, key=lambda x: (x.row, x.col)):
            key = (p.row, p.col)
            if key not in seen:
                seen[key] = n
                n += 1
            p.number = seen[key]

    # ── Derived helpers ───────────────────────────────────────────────────

    def word_cells(self) -> Dict[Tuple[int, int], str]:
        """Return {(r,c): correct_letter} for every active cell."""
        result: Dict[Tuple[int, int], str] = {}
        for p in self.placements:
            for i, letter in enumerate(p.word):
                r = p.row + (i if p.direction == "V" else 0)
                c = p.col + (i if p.direction == "H" else 0)
                result[(r, c)] = letter
        return result

    def start_cells(self) -> Dict[Tuple[int, int], int]:
        """Return {(r,c): number} for cells that start a word."""
        return {(p.row, p.col): p.number for p in self.placements}

    # ── Scoring helpers ───────────────────────────────────────────────────

    def apply_correct(self) -> None:
        """Add points for correct answer"""
        self.score += SCORE_CORRECT

    def apply_wrong(self) -> None:
        """Deduct points for wrong answer"""
        self.score = max(0, self.score + SCORE_WRONG)

    def can_hint(self) -> bool:
        """Check if player can afford a hint"""
        return self.score >= abs(SCORE_HINT)

    def apply_hint(self) -> bool:
        """Deduct points for hint"""
        if not self.can_hint():
            return False
        self.score = max(0, self.score + SCORE_HINT)
        return True

    # ── Game-completion check ─────────────────────────────────────────────

    def is_complete(self) -> bool:
        """True when every word cell is either correct or revealed."""
        wc = self.word_cells()
        return all(
            cell in self.correct_cells or cell in self.revealed
            for cell in wc
        )