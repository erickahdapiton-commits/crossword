"""
view.py — MVC View Layer  (Enhanced Pink/Purple Theme + Centered Layout)
"""

from __future__ import annotations
from typing import Callable, Dict, List, Optional, Tuple

import flet as ft

# ─── Enhanced Pink/Purple Color Scheme ────────────────────────────────────────
C_PAGE_BG      = "#FFF5F7"   # soft pink page background
C_HEADER_L     = "#FF1493"   # deep pink (left gradient)
C_HEADER_R     = "#9B30FF"   # purple (right gradient)
C_PRIMARY      = "#FF69B4"   # hot pink — main accent
C_SECONDARY    = "#9370DB"   # medium purple
C_TEAL         = "#20B2AA"   # light sea green (accent)
C_GOLD         = "#FFD700"   # gold
C_GREEN        = "#32CD32"   # lime green (correct)
C_GREEN_BG     = "#E8F5E9"   # light green bg
C_RED          = "#FF4444"   # bright red (wrong)
C_RED_BG       = "#FFEBEE"   # light red bg
C_DARK_TEXT    = "#4A148C"   # deep purple text
C_MID_TEXT     = "#666666"   # medium gray text
C_PANEL_BG     = "#FFFFFF"   # white panel / card bg
C_PANEL_BORDER = "#FFB6C1"   # light pink border
C_SHADOW       = "#FF69B4"   # pink shadow

# Score colors - Black and White
C_SCORE_BG     = "#FFFFFF"   # white background for score
C_SCORE_TEXT   = "#000000"   # black text for score
C_SCORE_BORDER = "#CCCCCC"   # light gray border

# Cell states
C_CELL_EMPTY   = "#FFFFFF"   # blank cell — pure white
C_CELL_WORD    = "#FFE4E1"   # misty rose (indigo-tint)
C_CELL_FOCUS   = "#FFB6C1"   # light pink (stronger)
C_CELL_BLOCKED = "#E0E0E0"   # light gray
C_CELL_STARTER = "#E6E6FA"   # lavender (free starter)
C_CELL_CORRECT = C_GREEN_BG  # light green
C_CELL_WRONG   = C_RED_BG    # light red
C_CELL_HINT    = "#FFFACD"   # lemon chiffon (paid hint)

C_BORDER_EMPTY   = "#FFB6C1"   # light pink border
C_BORDER_WORD    = "#FF69B4"   # hot pink for word highlight
C_BORDER_FOCUS   = "#FF1493"   # deep pink for focused cell
C_BORDER_STARTER = "#9370DB"   # medium purple for starters
C_BORDER_CORRECT = "#32CD32"   # lime green border
C_BORDER_WRONG   = "#FF4444"   # bright red border
C_BORDER_HINT    = "#FFD700"   # gold border

CELL_SIZE = 52  # Slightly larger cells
FONT_CELL = 22  # Larger font
FONT_NUM  = 10  # Slightly larger numbers


