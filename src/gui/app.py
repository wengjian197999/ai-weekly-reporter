"""AI Weekly Reporter - Flet GUI Application Entry Point."""

import sys
import os

_basedir = os.path.join(os.path.dirname(__file__), "..", "..")
if _basedir not in sys.path:
    sys.path.insert(0, os.path.abspath(_basedir))

import flet as ft
from src.gui.state import AppState


def main(page):
    state = AppState()
    state.load()
    state.api_key = os.getenv("OPENAI_API_KEY", state.api_key)
    state.api_base = os.getenv("OPENAI_API_BASE", state.api_base)

    page.title = "AI Weekly Reporter"
    page.theme_mode = ft.ThemeMode.DARK if state.theme == "dark" else ft.ThemeMode.LIGHT
    page.window_width = 1100
    page.window_height = 800
    page.window_min_width = 800
    page.window_min_height = 600
    page.padding = 0

    def route_change(e):
        from src.gui.views.home import build_home_page
        from src.gui.views.report import build_report_page
        from src.gui.views.settings import build_settings_page

        page.views.clear()
        if page.route == "/settings":
            page.views.append(build_settings_page(page))
        elif page.route == "/report":
            page.views.append(build_report_page(page))
        else:
            page.views.append(build_home_page(page))
        page.update()

    def view_pop(e):
        page.views.pop()
        top_view = page.views[-1] if page.views else None
        if top_view:
            page.go(top_view.route)
        else:
            page.go("/")

    page.on_route_change = route_change
    page.on_view_pop = view_pop
    page.go("/")


def run():
    ft.app(target=main)

if __name__ == "__main__":
    run()
