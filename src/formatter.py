"""
Report formatting module.
"""

from datetime import datetime
from .git_parser import Commit, CommitStats


def render_report(repo_name, since, until, commits, stats, ai_content, language="zh"):
    lines = []

    lines.append("# Weekly Report — {}".format(repo_name))
    lines.append("")
    lines.append("> **Period:** {} → {}  |  **Generated:** {}".format(
        since, until, datetime.now().strftime("%Y-%m-%d %H:%M")))
    lines.append("")

    lines.append("## 📊 数据概览")
    lines.append("")
    lines.append("| 指标 | 数值 |")
    lines.append("|------|------|")
    lines.append("| 提交次数 | {} |".format(stats.total_commits))
    lines.append("| 变更文件 | {} |".format(stats.total_files_changed))
    lines.append("| 代码增加 | +{} |".format(stats.total_insertions))
    lines.append("| 代码删除 | -{} |".format(stats.total_deletions))
    lines.append("| 贡献者 | {} |".format(", ".join(stats.unique_authors)))
    lines.append("")

    lines.append("## 📝 本周总结")
    lines.append("")
    lines.append(ai_content.get("summary", ""))
    lines.append("")

    lines.append("## 📦 工作分类")
    lines.append("")
    cats = ai_content.get("categories", [])
    if cats:
        for cat in cats:
            lines.append("### {}".format(cat.get("name", "")))
            lines.append("")
            lines.append(cat.get("description", ""))
            lines.append("")
            detail = []
            if cat.get("commits_count"):
                detail.append("提交: {} 次".format(cat["commits_count"]))
            if cat.get("files"):
                detail.append("文件: {} 个".format(cat["files"]))
            if detail:
                lines.append("> {}".format(" | ".join(detail)))
                lines.append("")
    else:
        lines.append("*暂无分类数据*")
        lines.append("")

    lines.append("## 🔥 关键成果")
    lines.append("")
    highlights = ai_content.get("highlights", [])
    if highlights:
        for h in highlights:
            title = h.get("title", "")
            detail = h.get("detail", "")
            lines.append("- **{}**: {}".format(title, detail))
    else:
        lines.append("*暂无高亮数据*")
    lines.append("")

    lines.append("## 📋 提交明细")
    lines.append("")
    lines.append("| 日期 | 作者 | 描述 |")
    lines.append("|------|------|------|")
    for c in commits:
        lines.append("| {} | {} | {} |".format(c.date, c.author, c.message))
    lines.append("")

    lines.append("## 📌 下周建议")
    lines.append("")
    next_week = ai_content.get("next_week", [])
    if next_week:
        for item in next_week:
            lines.append("- **{}**: {}".format(item.get("suggestion", ""), item.get("reason", "")))
    else:
        lines.append("*暂无建议*")
    lines.append("")

    lines.append("## ⚠️ 风险与阻塞")
    lines.append("")
    risks = ai_content.get("risk", [])
    if risks:
        for r in risks:
            lines.append("- {}".format(r))
    else:
        lines.append("*暂无*")
    lines.append("")

    lines.append("---")
    lines.append("*本报告由 AI Weekly Reporter 自动生成*")
    lines.append("")

    return "\n".join(lines)
