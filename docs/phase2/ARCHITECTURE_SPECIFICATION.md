# SUARA Phase 2 — Consolidated Architecture Specification

Status: A01–A10 approved by project owner, 2026-12-25. Design baseline, not implemented or scientifically validated. Exact field schemas, algorithm equations, model winners, versions and numerical thresholds are provisional until audit/experiment gates. Read alongside MASTER_SPECIFICATION.md (objectives), MASTER_EXPERIMENT_PLAN.md (R01–R12 and P2-E01–P2-E11), DEVELOPMENT_ROADMAP.md (DR01–DR04 and M0–M6). The latter two supersede earlier provisional scheduling, pilot counts and experiment organization in the objective document. Phase 1 reference a6892546303abfb5d7a47cfe8e39807fd5953b81. No destructive migration.

## 1. Purpose and scope
Comfortable singing for casual/beginner singers first, experienced singers second. Primary outcome: human-reported comfort on independent evaluation performances, not pitch accuracy, identity retrieval, listening taste or clinical assessment. Proposed contribution: multidimensional capability functions, demand modelling and personalized demand–capability matching (DCM), including key optimization. Novelty and performance improvement require evidence. Research broadly, implement selectively; solo + AI, free local-first compute, flexible maximum 12 weeks; engine, report, experiment artifacts and demonstration. E07 and E11 conditional. No commercial integrations, accounts, mobile app, production infrastructure or other new product features during Phase 2.

## 2. Overall design and data flow
Modular monolith; one logically integrated engine with isolated worker processes only where dependency compatibility demands them. Explicit orchestration and typed interfaces; interchangeable model/algorithm adapters. Research and engine environments are separate in responsibility (not necessarily separate for every dependency). Singer and song pipelines execute independently; recommendation consumes prepared profiles, not raw audio. Offline catalog preparation plus on-demand research ingestion. Standardized assessments first; support natural/hybrid and optional adaptive. No hidden network dependency.

```mermaid
flowchart TD
    CLI[CLI / minimal demo / future API] --> O[Orchestration]
    O --> S[Singer assessment]
    O --> G[Song ingestion]
    S --> A[Common audio preparation and quality]
    G --> A
    G --> SY[Authorized symbolic / verified reference]
    A --> F[Feature extractors and adapters: pitch, notes, timing, optional timbre]
    F --> SE[Assessment measurements and evidence]
    F --> MU[Musical representation and verification]
    SY --> MU
    SE --> CP[Versioned singer capability profile]
    MU --> DP[Versioned song demand profile]
    CP --> DCM[Compatibility evaluator + aggregation + uncertainty]
    DP --> DCM
    DP --> K[Key candidate generation and demand transforms]
    CP --> K
    K -->|evaluate each candidate| DCM
    DCM -->|candidate scores| K
    DCM --> R[Ranking and evidence-based explanations]
    K --> R
    R --> OUT[Original-key and optimized-key recommendations]
    CP --> STO[(Local storage / artifact index)]
    DP --> STO
    OUT --> STO
    CFG[Contracts, configuration, provenance] -.-> O
    CFG -.-> F
    CFG -.-> DCM
    EXP[Research and experiment runner] --> O
    OUT --> EV[Independent evaluation]
    HUMAN[Held-out performances and reported comfort] --> EV
    EV --> REP[Metrics, limitations and adoption decision]
```

The diagram's key-evaluation feedback is an invocation/return, not a module import cycle. Research may call public engine interfaces; engine never imports experiments, reports, notebooks or evaluation labels. Evaluation reads persisted locked predictions and held-out outcomes through separated access. Symbolic inputs bypass audio. Supporting services are shared within Phase 2.

## 3. Modules and dependency rules
MODxx IDs retain the 12 conceptual module numbers from A01, with MOD prefix to distinguish roadmap milestones M0–M6. Names below are canonical logical responsibilities; use compact Python modules initially, split directories only when needed.

