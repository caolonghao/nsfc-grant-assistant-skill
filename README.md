# Proposal Assistant Skills

这个仓库包含两个面向项目申报材料的 Agent Skill：

- `nsfc-grant-assistant`：面向国家自然科学基金（NSFC / 国自然）申请书写作。
- `ndrc-bid-assistant`：面向发改委 / NDRC 项目申报书、项目标书、可研式材料、实施方案和资金申请材料写作。

两者都不是单纯的写作模板，而是带有事实门禁、条件证据检查、写作、评审、回改、默认最终润色和可选图示规划的工作流。核心目标是让 AI 在辅助申报材料时保持边界清晰：先确认材料、数据、政策和证据边界，再写作；写完必须经过严格评审；最后在逻辑稳定后自动做语言润色。

## 架构思路

两个 skill 都采用“总控工作流 + 角色代理 + 工具脚本”的结构：

```text
Proposal Assistant
├── Intake / validation gate
├── Conditional Evidence Layer
│   ├── literature search
│   ├── citation verification
│   ├── policy check
│   └── template / section check
├── Agent A: Architect
├── Agent B: Strict Critic
├── Optional Revision Loop
├── Agent C: Default Final Stylist
└── Optional Outputs
    ├── figure plan
    ├── roadmap image
    └── reference list
```

与普通“帮我写一段申请书/标书”的方式不同，这两个 skill 默认不让写作代理自由发挥。材料、数据、投资、绩效、合规和实施路径都需要进入 confirmed facts；文献、政策、模板、统计和引用等外部依据只有在任务需要时才进入 evidence packet，再交给写作和评审角色使用。

## 平台边界

这个仓库按 **Codex Skill** 的目录和运行约定维护，目标安装位置是 Codex workspace 的 `.codex/skills/` 或兼容的 Codex skill 目录。`agents/openai.yaml` 也是面向 Codex/OpenAI 界面的元数据，用来描述 skill 卡片和默认提示。

如果需要在 Claude Code 中使用，本仓库可能需要额外适配。Claude Code 可以参考 `SKILL.md` 中的工作流，但 skill 发现、上下文加载、subagent 授权、工具名称、并行代理能力、以及 `agents/openai.yaml` 的使用方式可能与 Codex 不同。因此，迁移到 Claude Code 时建议按 Claude Code 的 skill 规范重新检查目录结构、元数据和 `Agent D/A/B/C/E` 的真实 subagent 编排方式。

## Skill 选择

### `nsfc-grant-assistant`

用于 NSFC / 国自然申请书：

- NSFC / 国自然申请书章节起草、扩写、重写
- 摘要、立项依据、研究内容、研究方案、研究基础、可行性分析、特色与创新、年度计划等章节优化
- 文献检索和候选证据整理
- DOI / PMID / arXiv 标识符引用生成
- 当前年度政策、模板标题、限项和形式审查风险检查
- 概念图、技术路线图、研究内容关系图、年度计划图规划
- 医学工程类项目的材料、数据、临床场景、伦理和转化路径核查

### `ndrc-bid-assistant`

用于发改委 / NDRC 项目申报书、项目标书、可研式材料、实施方案和资金申请材料：

- 项目概况、政策依据、建设必要性、建设内容、实施方案、投资与资金筹措、绩效目标、风险控制等章节起草和回改
- 发改委项目常见口径检查：政策适配、支持方向、申报条件、资金范围、附件要求、形式审查风险
- 投资、资金来源、采购边界、绩效目标、验收指标和运营可持续性检查
- 政策依据、官方通知、地方发改委材料、统计数据、标准和项目案例的证据分层
- 项目架构图、实施路线图、资金使用结构图、绩效指标图、风险控制图规划
- 简单路线图 PNG 生成

## 角色设计

### Agent A: Architect

负责实质性写作和修改。NSFC 版围绕一个核心科学问题组织申请书逻辑；发改委版围绕政策适配、建设必要性、实施方案、投资绩效和风险合规组织标书/申报书逻辑。

