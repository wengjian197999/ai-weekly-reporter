"""
Configuration management for AI Weekly Reporter.
"""

import os
from dataclasses import dataclass, field
from typing import List, Optional


@dataclass
class Config:
    """Application configuration."""

    api_key: str = field(default_factory=lambda: os.getenv("OPENAI_API_KEY", ""))
    api_base: str = field(default_factory=lambda: os.getenv("OPENAI_API_BASE", "https://api.openai.com/v1"))
    model: str = field(default="gpt-4o")
    temperature: float = 0.3
    language: str = "zh"
    output_dir: str = "."

    @classmethod
    def from_env(cls) -> "Config":
        return cls()

    def validate(self) -> List[str]:
        errors = []
        if not self.api_key:
            errors.append(
                "OPENAI_API_KEY 未设置。请设置环境变量，或创建 .env 文件。\n"
                "  如需使用国内代理，同时设置 OPENAI_API_BASE。"
            )
        return errors
