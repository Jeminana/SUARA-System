# SUARA demo redesign: Suara Records

A redesign of the T13 demo interface (`../app.py`) for the T11 examiner demonstration, built on
the team logo in `logo/`. It runs exactly what `app.py` runs; the design and the way you give it a
voice differ.

- **Sing straight into the page.** The main input is a live microphone recorder. When you stop,
  the recording is analysed automatically. A WAV upload is still available behind
  "or upload a WAV instead"; whichever input you used last is the one analysed.
- **A tuning dial in the logo's colours** shows the range the pipeline reports as a lavender band
  on a pitch scale, and the needle sweeps to the median note. Choose a recommended song below the
  dial. When its melody range is available, the dial draws it in rose and highlights shared pitches
  in muted gold. The fictional demo tracks show “Song melody range unavailable.”
- **A sleeve tracklist** lists the ranked songs with their fixed demo scores, with liner notes
  for the voice profile.
- **A singing guide** beside the recorder: quiet room and mic close, glide like a siren from the
  lowest to the highest comfortable note, and hold both ends. The pitch adapter's range is the
  lowest and highest accepted 10 ms frame with no outlier trimming, so a clean, steady glide with no
  background sound is what makes the reading reliable.
- **The logo record** spins slowly behind the page as decoration. When a new recording or upload is
  analysed, the rest of the page fades out, the record and a tonearm glide to the centre of the screen
  (this is also the loading state), the arm cues down slowly and the grooves light up ring by ring. The
  record then glides home behind the page, and only then does the page fade back in and scroll smoothly
  down to the tracklist, so nothing overlaps on the way. It plays once per new recording; under reduced
  motion nothing moves and the scroll is instant. Outside the animation the record sits under the
  content and ignores clicks.

Up to five songs are listed (the pipeline's maximum), fewer when the catalog is smaller. Clearing the
recording clears the results.

## Run

Install the pipeline and Streamlit as in [../README.md](../README.md), then from the repository root:

```bash
main_pipeline/.venv/bin/python -m streamlit run main_pipeline/demo/redesigns/vinyl.py
```

On Windows use `main_pipeline/.venv/Scripts/python.exe`. Browsers only allow microphone access on
`localhost` or HTTPS, so record on the machine running the app; opening it from another device by
its network address will not record (upload still works).

## What it runs

`shared.analyze` makes the same call as `app.py`: `run_pipeline(path, mode="mock", top_k=...)`.
That means synthetic pitch (A2–E4) and timbre, the five fictional catalog songs, and the fixed
mock ranking (scores 0.9, 0.8, ... in song ID order). Only WAV preprocessing touches the recording.
The recorder (`st.audio_input`) produces a 16 kHz WAV, the pipeline's own rate. The page labels the
mock values where they appear, shows the ranker's explanation once, and shows pipeline errors with
recovery advice and no file paths.

## Files

- `vinyl.py`: the app.
- `shared.py`: analysis, view data, the pitch scale and tuning dial, the recording-length helper,
  inlined fonts and error advice. Tested in `main_pipeline/tests/test_demo_shared.py`.
- `fonts/`: Cormorant Garamond and Jost, inlined into the page at runtime so the demo works
  offline. Both are under the SIL Open Font License (`fonts/licenses/`).
- `assets/suara-mark-no-label.svg`: the team logo mark from `logo/`, used for the header and the
  spinning record. The file keeps its embedded C2PA provenance; the page strips that metadata only
  when inlining it.

## Known limits

- The phone layout stacks the dial and intro above the recorder, so the main control needs
  scrolling on small screens. To be revisited.
- The recorder's waveform is drawn by Streamlit; its colour is shifted to lavender with a CSS filter.
- The dial is inline SVG rendered through `st.markdown(unsafe_allow_html=True)`, because `st.html`
  strips SVG. Only escaped catalog and pipeline text is placed in it.
- After editing `shared.py`, restart the Streamlit server; it does not always reload helper modules.
- The animation is driven by a hidden state marker read with CSS `:has()` (current Chrome, Edge, Safari
  and Firefox), so the record element is never replaced mid-motion. Streamlit's grey-out of elements
  during a re-run is switched off for this page.