重点检查：

- 事实和政策边界是否清楚
- 每个目标或建设任务是否对应方法、资源、验证或验收指标
- 是否存在未经确认的数据、样本、投资、审批、合作、资金比例或政策规则
- 面向医学工程、数字化、基础设施、产业或公共服务项目时，是否说明应用场景、服务对象和可落地路径

### Agent B: Strict Critic

负责以严格评审人的视角审稿。任何实质性文本在交付前都应经过 Agent B。

NSFC 版会从以下维度打分：

- Scientific Significance
- Content
- Feasibility
- Method Innovation

发改委版会从以下维度打分：

- Policy Fit
- Necessity
- Feasibility
- Investment / Performance Logic
- Compliance / Risk Control
- Document Readiness

并给出 `Pass`、`Needs Revision` 或 `Critical Failure`。

### Agent C: De-AI Stylist

正文类任务的默认最后一步。它只在核心逻辑稳定后运行，负责降低 AI 味、减少空泛连接词和模板化表达，但不能新增证据、增强结论、改变事实边界或改变政策/合规口径。

### Agent D: Evidence Scout

写作前的条件门禁。只有在任务涉及文献、引用、当前政策、模板规则、项目代码、统计数据、标准、官方通知或 source-backed claims 时才运行。它负责联网或脚本辅助的证据层工作，不直接写正文。

### Agent E: Figure Planner

逻辑稳定后的可选输出模块。它负责把已经通过评审或被用户确认的核心逻辑转化为图示方案。NSFC 版偏概念图、技术路线图、研究内容关系图和年度计划图；发改委版偏项目架构图、实施路线图、资金使用结构图、绩效指标图和风险控制图。

## 触发真实 subagent

这两个 skill 都内置了 Agent D/A/B/C/E 的流程，但 Codex 是否能真正调用 subagent 取决于当前会话的工具权限。为了让 Codex 有权限启动真实 subagent，使用者需要在请求里明确授权，例如：

```text
请用真实 subagent 跑完整流程，先做必要的证据核查，再起草，再严格评审和回改，最后做终稿润色。
```

```text
请并行调用 subagent：Agent D 做政策和证据核查，Agent A 起草，Agent B 严格评审，Agent C 做最终润色。
```

```text
用 subagent 执行这个 skill 的 review-revise pipeline，不要只在单 agent 里模拟 Agent A/B。
```

如果请求里没有明确提到 `subagent`、`并行代理`、`委派` 等授权词，Codex 可能不能主动启动真实 subagent。此时 skill 会执行同一套流程，但以单 agent 的 labeled stages 形式呈现，例如 `Evidence Gate`、`Agent A stage`、`Agent B stage`、`Revision stage`，或先询问是否启用真实 subagent。

## 文件结构

```text
.
├── README.md
├── LICENSE
├── .gitignore
├── scripts/
│   └── install-local-skills.sh
├── nsfc-grant-assistant/
│   ├── SKILL.md
│   ├── agents/
│   │   └── openai.yaml
│   ├── references/
│   │   ├── agent-a-grant-architect.md
│   │   ├── agent-b-nsfc-critic.md
│   │   ├── agent-c-de-ai-stylist.md
│   │   ├── agent-d-evidence-scout.md
│   │   ├── agent-e-figure-planner.md
│   │   ├── evaluation-criteria.md
│   │   ├── nsfc-section-guide.md
│   │   └── policy-check-guide.md
│   └── scripts/
│       ├── search_literature.py
│       ├── generate_references.py
│       └── generate_roadmap.py
└── ndrc-bid-assistant/
    ├── SKILL.md
    ├── agents/
    │   └── openai.yaml
    ├── references/
    │   ├── agent-a-bid-architect.md
    │   ├── agent-b-ndrc-critic.md
    │   ├── agent-c-de-ai-stylist.md
    │   ├── agent-d-evidence-scout.md
    │   ├── agent-e-figure-planner.md
    │   ├── evaluation-criteria.md
    │   ├── ndrc-section-guide.md
    │   └── policy-check-guide.md
    └── scripts/
        ├── search_literature.py
        ├── generate_references.py
        └── generate_roadmap.py
```

