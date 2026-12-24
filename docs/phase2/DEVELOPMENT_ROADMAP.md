# SUARA Phase 2 — Development Roadmap

Status: approved by project owner (DR01–DR04). Dates are flexible planning windows, not commitments. See MASTER_SPECIFICATION.md and MASTER_EXPERIMENT_PLAN.md. No implementation or runtime validation is claimed.

## Final roadmap decisions
- DR01: Iterative research-driven development.
- DR02: Flexible milestones within a maximum of 12 weeks.
- DR03: Progressive integration of validated components.
- DR04: Study theory and apply it through implementation and experiments.

## Milestones (proposed 28 December 2026–21 March 2027)
| Milestone | Weeks | Scope | Exit evidence |
|---|---|---|---|
| M0 | 1 | P2-001 baseline audit; environment, existing data, permissions, tracking | Reproduced Phase 1 baseline or documented blockers; integration risks and reference commit recorded |
| M1 | 2–3 | E01–E04 preprocessing, robust pitch, melody, timing | Benchmarked feature extraction with quality/confidence and failure handling |
| M2 | 4–5 | E05–E06 capability and demand profiles; E07 conditional | Compatible measurable profiles, uncertainty and coverage, independent assessment/evaluation data design |
| M3 | 5–6 | E08–E09 DCM, key search, E10 pilot (tentatively 4–6) | Integrated engine, baseline comparisons, pilot report, lock primary evaluation criteria before final testing |
| M4 | 7–9 | E10 main study, E05/E08/E09 validation | Independent human reported comfort outcomes and grouped generalization; target 20–30 participants subject to feasibility |
| M5 | 10–11 | Analysis, ablation, errors, robustness, runtime; E11 conditional | Comparative results, uncertainty and limitations; post-test changes evaluated separately or labeled exploratory |
| M6 | 11–12 | Final report, reproducible results, engine, demonstration, buffer | Four deliverables and documented remaining limitations |

Prepare recruitment, data permissions and consent early. Keep assessment separate from evaluation excerpts; group original and shifted variants. Freeze final evaluation predictions/criteria before test outcomes are known. No forced superiority or numerical targets before feasibility and baseline results. Essential experiments ahead of conditional E07/E11; simplify methods rather than sacrifice independent validation. Use authorized audio only; do not commit private recordings, protected tracks, credentials, model weights, virtual environments, or sensitive participant data.

## Repository organization requirement (for Codex startup)
The owner wants a single repository with clearly separated Phase 1 and Phase 2 folders. Phase-specific materials stay in their phase; only genuinely reusable assets belong in a general/shared area. Keep the root clean with a project README and essential Git/agent configuration. Proposed names: phase1/, phase2/, shared/ (only as justified), .github/, .gitignore, AGENTS.md, README.md. Exact nesting awaits technical architecture and audit. Preserve Phase 1 implementation, experiments, reports, evidence and original commit history. Capture original baseline and test behavior before migration. Use a dedicated branch, move tracked files without destructive history changes, update path/import/config/CI/document links, verify before and after, report discrepancies, and use reviewable commits. Do not refactor Phase 1 merely to maximize sharing; prefer reproducibility and independent phase environments. Keep prior experiment IDs E1–E9 distinct from Phase 2 P2-E01–P2-E11. No migration has been performed by this planning document.

Next: technical architecture planning, integration contracts, final folder plan, Codex startup prompt, and baseline audit/migration tasks.