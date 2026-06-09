"""
Report preview page — shows the generated report with export.
"""

import os
import flet as ft

from src.gui.state import AppState
from src.gui.components.stats_cards import build_stats_cards


def build_report_page(page: ft.Page) -> ft.View:
    state = AppState()

    if not state.report_data:
        page.go("/")
        return ft.View("/report", controls=[ft.Text("无报告数据")])

    data = state.report_data

    # ── Summary Section ──
    summary = ft.Container(
        content=ft.Column([
            ft.Text("📝 本周总结", size=18, weight=ft.FontWeight.BOLD),
            ft.Container(
                content=ft.Text(data.get("summary", ""), size=14),
                bgcolor=ft.colors.with_opacity(0.05, ft.colors.PRIMARY),
                padding=15,
                border_radius=8,
            ),
        ], spacing=8),
        padding=5,
    )

    # ── Categories Section ──
    cat_blocks = []
    for cat in data.get("categories", []):
        detail_parts = []
        if cat.get("commits_count"):
            detail_parts.append("提交: {} 次".format(cat["commits_count"]))
        if cat.get("files"):
            detail_parts.append("文件: {} 个".format(cat["files"]))
        detail_str = " | ".join(detail_parts) if detail_parts else ""

        cat_blocks.append(
            ft.Container(
                content=ft.Column([
                    ft.Row([
                        ft.Icon(ft.icons.FOLDER, color=ft.colors.AMBER),
                        ft.Text(cat.get("name", ""), size=16, weight=ft.FontWeight.BOLD),
                    ]),
                    ft.Text(cat.get("description", ""), size=13),
                    ft.Text(detail_str, size=12, color=ft.colors.GREY_500, italic=True) if detail_str else ft.Text(""),
                ], spacing=4),
                padding=12,
                border=ft.border.all(1, ft.colors.with_opacity(0.2, ft.colors.OUTLINE)),
                border_radius=8,
                margin=ft.margin.only(bottom=8),
            )
        )

    categories_section = ft.Column([
        ft.Text("📦 工作分类", size=18, weight=ft.FontWeight.BOLD),
        ft.Column(cat_blocks, spacing=4),
    ], spacing=8) if cat_blocks else ft.Text("")

    # ── Highlights Section ──
    highlight_items = []
    for h in data.get("highlights", []):
        highlight_items.append(
            ft.Container(
                content=ft.Row([
                    ft.Icon(ft.icons.STAR, color=ft.colors.AMBER_ACCENT, size=18),
                    ft.Column([
                        ft.Text(h.get("title", ""), size=15, weight=ft.FontWeight.BOLD),
                        ft.Text(h.get("detail", ""), size=13),
                    ], spacing=2, expand=True),
                ], spacing=8),
                padding=10,
                border_radius=6,
            )
        )

    highlights_section = ft.Column([
        ft.Text("🔥 关键成果", size=18, weight=ft.FontWeight.BOLD),
        ft.Column(highlight_items, spacing=4),
    ], spacing=8) if highlight_items else ft.Text("")

    # ── Commit Log Table ──
    commit_rows = []
    for c in state.report_commits:
        commit_rows.append(
            ft.DataRow(cells=[
                ft.DataCell(ft.Text(c.date, size=12)),
                ft.DataCell(ft.Text(c.author, size=12)),
                ft.DataCell(ft.Text(c.message, size=12)),
            ])
        )

    commit_table = ft.DataTable(
        columns=[
            ft.DataColumn(ft.Text("日期", size=13, weight=ft.FontWeight.BOLD)),
            ft.DataColumn(ft.Text("作者", size=13, weight=ft.FontWeight.BOLD)),
            ft.DataColumn(ft.Text("描述", size=13, weight=ft.FontWeight.BOLD)),
        ],
        rows=commit_rows,
        border_radius=8,
        horizontal_margin=10,
    ) if commit_rows else ft.Text("*暂无提交明细*")

    commits_section = ft.Column([
        ft.Text("📋 提交明细", size=18, weight=ft.FontWeight.BOLD),
        ft.Container(content=commit_table, padding=5),
    ], spacing=8)

    # ── Next Week ──
    next_items = []
    for item in data.get("next_week", []):
        next_items.append(
            ft.Container(
                content=ft.Column([
                    ft.Text("🎯 {}".format(item.get("suggestion", "")), size=15, weight=ft.FontWeight.BOLD),
                    ft.Text(item.get("reason", ""), size=13),
                ]),
                padding=10,
                border=ft.border.all(1, ft.colors.with_opacity(0.2, ft.colors.PRIMARY)),
                border_radius=8,
                margin=ft.margin.only(bottom=6),
            )
        )

    next_week_section = ft.Column([
        ft.Text("📌 下周建议", size=18, weight=ft.FontWeight.BOLD),
        ft.Column(next_items, spacing=4),
    ], spacing=8) if next_items else ft.Text("")

    # ── Risks ──
    risk_items = []
    for r in data.get("risk", []):
        risk_items.append(
            ft.Container(
                content=ft.Row([
                    ft.Icon(ft.icons.WARNING_AMBER, color=ft.colors.RED, size=18),
                    ft.Text(str(r) if not isinstance(r, dict) else r.get("risk", str(r)), size=13),
                ]),
                padding=8,
            )
        )

    risk_section = ft.Column([
        ft.Text("⚠️ 风险与阻塞", size=18, weight=ft.FontWeight.BOLD),
        ft.Column(risk_items, spacing=2),
    ], spacing=8) if risk_items else ft.Text("")

    # ── Export ──
    export_status = ft.Text("")

    def export_clicked(e):
        try:
            from datetime import datetime
            filename = "weekly-report-{}.md".format(datetime.now().strftime("%Y%m%d"))
            desktop = os.path.join(os.path.expanduser("~"), "Desktop")
            save_path = os.path.join(desktop, filename)
            with open(save_path, "w", encoding="utf-8") as f:
                f.write(state.report_markdown)
            export_status.value = "✓ 已导出: {}".format(filename)
            export_status.color = ft.colors.GREEN
        except Exception as ex:
            export_status.value = "❌ 导出失败: {}".format(str(ex)[:80])
            export_status.color = ft.colors.RED
        page.update()

    # ── Build View ──
    repo_name = os.path.basename(state.repo_path) if state.repo_path else ""
    content = ft.Column([
        ft.Row([
            ft.IconButton(ft.icons.ARROW_BACK, on_click=lambda e: page.go("/")),
            ft.Text("📊 Weekly Report — {}".format(repo_name), size=22, weight=ft.FontWeight.BOLD, expand=True),
            ft.ElevatedButton("📥 导出 Markdown", icon=ft.icons.DOWNLOAD, on_click=export_clicked),
        ]),
        ft.Divider(),
        build_stats_cards(state.report_stats),
        ft.Divider(),
        summary,
        categories_section,
        highlights_section,
        commits_section,
        next_week_section,
        risk_section,
        export_status,
        ft.Container(
            content=ft.Text("---\n*本报告由 AI Weekly Reporter 自动生成*", size=12, color=ft.colors.GREY_500),
            padding=ft.padding.only(top=20),
        ),
    ], spacing=12, scroll=ft.ScrollMode.AUTO)

    return ft.View(
        "/report",
        controls=[
            ft.Container(content=content, padding=20, expand=True),
        ],
        padding=0,
    )