| ID | Module / suggested package | Inputs -> outputs | Responsibility |
|---|---|---|---|
| MOD01 | audio | source -> AudioArtifact + RecordingQuality | Decode, validate, assess quality, preserve native waveform/timeline, per-task resampling and optional enhancement |
| MOD02 | features.pitch | AudioArtifact -> PitchContour | Native timestamp F0/voicing, estimator adapter, confidence metadata |
| MOD03 | features.melody | source / audio / PitchContour -> NoteSequence / MusicalRepresentation | Symbolic parsing, vocal isolation or transcription routes, note segmentation and verification |
| MOD04 | features.temporal | audio / notes / score -> TemporalFeatures | Beat/onset, duration, phrase/rest analysis, reference alignment preserving raw timing |
| MOD05 | singer | assessment + shared features -> AssessmentEvidence -> SingerCapabilityProfile | Assessment policy, observed performance, capability functions, uncertainty, profile updating |
| MOD06 | song | verified representation -> SongDemandProfile | Hierarchy, singer-independent demand extraction, catalog preparation and versioned transposition transformations |
| MOD07 | features.timbre (conditional) | audio -> TimbreFeatures | Acoustic and embedding analysis; similarity separate from comfort |
| MOD08 | compatibility | SingerCapabilityProfile + SongDemandProfile -> CompatibilityResult | Baselines, event/dimension matching, interactions, hierarchical aggregation, uncertainty |
| MOD09 | key_optimization | singer + original demand + policy -> KeyOptimizationResult | Candidate generation, call compatibility on derived profiles, compare/select near-optimal keys |
| MOD10 | recommendation | profiles + compatibility/key results -> RecommendationResult | Exhaustive ranking first, optional retrieval later, separately rank original and optimized |
| MOD11 | explanations | structured compatibility/key evidence -> explanation payload | Deterministic supports, challenges, missing info and key differences; optional language renderer later |
| MOD12 | orchestration | requests, interfaces, config -> ProcessingResult | Explicit workflows, load artifacts, invoke modules, persist results, propagate status |

Supporting packages: contracts (data only), interfaces (protocols), adapters (external model calls), config, storage (interfaces + file/in-memory/SQLite implementation), provenance/logging. Keep algorithms independent of DB, GUI, CLI, external model frameworks and research scripts where possible. Dependencies point inward: interfaces/contracts do not import implementations; feature extractors do not import singer/song; singer/song do not import compatibility; compatibility does not import key/recommendation; key calls compatibility interface and song transforms; recommendation calls key and compatibility interfaces; explanations consume evidence, not raw audio. Orchestrator wires dependencies. Central contracts replace scattered competing definitions. Keep Phase 1 imports isolated; Phase 2 package name proposed suara_phase2 (avoid import collisions with existing suara), distribution name suara-phase2 and CLI suara-p2. These names are proposed implementation conventions, verify during migration.

## 4. Audio and musical representation
Preserve original/native samples and channel metadata during processing subject to consent; shared load/validity/quality foundation then task-specific preparation. Generate enhanced copies only when experimentally justified. Never equate recording quality with singing ability. Quality dimensions: background noise, clipping, signal level, vocal activity, room/reverb, temporal coverage, channels, competing sound, technical validity; estimates may be unknown. Adaptive normal/partial/re-record/reject with clear status. Track trim offsets, resampling/filter latency and coordinate mappings for original time; preserve original timing errors separate from aligned coordinates. Native timestamps first; explicit resampling for metrics, no interpolation over unvoiced/missing spans without justified policy. Record final resolved processing preset and all transformations.
Song source routes: authorized symbolic references, isolated vocal, full mix with separation/direct/transcription comparisons. Store core melody, performed contours/timing and expressive features separately; no assumption that one is more useful until tested. Infer intended melody only from available evidence; uncertain or missing spans flagged, never reconstruct missing protected content. Verification states extracted, validated (structural checks), reviewed (reference agreement/manual review); not accuracy guarantees. Store song, arrangement, source, excerpt, variant and profile version IDs. Excerpt findings not full-song claims. Hierarchy frame -> note / transition -> phrase -> section -> arrangement with source time/coverage. Catalog demand profile is singer-independent. Reuse shared pitch/temporal extractors from singer/song.

