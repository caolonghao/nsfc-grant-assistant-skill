---
name: ndrc-bid-assistant
description: Use when drafting, revising, critiquing, polishing, evidence-checking, policy-checking, compliance-reviewing, or planning figures for NDRC / 发改委 or local DRC project proposals, bids, funding applications, feasibility-style materials, implementation plans, or project declaration documents.
---

<SUBAGENT-STOP>
If launched as a subagent for this workflow, do not start more subagents. Execute only the assigned role and return the requested format.
</SUBAGENT-STOP>

# NDRC Bid Assistant

## Overview

Coordinate 发改委 project proposal and bid writing as a controlled pipeline, not as free-form copywriting. Separate policy basis, conditional evidence collection, project logic, drafting, strict review, revision, and final style polishing.

Default pipeline:

1. Validate project facts, policy basis, funding channel, template requirements, and compliance boundaries.
2. Set `Evidence Status` before drafting: `verified | user-provided only | not required | blocked`.
3. Run Agent D evidence or policy checks before drafting only when current policy, program notices, eligibility, funding scope, standards, statistics, project examples, or source-backed claims matter.
4. Launch Agent A for drafting or revision only after the evidence gate is resolved.
5. Launch Agent B before treating substantive text as ready.
6. If Agent B returns issues, revise through Agent A once or twice using the issue list.
7. Launch Agent C as the default final pass for substantive draft or rewrite tasks after policy logic, implementation logic, investment logic, and performance logic are stable.
8. Use Agent E figure planning and scripts only when requested or when the user approves a stable draft and asks for visual outputs.

## Operating Rules

Run the role workflow by default for any task that drafts, rewrites, expands, or reviews more than one paragraph. For tasks that produce or materially revise proposal prose, Agent C is part of the default workflow and should run after Agent B passes or after the coordinator determines the remaining issues are stylistic only.

Native subagent use depends on host tool policy. Use real role-specific subagents only when the current user request explicitly authorizes subagents, parallel agents, or delegation, or when the host policy otherwise permits it. If real subagents would improve the task but the current user request does not authorize them, ask one concise question before substantive drafting: "要不要我用真实 subagent 跑 Agent D/A/B/C 流程？" If the user does not authorize subagents, execute the same workflow as labeled single-agent stages.

Use single-agent mode only for narrow tasks, such as explaining one reviewer comment, polishing one or two sentences, or answering a small formatting question.

Do not let a writing agent invent:

- policy notices, program categories, eligibility, funding ratios, investment amounts, subsidy amounts, project codes, deadlines, approval status, land or planning approvals, energy assessment, environmental assessment, safety assessment, data sources, benchmark projects, procurement requirements, partner commitments, implementation milestones, performance indicators, or official statistics;
- claims such as national first, leading, demonstrative, filling a gap, urgently required by policy, or fully compliant unless the user provides evidence or Agent D verifies support.

Before Agent A, set a hard Evidence Status gate:

- `verified`: Agent D, an official source, or checked user-provided material supports the needed facts.
- `user-provided only`: the user supplied the facts or current-year materials; preserve this boundary in the answer.
- `not required`: the task is narrow style, structure, or internal logic work that does not depend on external evidence or current rules.
- `blocked`: required evidence is missing; do not draft final claims and ask for the missing source or facts.

Mixed evidence is common. If user-provided project facts are usable but policy, eligibility, funding ratio, deadline, attachment, or current-rule claims are blocked, report both layers explicitly:

```text
Evidence Status: user-provided only
Current-rule status: blocked
```

Run Agent D or a policy check before drafting or finalizing policy basis, eligibility, funding scope, investment/subsidy claims, project schedule requirements, compliance statements, official statistics, or current-rule claims. Do not run Agent D by default for pure logic restructuring, rewriting against user-provided facts, or final style work when external evidence is not required.

If the user asks to "write it definitively", "package it as compliant", "say it can get funding", "write a fixed subsidy ratio", or similar without evidence, refuse the unsupported conclusion and provide a safe alternative: a source-needed policy framework, missing-material list, and hedged wording.

When native subagents are both available and authorized, the coordinator must launch real role-specific subagents instead of simulating `Agent A says...` in its own voice. If a subagent call fails, retry once with a smaller context packet. If it still fails, degrade explicitly to labeled single-agent stages. When subagents are not authorized, do not claim real subagents ran; label the inline stages as `Evidence Gate`, `Agent A stage`, `Agent B stage`, `Revision stage`, and `Agent C stage` as applicable.

## Intake Gate

Before substantive writing, identify the task type:

