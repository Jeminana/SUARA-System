# SUARA System — Phase 2 master specification

Status: objectives approved by project owner; research design and numeric targets to be refined after baseline/pilot.  
Planning window: 2026-12-21 through approximately 2027-03-21 (finish earlier when evidence gates are satisfied).  
Phase 1 reference: `a6892546303abfb5d7a47cfe8e39807fd5953b81` (main, 2026-11-30).
This document does not change the Phase 1 code or claim experimental success.

## 1. Purpose and confirmed decisions

Develop and validate an explainable voice-based recommendation engine matching a singer's individual vocal capabilities to song demands to identify comfortable songs and suitable keys.

- Primary users: casual and beginner singers; secondary: experienced singers.
- Compatibility comprises reachability, comfort and technical capability. Vocal aesthetics/timbre similarity is a separate research track; preference personalization is deferred.
- Research broadly; implement selectively based on evidence and feasibility.
- Original research direction: a unified framework for singer capability modelling, musical demand modelling, and personalized compatibility ranking including key optimization. Novelty remains a literature-review question.
- Benchmark existing models before considering fine-tuning. Fine-tuning is not mandatory. Do not train a large model from scratch just to claim novelty.
- Evaluation: component benchmarks, profile validation, controlled human evaluation, baseline comparisons, ablation studies. Pilot followed by 20–30 participants subject to feasibility. Numerical thresholds locked after baseline/pilot and before final evaluation.
- Solo researcher with AI assistance; zero-cost budget; local GPU plus free cloud computing where permitted and practical; flexible milestone-based schedule; theoretical and practical learning.
- Deliverables: integrated engine, research report, reproducible experiment results and demonstration prototype.
- Authorized existing songs/excerpts, consented participant recordings, permitted research datasets and synthetic audio are eligible. Private research does not itself confer permission to copy, train on or redistribute music. Do not commit private recordings, embeddings, copyrighted audio, credentials or generated model weights. No cloud upload of sensitive recordings without appropriate authorization and consent; prefer local processing. Record sources, permissions, retention and deletion policies.
- Defer new public product features, commercial streaming integration, accounts, preferences, mobile app, and deployment until core research closes.

## 2. Research objectives and questions

RQ1 — Can a singer capability representation (reachable vs comfortable pitch, pitch control, timing and other justified dimensions, plus uncertainty) predict reported comfort better than observed min/max alone?
RQ2 — Which musical demands (pitch distribution/tessitura, intervals, duration, rhythm, phrase demands and other justified features) improve comfort prediction, and can they be extracted reliably?
RQ3 — Can the proposed singer–song compatibility ranking and semitone key optimization outperform Phase 1 and simpler baselines on unseen users, with understandable explanations?
RQ4 — Separately, can singing-specific embeddings represent perceptual vocal similarity better than MFCC/ECAPA identity-oriented baselines? Do not equate same-singer retrieval with cross-person aesthetic similarity.
RQ5 — What accuracy, reproducibility, failure modes, computational costs and data limitations characterize the selected methods?

Investigate pitch/range, pitch accuracy and stability, rhythm/timing, endurance/phrase demands, dynamics/techniques and timbre/aesthetics. Technical capability is not equivalent to comfort; test its incremental relevance rather than assuming weights. Avoid clinical claims or requests for strained singing. Short samples show observed performance; missing capability is unknown rather than low capability. Comfort is singer-reported in context, not a diagnosis.

## 3. Initial repository audit (static reading, no test execution)