## 5. Singer capabilities, demand and DCM
Three distinct layers: extracted features, observed performance (including self-reports where collected), inferred capability. Reachability, repeatability, technical execution and comfort are separate. Evidence includes protocol, context, recording quality, source, observation count/coverage; versioned updates combine evidence using simple aggregation first. Never force strain. Capability groups VC01 pitch, VC02 pitch control, VC03 sustain, VC04 transitions, VC05 sequences, VC06 rhythm, VC07 phrases, VC08 technique/articulation optional, VC09 timbre separate/optional. Compare fixed features, context-dependent capability functions and learned representations if justified. Unknown is not zero or incapacity; extrapolation must be marked.
Demand dimensions from R07 D01 range, D02 tessitura, D03 sustain, D04 intervals, D05 rhythm/speed including melodic density/sequence context, D06 phrase/rest; D07 technique/register and D08 articulation selectively. Preserve intended vs performed layers. Feature/dimension mapping can be many-to-many; avoid double counting. Individual evaluators return scores plus evidence status and local references. Add context interactions such as pitch-duration, interval-tempo only as justified.
Conceptual matching m_e=f_theta(C_u,D_s,e) and aggregation S=A_phi(m_1,...,m_n). No formula/weight locked; mathematical DCM first. Compare actual V1, range/tessitura, nonpersonal and multidimensional/feature baselines. Replaceable mean/duration-weighted, challenging-passage/lower percentile and hybrid hierarchical aggregation. Separate estimated comfort and uncertainty/coverage; an ordinal score is not a calibrated probability. Confidence-aware ranking, conservative policies and abstention only with defined semantics. Optional learned parameters/rankers after sufficient dev data and grouped evaluation. Deterministic explanations traceable to supporting/limiting events and missing observations; no LLM requirement. Preference/taste and vocal similarity remain separate, optional future ranking inputs.

## 6. Key optimization
Candidate identity = original arrangement and demand version + signed integer semitone shift + transformation version; optional tonal key metadata, absolute pitch preserved. Include original zero shift. Exhaustive permitted shifts first; configurable range + practical/user constraints, no blind exclusion of unknown registers. Derived profiles always from versioned original: absolute MIDI n'=n+k; F0'=F0*2^(k/12); recompute tessitura/register-dependent demands, preserve relative intervals/timing/tempo when invariant, flag timbre/technique/arrangement changes not inferable. No audio rendering per candidate. Reuse same DCM scorer; compare no shift, coverage, midpoint, tessitura and DCM policies. Separate comfort-first, adjustment preference and confidence-aware objectives, retain raw comfort. Near-optimal alternatives and no-change option; thresholds based on pilot/uncertainty not arbitrary. Output original, candidate evaluations, preferred and alternatives or abstain, gain/limitations and provenance. Authorized existing audio transformation for selected study conditions separate from mathematical optimization, quality checked; never synthesize missing protected material. Cache only by version/config/input identity, vectorize after measurement; pruning optional after exhaustive reference.

## 7. Integration contract registry
Central typed data models, validated at boundaries, controlled compatible extensions or explicit migration. Below are minimum semantic requirements, not committed JSON/Python field definitions. IC09 canonical name SingerCapabilityProfile (earlier plan VocalCapabilityProfile is an alias in prose, not second schema).

