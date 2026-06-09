"""
Statistics cards component — shows commit stats in card format.
"""

import flet as ft


def build_stats_cards(stats) -> ft.Row:
    """Build a row of stat cards from CommitStats."""
    if stats is None:
        return ft.Row([])

    cards = [
        ("提交次数", str(stats.total_commits), ft.icons.COMMIT, ft.colors.BLUE),
        ("变更文件", str(stats.total_files_changed), ft.icons.DESCRIPTION, ft.colors.GREEN),
        ("代码增加", "+{}".format(stats.total_insertions), ft.icons.ADD_CIRCLE, ft.colors.GREEN_ACCENT),
        ("代码删除", "-{}".format(stats.total_deletions), ft.icons.REMOVE_CIRCLE, ft.colors.RED_ACCENT),
        ("贡献者", str(len(stats.unique_authors)), ft.icons.PEOPLE, ft.colors.PURPLE),
    ]

    card_widgets = []
    for title, value, icon, color in cards:
        card_widgets.append(
            ft.Container(
                content=ft.Column([
                    ft.Icon(icon, color=color, size=24),
                    ft.Text(value, size=28, weight=ft.FontWeight.BOLD, color=color),
                    ft.Text(title, size=12, color=ft.colors.GREY_500),
                ], horizontal_alignment=ft.CrossAxisAlignment.CENTER, spacing=4),
                padding=15,
                border_radius=10,
                bgcolor=ft.colors.with_opacity(0.08, color),
                expand=True,
            )
        )

    return ft.Row(card_widgets, spacing=12)
