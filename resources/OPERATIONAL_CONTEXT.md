# Operational Context

Read this file before running any database query or analysis.

---

## My Strategic Bet

**Schema governance over content production.**

One structure across LP, FICO, TT, EG, assessments. We are the governance layer for instructional quality—the "teaching OS." We define schema, standards, pedagogical logic, and validation criteria. We do NOT do content production, tool building, or field deployment.

## Products

| Product | Purpose | Loop Role | Key Data |
|---------|---------|-----------|----------|
| **LP (Lesson Plans)** | Planning tool, schema-validated | Loop 1 start | Creation, edits, SLO tags |
| **DC (Digital Coach)** | Observation + AI feedback | Loop 2 core | FICO scores, feedback, actions |
| **TT (Teacher Training)** | Context-triggered modules | Loop 3 core | Completion, triggers, transfer |
| **EG (Exam Generator)** | Assessment creation | Loop 1 middle | Items, results, mastery |

## Databases

For full schema, connections, and queries see `resources/DATABASE_MAP.md`.

Quick overview: SchoolPilot (schools/teachers), Rumi (AI coaching), Digital Coach (observations), BigQuery (62.5M events), Balochistan DB (self-service). All read-only.

## Regions

| Region | Scale | Model | Key Characteristics |
|--------|-------|-------|---------------------|
| **ICT** | 342 schools | Intensive coaching | Gold standard, high coach density |
| **Balochistan** | 500 schools | UNICEF partnership | Winter program, limited infrastructure |
| **Rawalpindi** | 100 schools | Study design phase | Rigorous evaluation |
| **Punjab** | Partner-led | PSRP partners | External implementation |
| **Sindh** | Government | Self-service experiment | Testing partner independence |

## Team Structure

**Forward Deployed (FD) Teams**
- Lead: Mahrah
- Rule: Autonomy and speed
- Expectation: Ship daily/weekly, 70% failure rate expected
- Output: Problem discovery, rapid prototypes, engagement as compass

**Internally Deployed (ID) Teams**
- Lead: Saima
- Rule: Build services for multiple regions
- Expectation: Schema compliance, cross-region flexibility
- Output: Services that FD teams can integrate

## Current Priorities (2026)

1. Establish schema governance across all programs
2. Validate Digital Coach model with rigorous experiments
3. Build complete instructional OS feedback loop
4. Generate credible evidence for external positioning
5. Prove WRER -> Fidelity -> Learning outcomes correlation
