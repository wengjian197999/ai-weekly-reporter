"""
Repository path picker component.
"""

import os
import flet as ft


def build_repo_picker(
    on_path_change,
    on_browse_click,
    recent_repos,
    current_value="",
) -> ft.Container:
    """Build the repo path selector UI block."""

    field = ft.TextField(
        label="📁 仓库路径",
        value=current_value,
        hint_text="C:\\Users\\...\\my-project",
        expand=True,
        on_change=on_path_change,
    )

    browse_btn = ft.ElevatedButton(
        "浏览",
        icon=ft.icons.FOLDER_OPEN,
        on_click=on_browse_click,
        style=ft.ButtonStyle(padding=ft.padding.all(15)),
    )

    recent_items = []
    for r in recent_repos:
        def make_click(path):
            def click(e):
                field.value = path
                field.update()
                if on_path_change:
                    on_path_change(ft.ControlEvent(None, None, None, {"value": path}))
            return click

        recent_items.append(
            ft.Container(
                content=ft.TextButton(
                    "📂 {}".format(os.path.basename(r)),
                    tooltip=r,
                    on_click=make_click(r),
                    style=ft.ButtonStyle(padding=ft.padding.symmetric(horizontal=5, vertical=2)),
                ),
                padding=ft.padding.only(left=10),
            )
        )

    return ft.Column([
        ft.Row([field, browse_btn], spacing=10),
        ft.Column(recent_items, spacing=2) if recent_items else ft.Text("", size=1),
    ], spacing=8)