- fresh draft
- critique only
- critique plus rewrite
- policy-grounded rewrite
- evidence/statistics support
- compliance/template check
- implementation-plan planning
- funding/performance target planning
- figure planning
- final polish

Ask only for facts that block reliable work. Stop and request correction when the draft would require unsupported evidence.

Required factual checks:

- Project identity: project name, applicant/unit, location, responsible department, project category, application year, target notice or funding channel.
- Policy basis: official notice, plan, catalogue, implementation rules, eligibility requirements, supported directions, deadline, reporting system, and source date.
- Construction content: scope, outputs, site, equipment/platform/system, technical route, capacity, service object, implementation owner, dependencies, and deliverables.
- Investment and funding: total investment, capital sources, requested support, self-raised funds, budget structure, procurement boundary, cost basis, and whether numbers are estimates or audited figures.
- Feasibility basis: approvals, land/planning, energy, environmental, safety, data security, preliminary work, team capability, suppliers/partners, and operation plan.
- Performance targets: outputs, outcomes, economic/social/ecological benefits, demonstrative effect, beneficiary group, KPI baseline, target value, verification method, and timeline.
- Risk and compliance: procurement, state-owned assets, subsidy duplication, debt risk, data/privacy, intellectual property, safety, environmental impact, and integrity commitments.
- Template/formal requirements: official headings, attachment list, page or word limits, table formats, seal/signature requirements, and file naming or upload rules.

## Context Packet

Use this compact packet for every real subagent call or labeled single-agent stage. Replace the packet each round instead of appending long history.

```text
Task Type: draft | revise | critique | polish | evidence | policy | figure
Section Scope: <target section(s)>
Project Type/Year: <central budget investment | special fund | equipment renewal | industrial project | feasibility-style material | other; year if known>
User Brief: <goal, project name, applicant, target notice, sector, location>
Confirmed Facts: <project facts, investment, outputs, approvals, milestones, team basis>
Evidence Packet: <verified policy, statistics, source notes, examples, or "none">
Evidence Status: <verified | user-provided only | not required | blocked>
Latest Draft: <only current section or trimmed excerpt>
Round Summary: <max 120 words>
Critic Issues: <numbered list or "none">
Constraints: <length cap, tone, official template, bidding style, formatting requirements>
Template/Page Constraints: <official headings, forms, attachment list, page/word caps, or "unknown">
```

## Evidence Layer

Use Agent D or the bundled scripts when the user asks for policy basis, references, statistics, current guidelines, project examples, standards, template rules, or claims that depend on external sources.

Load `references/agent-d-evidence-scout.md` for evidence collection.

Use `scripts/search_literature.py` only when technical, industrial, medical, environmental, energy, digital, or standards-related background literature is useful:

```bash
uv run scripts/search_literature.py "digital public service infrastructure evaluation" --limit 20 --year-from 2022 --sort cited_by_count
uv run scripts/search_literature.py "energy saving equipment renewal performance indicators" --limit 20 --sort publication_date --compact
```

Use `scripts/generate_references.py` for DOI-based references when academic references are needed:

```bash
uv run scripts/generate_references.py refs.txt --format text --output references.txt
```

Evidence rules:

- Treat search results as candidate evidence, not proof.
- Prefer official 发改委/NDRC sources, official local DRC notices, ministry documents, standards, statistical yearbooks, government data portals, user-provided official PDFs, and original tender/application documents.
- Separate verified evidence from plausible but unverified leads.
- Do not insert references, policy rules, statistics, funding ratios, deadlines, or eligibility conclusions into final text unless the source has been checked.
- For current policy, verify from official documents or user-provided current-year materials. If neither exists, mark Evidence Status `blocked` for final rule conclusions.

## Writing Workflow

### Agent A: Bid Architect

Launch Agent A for substantive drafting or revision. Load `references/agent-a-bid-architect.md`.

Agent A must:

- build one coherent project logic around policy fit, necessity, feasibility, implementation, investment, performance, and risk control;
- map each construction task to inputs, outputs, budget basis, schedule, responsible party, KPI, and risk mitigation;
- use confirmed facts and verified evidence only;
- flag unsupported claims instead of filling gaps;
- preserve official section headings when provided by the template.

### Agent B: NDRC Critic

Launch Agent B after every substantive Agent A output. Load both `references/agent-b-ndrc-critic.md` and `references/evaluation-criteria.md` for every substantive review.

Agent B must score policy fit, necessity, feasibility, investment/performance logic, compliance/risk control, and document readiness; identify 2 to 5 concrete issues; and end with `Pass`, `Needs Revision`, or `Critical Failure`.

