# NSFC Grant Assistant Skill

一个面向国家自然科学基金（NSFC / 国自然）申请书写作的 Agent Skill。它不是单纯的写作模板，而是一个带有证据收集、政策检查、写作、评审、图示规划和最终润色的工作流。

核心目标是让 AI 在辅助申请书时保持边界清晰：先确认材料、数据、政策和证据，再写作；写完必须经过严格评审；最后只在科学逻辑稳定后做语言润色。

## 架构思路

这个 skill 采用“总控工作流 + 角色代理 + 工具脚本”的结构：

```text
NSFC Grant Assistant
├── Intake / validation gate
├── Evidence Layer
│   ├── literature search
│   ├── citation verification
│   ├── policy check
│   └── template / section check
├── Agent A: Grant Architect
├── Agent B: NSFC Critic
├── Optional Revision Loop
├── Agent C: De-AI Stylist
└── Optional Outputs
    ├── figure plan
    ├── roadmap image
    └── reference list
```

与普通“帮我写一段申请书”的方式不同，这个 skill 默认不让写作代理自由发挥。文献、政策、材料、数据和临床转化路径都需要先进入 evidence packet 或 confirmed facts，再交给写作和评审角色使用。

## 主要能力

- NSFC / 国自然申请书章节起草、扩写、重写
- 摘要、立项依据、研究内容、研究方案、研究基础、可行性分析、特色与创新、年度计划等章节优化
- 多角色写作闭环：写作架构师、严格评审人、去 AI 润色编辑
- 文献检索和候选证据整理
- DOI / PMID / arXiv 标识符引用生成
- 当前年度政策、模板标题、限项和形式审查风险检查
- 概念图、技术路线图、研究内容关系图、年度计划图规划
- 简单路线图 PNG 生成
- 医学工程类项目的材料、数据、临床场景、伦理和转化路径核查

## 角色设计

### Agent A: Grant Architect

负责实质性写作和修改。它的任务不是堆砌术语，而是围绕一个核心科学问题组织申请书逻辑。

重点检查：

- 科学问题是否聚焦
- 每个研究目标是否对应材料、方法、验证和预期结果
- 是否存在未经确认的数据、样本、队列、合作或验证路径
- 医学工程项目是否说明临床问题、目标人群和转化路径

### Agent B: NSFC Critic

负责以严格评审人的视角审稿。任何实质性文本在交付前都应经过 Agent B。

它会从以下维度打分：

- Scientific Significance
- Content
- Feasibility
- Method Innovation

并给出 `Pass`、`Needs Revision` 或 `Critical Failure`。

### Agent C: De-AI Stylist

只在科学逻辑稳定后运行。它负责降低 AI 味、减少空泛连接词和模板化表达，但不能新增证据、增强结论或改变事实边界。

### Agent D: Evidence Scout

负责联网或脚本辅助的证据层工作，包括文献、政策、模板和引用核验。它不直接写申请书正文。

### Agent E: Figure Planner

负责把科学逻辑转化为图示方案，例如概念图、技术路线图、研究内容关系图和年度计划图。

## 文件结构

```text
.
├── README.md
├── LICENSE
├── .gitignore
└── nsfc-grant-assistant/
    ├── SKILL.md
    ├── agents/
    │   └── openai.yaml
    ├── references/
    │   ├── agent-a-grant-architect.md
    │   ├── agent-b-nsfc-critic.md
    │   ├── agent-c-de-ai-stylist.md
    │   ├── agent-d-evidence-scout.md
    │   ├── agent-e-figure-planner.md
    │   ├── evaluation-criteria.md
    │   ├── nsfc-section-guide.md
    │   └── policy-check-guide.md
    └── scripts/
        ├── search_literature.py
        ├── generate_references.py
        └── generate_roadmap.py
```

`nsfc-grant-assistant/SKILL.md` 是 agent 实际加载的入口文件。`references/` 只在对应任务需要时加载，避免一次性塞入过多上下文。`scripts/` 提供可重复执行的文献检索、引用生成和图示生成能力。

## 安装

如果你的 agent 平台支持从 GitHub 安装 skill，请把 skill path 指向仓库内的 `nsfc-grant-assistant` 子目录，而不是仓库根目录。例如使用 Codex skill installer 时：

