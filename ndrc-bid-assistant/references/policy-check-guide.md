# NDRC Policy Check Guide

Use this file to structure policy and formal-compliance checks. Do not treat it as a substitute for the current official notice, guide, bidding document, or implementation rules.

## Source Priority

Use sources in this order:

1. User-provided current official notice, application guide, template, bidding document, system screenshot, or competent-department instruction.
2. Official NDRC / 发改委 website or official downloadable guide.
3. Official local development and reform commission notice.
4. Other official ministry, standards, statistical, or government-data source.
5. Institution or park notice that cites the official guide.
6. Older notes or cached policy summaries only as leads to verify.

Hard current-policy gate: do not give a final rule conclusion on eligibility, funding scope, funding ratio, deadlines, attachment requirements, template rules, or formal review risks without a current official source or user-provided current material.

If user-provided project facts can be used but the policy conclusion is unsupported, use a mixed status:

```text
Evidence Status: user-provided only
Current-rule status: blocked
```

Never convert a user-requested or user-assumed subsidy ratio, eligibility claim, or "符合申报条件" statement into a final conclusion unless the official source supports it.

## Required Policy Questions

Before giving policy-sensitive advice, identify:

- application year and region;
- target notice, special fund, or application channel;
- project type and supported direction;
- applicant type, ownership, qualification, credit status, and prior project status where relevant;
- total investment, requested support, and capital source;
- whether the project has received or is applying for overlapping subsidies;
- site, land, planning, energy, environmental, safety, data, or other approval status where relevant;
- whether the user is asking about official requirement, reviewer preference, or writing strategy.

## High-Risk Checks

Check these explicitly when relevant:

- eligibility and supported scope;
- funding ratio, subsidy cap, eligible cost boundary, and prohibited cost items;
- deadline, submission system, region, competent department, and recommendation process;
- same project duplicate application or subsidy duplication;
- investment authenticity and source-of-funds proof;
- required approvals, filings, permits, credit records, and integrity commitments;
- procurement, state-owned assets, tendering, and contract compliance;
- environmental, energy, safety, data security, privacy, cybersecurity, and IP risks;
- performance target table, budget performance consistency, and acceptance criteria;
- formal review risks such as missing materials, missing seals, inconsistent names, unreadable figures, or unsupported attachments.

## Output Format

```text
Policy Check:
- Status: verified | user-provided only | blocked
- Current-rule status: verified | user-provided only | blocked
- Source used:
- Applicable rule:
- Practical implication:
- Risk if ignored:
- Next action:
```

When blocked, still provide useful safe output:

1. Policy framework to verify: target notice, supported direction, applicant eligibility, funding scope, funding ratio, deadline, attachments.
2. Missing materials: exact documents or facts needed before final wording.
3. Safe wording: hedged language such as "拟围绕...开展建设，政策适配性需以...为准" instead of "已符合...".

## Guardrails

- If the source is not current official material, say so.
- If no current official or user-provided source is available for a current-rule claim, mark the conclusion blocked instead of inferring from older notes.
- If the user asks to "write it definitively", "say it meets conditions", or "say it can receive a specific subsidy ratio" without evidence, reject the certainty and provide the blocked-safe output above.
- Do not infer eligibility from partial facts.
- Do not advise hiding subsidy duplication, missing approvals, debt risk, procurement issues, conflicts, false investment, or ineligible participation.
- Distinguish formal compliance from reviewer-facing strategy.
