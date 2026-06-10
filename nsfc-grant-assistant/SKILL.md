---
name: nsfc-grant-assistant
description: Use when drafting, revising, critiquing, polishing, fact-checking, literature-grounding, policy-checking, or planning figures for NSFC or 国自然 grant applications.
---

<SUBAGENT-STOP>
If launched as a subagent for this workflow, do not start more subagents. Execute only the assigned role and return the requested format.
</SUBAGENT-STOP>

# NSFC Grant Assistant

## Overview

Coordinate NSFC grant work as a controlled pipeline, not as free-form writing. Separate conditional evidence collection, policy/template verification, scientific drafting, strict review, optional revision, and final style polishing.

Default pipeline:

1. Validate factual foundations and section requirements.
2. Set `Evidence Status` before drafting: `verified | user-provided only | not required | blocked`.
3. Run Agent D evidence scouting or policy checks before drafting only when facts, citations, current rules, project codes, or source-backed claims matter.
4. Launch Agent A for drafting or revision only after the evidence gate is resolved.
5. Launch Agent B before treating substantive text as ready.
6. If Agent B returns `Needs Revision` or `Critical Failure`, send the active issues back to Agent A for a bounded revision loop.
7. Launch Agent C as the default final pass for substantive draft or rewrite tasks after the scientific logic is stable.
8. Use Agent E figure planning and scripts only when requested or when the user approves a stable draft and asks for visual outputs.

## Operating Rules

Run the role workflow by default for any task that drafts, rewrites, expands, or reviews more than one paragraph. For tasks that produce or materially revise application prose, Agent C is part of the default workflow and should run after Agent B passes or after the coordinator determines the remaining issues are stylistic only.

Native subagent use depends on host tool policy. Use real role-specific subagents only when the current user request explicitly authorizes subagents, parallel agents, or delegation, or when the host policy otherwise permits it. If real subagents would improve the task but the current user request does not authorize them, ask one concise question before substantive drafting: "要不要我用真实 subagent 跑 Agent D/A/B/C 流程？" If the user does not authorize subagents, execute the same workflow as labeled single-agent stages.

Use single-agent mode only for narrow tasks, such as explaining one reviewer comment, polishing one or two sentences, or answering a small formatting question.

Do not let a writing agent invent:

- materials, samples, datasets, sample size, labels, cohorts, external validation, preliminary results, collaborators, approvals, project codes, policy rules, or citations;
- claims of novelty such as first, leading, gap-filling, or internationally advanced unless the user provides evidence or the evidence scout verifies support.

Before Agent A, set a hard Evidence Status gate:

- `verified`: Agent D, an official source, or checked bibliographic identifiers support the needed facts.
- `user-provided only`: the user supplied the facts or current-year materials; preserve this boundary in the answer.
- `not required`: the task is narrow style, structure, or internal logic work that does not depend on external evidence or current rules.
- `blocked`: required evidence is missing; do not draft final claims and ask for the missing source or facts.

Run Agent D or a policy check before drafting or finalizing rationale, novelty, significance, references, project codes, current-rule claims, or any claim that depends on current NSFC policy. Do not run Agent D by default for pure logic restructuring, rewriting against user-provided facts, or final style work when external evidence is not required.

When native subagents are both available and authorized, the coordinator must launch real role-specific subagents instead of simulating `Agent A says...` in its own voice. If a subagent call fails, retry once with a smaller context packet. If it still fails, degrade explicitly to labeled single-agent stages. When subagents are not authorized, do not claim real subagents ran; label the inline stages as `Evidence Gate`, `Agent A stage`, `Agent B stage`, `Revision stage`, and `Agent C stage` as applicable.

## Intake Gate

Before substantive writing, identify the task type:

- fresh draft
- critique only
- critique plus rewrite
- literature-grounded rewrite
- policy/template check
- figure planning
- final polish

Ask only for facts that block reliable work. Stop and request correction when the draft would require unsupported evidence.

Required factual checks:

- Experimental materials: species, strain, cell line, clinical sample type, source, sample size, inclusion/exclusion rules, acquisition conditions, and availability.
- Datasets: name/source, modality, sample size, labels, collection scenario, split or external validation plan, access status, and fit to the scientific question.
- Preliminary basis: published work, unpublished pilot data, team capability, equipment, software, collaborations, ethics status, and project dependency.
- Medical translation: target population, clinical decision point, validation pathway, safety constraints, and ethics/compliance risks.
- Template/policy: project type, application year, official section headings, page or character limits, representative-work rules, and AI-use declaration requirements.

## Context Packet

Use this compact packet for every real subagent call or labeled single-agent stage. Replace the packet each round instead of appending long history.

```text
Task Type: draft | revise | critique | polish | evidence | policy | figure
Section Scope: <target section(s)>
Project Type/Year: <青年C | 面上 | 重点 | other; year if known>
User Brief: <goal, keywords, target program, template, discipline>
Confirmed Facts: <materials, datasets, preliminary evidence, team basis>
Evidence Packet: <verified citations, policy facts, search notes, or "none">
Evidence Status: <verified | user-provided only | not required | blocked>
Latest Draft: <only current section or trimmed excerpt>
Round Summary: <max 120 words>
Critic Issues: <numbered list or "none">
Constraints: <length cap, tone, medical lens, formatting requirements>
Template/Page Constraints: <official headings, page/character caps, figure limits, or "unknown">
```

## Evidence Layer

Use Agent D or the bundled scripts when the user asks for literature, references, up-to-date policy, current guidelines, application codes, or claims that depend on external sources.

Load `references/agent-d-evidence-scout.md` for evidence collection.

