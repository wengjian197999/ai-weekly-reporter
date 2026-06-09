"""
AI-powered report generation module.
"""

import json
from openai import OpenAI

from .git_parser import Commit, CommitStats

REPORT_PROMPT_TEMPLATE = """
你是一个专业的技术团队周报生成助手。请根据以下 Git 提交数据分析本周工作，生成一份结构化周报。

== 提交数据 ==
总提交数: {total_commits}
涉及文件: {total_files}
代码变更: +{insertions} / -{deletions}
贡献者: {authors}

== 详细提交记录 ==
{commit_details}

== 要求 ==
请输出 JSON 格式（不要 markdown 代码块标记），包含以下字段：
1. summary: 一段话概括本周工作重点（200字以内）
2. categories: 按功能/模块分类的工作项列表[{name, description, commits_count, files}]
3. highlights: 本周关键成果列表[{title, detail}]
4. next_week: 基于当前进度推断的下周建议方向列表[{suggestion, reason}]
5. risk: 潜在风险或阻塞项（如果没有则返回空列表）

语言：{language}
"""


def build_commit_details(commits):
    lines = []
    for c in commits:
        files_str = ", ".join(c.files_changed[:5])
        if len(c.files_changed) > 5:
            files_str += " ... (+{} files)".format(len(c.files_changed) - 5)
        lines.append("[{}] {}: {}".format(c.date, c.author, c.message))
        lines.append("  Files: {}".format(files_str))
    return "\n".join(lines)


def generate_report(commits, stats, api_key, api_base="https://api.openai.com/v1",
                    model="gpt-4o", language="zh", temperature=0.3):
    prompt = REPORT_PROMPT_TEMPLATE.format(
        total_commits=stats.total_commits,
        total_files=stats.total_files_changed,
        insertions=stats.total_insertions,
        deletions=stats.total_deletions,
        authors=", ".join(stats.unique_authors),
        commit_details=build_commit_details(commits),
        language=language,
    )

    client = OpenAI(api_key=api_key, base_url=api_base)

    response = client.chat.completions.create(
        model=model,
        messages=[
            {"role": "system", "content": "你是一个专业的技术报告分析师。严格输出 JSON。"},
            {"role": "user", "content": prompt},
        ],
        temperature=temperature,
        response_format={"type": "json_object"},
    )

    content = response.choices[0].message.content
    if content is None:
        raise RuntimeError("AI 返回了空内容")

    result = json.loads(content)

    required = {"summary", "categories", "highlights", "next_week", "risk"}
    missing = required - set(result.keys())
    if missing:
        raise RuntimeError("AI 返回缺少字段: {}".format(missing))

    return result