| ID | Contract | Minimum semantics / consumer |
|---|---|---|
| IC01 | AudioInput | Source ID, permitted access reference, purpose, input format/scope, metadata; audio loader |
| IC02 | AudioArtifact | Signal/ref, sample rate, channels, length, source timeline mapping, process config, provenance; extractors |
| IC03 | RecordingQuality | Quality dimensions and task-specific usability, reliability, missingness/warnings; extraction & assessment |
| IC04 | PitchContour | Native ordered timestamps, F0 Hz, voicing state, valid/missing mask, optional native confidence and semantics; note/assessment/demand |
| IC05 | NoteSequence | Note ID, absolute MIDI pitch (fractional allowed), onset/offset, duration, timeline, confidence, intended/performed label, source links; temporal & profiles |
| IC06 | TemporalFeatures | Tempo/beat unit, note events, IOI, density, transition rate, phrase/rest, original vs aligned timing/mapping and coverage; singer/song |
| IC07 | TimbreFeatures | Feature vector/embedding, model/dimension/normalization/context, validity and provenance; separate similarity or conditional DCM |
| IC08 | AssessmentEvidence | Pseudonymous singer/session/task/recording, assessment purpose, observed measures and self-reported comfort if allowed, context, support, quality; capability builder |
| IC09 | SingerCapabilityProfile | Singer/profile version, observed and inferred capabilities, function parameters/representation, uncertainty/coverage/support per context, assessment IDs, limitations; compatibility |
| IC10 | MusicalRepresentation | Source identities, intended/performed layers, frame/note/phrase/section references, coverage, verification and timing; song demand |
| IC11 | SongDemandProfile | Song/arrangement/excerpt/variant/profile IDs, scope, hierarchical demand dimensions and summary, transposition semantics, confidence, evidence refs; compatibility and key search |
| IC12 | CompatibilityResult | Profile IDs/versions, key variant, method/config, raw predicted comfort, local/hierarchical scores, supports/limits, uncertainty/coverage, abstention; ranker/optimizer |
| IC13 | KeyOptimizationResult | Original/candidate results, search constraints, selection policy, preferred/alternative shifts, gain, objective/evidence, abstention and provenance; ranking |
| IC14 | RecommendationResult | Ranking mode, ranked IDs, scores and associated key results, evidence-based explanations, uncertainty/coverage and status; CLI/demo |
| IC15 | ProvenanceRecord | Artifact IDs/lineage, checksums where permitted, schema/model/algorithm/code/config versions, manifest/split, environment and device, seeds, timestamps; all stages |
| IC16 | EvaluationRecord | Independent evaluation event, pseudonymous participant, song/excerpt/key/order, locked prediction ID, observed performance, rating/skip/familiarity; evaluation only |
| IC17 | ProcessingResult | SUCCESS/PARTIAL/FAILURE, typed payload or absence, reason codes/warnings, actual mode/model/fallback and trace ID; all boundaries |

Canonical units: time seconds with source timeline, sample index + sample rate, F0 Hz, absolute MIDI note, interval semitones, error cents signed/absolute specified, duration seconds, beat position + tempo map, BPM with beat unit, amplitude reference/scaling, dB with reference. Native confidence semantics preserved, no cross-model probability equivalence. Distinguish measured zero, unknown null, unvoiced, not assessed, invalid and unreliable; statuses/masks not magic fallback. Numeric arrays shape/finite checks, duration and identity invariants, schema versions and provenance required. No synthetic fallback in real mode; mock fixtures clearly identified. Research mode strict no model substitution; application fallback only approved and explicitly recorded; partial results with relevant missing values, fail when required inputs absent. Unexpected contract violations may raise typed exceptions, expected outcomes structured. Configuration layering default -> preset -> explicit run -> allowed overrides; record resolved settings minus secrets. Schema, algorithm and model identities separate. Unit/contract/integration/end-to-end tests including negative cases; tests establish correctness not scientific validity.

