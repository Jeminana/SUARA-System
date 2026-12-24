# Phase 2 — Development task board

Approved roadmap DR01–DR04; initial task ordering proposed from approved architecture. All statuses below are planning statuses, not executed work. Solo project owner + Codex; dates are milestone windows, not hard daily commitments. Canonical experiment IDs are in MASTER_EXPERIMENT_PLAN.md. Read ARCHITECTURE_SPECIFICATION.md before coding. Do not reuse Phase 1 task IDs.

| Task | Milestone / window | Description | Dependencies | Exit evidence | Status |
|---|---|---|---|---|---|
| P2-001 | M0 W1 | Reproduce original Phase 1 baseline and audit environment/data/real vs mock/demo | None | BASELINE_AUDIT.md, actual commands/results/failures, environment, baseline reference | Ready |
| P2-002 | M0 W1 | Phase-separated migration, preserve original reference/tag, update links/paths/tests | P2-001 audit reviewed | Before/after equivalence or explicit blockers, path map, reviewable branch | Pending |
| P2-003 | M0–M1 W1–2 | Minimal Phase 2 packaging, contracts, configuration, fixture tests and real/mock separation | P2-002 | Install/smoke and contract tests, isolated dependencies | Pending |
| P2-004 | M0–M3 W1–6 | Protocol, permissions/advisor, data inventory, recruitment preparation, versioned manifest roles and grouping | P2-001 for inventory; can prepare in parallel | Approved protocol and rights/consent, no private data in Git | Pending |
| P2-005 | M1 W2 | E01 audio prep and quality, ordinary-device benchmark | P2-003 | Quality/preprocess adapter, coverage and robustness evidence | Pending |
| P2-006 | M1 W2 | E02 pitch benchmarks, native contour contract | P2-003; E01 overlaps | Reproducible comparisons, selected implementation or blocker | Pending |
| P2-007 | M1 W3 | E03 melody source routes and reference verification | P2-005/006; symbolic preparation early | Verified note/contour artifacts, source provenance | Pending |
| P2-008 | M1 W3 | E04 temporal features and alignment | P2-007 for note output | Timing metrics, preserved original timing | Pending |
| P2-009 | M2 W4–5 | E05 singer assessment and capability models | P2-005/006/008, protocol | Capability baseline/functions, coverage and uncertainty | Pending |
| P2-010 | M2 W4–5 | E06 demand profile modelling | P2-007/008; verified symbolic route can start earlier | Hierarchical song profiles, feature and scope verification | Pending |
| P2-011 | M2 conditional | E07 timbre contribution and separate similarity | P2-003, permissible data; defer unless core protected | Robustness/perceptual/downstream evidence, adopt/defer decision | Conditional |
| P2-012 | M3 W5–6 | E08 DCM, comparison, uncertainty/ranking/explanations | P2-009/010 | Baseline/DCM integrated scorer and comparable dev results | Pending |
| P2-013 | M3 W5–6 | E09 key search and original/optimized views | P2-012/010 | Exhaustive candidate tests, invariants, key policies | Pending |
| P2-014 | M3 W5–6 | E10 integrated real-mode CLI/demo and pilot | P2-004/012/013 | End-to-end behavior; pilot feasibility, revised approved protocol | Pending |
| P2-015 | M3–M4 W6–7 | Freeze confirmatory methods, predictions procedure, metrics/splits and analysis criteria | P2-014 | Versioned locked plan, test-label isolation | Pending |
| P2-016 | M4 W7–9 | Main human evaluation and grouped generalization | P2-015, permission and feasible recruitment | Independent assessment/evaluation, recorded predictions and ratings, skips/exclusions | Pending |
| P2-017 | M5 W10–11 | E10 comparative analysis, ablation, device robustness, runtime, uncertainty/reproducibility | P2-016 | Honest comparative evidence, clustered uncertainty, coverage, limitations | Pending |
| P2-018 | M5 conditional | E11 advanced learning/fine-tune | Specific dev benchmark weakness, permissible training data and available compute; no final-test tuning | Separate exploratory or fresh independent evaluation, compute/data cost and decision | Conditional |
| P2-019 | M6 W11–12 | Final validated engine, report, reproducible artifacts, demo, buffer | P2-017 | Four deliverables, unresolved gaps, decision on deferred scope | Pending |

Each task records owner, start/end dates, status, relevant commits, prerequisites, exact verification commands, evidence links and blockers as work occurs. Do not confuse task completion and scientific success. Before a method is adopted, capture hypothesis, baseline, configuration, results, limitations, decision. P2-004 can begin ethics/permission planning early without collecting data before approval. If time tight, defer E07/E11 and advanced interactions before compromising essential evaluation; document simplified approaches and limits. Exact dates: roadmap proposed 28 Dec 2026–21 Mar 2027, flexible milestone pacing.

First action: follow CODEX_STARTUP.md, perform P2-001 only; review audit before migration. No model implementation, dependency overhaul, or code migrations during P2-001.
