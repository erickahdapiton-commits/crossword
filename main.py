"""
main.py — Application Entry Point
Bootstraps the Flet page and wires up the MVC triad.
"""

import flet as ft

from Model.model import CrosswordModel
from View.view import CrosswordView
from Controller.controller import CrosswordController


def main(page: ft.Page) -> None:
    model      = CrosswordModel()
    view       = CrosswordView(page)
    controller = CrosswordController(model, view)
    controller.start()



ft.run(main)
