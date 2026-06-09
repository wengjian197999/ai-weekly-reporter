"""
Global application state management.
"""

import json
import os
from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional

CONFIG_FILE = os.path.join(os.path.expanduser("~"), ".ai-weekly-reporter", "config.json")


@dataclass
class AppState:
    """Singleton application state."""
    api_key: str = ""
    api_base: str = "https://api.openai.com/v1"
    model: str = "gpt-4o"
    language: str = "zh"
    theme: str = "dark"

    repo_path: str = ""
    since: str = ""
    until: str = ""
    recent_repos: List[str] = field(default_factory=list)

    report_data: Optional[Dict[str, Any]] = None
    report_markdown: str = ""
    report_commits: List[Any] = field(default_factory=list)
    report_stats: Optional[Any] = None

    _instance: Optional["AppState"] = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance

    def load(self) -> None:
        """Load config from disk."""
        try:
            if os.path.exists(CONFIG_FILE):
                with open(CONFIG_FILE, "r", encoding="utf-8") as f:
                    data = json.load(f)
                self.api_key = data.get("api_key", "")
                self.api_base = data.get("api_base", "https://api.openai.com/v1")
                self.model = data.get("model", "gpt-4o")
                self.language = data.get("language", "zh")
                self.theme = data.get("theme", "dark")
                self.recent_repos = data.get("recent_repos", [])
        except Exception:
            pass

    def save(self) -> None:
        """Save config to disk."""
        os.makedirs(os.path.dirname(CONFIG_FILE), exist_ok=True)
        data = {
            "api_key": self.api_key,
            "api_base": self.api_base,
            "model": self.model,
            "language": self.language,
            "theme": self.theme,
            "recent_repos": self.recent_repos,
        }
        with open(CONFIG_FILE, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)

    def add_recent_repo(self, path: str) -> None:
        if path in self.recent_repos:
            self.recent_repos.remove(path)
        self.recent_repos.insert(0, path)
        self.recent_repos = self.recent_repos[:10]
