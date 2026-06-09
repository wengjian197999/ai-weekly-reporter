"""
Settings page — API key, model, theme configuration.
"""

import flet as ft
from src.gui.state import AppState


def build_settings_page(page: ft.Page) -> ft.View:
    state = AppState()

    api_key_field = ft.TextField(
        label="API Key",
        value=state.api_key,
        password=True,
        can_reveal_password=True,
        width=500,
        hint_text="sk-...",
    )
    api_base_field = ft.TextField(
        label="API Base URL",
        value=state.api_base,
        width=500,
        hint_text="https://api.openai.com/v1",
    )
    model_field = ft.Dropdown(
        label="模型",
        width=500,
        value=state.model,
        options=[
            ft.dropdown.Option("gpt-4o"),
            ft.dropdown.Option("gpt-4o-mini"),
            ft.dropdown.Option("gpt-4-turbo"),
            ft.dropdown.Option("claude-3-opus-20240229"),
            ft.dropdown.Option("claude-3-sonnet-20240229"),
            ft.dropdown.Option("deepseek-chat"),
        ],
    )
    lang_switch = ft.Switch(label="中文", value=(state.language == "zh"))
    theme_switch = ft.Switch(label="深色模式", value=(state.theme == "dark"))

    status_text = ft.Text("", color=ft.colors.GREEN)

    def save_clicked(e):
        state.api_key = api_key_field.value.strip()
        state.api_base = api_base_field.value.strip()
        state.model = model_field.value
        state.language = "zh" if lang_switch.value else "en"
        state.theme = "dark" if theme_switch.value else "light"
        page.theme_mode = ft.ThemeMode.DARK if state.theme == "dark" else ft.ThemeMode.LIGHT
        state.save()
        status_text.value = "✓ 设置已保存"
        page.update()

    def back_clicked(e):
        page.go("/")

    return ft.View(
        "/settings",
        controls=[
            ft.Row([
                ft.IconButton(ft.icons.ARROW_BACK, on_click=back_clicked),
                ft.Text("⚙️ 设置", size=28, weight=ft.FontWeight.BOLD),
            ]),
            ft.Divider(),
            ft.Container(
                content=ft.Column([
                    ft.Text("🤖 AI 提供商", size=18, weight=ft.FontWeight.BOLD),
                    api_key_field,
                    api_base_field,
                    model_field,
                    ft.Divider(),
                    ft.Text("🌐 报告设置", size=18, weight=ft.FontWeight.BOLD),
                    lang_switch,
                    theme_switch,
                    ft.Divider(),
                    ft.ElevatedButton("💾 保存设置", icon=ft.icons.SAVE, on_click=save_clicked),
                    status_text,
                ], spacing=15, scroll=ft.ScrollMode.AUTO),
                padding=30,
                expand=True,
            ),
        ],
        padding=20,
    )