## 8. Storage, versioning and privacy
Hybrid local SQLite index and structured artifacts with replaceable repository interfaces (file and in-memory for tests/early experiments), no SQL inside numerical code. Index IDs, versions/status and searchable metadata; complete profiles JSON + arrays; NumPy for dense arrays, CSV/Parquet for tables, native audio or lossless working copies where authorized, YAML/TOML/JSON configs. Keep source metadata and derived artifacts linked, versioned, checksum/manifest/config/code lineage. Cache keys include original input, data/config/model/schema/code/profile versions and relevant context; verify integrity, invalidate dependent stale artifacts; no retention conflicts. External configurable restricted storage outside Git for raw audio, consent and identity mappings (separate restricted location), private observations/embeddings/profiles, models, runs, prediction cache and database. Pseudonymous IDs are still sensitive. Deletion includes applicable derived artifacts and caches; preserve only permitted sanitized aggregates. No sensitive data or credentials in logs, Git, checkpoints or unapproved cloud. Use only authorized sources and existing material; no external protected music acquisition or reconstruction of missing portions.

Separate data purpose (assessment vs evaluation source) from experimental partition (pilot/development/validation/test). These are orthogonal: new held-out singers may supply independent assessment evidence at inference, but held-out evaluation performances and ratings are never profile inputs or fitted parameters. Manifest locks, group by underlying singer/song and derived variants, check overlap, keep final labels inaccessible in training. Pilot first, 4–6 proposed, main 20–30 subject to feasibility and institutional/consent requirements; no forced singing, skip/rest/withdraw, missing ratings not zero. Counterbalance key order and keep predictions locked before performances. Retain original/optimized cases separately, excerpt claim boundaries.

## 9. Research infrastructure and experiment-to-module map
Authoritative script-driven runs, notebooks for learning; registry/configuration-driven candidates through common metrics. Fixture/mock vs real evidence separated. Run artifacts include manifest, resolved config, code/environment/seed, predictions, metrics (coverage/failure/exclusions too), logs, summary and sanitized figures. Shared evaluation package consumes interfaces; no independent reimplementation of adopted algorithms. Separate component accuracy, representation validation, algorithm ranking and integrated human comfort; exact primary metric/criteria lock after pilot before test. Actual Phase 1 end-to-end benchmark and same-feature algorithm comparisons identify DCM contribution. Grouped singer/song/both generalization where feasible, fit parameters within allowed groups only, repeated observations cluster-aware; paired within-singer/excerpt key study; report effect sizes/uncertainty, NDCG/rank correlation on rated candidates, MAE after dev-only score mapping, coverage and deterioration. Ablation under consistent splits, no final-test tuning. No fabricated improvement. For every method adopt/improve/defer/reject; report negative findings.

| Experiment | Modules principally tested | Required output |
|---|---|---|
| P2-E01 | MOD01 and downstream MOD02–04/05/06 | Quality, preprocessing and device robustness decision |
| P2-E02 | MOD02 | Pitch/voicing benchmark, frame contour adapter |
| P2-E03 | MOD03, MOD01/02/06 | Verified notes/contours, source routes and coverage |
| P2-E04 | MOD04, MOD03 | Temporal features, original/aligned timing |
| P2-E05 | MOD05 | Capability models, repeatability/coverage and assessment comparison |
| P2-E06 | MOD06 | Hierarchical demands, core/performed/hybrid investigation |
| P2-E07 conditional | MOD07, MOD05/06/08 | Separate identity/perceptual similarity/downstream incremental comfort decision |
| P2-E08 | MOD08, MOD10, MOD11 | DCM vs baselines, ranking, ablation, uncertainty, evidence |
| P2-E09 | MOD09, MOD06/08 | Candidate invariants, paired comfort, search policy |
| P2-E10 | MOD12 and all essential modules | Locked integrated validation, human study, real-mode demo, robustness/runtime |
| P2-E11 conditional | targeted modules only | Evidence-triggered learning/fine-tune, separate dev/held-out validation |