Observed on pinned Phase 1 commit:
- `main_pipeline/src/suara/pipeline.py`: sequential orchestrator with injectable preprocessing, pitch, timbre and ranker; explicit real-mode inputs and mock provenance enforcement. Retain this pattern and error validation.
- `main_pipeline/src/suara/contracts.py`: schema 1.0.0. Pitch aggregates (min/max/median/voiced ratio/confidence); voice profile = pitch + timbre; song profile = melody min/max + provenance; recommendation = score/explanation, no key shift. Richer features will require a versioned, backward-compatible migration or parallel contracts proposed after research.
- `main_pipeline/src/suara/pitch.py`: separate CREPE worker produces per-frame pitch/confidence; adapter aggregates accepted frames, losing frame sequence at the profile boundary. Candidate: expose timestamped contours through versioned research artifacts without breaking existing output.
- `main_pipeline/src/suara/recommender.py`: pitch-range-fit-v1 = 0.8 * max(0, 1 - outside_semitones/12) + 0.2 * max(0, 1 - center_distance/12), unvalidated weights. This is the preserved V1 baseline, not a calibrated comfort prediction.
- `main_pipeline/README.md`: real CLI requires explicit E3 catalog and separate CREPE environment; Windows TensorFlow load blocker was documented. Mock is default. Verify actual local hardware/environment and real-worker execution.
- `experiments/E3/handoff/song_features.json`: five prepared written-melody records per Phase 1 docs; E3 real singers' annotation re-check was pending. Need verified real-song/excerpt profiles and rights.
- E1 synthetic comparison (99.30% CREPE vs 91.67% pYIN raw pitch accuracy on clean synthetic audio; pYIN boundary confound); E6 pilot (14/14 ECAPA cross-melody identity retrieval, 7 singers); neither validates human comfort.
- `evaluation/README.md`: synthetic fixture and metrics framework; integrated human evaluation T10 not documented as complete. `tasks/TASK_BOARD.md` is historical and can lag demo commits. Preserve original task history; verify each claim.
- `main_pipeline/demo/app.py` explicitly invokes mock mode; recent Vinyl code distinguishes measured and mock pitch, but its docstring/README still describes mock behavior. Audit shared helpers and every UI route before declaring end-to-end real analysis. UI range comparison is not comfort validation.
- No tests, real inference, hardware access or private-data verification performed in this static audit.

## 4. Provisional system design

Singer audio + guided reference prompts -> audio quality, pitch/notes/timing -> singer capability profile with support and uncertainty.
Authorized song audio or verified melody score -> lead-vocal extraction/transcription as needed -> song demand profile with source/section/quality.
Singer profile + song demand + candidate transposition -> compatibility model -> ranked songs, proposed key shifts, reasons and uncertainty. Report insufficient evidence rather than fabricated scores. Preference and aesthetics stay separate. Key shifts must be tested without claiming arbitrary transpositions remove rhythm/phrase difficulty.

Retain modular adapters, contracts, meaningful errors and mock/real separation. Keep model versions, feature units, audio/excerpt provenance, split IDs, configuration and code revision traceable. Design final schema only after evaluating feature definitions.

## 5. Evaluation plan

- Level 1: pitch cent error, raw pitch accuracy, voicing/octaves, transcription F1/onset/offset, feature accuracy, latency and failure rate with verified references.
- Level 2: repeatability and agreement to participant ratings or annotated references, across takes, song excerpts, keys/devices/noise as feasible.
- Level 3 (primary): after singing assigned standardized excerpts, blinded to model predictions, participants rate overall comfort on a piloted ordinal scale; separate reachability, melody, rhythm, note/phrase sustain questions. Randomize/counterbalance order; record familiarity, key, excerpt, self-rated experience; avoid vocal strain, permit withdrawal/rest/skips; missing ratings are not failures. Optional expert ratings support technical analysis, not substitute for subjective comfort.
- Compare random, actual V1, range-only, range+tessitura, reproducible published methods or simple learned methods where feasible, and candidate V2. Same test candidates and information where method permits; distinguish fixed-key ranking and transposition tasks. Use NDCG@k and rank agreement on shared rated sets, key comfort paired comparisons, uncertainty intervals (participant-level resampling as feasible) and error analysis. Report coverage/abstentions, not only successful cases.
- Split by singer and where feasible by song; never share repeated takes between train/held-out test. Pilot/dev data for tuning; locked final evaluation data not used to choose features, weights or thresholds. Plan consent and any university research/ethics requirements before recruitment.
- Pilot 5–7 as an initial estimate; main 20–30 adjusted based on feasibility/pilot. 8–10 excerpts per singer and 20–30 catalog entries are unapproved planning estimates, not guaranteed sample sizes. Plan a balanced subset design if not all singers rate all songs.
- Ablation: remove/add validated features under equivalent splits to determine actual contribution; report negative results and efficiency tradeoffs. Aesthetic track uses distinct labels/evaluation, not core comfort scores.