Use `scripts/search_literature.py` for quick OpenAlex searches:

```bash
uv run scripts/search_literature.py "brain vessel segmentation topology" --limit 20 --year-from 2022 --sort cited_by_count
uv run scripts/search_literature.py "cognitive disorder MRI foundation model" --limit 20 --sort publication_date --compact
```

Use `scripts/generate_references.py` for DOI-based references:

```bash
uv run scripts/generate_references.py refs.txt --format text --output references.txt
```

Evidence rules:

- Treat search results as candidate evidence, not proof.
- Prefer DOI, PMID, arXiv ID, publisher page, official NSFC page, or user-provided PDF when available.
- Separate verified evidence from plausible but unverified leads.
- Do not insert references into final text unless identifiers and bibliographic details have been checked.
- For rationale, novelty, significance, references, project codes, and current-rule claims, run Agent D or a policy check first unless Evidence Status is `not required`.
- For current NSFC policy, verify from official NSFC documents or user-provided current-year materials. If neither exists, mark Evidence Status `blocked` for final rule conclusions.

## Writing Workflow

### Agent A: Grant Architect

Launch Agent A for substantive drafting or revision. Load `references/agent-a-grant-architect.md`.

Agent A must:

- build one central scientific question;
- map each aim to methods, data/materials, validation, expected output, and risk mitigation;
- use confirmed facts and verified evidence only;
- flag unsupported claims instead of filling gaps;
- preserve official section headings when provided by the template.

### Agent B: NSFC Critic

Launch Agent B after every substantive Agent A output. Load both `references/agent-b-nsfc-critic.md` and `references/evaluation-criteria.md` for every substantive review.

Agent B must score significance, content, feasibility, and method innovation; identify 2 to 4 concrete issues; and end with `Pass`, `Needs Revision`, or `Critical Failure`.

If Agent B returns `Needs Revision` or `Critical Failure`, either ask for missing facts or send the issue list back to Agent A. Do not run endless loops. After two revision rounds without new facts, surface the blocker.

### Agent C: De-AI Stylist

Run Agent C by default after Agent B passes for substantive draft or rewrite tasks. Also run Agent C when the coordinator determines all remaining issues are stylistic and no factual, evidentiary, or structural blocker remains. Load `references/agent-c-de-ai-stylist.md`.

Agent C must preserve all claims, numbers, evidence boundaries, section structure, and degree of certainty.

## Policy And Section Guidance

Load `references/nsfc-section-guide.md` when the task concerns section structure, official headings, writing strategy, or project-type differences.

Load `references/policy-check-guide.md` when the task concerns current rules, limits, project eligibility, representative works, AI declaration, project codes, or formal review risks.

Policy rules:

- Never treat cached policy notes as current law.
- Do not give a final rule conclusion on eligibility, limits, representative works, AI declarations, project codes, or template rules without a current-year official source or user-provided current-year material.
- Preserve official template headings exactly. Do not rename fixed first- or second-level headings.
- For current-year questions, cite the source used or state that the answer is based on the user-provided template/material. If neither source exists, state that the rule conclusion is blocked.

## Figure Planning

Load `references/agent-e-figure-planner.md` when the user asks for a concept figure, roadmap, technical route, research-content relationship diagram, annual plan, graphical abstract, or figure captions. Agent E is a post-logic visual planning module by default: use it after the draft logic has passed Agent B, or when the user explicitly asks for early visual planning as part of project design.

Use `scripts/generate_roadmap.py` only for simple draft roadmap figures. For high-stakes final application figures, produce a figure brief first and let the user confirm content and style before making final visuals.

```bash
uv run scripts/generate_roadmap.py --title "技术路线图" --nodes "科学问题,数据构建,模型开发,外部验证,临床转化" --output roadmap.png --dpi 300
```

## Output Contract

Present results in this order:

1. Stage status: what was checked or run.
2. Blocker or verdict, if any.
3. Claim Boundary:
   - Evidence Status: `verified | user-provided only | not required | blocked`
   - Verified claims:
   - User-provided-only claims:
   - Unsupported or blocked claims:
   - Current-rule source used, if any:
4. Draft, critique, evidence packet, policy check, or figure plan.
5. Short next-step recommendation when another round is needed.

For full-section drafting, ensure the output covers the requested pieces, typically rationale, research content/aims, methods, validation logic, research foundation, risk mitigation, and expected outcomes.

## Quantitative QA

Before presenting a ready draft, check:

- one central scientific question;
- no more than 3 major aims unless requested;
- every aim maps to methods, data/materials, validation, and risk mitigation;
- significance is based on a concrete gap, not generic importance;
- research foundation includes concrete prior basis;
- materials and datasets are plausible and matched to the validation path;
- innovation is explicit and not a routine combination;
- medical engineering projects state the clinical problem, target population, and translation path;
- references and policy claims are marked as verified or unverified.

## Resources

- `references/agent-a-grant-architect.md`
- `references/agent-b-nsfc-critic.md`
- `references/agent-c-de-ai-stylist.md`
- `references/agent-d-evidence-scout.md`
- `references/agent-e-figure-planner.md`
- `references/evaluation-criteria.md`
- `references/nsfc-section-guide.md`
- `references/policy-check-guide.md`
- `scripts/search_literature.py`
- `scripts/generate_references.py`
- `scripts/generate_roadmap.py`

## Credits

This skill's evidence, policy, and figure-planning layers were informed by the modular design of `njzjz/nsfc-agent-skills`: https://github.com/njzjz/nsfc-agent-skills. Thanks to that project for the useful NSFC skill package idea and practical script patterns.