## 10. Technology and environments
Python-first; start investigating 3.12 (V1 uses 3.12+), exact versions audit. NumPy/SciPy core; librosa, SoundFile, FFmpeg, symbolic parser (mido/pretty_midi), pandas, scikit-learn, Pydantic, pytest, Ruff, mypy/Pyright, Matplotlib/Seaborn/Jupyter and statsmodels/mir_eval as needed. PyTorch-first neural development, original CREPE TensorFlow worker isolated where needed. Candidates CREPE/pYIN/YIN/PESTO; RMVPE song route, Demucs, Basic Pitch, symbolic/direct; Beat This!, conventional timing; ECAPA/singing-specific/MERT conditional. Check model/checkpoint/data permissions and actual performance; no install-all mandate. Mathematical DCM first, traditional ML then selective fine-tuning if justified. Investigate uv lock/dependency groups with separate phase environments, worker environments only for genuine conflicts. Windows-first audit, WSL2/Linux when compatible/needed; CPU numerical default, local NVIDIA GPU neural inference/training if available, free cloud optional with permission, no paid services. Record memory/VRAM/cold/warm timing and checkpoints for resumable experiments. CLI first, lightweight local demo after integration (Streamlit/Gradio candidate), optional API later. Lightweight CI CPU checks, real GPU opt-in. Avoid production DB, microservices, deployment, mandatory Docker, tracking platform unless demonstrated need. Technology shortlist is not validated installation.

## 11. Intended repository organization (migration after baseline audit)
```text
SUARA-System/
  README.md                 # overview and navigation
  AGENTS.md                 # cross-phase guardrails
  .gitignore
  .github/                  # only repo-wide automation
  phase1/
    README.md               # preserved old root README with adjusted links
    main_pipeline/
    experiments/            # E1–E9, unchanged IDs
    evaluation/
    docs/
    tasks/
    ...                     # remaining phase-specific files established by audit
  phase2/
    README.md
    engine/
      pyproject.toml        # proposed installable Python package
      src/suara_phase2/
        contracts/
        interfaces/
        config/
        adapters/
        audio/
        features/           # pitch, melody, temporal, optional timbre
        singer/
        song/               # includes catalog logic and demand transformations
        compatibility/      # baselines, evaluators, aggregation, uncertainty
        key_optimization/   # search/selection, reuse song transforms and DCM
        recommendation/
        explanations/
        orchestration/
        storage/
        cli.py
    research/               # R01–R12 theory and related-work notes
    experiments/            # P2-E01–P2-E11; protocol/config/scripts/notebooks/report as needed
    evaluation/             # shared metrics, manifests tooling, runners, statistics, human study
    configs/                # tracked safe presets and run configurations
    data_examples/          # permitted non-sensitive numerical fixtures and example manifests
    tests/                  # unit, contract, integration, end_to_end
    demo/                   # minimal interface, calls engine
    docs/                   # master spec, experiment plan, roadmap, this spec, audit, startup instructions
    tasks/                  # active phase task board
  shared/                   # only if genuinely stable cross-phase utilities are identified
```

Do not create empty deep trees or duplicate contracts/metrics simply to match a drawing. One schema authority in engine/contracts, optionally export generated schemas; one song transform authority in song; one DCM scorer in compatibility; one feature extractor per selected method; no duplicated recommendation implementation. Test fixtures safe and non-sensitive only. External data root outside Git (participant_data, separate consent records, song_sources, extracted_features, profiles, datasets, models, runs, cache, SQLite); configure per environment. Shared stays minimal, never a dumping ground or reason to refactor Phase 1. Preserve original Phase 1 commit, tag/reference pre-migration original, baseline test before moving and after with same inputs/settings, map old paths and imports, update CI/readmes. Do not merge main or rewrite history; review migration PR separately. Keep original historical reports/evidence intact; update links rather than measurements. Move current planning docs under phase2/docs during migration, update links. Until then they live in docs/phase2 on research branch.