# ─── Animated Cell Widget ─────────────────────────────────────────────────────
class CrosswordCell(ft.Container):
    def __init__(self, row, col, number=None, on_change=None, on_cell_click=None):
        super().__init__()
        self.cell_row = row
        self.cell_col = col
        self._on_change = on_change
        self._on_cell_click = on_cell_click
        self._letter = ""
        self._state = "empty"

        # Number label
        self.number_container = ft.Container(
            content=ft.Text(
                str(number) if number else "",
                size=FONT_NUM,
                color=C_PRIMARY,
                weight=ft.FontWeight.BOLD,
            ),
            left=4,
            top=2,
        )

        # Text field for input
        self.field = ft.TextField(
            value="",
            text_align=ft.TextAlign.CENTER,
            text_size=FONT_CELL,
            color=C_DARK_TEXT,
            bgcolor="transparent",
            border=ft.InputBorder.NONE,
            cursor_color=C_PRIMARY,
            cursor_width=3,
            max_length=1,
            width=CELL_SIZE,
            height=CELL_SIZE,
            content_padding=ft.padding.all(0),
            text_style=ft.TextStyle(
                weight=ft.FontWeight.BOLD,
                size=FONT_CELL,
            ),
            on_change=self._handle_change,
        )

        # Stack to overlay number on text field
        self.content = ft.Stack(
            [
                self.field,
                self.number_container,
            ],
            width=CELL_SIZE,
            height=CELL_SIZE,
        )

        # Container properties
        self.width = CELL_SIZE
        self.height = CELL_SIZE
        self.bgcolor = C_CELL_EMPTY
        self.border = ft.border.all(2, C_BORDER_EMPTY)
        self.border_radius = 8  # More rounded corners
        self.alignment = ft.Alignment.CENTER
        self.scale = 1.0
        self.opacity = 1.0
        self.shadow = ft.BoxShadow(
            spread_radius=2, blur_radius=8,
            color=C_SHADOW + "40", offset=ft.Offset(2, 2),
        )
        # Add click handler to the container
        self.on_click = self._container_click

    def _container_click(self, e):
        """Handle container click by focusing the text field"""
        if self._state == "empty":
            self.field.read_only = False

        # Use run_task to handle async focus properly
        if self.page:
            self.page.run_task(self._focus_field)

        if self._on_cell_click:
            self._on_cell_click(self.cell_row, self.cell_col)

    async def _focus_field(self):
        """Async method to focus the field"""
        try:
            await self.field.focus_async()
        except:
            self.field.focus()
        if self.page:
            self.page.update()

    def _handle_change(self, e):
        """Handle text change"""
        raw = e.control.value.upper() if e.control.value else ""

        if len(raw) > 1:
            raw = raw[-1]
            e.control.value = raw

        self._letter = raw

        if self._on_change and raw:
            self._on_change(self.cell_row, self.cell_col, raw)

        if self.page:
            self.page.update()

    @property
    def letter(self):
        return self._letter

    # Public methods for state changes
    def mark_correct(self, letter):
        """Mark cell as correct"""
        self.set_state("correct", letter)

    def mark_wrong(self):
        """Mark cell as wrong"""
        self.set_state("wrong")

    def reveal_letter(self, letter):
        """Reveal a cell (hint)"""
        self.set_state("revealed", letter)

    def reveal_starter_letter(self, letter):
        """Reveal starter cell"""
        self.set_state("starter", letter)

    def set_state(self, state: str, letter: str = "") -> None:
        """Set visual state of the cell"""
        self._state = state

        if state == "blocked":
            self.bgcolor = C_CELL_BLOCKED
            self.border = ft.border.all(1, "#CCCCCC")
            self.shadow = None
            self.field.read_only = True
            self.field.value = ""

        elif state == "starter":
            self.bgcolor = C_CELL_STARTER
            self.border = ft.border.all(2, C_BORDER_STARTER)
            self.field.value = letter
            self.field.color = C_SECONDARY
            self.field.read_only = True
            self.shadow = ft.BoxShadow(
                spread_radius=2, blur_radius=6,
                color=C_SECONDARY + "40", offset=ft.Offset(1, 1),
            )

        elif state == "correct":
            self.bgcolor = C_CELL_CORRECT
            self.border = ft.border.all(2, C_BORDER_CORRECT)
            self.field.value = letter or self._letter
            self.field.color = C_GREEN
            self.field.read_only = True
            self.shadow = ft.BoxShadow(
                spread_radius=2, blur_radius=8,
                color=C_GREEN + "40", offset=ft.Offset(1, 1),
            )
            self._bounce()

        elif state == "wrong":
            self.bgcolor = C_CELL_WRONG
            self.border = ft.border.all(2, C_BORDER_WRONG)
            self.opacity = 0.8
            self.field.read_only = False
            self.shadow = ft.BoxShadow(
                spread_radius=2, blur_radius=8,
                color=C_RED + "40", offset=ft.Offset(1, 1),
            )

        elif state == "revealed":
            self.bgcolor = C_CELL_HINT
            self.border = ft.border.all(2, C_BORDER_HINT)
            self.field.value = letter
            self.field.color = "#8B4513"
            self.field.read_only = True
            self.shadow = ft.BoxShadow(
                spread_radius=2, blur_radius=6,
                color=C_GOLD + "40", offset=ft.Offset(1, 1),
            )
            self._bounce()

        elif state == "empty":
            self.bgcolor = C_CELL_EMPTY
            self.border = ft.border.all(2, C_BORDER_EMPTY)
            self.field.read_only = False
            self.field.value = ""
            self.field.color = C_DARK_TEXT
            self._letter = ""
            self.shadow = ft.BoxShadow(
                spread_radius=2, blur_radius=8,
                color=C_SHADOW + "40", offset=ft.Offset(2, 2),
            )
            self.opacity = 1.0

        if self.page:
            self.page.update()

    def set_highlight(self, mode: str) -> None:
        """Set highlight mode without changing game state"""
        if self._state in ("correct", "revealed", "starter", "blocked"):
            return

        if mode == "word":
            self.bgcolor = C_CELL_WORD
            self.border = ft.border.all(2, C_BORDER_WORD)
        elif mode == "focus":
            self.bgcolor = C_CELL_FOCUS
            self.border = ft.border.all(3, C_BORDER_FOCUS)
        else:  # "none"
            self.bgcolor = C_CELL_EMPTY
            self.border = ft.border.all(2, C_BORDER_EMPTY)

        if self.page:
            self.page.update()

    def _bounce(self):
        """Bounce animation"""
        self.scale = 1.15
        self.opacity = 0.95

    def reset_scale(self):
        """Reset scale after animation"""
        self.scale = 1.0
        self.opacity = 1.0