## 6. Milestones and gates (provisional sequence; overlap independent work as feasible)

| Milestone | Work | Completion gate |
|---|---|---|
| M0 (first) | Freeze V1 reference; run audit and baseline reproduction, map datasets and resources | Audit report, environment manifest, test logs, failures/unknowns, actual V1 outputs or documented blockers |
| M1 | Learn relevant vocal/music/DSP/MIR and recommendation foundations; targeted literature review; evidence-backed feature candidates and evaluation protocol | Research notes, related-work matrix, prioritized hypotheses, pilot procedure and data rights plan |
| M2 | Benchmark and improve singer/song analysis; start pilot; revisit E1/E3/E6 limitations | Validated feature measurements, repeatability, baseline/pilot results; lock metrics and acceptance targets |
| M3 | Design and test compatibility algorithm/key search; compare simple/learned approaches where data supports them | Reproducible implementation, development comparisons and locked final method |
| M4 | Integrate with versioned contracts; test real pipeline and minimal demo | Tests, provenance, graceful failures, latency and verified real-mode demo |
| M5 | Held-out human evaluation, comparisons, ablation and errors | Completed evaluation with honest evidence, limitations and uncertainty |
| M6 | Final review | Engine, research report, reproducible results, demonstration and decision on deferred features |

Research and pilot recruitment preparation can run alongside baseline reproduction. Aim to start pilot preparation early; do not defer all participant work until the final month. Treat optional aesthetics/fine-tuning as gated tracks, not prerequisites for core milestones. If evidence fails to support V2, report honestly and retain the best-supported method.

## 7. First actionable task — P2-001 baseline reproduction

Owner: project owner + Codex. Status: ready; no execution yet. Work in a research branch, not main.
1. Read Phase 1 docs, task records and real/demo paths; inventory runtime dependencies and GPUs (local/free only; no paid services). Record exact package/platform versions.
2. Preserve pinned Phase 1 commit. Set up isolated environments using documented instructions; don't modify locked experiments just to pass tests.
3. Run pipeline and evaluation test suites, capture exact commands, pass/fail/skip counts, test mode and logs. Run synthetic/mock smoke test separately from actual CREPE worker + measured timbre + E3 catalog real-mode invocation. If worker fails, report error and investigate minimally; never replace it with fake measurements.
4. Inspect feature schemas and flow (timestamps, units, confidence, missingness, provenance) and trace the current UI upload/live recording path to actual mode. Verify whether any post-Phase-1 branches contain useful work; no automatic merge.
5. Identify existing authorized human data/reference tracks, catalog permissions and reusable metrics. Record availability only; do not expose private files in Git.
6. Establish reproducible baseline timings (cold vs warm, input duration, hardware, memory), rankings on verified inputs and missing human-comfort ground truth. Do not tune outputs or infer human accuracy from synthetic data.
7. Output `docs/phase2/BASELINE_AUDIT.md` with evidence paths, failures, risks, reusable modules, keep/improve/replace decisions and suggested next experiments. Record exact commands, commit and config, and whether each claim comes from code, tests or real measurements. Keep raw sensitive data and generated logs containing sensitive data out of Git.

Do not implement new models or change scoring during P2-001. After review, proceed to research topic 1: definition and measurement of vocal comfort, then foundations of pitch, range and tessitura. No final model/dataset selections before evidence review.

## 8. Working method

For each research topic: learn concepts and math at accessible depth, review literature and existing methods, evaluate relevant datasets/licensing, formulate hypothesis, design reproducible tests, implement and analyze, then document findings and integration decisions. AI assists research and implementation; project owner decides. No paid APIs or cloud commitments.