## 12. Approved architecture decision ledger
A01: 1 C modular monolith + independent research; 2 B separate singer/song; 3 B contracts/adapters; 4 B interchangeable configurable models; 5 C local CPU/GPU and selective free cloud; 6 B engine/CLI/minimal demo/future interface.
A02: 1 C common foundation/task-specific prep; 2 C original + selective enhancement; 3 B multidimensional quality; 4 C adaptive partial/reject; 5 C native + task resample; 6 B preserve original timestamps/transforms; 7 B versioned presets/provenance.
A03: 1 C standardized/natural/hybrid; 2 B features/observations/capability separate; 3 D baseline/functions/optional learned; 4 B per-capability uncertainty/coverage; 5 C evidence-aware version updates simple first; 6 C replaceable policies standardized first; 7 B enforce purpose/group/provenance/profile versions.
A04: 1 C multi-source; 2 C separate core/performed/expressive; 3 C hierarchy; 4 B singer-independent demands; 5 B distinct identities; 6 C progressive verification; 7 C prepared + on-demand; 8 C excerpt/full explicit coverage; 9 B derive shifts from originals.
A05: 1 D DCM-primary modular hybrid; 2 B separate matching/aggregation/uncertainty/ranking/explanation; 3 C independent evaluators selective interactions; 4 C replaceable hierarchy/overall/local/hybrid; 5 B uncertainty separate, confidence/abstain; 6 C exhaustive first; 7 C separate original/optimized ranking; 8 B deterministic explanations optional rendering; 9 B comfort independent of taste.
A06: 1 B shared DCM; 2 B semitone/absolute pitch/arrangement/key metadata; 3 C exhaustive first; 4 C configurable constraints; 5 B transform dependent/reuse invariant/flag unsupported; 6 C replaceable objective policies; 7 B original/preferred/alternatives; 8 B separate authorized audio transformation; 9 B reproducible exhaustive before efficiency.
A07: 1 D SQLite + artifacts; 2 C suitable formats with schemas; 3 C versioned artifacts indexed; 4 B lineage/version/retention; 5 B restricted external data/pseudonymous/deletion; 6 B grouped locked manifests; 7 C standardized runs first; 8 C version-aware cache; 9 B replaceable repositories.
A08: 1 C typed validated extensible versioned contracts; 2 B central registry; 3 B canonical units/semantics/coordinates; 4 B native frames explicit alignment; 5 B availability/reliability/uncertainty/coverage separate; 6 C structured success/partial/failure exceptions/logging; 7 C strict research vs recorded application fallback; 8 B versioned resolved config; 9 B controlled schema evolution, separate IDs; 10 B lightweight orchestration; 11 B progressive tests.
A09: 1 C notebooks + reproducible scripts; 2 C progressive shared evaluation; 3 B config registry; 4 C multilevel reported comfort primary; 5 B actual V1/simple/proposed/ablations; 6 B grouped stats/paired/effect/uncertainty; 7 B shared pilot and independent performances; 8 B versioned runs; 9 B evidence-based adoption; 10 B grouped isolation and prelocked evaluation.
A10: 1 B Python-first; 2 C PyTorch-first framework-independent; 3 B established libraries, original capability/DCM; 4 B independent phase envs, isolated conflicts, uv first; 5 C Windows-first WSL2/Linux conditional; 6 C local CPU/GPU free cloud measured; 7 C math-first ML/fine-tune conditional; 8 B validation/SQLite/arrays/artifacts; 9 B notebooks + scientific scripts; 10 B CLI first/demo later/API justified; 11 B tests/lint/types/Git/CI; 12 B evidence-triggered infrastructure.

## 13. Execution rules and immediate exit gate
M0 P2-001 baseline before migration and development. Audit actual repo and local machine, permissions, dependencies, original test counts, mock vs real paths, actual pitch-range ranking and demo status. Report blockers (including prior Windows CREPE load issue); no fake results, no changes to Phase 1 algorithm. Use reviewable branch. Next migrate and verify unchanged behavior, scaffold minimum contracts and registry incrementally, run E01/E02 first. Human protocol/permissions and recruitment preparation early. End-to-end prototype before pilot; lock primary comparisons after pilot and before main test, optional E07/E11 only when justified. See TASK_BOARD.md for sequence and CODEX_STARTUP.md for bounded first task. Document deviations and owner confirmation for changes to approved requirements. Final report may find no improvement; retain best-supported method, honestly describe limitations.