# ─── Main Application View ────────────────────────────────────────────────────
class CrosswordView:
    def __init__(self, page: ft.Page) -> None:
        self.page = page
        self._setup_page()

        self._cells: List[List] = []
        self._on_letter_entered: Optional[Callable] = None
        self._on_hint_clicked: Optional[Callable] = None
        self._on_new_game: Optional[Callable] = None

        # Navigation state
        self._cell_to_hword: Dict[Tuple[int, int], List[Tuple[int, int]]] = {}
        self._cell_to_vword: Dict[Tuple[int, int], List[Tuple[int, int]]] = {}
        self._cur_cell: Optional[Tuple[int, int]] = None
        self._cur_direction: str = "H"

        # UI elements with improved styling
        self._score_text = ft.Text(
            "0",
            size=42,
            color=C_SCORE_TEXT,
            weight=ft.FontWeight.BOLD,
            text_align=ft.TextAlign.CENTER,
        )

        self._score_label = ft.Text(
            "SCORE",
            size=12,
            color=C_SCORE_TEXT,
            weight=ft.FontWeight.BOLD,
        )

        self._msg_text = ft.Text(
            "",
            size=13,
            color=C_MID_TEXT,
            weight=ft.FontWeight.W_500,
            italic=True,
        )

        self._grid_col = ft.Column(spacing=4, tight=True)
        self._clues_col = ft.Column(spacing=3, scroll=ft.ScrollMode.AUTO, height=350)

        self._progress_bar = ft.ProgressBar(
            value=0,
            bgcolor="#FFE4E1",
            color=C_PRIMARY,
            width=400,
            height=10,
        )

        # Create direction badge without Icon first, will update later
        self._dir_badge = ft.Container(
            content=ft.Row(
                [
                    ft.Text(
                        "→" if self._cur_direction == "H" else "↓",
                        size=16,
                        color="#FFFFFF",
                        weight=ft.FontWeight.BOLD,
                    ),
                    ft.Text(
                        "ACROSS" if self._cur_direction == "H" else "DOWN",
                        size=12,
                        color="#FFFFFF",
                        weight=ft.FontWeight.BOLD,
                    ),
                ],
                spacing=5,
                alignment=ft.MainAxisAlignment.CENTER,
            ),
            bgcolor=C_PRIMARY,
            border_radius=20,
            padding=ft.padding.symmetric(horizontal=12, vertical=6),
        )

        self._hint_btn = self._make_hint_btn()
        self._new_game_btn = self._make_new_game_btn()
        self._complete_banner = self._make_complete_banner()

    def _setup_page(self):
        self.page.title = "Crossword Puzzle"
        self.page.theme_mode = ft.ThemeMode.LIGHT
        self.page.bgcolor = C_PAGE_BG
        self.page.padding = 0
        self.page.window_width = 1000
        self.page.window_height = 800
        self.page.window_resizable = True

    def _make_hint_btn(self):
        return ft.ElevatedButton(
            content=ft.Row(
                [
                    ft.Text("💡", size=20, color="#FFFFFF"),
                    ft.Text("Hint  (−50 pts)", size=14, weight=ft.FontWeight.BOLD, color="#FFFFFF"),
                ],
                spacing=8,
                alignment=ft.MainAxisAlignment.CENTER,
            ),
            style=ft.ButtonStyle(
                shape=ft.RoundedRectangleBorder(radius=12),
                bgcolor=C_PRIMARY,
                padding=ft.padding.symmetric(horizontal=20, vertical=15),
                elevation=8,
            ),
            on_click=lambda _: self._on_hint_clicked and self._on_hint_clicked(),
        )

    def _make_new_game_btn(self):
        return ft.ElevatedButton(
            content=ft.Row(
                [
                    ft.Text("🔄", size=20, color="#FFFFFF"),
                    ft.Text("New Game", size=14, weight=ft.FontWeight.BOLD, color="#FFFFFF"),
                ],
                spacing=8,
                alignment=ft.MainAxisAlignment.CENTER,
            ),
            style=ft.ButtonStyle(
                shape=ft.RoundedRectangleBorder(radius=12),
                bgcolor=C_SECONDARY,
                padding=ft.padding.symmetric(horizontal=20, vertical=15),
                elevation=8,
            ),
            on_click=lambda _: self._on_new_game and self._on_new_game(),
        )

    def _make_complete_banner(self):
        return ft.Container(
            visible=False,
            content=ft.Column(
                [
                    ft.Container(
                        content=ft.Text("🏆", size=48),
                        margin=ft.margin.only(bottom=5),
                    ),
                    ft.Text(
                        "PUZZLE COMPLETE!",
                        size=22,
                        weight=ft.FontWeight.BOLD,
                        color=C_PRIMARY,
                        text_align=ft.TextAlign.CENTER,
                    ),
                    ft.Text(
                        "Amazing! Start a new game?",
                        size=14,
                        color=C_MID_TEXT,
                        text_align=ft.TextAlign.CENTER,
                    ),
                ],
                horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                spacing=5,
            ),
            bgcolor="#FFFFFF",
            border=ft.border.all(3, C_GOLD),
            border_radius=20,
            padding=ft.padding.all(25),
            shadow=ft.BoxShadow(
                spread_radius=5, blur_radius=25,
                color=C_GOLD + "40", offset=ft.Offset(0, 5),
            ),
        )

    def build(self):
        """Build the main UI with centered layout and clues on the left"""
        # Top bar with centered content - score in black and white
        top_bar = ft.Container(
            content=ft.Row(
                [
                    # Left side - Game title
                    ft.Row(
                        [
                            ft.Text("🧩", size=30, color="#FFFFFF"),
                            ft.Column(
                                [
                                    ft.Text(
                                        "CROSSWORD",
                                        size=22,
                                        weight=ft.FontWeight.BOLD,
                                        color="#FFFFFF",
                                    ),
                                    ft.Text(
                                        "PUZZLE",
                                        size=11,
                                        color="#FFFFFFCC",
                                    ),
                                ],
                                spacing=0,
                                horizontal_alignment=ft.CrossAxisAlignment.START,
                            ),
                        ],
                        spacing=10,
                    ),

                    # Center - Score display (Black and White)
                    ft.Container(
                        content=ft.Column(
                            [
                                self._score_label,
                                self._score_text,
                            ],
                            horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                            spacing=2,
                        ),
                        bgcolor=C_SCORE_BG,
                        border_radius=15,
                        border=ft.border.all(2, C_SCORE_BORDER),
                        padding=ft.padding.symmetric(horizontal=30, vertical=8),
                        shadow=ft.BoxShadow(
                            spread_radius=1, blur_radius=5,
                            color="#00000020", offset=ft.Offset(0, 2),
                        ),
                    ),

                    # Right side - Empty space for balance
                    ft.Container(width=120),
                ],
                alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                vertical_alignment=ft.CrossAxisAlignment.CENTER,
            ),
            gradient=ft.LinearGradient(
                begin=ft.Alignment.CENTER_LEFT,
                end=ft.Alignment.CENTER_RIGHT,
                colors=[C_HEADER_L, C_HEADER_R],
            ),
            padding=ft.padding.symmetric(horizontal=30, vertical=15),
            shadow=ft.BoxShadow(
                spread_radius=2, blur_radius=15,
                color="#00000030", offset=ft.Offset(0, 5),
            ),
        )

        # Main content area - with clues on the LEFT and grid on the RIGHT
        main_content = ft.Container(
            content=ft.Row(
                [
                    # LEFT side - Clues panel (now on the left)
                    ft.Container(
                        content=ft.Column(
                            [
                                ft.Container(
                                    content=ft.Row(
                                        [
                                            ft.Text("📝", size=18, color=C_PRIMARY),
                                            ft.Text(
                                                "CLUES",
                                                size=14,
                                                color=C_PRIMARY,
                                                weight=ft.FontWeight.BOLD,
                                            ),
                                        ],
                                        spacing=5,
                                        alignment=ft.MainAxisAlignment.CENTER,
                                    ),
                                    bgcolor="#FFE4E1",
                                    border_radius=8,
                                    padding=ft.padding.symmetric(horizontal=15, vertical=8),
                                ),

                                ft.Container(height=10),

                                # Clues container
                                ft.Container(
                                    content=self._clues_col,
                                    bgcolor=C_PANEL_BG,
                                    border_radius=16,
                                    border=ft.border.all(2, C_PANEL_BORDER),
                                    padding=ft.padding.all(20),
                                    width=320,
                                    height=380,
                                    shadow=ft.BoxShadow(
                                        spread_radius=2, blur_radius=20,
                                        color="#00000015", offset=ft.Offset(0, 5),
                                    ),
                                ),

                                ft.Container(height=20),

                                # Buttons
                                ft.Column(
                                    [
                                        self._hint_btn,
                                        ft.Container(height=10),
                                        self._new_game_btn,
                                    ],
                                    spacing=0,
                                    horizontal_alignment=ft.CrossAxisAlignment.STRETCH,
                                ),

                                ft.Container(height=20),

                                # Complete banner
                                self._complete_banner,
                            ],
                            spacing=0,
                            horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                        ),
                        expand=1,
                        padding=ft.padding.only(left=30, top=30, bottom=30),
                    ),

                    # RIGHT side - Grid panel (now on the right)
                    ft.Container(
                        content=ft.Column(
                            [
                                # Grid header with direction badge
                                ft.Container(
                                    content=ft.Row(
                                        [
                                            ft.Container(
                                                content=ft.Row(
                                                    [
                                                        ft.Text("📊", size=18, color=C_PRIMARY),
                                                        ft.Text(
                                                            "CROSSWORD GRID",
                                                            size=12,
                                                            color=C_PRIMARY,
                                                            weight=ft.FontWeight.BOLD,
                                                        ),
                                                    ],
                                                    spacing=5,
                                                ),
                                                bgcolor="#FFE4E1",
                                                border_radius=8,
                                                padding=ft.padding.symmetric(horizontal=12, vertical=6),
                                            ),
                                            ft.Container(width=10),
                                            self._dir_badge,
                                        ],
                                        alignment=ft.MainAxisAlignment.CENTER,
                                    ),
                                    margin=ft.margin.only(bottom=15),
                                ),

                                # Grid
                                ft.Container(
                                    content=self._grid_col,
                                    bgcolor=C_PANEL_BG,
                                    border_radius=16,
                                    border=ft.border.all(2, C_PANEL_BORDER),
                                    padding=ft.padding.all(20),
                                    shadow=ft.BoxShadow(
                                        spread_radius=2, blur_radius=20,
                                        color="#00000015", offset=ft.Offset(0, 5),
                                    ),
                                ),

                                # Progress section
                                ft.Container(
                                    content=ft.Column(
                                        [
                                            ft.Row(
                                                [
                                                    ft.Text("📈", size=16, color=C_PRIMARY),
                                                    ft.Text(
                                                        "PROGRESS",
                                                        size=11,
                                                        color=C_MID_TEXT,
                                                        weight=ft.FontWeight.BOLD,
                                                    ),
                                                ],
                                                spacing=5,
                                                alignment=ft.MainAxisAlignment.CENTER,
                                            ),
                                            ft.Container(height=5),
                                            self._progress_bar,
                                            ft.Container(height=5),
                                            self._msg_text,
                                        ],
                                        horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                                        spacing=0,
                                    ),
                                    margin=ft.margin.only(top=20),
                                ),
                            ],
                            horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                            spacing=0,
                        ),
                        expand=2,
                        padding=ft.padding.only(right=30, top=30, bottom=30),
                    ),
                ],
                alignment=ft.MainAxisAlignment.CENTER,
                vertical_alignment=ft.CrossAxisAlignment.START,
                expand=True,
            ),
        )

        self.page.controls.clear()
        self.page.add(
            ft.Column(
                [
                    top_bar,
                    main_content,
                ],
                spacing=0,
                expand=True,
            )
        )
        self.page.update()

    def render_grid(self, active_cells, number_map, grid_size=7):
        """Render the crossword grid"""
        self._cells = []
        self._grid_col.controls.clear()
        self._cur_cell = None
        self._cur_direction = "H"

        for r in range(grid_size):
            row_cells = []
            for c in range(grid_size):
                if (r, c) in active_cells:
                    cell = CrosswordCell(
                        row=r, col=c,
                        number=number_map.get((r, c)),
                        on_change=self._on_letter_entered,
                        on_cell_click=self._on_cell_clicked,
                    )
                else:
                    cell = ft.Container(
                        width=CELL_SIZE, height=CELL_SIZE,
                        bgcolor=C_CELL_BLOCKED,
                        border_radius=8,
                        border=ft.border.all(1.5, "#CCCCCC"),
                    )
                row_cells.append(cell)
            self._cells.append(row_cells)
            self._grid_col.controls.append(
                ft.Row(controls=row_cells, spacing=4, tight=True)
            )
        self.page.update()

    def render_clues(self, across, down):
        """Render the clues panel"""
        self._clues_col.controls.clear()

        def add_section(title, color_bg, color_text, items):
            # Section title
            self._clues_col.controls.append(
                ft.Container(
                    content=ft.Row(
                        [
                            ft.Container(
                                width=4,
                                height=20,
                                bgcolor=color_text,
                                border_radius=2,
                            ),
                            ft.Text(
                                title,
                                size=14,
                                weight=ft.FontWeight.BOLD,
                                color=color_text,
                            ),
                        ],
                        spacing=8,
                        alignment=ft.MainAxisAlignment.START,
                    ),
                    margin=ft.margin.only(bottom=8, top=0 if not self._clues_col.controls else 15),
                )
            )

            # Clue items
            for num, clue in items:
                self._clues_col.controls.append(
                    ft.Container(
                        content=ft.Row(
                            [
                                ft.Container(
                                    content=ft.Text(
                                        str(num),
                                        size=11,
                                        color=color_text,
                                        weight=ft.FontWeight.BOLD,
                                    ),
                                    bgcolor=color_bg,
                                    border_radius=6,
                                    padding=ft.padding.symmetric(horizontal=8, vertical=4),
                                    width=30,
                                    height=24,
                                    alignment=ft.Alignment.CENTER,
                                ),
                                ft.Container(
                                    content=ft.Text(
                                        clue,
                                        size=12,
                                        color=C_MID_TEXT,
                                        max_lines=2,
                                    ),
                                    expand=True,
                                    padding=ft.padding.only(left=5),
                                ),
                            ],
                            spacing=8,
                            alignment=ft.MainAxisAlignment.START,
                        ),
                        padding=ft.padding.symmetric(vertical=4),
                    )
                )

        if across:
            add_section("ACROSS", "#FFE4E1", C_PRIMARY, across)
        if down:
            add_section("DOWN", "#E6E6FA", C_SECONDARY, down)

        self.page.update()

    def build_navigation(self, placements):
        """Build navigation maps for word highlighting"""
        self._cell_to_hword = {}
        self._cell_to_vword = {}

        for p in placements:
            cells = [(p.row + (i if p.direction == "V" else 0),
                      p.col + (i if p.direction == "H" else 0))
                     for i in range(len(p.word))]
            if p.direction == "H":
                for cell in cells:
                    self._cell_to_hword[cell] = cells
            else:
                for cell in cells:
                    self._cell_to_vword[cell] = cells

    def _on_cell_clicked(self, row: int, col: int):
        """Handle cell click"""
        has_h = (row, col) in self._cell_to_hword
        has_v = (row, col) in self._cell_to_vword

        if (row, col) == self._cur_cell:
            if has_h and has_v:
                self._cur_direction = "V" if self._cur_direction == "H" else "H"
        else:
            self._cur_cell = (row, col)
            if has_h:
                self._cur_direction = "H"
            elif has_v:
                self._cur_direction = "V"

        self._update_direction_badge()
        self._highlight_word(row, col)

    def _update_direction_badge(self):
        """Update direction indicator"""
        # Update the direction badge with simple text arrows
        self._dir_badge.content.controls[0].value = "→" if self._cur_direction == "H" else "↓"
        self._dir_badge.content.controls[1].value = "ACROSS" if self._cur_direction == "H" else "DOWN"
        self._dir_badge.update()

    def _highlight_word(self, focus_row: int, focus_col: int):
        """Highlight the current word"""
        word_cells = set(self._get_current_word_cells(focus_row, focus_col))

        for r, row_list in enumerate(self._cells):
            for c, cell in enumerate(row_list):
                if not isinstance(cell, CrosswordCell):
                    continue
                if (r, c) == (focus_row, focus_col):
                    cell.set_highlight("focus")
                elif (r, c) in word_cells:
                    cell.set_highlight("word")
                else:
                    cell.set_highlight("none")

        self.page.update()

    def _get_current_word_cells(self, row, col) -> List[Tuple[int, int]]:
        """Get cells in current word"""
        if self._cur_direction == "H":
            return self._cell_to_hword.get((row, col), [])
        return self._cell_to_vword.get((row, col), [])

    def advance_cursor(self, row: int, col: int):
        """Move cursor to next empty cell in word"""
        word_cells = self._get_current_word_cells(row, col)
        if not word_cells:
            return

        try:
            idx = word_cells.index((row, col))
        except ValueError:
            return

        for i in range(idx + 1, len(word_cells)):
            r, c = word_cells[i]
            cell = self._get_cell(r, c)
            if isinstance(cell, CrosswordCell) and not cell.field.read_only:
                self._cur_cell = (r, c)
                self._highlight_word(r, c)
                if cell.page:
                    cell.page.run_task(cell._focus_field)
                self.page.update()
                return

    def flash_correct(self, row, col, letter):
        """Flash cell green for correct answer"""
        cell = self._get_cell(row, col)
        if isinstance(cell, CrosswordCell):
            cell.mark_correct(letter)
            self.page.update()

    def flash_wrong(self, row, col):
        """Flash cell red for wrong answer"""
        cell = self._get_cell(row, col)
        if isinstance(cell, CrosswordCell):
            cell.mark_wrong()
            self.page.update()

    def reset_cell_anim(self, row, col):
        """Reset cell animation"""
        cell = self._get_cell(row, col)
        if isinstance(cell, CrosswordCell):
            cell.reset_scale()
            self.page.update()

    def restore_empty_cell(self, row, col):
        """Restore cell to empty state"""
        cell = self._get_cell(row, col)
        if isinstance(cell, CrosswordCell):
            cell.set_state("empty")
            self.page.update()

    def reveal_cell(self, row, col, letter):
        """Reveal a cell (hint)"""
        cell = self._get_cell(row, col)
        if isinstance(cell, CrosswordCell):
            cell.reveal_letter(letter)
            self.page.update()

    def reveal_starter(self, row, col, letter):
        """Reveal starter cell"""
        cell = self._get_cell(row, col)
        if isinstance(cell, CrosswordCell):
            cell.set_state("starter", letter)
            self.page.update()

    def set_score(self, score):
        """Update score display"""
        self._score_text.value = str(score)
        self._score_text.update()

    def set_message(self, msg, color=C_MID_TEXT):
        """Update message display"""
        self._msg_text.value = msg
        self._msg_text.color = color
        self._msg_text.update()

    def set_progress(self, value):
        """Update progress bar"""
        self._progress_bar.value = max(0.0, min(1.0, value))
        self._progress_bar.update()

    def show_complete(self):
        """Show completion banner"""
        self._complete_banner.visible = True
        self._complete_banner.opacity = 1.0
        self._complete_banner.update()

    def hide_complete(self):
        """Hide completion banner"""
        self._complete_banner.visible = False
        self._complete_banner.opacity = 0.0
        self._complete_banner.update()

    def show_loading(self, loading):
        """Show/hide loading message"""
        self.set_message("⏳  Generating puzzle…" if loading else "",
                         C_PRIMARY if loading else C_MID_TEXT)

    def _get_cell(self, row, col):
        """Get cell at coordinates"""
        if 0 <= row < len(self._cells) and 0 <= col < len(self._cells[row]):
            return self._cells[row][col]
        return None

    def bind(self, on_letter_entered, on_hint_clicked, on_new_game):
        """Bind controller callbacks"""
        self._on_letter_entered = on_letter_entered
        self._on_hint_clicked = on_hint_clicked
        self._on_new_game = on_new_game