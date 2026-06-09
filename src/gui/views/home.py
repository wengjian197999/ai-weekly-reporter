"""
Home page - repo selection, date range, and generate button.
"""

import os
import flet as ft
from datetime import datetime, timedelta

from src.gui.state import AppState
from src.gui.components.repo_picker import build_repo_picker


_state_holder = None


def build_home_page(page):
    global _state_holder
    state = AppState()
    current_path = state.repo_path
    since_str = state.since or (datetime.now() - timedelta(days=7)).strftime("%Y-%m-%d")
    until_str = state.until or datetime.now().strftime("%Y-%m-%d")
    _state_holder = state

    since_field = ft.TextField(label="起始日期", value=since_str, width=180, hint_text="YYYY-MM-DD")
    until_field = ft.TextField(label="结束日期", value=until_str, width=180, hint_text="YYYY-MM-DD")
    progress_bar = ft.ProgressBar(visible=False, width=400, color=ft.colors.BLUE)
    status_text = ft.Text("")

    def on_path_change(e):
        _state_holder.repo_path = e.control.value

    def on_browse_click(e):
        dp = ft.FilePicker(on_result=lambda r: set_path(r.path) if r.path else None)
        page.overlay.append(dp)
        page.update()
        dp.get_directory_path()

    def set_path(path):
        repo_picker.controls[0].controls[0].value = path
        repo_picker.controls[0].controls[0].update()
        _state_holder.repo_path = path

    repo_picker = build_repo_picker(
        current_value=current_path,
        recent_repos=state.recent_repos,
        on_path_change=on_path_change,
        on_browse_click=on_browse_click,
    )

    def set_range(days):
        since_field.value = (datetime.now() - timedelta(days=days)).strftime("%Y-%m-%d")
        until_field.value = datetime.now().strftime("%Y-%m-%d")
        since_field.update()
        until_field.update()

    quick_btns = ft.Row([
        ft.ElevatedButton("本周", on_click=lambda e: set_range(7)),
        ft.ElevatedButton("上周", on_click=lambda e: set_range(14)),
        ft.ElevatedButton("本月", on_click=lambda e: set_range(30)),
        ft.ElevatedButton("自定义", on_click=lambda e: set_range(7)),
    ], spacing=8)

    def generate_clicked(e):
        path = repo_picker.controls[0].controls[0].value
        if not path or not os.path.isdir(os.path.join(path, ".git")):
            status_text.value = "Warning: select a valid Git repo"
            status_text.color = ft.colors.RED
            page.update()
            return

        if not state.api_key:
            status_text.value = "Warning: configure API Key in Settings first"
            status_text.color = ft.colors.RED
            page.update()
            return

        progress_bar.visible = True
        status_text.value = "Generating report..."
        status_text.color = ft.colors.BLUE
        page.update()

        try:
            from src.git_parser import parse_commits, get_commit_stats
            from src.ai_generator import generate_report
            from src.formatter import render_report

            since = since_field.value
            until = until_field.value

            commits = parse_commits(path, since, until)
            if not commits:
                status_text.value = "No commits found in this period"
                status_text.color = ft.colors.ORANGE
                progress_bar.visible = False
                page.update()
                return

            stats = get_commit_stats(commits, path)
            ai_content = generate_report(
                commits, stats, state.api_key, state.api_base,
                state.model, state.language,
            )
            report_md = render_report(
                os.path.basename(path), since, until,
                commits, stats, ai_content, state.language,
            )

            state.repo_path = path
            state.since = since
            state.until = until
            state.add_recent_repo(path)
            state.save()

            state.report_data = ai_content
            state.report_markdown = report_md
            state.report_commits = commits
            state.report_stats = stats

            page.go("/report")

        except Exception as ex:
            status_text.value = "Error: {}".format(str(ex)[:120])
            status_text.color = ft.colors.RED
            progress_bar.visible = False
            page.update()

    generate_btn = ft.ElevatedButton(
        "Generate Weekly Report",
        icon=ft.icons.AUTO_AWESOME,
        on_click=generate_clicked,
        style=ft.ButtonStyle(
            padding=ft.padding.all(20),
            text_style=ft.TextStyle(size=18, weight=ft.FontWeight.BOLD),
        ),
    )

    return ft.View(
        "/",
        controls=[
            ft.Row([
                ft.Text("AI Weekly Reporter", size=28, weight=ft.FontWeight.BOLD, expand=True),
                ft.IconButton(ft.icons.SETTINGS, icon_size=28, on_click=lambda e: page.go("/settings")),
            ]),
            ft.Divider(),
            ft.Container(
                content=ft.Column([
                    repo_picker,
                    ft.Divider(height=1),
                    ft.Text("Date Range", size=16, weight=ft.FontWeight.BOLD),
                    quick_btns,
                    ft.Row([since_field, ft.Text(" -> ", size=20), until_field], spacing=8),
                    ft.Divider(height=1),
                    ft.Container(content=generate_btn, alignment=ft.alignment.center, padding=20),
                    progress_bar,
                    status_text,
                ], spacing=15, scroll=ft.ScrollMode.AUTO),
                padding=30,
                expand=True,
            ),
        ],
        padding=20,
    )
