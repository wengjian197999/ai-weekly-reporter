"""
CLI entry point for AI Weekly Reporter.
"""

import argparse
import os
import sys
from datetime import datetime, timedelta

from rich.console import Console
from rich.panel import Panel
from rich.progress import Progress, SpinnerColumn, TextColumn

from .git_parser import parse_commits, get_commit_stats
from .ai_generator import generate_report
from .formatter import render_report


console = Console()


def parse_args():
    parser = argparse.ArgumentParser(
        description="AI Weekly Reporter - from Git logs to weekly reports",
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument("repo", help="Git 仓库路径")
    parser.add_argument("--since", help="起始日期 (默认: 7 天前)")
    parser.add_argument("--until", help="结束日期 (默认: 今天)")
    parser.add_argument("--model", default="gpt-4o", help="AI 模型 (默认: gpt-4o)")
    parser.add_argument("--lang", choices=["zh", "en"], default="zh", help="报告语言")
    parser.add_argument("--output", "-o", help="输出文件路径")
    parser.add_argument("--api-base", help="API 地址 (默认: OPENAI_API_BASE 环境变量)")
    parser.add_argument("--api-key", help="API Key (默认: OPENAI_API_KEY 环境变量)")
    return parser.parse_args()


def main():
    args = parse_args()

    git_dir = os.path.join(args.repo, ".git")
    if not os.path.isdir(git_dir):
        console.print("[red]X[/] 不是有效的 Git 仓库: {}".format(args.repo))
        sys.exit(1)

    since = args.since or (datetime.now() - timedelta(days=7)).strftime("%Y-%m-%d")
    until = args.until or datetime.now().strftime("%Y-%m-%d")

    api_key = args.api_key or os.getenv("OPENAI_API_KEY", "")
    api_base = args.api_base or os.getenv("OPENAI_API_BASE", "https://api.openai.com/v1")
    lang = args.lang

    if not api_key:
        console.print("[red]X[/] 未设置 API Key")
        print("  请设置 OPENAI_API_KEY 环境变量，或使用 --api-key 参数")
        print("  国内用户可设置 OPENAI_API_BASE 指向兼容 API（如 DeepSeek、通义千问）")
        sys.exit(1)

    repo_name = os.path.basename(os.path.abspath(args.repo))

    try:
        console.print(Panel("[bold]AI Weekly Reporter[/]\n仓库: {}\n时间: {} -> {}".format(repo_name, since, until), style="blue"))

        with Progress(
            SpinnerColumn(),
            TextColumn("[progress.description]{task.description}"),
            console=console,
        ) as progress:
            task1 = progress.add_task("[cyan]解析 Git 历史...", total=None)
            commits = parse_commits(args.repo, since, until)
            progress.update(task1, description="[green]v 找到 {} 个提交".format(len(commits)))

            if not commits:
                console.print("[yellow]w 指定时间段内没有提交记录")
                sys.exit(0)

            stats = get_commit_stats(commits, args.repo)

            task2 = progress.add_task("[cyan]AI 分析提交记录...", total=None)
            ai_content = generate_report(
                commits=commits,
                stats=stats,
                api_key=api_key,
                api_base=api_base,
                model=args.model,
                language=lang,
            )
            progress.update(task2, description="[green]v AI 分析完成")

            task3 = progress.add_task("[cyan]生成周报...", total=None)
            report = render_report(
                repo_name=repo_name, since=since, until=until,
                commits=commits, stats=stats, ai_content=ai_content, language=lang,
            )
            progress.update(task3, description="[green]v 周报生成完成")

        if args.output:
            with open(args.output, "w", encoding="utf-8") as f:
                f.write(report)
            console.print("\n[green]V[/] 周报已保存: {}".format(args.output))
        else:
            console.print("\n" + "=" * 60)
            print(report)

    except Exception as e:
        console.print("\n[red]X 错误: {}[/]".format(e))
        sys.exit(1)


if __name__ == "__main__":
    main()