If Agent B returns `Needs Revision` or `Critical Failure`, either ask for missing facts or send the issue list back to Agent A. Do not run endless loops. After two revision rounds without new facts, surface the blocker. In every revision-loop output, state whether new facts are required before another round; if no new facts are supplied, do not keep polishing the same unsupported claims.

### Agent C: De-AI Stylist

Run Agent C by default after Agent B passes for substantive draft or rewrite tasks. Also run Agent C when the coordinator determines all remaining issues are stylistic and no factual, policy, evidentiary, compliance, or structural blocker remains. Load `references/agent-c-de-ai-stylist.md`.

Agent C must preserve all claims, numbers, evidence boundaries, section structure, official terminology, and degree of certainty.

## Policy And Section Guidance

Load `references/ndrc-section-guide.md` when the task concerns section structure, official headings, writing strategy, feasibility-style structure, implementation plan structure, funding application structure, or project-type differences.

Load `references/policy-check-guide.md` when the task concerns current rules, eligibility, funding scope, deadlines, attachment requirements, investment boundaries, performance target tables, procurement/compliance risk, or formal review risks.

Policy rules:

- Never treat cached policy notes as current rules.
- Do not give a final rule conclusion on eligibility, supported scope, funding ratio, deadlines, required attachments, template rules, or formal review risks without a current official source or user-provided current material.
- Preserve official template headings exactly. Do not rename fixed first- or second-level headings.
- Distinguish official requirements, reviewer-facing strategy, and writing preference.
- For current-year questions, cite the source used or state that the answer is based on the user-provided template/material. If neither source exists, state that the rule conclusion is blocked.

## Figure Planning

Load `references/agent-e-figure-planner.md` when the user asks for a project architecture figure, construction roadmap, implementation schedule, funding-use diagram, performance target map, governance model, risk-control diagram, or figure captions. Agent E is a post-logic visual planning module by default: use it after the draft logic has passed Agent B, or when the user explicitly asks for early visual planning as part of project design.

Use `scripts/generate_roadmap.py` only for simple draft roadmap figures. For high-stakes final proposal figures, produce a figure brief first and let the user confirm content and style before making final visuals.

```bash
uv run scripts/generate_roadmap.py --title "项目实施路线图" --nodes "政策依据,建设内容,实施路径,验收指标,运营绩效" --output roadmap.png --dpi 300
```

## Output Contract

Present results in this order:

1. Stage status: what was checked or run.
2. Blocker or verdict, if any.
3. Claim Boundary:
   - Evidence Status: `verified | user-provided only | not required | blocked`
   - Current-rule status: `verified | user-provided only | not required | blocked`, when different from Evidence Status
   - Verified claims:
   - User-provided-only claims:
   - Unsupported or blocked claims:
   - Current-rule source used, if any:
4. Draft, critique, evidence packet, policy check, compliance review, or figure plan.
5. Short next-step recommendation when another round is needed.

When required policy or compliance evidence is blocked but a useful draft can still be prepared from user-provided facts, label the draft as an interim/application-preparation draft, not a final policy basis or final performance commitment.

For full-section drafting, ensure the output covers the requested pieces, typically project background, policy basis, necessity, construction content, implementation plan, investment and funding, performance targets, feasibility basis, compliance, risk mitigation, operation/sustainability, and expected benefits.

## Quantitative QA

Before presenting a ready draft, check:

- one central project logic, not a pile of policy phrases;
- every construction task maps to output, schedule, budget basis, responsible party, KPI, and risk mitigation;
- necessity is based on concrete policy demand, current bottleneck, service gap, capacity gap, or development need;
- policy fit uses source-backed language and avoids overstated compliance;
- investment and funding claims match the provided numbers and do not invent subsidy ratios;
- performance targets have measurable baseline, target value, timing, and verification method where applicable;
- missing KPI values are labeled as pending guide/material confirmation rather than invented for completeness;
- feasibility includes preliminary work, approvals, resources, organization, and operation plan;
- risk control covers schedule, budget, procurement, safety, environmental, data, integrity, and sustainability risks when relevant;
- official headings, forms, attachments, and source boundaries are preserved.

## Resources

- `references/agent-a-bid-architect.md`
- `references/agent-b-ndrc-critic.md`
- `references/agent-c-de-ai-stylist.md`
- `references/agent-d-evidence-scout.md`
- `references/agent-e-figure-planner.md`
- `references/evaluation-criteria.md`
- `references/ndrc-section-guide.md`
- `references/policy-check-guide.md`
- `scripts/search_literature.py`
- `scripts/generate_references.py`
- `scripts/generate_roadmap.py`
