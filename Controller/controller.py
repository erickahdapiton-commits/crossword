"""
controller.py — MVC Controller Layer
Wires model <-> view, enforces game rules, manages timers/animations,
and drives every state transition.

Changes (v3):
  - Calls view.build_navigation() after grid renders so auto-advance works
  - Calls view.advance_cursor() after every letter entered (correct or wrong)
    so the cursor automatically moves to the next empty cell in the word
"""

from __future__ import annotations

import threading
import time
import random
from typing import Dict, Tuple

from Model.model import CrosswordModel, GRID_SIZE
from View.view import CrosswordView


class CrosswordController:
    def __init__(self, model: CrosswordModel, view: CrosswordView) -> None:
        self.model = model
        self.view = view

        self._answer_map: Dict[Tuple[int, int], str] = {}
        self._solved_count: int = 0
        self._total_cells: int = 0
        self._loading: bool = False

        print("Controller: binding callbacks")  # Debug
        self.view.bind(
            on_letter_entered=self._on_letter_entered,
            on_hint_clicked=self._on_hint_clicked,
            on_new_game=self._start_game,
        )
        print("Controller: callbacks bound")  # Debug

    # ── Start / generate ─────────────────────────────────────────────────
    def _start_game(self) -> None:
        if self._loading:
            return
        self._loading = True
        self.view.show_loading(True)
        self.view.hide_complete()

        def _work():
            try:
                words = self.model.fetch_words()
                ok = self.model.generate_crossword(words)

                if not ok:
                    random.shuffle(words)
                    ok = self.model.generate_crossword(words)

                if ok:
                    self._setup_ui_from_model()
                else:
                    self.view.set_message("❌ Puzzle generation failed.", "#E53935")
            except Exception as exc:
                print(f"[Controller] Game start error: {exc}")
                self.view.set_message(f"❌ Error: {exc}", "#E53935")
            finally:
                self._loading = False

        threading.Thread(target=_work, daemon=True).start()

    def _setup_ui_from_model(self) -> None:
        self._answer_map = self.model.word_cells()
        self._total_cells = len(self._answer_map)
        self._solved_count = 0
        self.model.score = 0

        across, down = [], []
        for p in sorted(self.model.placements, key=lambda x: x.number):
            if p.direction == "H":
                across.append((p.number, p.clue))
            else:
                down.append((p.number, p.clue))

        number_map = self.model.start_cells()

        self.view.render_grid(self._answer_map, number_map, GRID_SIZE)
        self.view.render_clues(across, down)

        # ── Build navigation map BEFORE revealing starters ────────────────
        self.view.build_navigation(self.model.placements)

        self.view.set_score(0)
        self.view.set_progress(0.0)
        self.view.show_loading(False)

        # ── Free starter hints: reveal first letter of every word ─────────
        self._reveal_starters()

        self.view.set_message(
            "🟦 Teal = free starters  |  Click a cell to begin! ✏️", "#5C35D4"
        )

    def _reveal_starters(self) -> None:
        """
        Reveal the first letter of each placed word for free (no score cost).
        Cells are marked as revealed so the player cannot overwrite them.
        solved_count is NOT incremented — player must still fill other cells.
        """
        seen: set = set()
        for p in self.model.placements:
            r, c = p.row, p.col
            letter = p.word[0]

            if (r, c) in seen:
                continue
            seen.add((r, c))

            self.model.revealed.add((r, c))
            self.view.reveal_starter(r, c, letter)

    # ── Letter entered ────────────────────────────────────────────────────
    def _on_letter_entered(self, row: int, col: int, letter: str) -> None:
        print(f"Controller received: ({row},{col}) = '{letter}'")  # Debug
        if self._loading:
            print("  Loading, ignoring")  # Debug
            return
        # Skip already-solved or hint-revealed cells
        if (row, col) in self.model.correct_cells or (row, col) in self.model.revealed:
            print(f"  Cell already solved/revealed")  # Debug
            return

        correct = self._answer_map.get((row, col))
        if correct is None:
            print(f"  No answer for this cell")  # Debug
            return

        print(f"  Correct answer: '{correct}'")  # Debug

        if letter.upper() == correct:
            # ── Correct ──────────────────────────────────────────────────
            self.model.correct_cells.add((row, col))
            self.model.apply_correct()
            self._solved_count += 1

            self.view.flash_correct(row, col, correct)
            self.view.set_score(self.model.score)
            self.view.set_progress(self._solved_count / max(1, self._total_cells))
            self.view.set_message("+20  Correct! ✅", "#2E7D32")
            self._schedule(0.40, self.view.reset_cell_anim, row, col)

            if self.model.is_complete():
                self._on_puzzle_complete()
                return

            # ── Auto-advance to next empty cell in word ───────────────────
            self._schedule(0.15, self.view.advance_cursor, row, col)

        else:
            # ── Wrong ─────────────────────────────────────────────────────
            self.model.apply_wrong()
            self.view.flash_wrong(row, col)
            self.view.set_score(self.model.score)
            self.view.set_message("−5  Wrong letter ❌", "#C62828")
            # Restore blank cell after flash so user can retry
            self._schedule(0.5, self.view.restore_empty_cell, row, col)
            # Still advance so player can keep going
            self._schedule(0.55, self.view.advance_cursor, row, col)

    # ── Hint ──────────────────────────────────────────────────────────────
    def _on_hint_clicked(self) -> None:
        if self._loading:
            return

        if not self.model.can_hint():
            self.view.set_message("⚠️  Need 50 pts for a hint!", "#E65100")
            return

        candidates = [
            cell for cell in self._answer_map
            if cell not in self.model.correct_cells
            and cell not in self.model.revealed
        ]
        if not candidates:
            self.view.set_message("All cells already solved! 🎉", "#2E7D32")
            return

        r, c = random.choice(candidates)
        letter = self._answer_map[(r, c)]

        self.model.apply_hint()
        self.model.revealed.add((r, c))
        self._solved_count += 1

        self.view.reveal_cell(r, c, letter)
        self.view.set_score(self.model.score)
        self.view.set_progress(self._solved_count / max(1, self._total_cells))
        self.view.set_message("💡  Hint used!  −50 pts", "#F9A825")
        self._schedule(0.45, self.view.reset_cell_anim, r, c)

        if self.model.is_complete():
            self._on_puzzle_complete()

    # ── Puzzle complete ───────────────────────────────────────────────────
    def _on_puzzle_complete(self) -> None:
        bonus = 50
        self.model.score += bonus
        self.view.set_score(self.model.score)
        self.view.set_progress(1.0)
        self.view.set_message(f"🏆  Puzzle Complete!  Bonus +{bonus} pts!", "#F9A825")
        self.view.show_complete()

    # ── Timer helper ──────────────────────────────────────────────────────
    def _schedule(self, delay: float, fn, *args) -> None:
        def _run():
            time.sleep(delay)
            fn(*args)

        threading.Thread(target=_run, daemon=True).start()

    # ── Entry point ───────────────────────────────────────────────────────
    def start(self) -> None:
        self.view.build()
        self._start_game()