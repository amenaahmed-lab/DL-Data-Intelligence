---
name: report-templates
description: Report formats and escalation rules for DL-Data-Intelligence stakeholder reports. Use when generating any report output.
---

# Report Templates

## Key Stakeholders

- **Mashhood (CTO)**: Process-oriented, wants metrics and structure
- **Haroon (CEO)**: Vision-oriented, wants strategic narrative
- **Sabeena (Chief of Impact)**: Program-oriented, wants field evidence
- **Waqas (Head of Programs & Ops)**: Execution and timelines focused
- **Ahmed (Head of Product)**: User experience and feasibility focused

## Weekly Principle Compliance Report

```
PRINCIPLE COMPLIANCE: [Product]
Period: Week of [Date]

APPRECIATION (Do teachers develop judgment?)
|- [Metric]: [Value]
|- STATUS: Y / ! / X

UNDERSTANDING (Do students construct mental models?)
|- [Metric]: [Value]
|- STATUS: Y / ! / X

ADAPTABILITY (Do teachers adjust based on evidence?)
|- [Metric]: [Value]
|- STATUS: Y / ! / X

CREATION (Are teachers creating or consuming?)
|- [Metric]: [Value]
|- STATUS: Y / ! / X

SOCIAL LEARNING (Building community?)
|- [Metric]: [Value]
|- STATUS: Y / ! / X
```

## Loop Status Report

```
LOOP STATUS: [Loop Number]
Period: [Date Range]

Stage                    | Count | % | Drop-off
-----------------------------------------
[Stage 1]                | X     |100| -
[Stage 2]                | X     | X%| X%
[Stage 3]                | X     | X%| X%
[Stage N]                | X     | X%| X%
-----------------------------------------
Loop Closure Rate: X%
Target: X%
Status: ON TRACK / AT RISK / FAILING
Biggest Drop-off: [Stage]
```

## THINK:DO Report

```
TURING TRAP REPORT: [Product]
Period: [Date Range]

THINK Behaviors:
|- [Behavior 1]: [Count]
|- [Behavior 2]: [Count]
|- Total THINK: [Sum]

DO Behaviors:
|- [Behavior 1]: [Count]
|- [Behavior 2]: [Count]
|- Total DO: [Sum]

THINK:DO Ratio: [Value]
Target: 0.40
Status: Y / ! / X

Verdict: AUGMENTING / AUTOMATING
```

## Escalation Rules

**Automatic Escalation Required:**
- Loop closure rate drops below 10%
- THINK:DO ratio drops below 0.15
- Any principle indicator at 0% for 2+ weeks
- Schema change affecting cross-product integration
- Finding that suggests principle definition needs revision

**Team Investigation Required (No Escalation):**
- Metric drops >20% week-over-week
- Loop stage shows >50% drop-off
- New feature launched without principle alignment

**Normal Operations (No Action):**
- Metrics within 10% of target
- Week-over-week variance <15%
- Experiments running with documented hypotheses

## Output Formats

- **Markdown (.md)** — Technical analysis with SQL shown, for results/ directory
- **HTML (.html)** — Styled stakeholder reports (Fraunces serif, DM Sans)
- **JSON (.json)** — Machine-readable aggregates for downstream processing

## Decision Rights

| Decision | Who Decides | Agent Only Sees |
|----------|-------------|-----------------|
| What rocks to pursue | Programs (for ID), FD self-direct | Conflicts with schema |
| Whether content meets schema | Validation team | Drift patterns monthly |
| Whether to ship intervention | ISL | Quarterly evidence reviews |
| HOW rock standards | Amena (once/quarter) | Exception requests |
