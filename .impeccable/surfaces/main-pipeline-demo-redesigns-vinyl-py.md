---
version: 1
slug: "main-pipeline-demo-redesigns-vinyl-py"
primary_target: "main_pipeline/demo/redesigns/vinyl.py"
related_targets: []
---

# SUARA demo redesign: Suara Records (T11 examiner demo)

Scope: main_pipeline/demo/redesigns/vinyl.py, the chosen redesign of demo/app.py (design A dropped). Mode: Operate (sing into the page, read the result). Audience: examiners watching a presenter's laptop or projector. Constraint: same mock pipeline call as app.py; mock values labelled where they appear; the ranker's shared explanation shown once. Main input is a live recorder (st.audio_input, 16 kHz) that analyses on stop; WAV upload sits behind a pop-over; the last-changed input wins. Open item: phone layout (recorder below dial on small screens), deferred by the user.

## Direction contract

THESIS: the screen is the comparison itself (the singer's range on a pitch scale, songs placed when they have a range), never a stack of metric cards and boxed results.
OWN-WORLD: logo burgundy ground, the tuning dial in cream glass with a lavender band and purple needle in a burgundy frame, the logo record spinning translucent behind the left half, a lavender capsule recorder, cream sleeve tracklist, Cormorant and Jost.
STORY: examiners see the dial waiting for a voice, watch someone sing, see the range light up and the needle sweep the moment recording stops, then read the ranked demo songs and that the values are mock.
FIRST VIEWPORT: the dial in the left half, vertically centred; heading, recorder (primary), upload link and track count in the right half.
FORM: radio tuning dial (own list #6, seed fdf35bc3) carried into the logo world from the brief.
FINISH: unreviewed and undocumented is unfinished; this build ends with the finish review, the verdict, DESIGN.md, and every shipping raster carrying its provenance