各 skill 子目录下的 `SKILL.md` 是 agent 实际加载的入口文件。`references/` 只在对应任务需要时加载，避免一次性塞入过多上下文。`scripts/` 提供可重复执行的文献检索、引用生成和图示生成能力。

## 安装

### 目录级安装

如果只想在某个工作目录内使用这两个 skill，而不是安装到全局 `${CODEX_HOME:-$HOME/.codex}/skills`，可以运行仓库脚本。这个仓库本身是 skill 源目录，通常应把 skill 安装到另一个实际写标书或写申请书的项目目录：

```bash
scripts/install-local-skills.sh all --workspace /path/to/your-project
```

这会把两个 skill 以符号链接安装到目标项目的 `.codex/skills/`：

```text
/path/to/your-project/.codex/skills/nsfc-grant-assistant -> <this repo>/nsfc-grant-assistant
/path/to/your-project/.codex/skills/ndrc-bid-assistant -> <this repo>/ndrc-bid-assistant
```

两个 skill 应作为两个完整目录安装到 `.codex/skills/`，不要把内部的 `references/`、`scripts/` 或 `agents/` 文件扁平合并。

也可以只安装其中一个：

```bash
scripts/install-local-skills.sh nsfc --workspace /path/to/grant-project
scripts/install-local-skills.sh ndrc --workspace /path/to/bid-project
```

如果已经知道目标 skills 目录，也可以直接传入：

```bash
scripts/install-local-skills.sh ndrc --target /path/to/your-project/.codex/skills
scripts/install-local-skills.sh all --target /path/to/your-project/.codex/skills --force
```

如果不想用符号链接，可以复制目录：

```bash
scripts/install-local-skills.sh all --workspace /path/to/your-project --copy --force
```

安装后重启 Codex 或重新加载对应 workspace，使 skill 索引刷新。

### 从 GitHub 安装

如果你的 agent 平台支持从 GitHub 安装 skill，请把 skill path 指向仓库内具体的 skill 子目录，而不是仓库根目录。

这种方式通常安装到 agent 默认 skills 位置；如果需要目录级 workspace 安装，优先克隆本仓库后使用 `scripts/install-local-skills.sh --workspace ...`。

安装 NSFC 版：

```bash
python path/to/install-skill-from-github.py \
  --repo caolonghao/nsfc-grant-assistant-skill \
  --path nsfc-grant-assistant
```

安装发改委版：

```bash
python path/to/install-skill-from-github.py \
  --repo caolonghao/nsfc-grant-assistant-skill \
  --path ndrc-bid-assistant
```

也可以克隆到本地后，用目录级安装脚本安装到指定 workspace：

```bash
git clone https://github.com/caolonghao/nsfc-grant-assistant-skill.git
cd nsfc-grant-assistant-skill
scripts/install-local-skills.sh all --workspace /path/to/your-project
```

安装后重启 Codex 或你的 agent 客户端，使新 skill 被重新加载。

## 脚本用法

### 文献检索

使用 OpenAlex API 检索候选文献：

```bash
uv run nsfc-grant-assistant/scripts/search_literature.py "brain vessel segmentation topology" --limit 20 --year-from 2022 --sort cited_by_count
uv run ndrc-bid-assistant/scripts/search_literature.py "energy saving equipment renewal performance indicators" --limit 20 --sort publication_date --compact
```

检索结果应作为候选证据，不能直接等同于已核验引用。正式写入申请书或标书前应核查 DOI、PMID、出版页面、官方来源或原文。

### 引用生成

从 DOI / PMID / arXiv ID 列表生成引用：

