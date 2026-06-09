# AI Weekly Reporter

> 从 Git 提交记录自动生成 AI 驱动的周报

## 概述

AI Weekly Reporter 是一个 CLI 工具，连接你的 Git 仓库和 LLM API，自动分析本周代码变更，生成结构化周报。

## 快速开始

### 1. 安装

```bash
cd ai-weekly-reporter
pip install -r requirements.txt
```

### 2. 设置 API Key

```bash
# OpenAI（海外用户）
export OPENAI_API_KEY=sk-xxxx

# 国内用户（以 DeepSeek 为例）
export OPENAI_API_KEY=sk-xxxx
export OPENAI_API_BASE=https://api.deepseek.com/v1
```

### 3. 生成周报

```bash
# 默认最近 7 天
python -m src.cli /path/to/your/repo

# 指定时间范围
python -m src.cli /path/to/your/repo --since 2026-06-01 --until 2026-06-07

# 保存到文件
python -m src.cli /path/to/your/repo -o weekly-report.md

# 英文报告
python -m src.cli /path/to/your/repo --lang en
```

## 输出示例

报告包含以下板块：

| 板块 | 内容 |
|------|------|
| 📊 数据概览 | 提交数、变更文件、代码增减、贡献者 |
| 📝 本周总结 | AI 提炼的本周工作重点 |
| 📦 工作分类 | 按功能/模块分类 |
| 🔥 关键成果 | 重点产出 |
| 📋 提交明细 | 完整 commit 列表 |
| 📌 下周建议 | AI 基于进度推断的下一步方向 |
| ⚠️ 风险与阻塞 | 潜在问题 |

## 路线图

- [x] 核心 CLI 工具
- [x] Git 日志解析
- [x] AI 周报生成（支持 OpenAI / DeepSeek 等）
- [x] Markdown 格式输出
- [ ] Cursor / VS Code 插件
- [ ] Web 版（可视化报告）
- [ ] 多仓库聚合报告
- [ ] Slack / 飞书机器人推送

## GUI 模式（推荐）

### 启动

```bash
cd ai-weekly-reporter
pip install -r requirements.txt
python -m src.gui.app
```

启动后访问 http://localhost:8550 即可看到主界面。

### 使用流程

1. **设置 API Key** -> 点击右上角 ⚙️，填写 API Key
2. **选择仓库** -> 点击「浏览」选 Git 项目，或从最近仓库列表中点选
3. **选择时间** -> 点击「本周」「上周」快捷按钮，或手动输入日期
4. **一键生成** -> 点击「🔥 一键生成周报」，等待 AI 分析完成
5. **预览导出** -> 在报告页预览完整周报，点击「📥 导出 Markdown」保存

---

## CLI 模式（备用）

```bash
pip install -r requirements.txt
export OPENAI_API_KEY=sk-xxxx
python -m src.cli /path/to/your/repo
```