```bash
python path/to/install-skill-from-github.py \
  --repo caolonghao/nsfc-grant-assistant-skill \
  --path nsfc-grant-assistant
```

也可以克隆到本地后，将子目录安装或链接到你的本地 skills 目录：

```bash
git clone https://github.com/caolonghao/nsfc-grant-assistant-skill.git
mkdir -p "${CODEX_HOME:-$HOME/.codex}/skills"
ln -s "$(cd nsfc-grant-assistant-skill && pwd)/nsfc-grant-assistant" "${CODEX_HOME:-$HOME/.codex}/skills/nsfc-grant-assistant"
```

安装后重启 Codex 或你的 agent 客户端，使新 skill 被重新加载。

## 脚本用法

### 文献检索

使用 OpenAlex API 检索候选文献：

```bash
uv run nsfc-grant-assistant/scripts/search_literature.py "brain vessel segmentation topology" --limit 20 --year-from 2022 --sort cited_by_count
uv run nsfc-grant-assistant/scripts/search_literature.py "cognitive disorder MRI foundation model" --limit 20 --sort publication_date --compact
```

检索结果应作为候选证据，不能直接等同于已核验引用。正式写入申请书前应核查 DOI、PMID、出版页面或原文。

### 引用生成

从 DOI / PMID / arXiv ID 列表生成引用：

```bash
uv run nsfc-grant-assistant/scripts/generate_references.py refs.txt --format text --output references.txt
```

`refs.txt` 每行一个标识符。

### 路线图生成

生成一个简单的技术路线图草图：

```bash
uv run nsfc-grant-assistant/scripts/generate_roadmap.py \
  --title "技术路线图" \
  --nodes "科学问题,数据构建,模型开发,外部验证,临床转化" \
  --output roadmap.png \
  --dpi 300
```

高质量正式图示仍建议先由 Agent E 产出 figure brief，再根据项目材料人工确认。

## 设计原则

- 写作之前先确认事实边界。
- 文献和政策进入 evidence layer，不让写作代理自由联网发挥。
- 写作和评审分离，避免自写自审。
- 去 AI 润色必须放在科学逻辑稳定之后。
- 政策信息以当年 NSFC 官方指南或用户提供的官方材料为准。
- 官方模板中的一级、二级标题必须保留，不应由 agent 自行改名。

## 验证

可用以下命令做可移植的结构检查：

```bash
test -f nsfc-grant-assistant/SKILL.md
test -f nsfc-grant-assistant/agents/openai.yaml
test -d nsfc-grant-assistant/references
test -d nsfc-grant-assistant/scripts
```

也可运行脚本级 smoke test：

```bash
uv run nsfc-grant-assistant/scripts/search_literature.py "brain vessel segmentation topology" --limit 2 --compact
uv run nsfc-grant-assistant/scripts/generate_roadmap.py --title "技术路线图" --nodes "科学问题,数据构建,模型开发,外部验证,临床转化" --output /tmp/nsfc-roadmap-test.png --dpi 120
```

如果要生成 `.skill` 包，请从 `nsfc-grant-assistant/` 子目录打包，并在打包前清理测试生成物：

```bash
find nsfc-grant-assistant -type d -name __pycache__ -prune -exec rm -rf {} +
python path/to/package_skill.py nsfc-grant-assistant ./dist
```

## Credit

本 skill 的文献、政策和图示模块化设计受到 `njzjz/nsfc-agent-skills` 启发，并保留对该项目的明确致谢：

https://github.com/njzjz/nsfc-agent-skills

感谢该项目提供的 NSFC agent skills 组织方式和实用脚本思路。本项目在此基础上重新组织为 Codex skill 可安装的子目录结构，并将联网和工具能力放在独立 evidence layer 中，以降低申请书写作中的幻觉和政策风险。

Provenance note: this repository is a separately organized MIT-licensed implementation. It credits `njzjz/nsfc-agent-skills` for architecture inspiration and practical module ideas, but does not vendor that repository as a dependency.

## License

This project is released under the MIT License. See [LICENSE](LICENSE).