```bash
uv run nsfc-grant-assistant/scripts/generate_references.py refs.txt --format text --output references.txt
uv run ndrc-bid-assistant/scripts/generate_references.py refs.txt --format text --output ndrc-references.txt
```

`refs.txt` 每行一个标识符。

### 路线图生成

生成一个简单的技术路线图或项目实施路线图草图：

```bash
uv run nsfc-grant-assistant/scripts/generate_roadmap.py \
  --title "技术路线图" \
  --nodes "科学问题,数据构建,模型开发,外部验证,临床转化" \
  --output roadmap.png \
  --dpi 300

uv run ndrc-bid-assistant/scripts/generate_roadmap.py \
  --title "项目实施路线图" \
  --nodes "政策依据,建设内容,实施路径,验收指标,运营绩效" \
  --output ndrc-roadmap.png \
  --dpi 300
```

高质量正式图示仍建议先由 Agent E 产出 figure brief，再根据项目材料人工确认。

## 设计原则

- 写作之前先确认事实边界。
- 文献、政策、统计、投资、绩效和合规进入 evidence layer，不让写作代理自由联网发挥。
- 写作和评审分离，避免自写自审。
- 去 AI 润色必须放在核心逻辑稳定之后。
- NSFC 政策信息以当年 NSFC 官方指南或用户提供的官方材料为准。
- 发改委项目政策信息以当前官方通知、指南、申报系统材料、招标/申报文件或用户提供的官方材料为准。
- 官方模板中的一级、二级标题必须保留，不应由 agent 自行改名。

## 验证

可用以下命令做可移植的结构检查：

```bash
test -f nsfc-grant-assistant/SKILL.md
test -f nsfc-grant-assistant/agents/openai.yaml
test -d nsfc-grant-assistant/references
test -d nsfc-grant-assistant/scripts
test -f ndrc-bid-assistant/SKILL.md
test -f ndrc-bid-assistant/agents/openai.yaml
test -d ndrc-bid-assistant/references
test -d ndrc-bid-assistant/scripts
```

也可运行脚本级 smoke test：

```bash
uv run nsfc-grant-assistant/scripts/search_literature.py "brain vessel segmentation topology" --limit 2 --compact
uv run nsfc-grant-assistant/scripts/generate_roadmap.py --title "技术路线图" --nodes "科学问题,数据构建,模型开发,外部验证,临床转化" --output /tmp/nsfc-roadmap-test.png --dpi 120
uv run ndrc-bid-assistant/scripts/generate_roadmap.py --title "项目实施路线图" --nodes "政策依据,建设内容,实施路径,验收指标,运营绩效" --output /tmp/ndrc-roadmap-test.png --dpi 120
```

如果要生成 `.skill` 包，请从具体 skill 子目录打包，并在打包前清理测试生成物：

```bash
find nsfc-grant-assistant -type d -name __pycache__ -prune -exec rm -rf {} +
python path/to/package_skill.py nsfc-grant-assistant ./dist
find ndrc-bid-assistant -type d -name __pycache__ -prune -exec rm -rf {} +
python path/to/package_skill.py ndrc-bid-assistant ./dist
```

## Credit

本仓库的文献、政策和图示模块化设计受到 `njzjz/nsfc-agent-skills` 启发，并保留对该项目的明确致谢：

https://github.com/njzjz/nsfc-agent-skills

感谢该项目提供的 NSFC agent skills 组织方式和实用脚本思路。本项目在此基础上重新组织为 Codex skill 可安装的子目录结构，并将联网和工具能力放在独立 evidence layer 中，以降低申请书、标书和项目申报材料写作中的幻觉和政策风险。

Provenance note: this repository is a separately organized MIT-licensed implementation. It credits `njzjz/nsfc-agent-skills` for architecture inspiration and practical module ideas, but does not vendor that repository as a dependency.

## License

This project is released under the MIT License. See [LICENSE](LICENSE).
