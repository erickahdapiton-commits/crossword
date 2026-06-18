# Model/__init__.py
from Model.constants import Placement, GRID_SIZE, MAX_WORDS, MIN_WORDS
from Model.constants import SCORE_CORRECT, SCORE_WRONG, SCORE_HINT
from Model.model import CrosswordModel
from Model.backtracking import CrosswordGenerator