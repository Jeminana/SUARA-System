"""Suara Records: the demo in the logo's world. The singer records straight into the page (a WAV
upload is the fallback), and a tuning dial in the logo's colours shows their range as a lavender
band as soon as they stop; the logo record spins behind the page as decoration.
Runs the original demo's mock pipeline, so the range, scores and songs are labelled fixtures.

    main_pipeline/.venv/bin/python -m streamlit run main_pipeline/demo/redesigns/vinyl.py
"""
from __future__ import annotations

import re

import hashlib

import streamlit as st

import shared
from shared import Analysis, Scale, Song, esc
from suara.contracts import PipelineError

st.set_page_config(page_title="Suara", page_icon="💿", layout="wide")

FONTS = shared.font_css(("Label", "cormorant-var.woff2", "500 600", "normal"),
                        ("Label", "cormorant-italic-var.woff2", "500 600", "italic"),
                        ("Sleeve", "jost-var.woff2", "400 500", "normal"))
MARK = re.sub(r"<metadata.*?</metadata>", "", (shared.HERE / "assets" / "suara-mark-no-label.svg").read_text(), flags=re.S)

CSS = """
:root {
  --deep: #400b15; --burgundy: #6e1728; --groove: #7a323b; --purple: #6f3e9d; --lavender: #cab1e8;
  --cream: #fbf0e4; --cream-2: #f3e2cf; --ink: #3a0a13; --ink-2: #6e3a44; --on-deep-2: #e2c9cf;
}
html, body, .stApp { background: var(--deep) !important; color: var(--cream); }
.stApp p, .stApp label, .stApp button, .stApp li { font-family: 'Sleeve', 'Futura', sans-serif; }
::selection { background: var(--lavender); color: var(--deep); }
:focus-visible { outline: 2px solid var(--lavender) !important; outline-offset: 3px; }
* { scrollbar-color: var(--groove) var(--deep); }
[data-testid="stMainBlockContainer"] { max-width: 1280px; padding-left: 2.5rem; padding-right: 2.5rem; }

.sr-head { display: flex; align-items: center; gap: 1.1rem; padding: 2.2rem 0 1rem; }
.sr-head svg { width: 64px; height: 64px; flex: none; }
.stApp .sr-word { font-family: 'Label', Georgia, serif !important; font-weight: 600; font-size: 3.4rem; line-height: 1; color: var(--cream);
  margin: 0 0 .3rem; letter-spacing: .01em; }
.stApp .sr-head p { margin: 0 0 0 auto; font-family: 'Label', Georgia, serif; font-style: italic; font-weight: 500;
  font-size: 1.45rem; color: var(--on-deep-2); max-width: 30ch; text-align: right; line-height: 1.35; }

/* The logo record spins behind the page as decoration: under the content, never clickable.
   When a new recording has been analysed, the rest of the page fades out, the record and tonearm glide
   to the centre, the arm cues down and the grooves light up; the record glides home and only then does
   the page fade back in and scroll to the tracklist. A hidden state marker (.sr-state) drives it, so the
   record element itself is never replaced and nothing restarts mid-motion. n0/n1 alternate per analysis
   so every animation restarts for the next recording. */
[data-testid="stMain"] { position: relative; z-index: 0; scrollbar-gutter: stable; }
.stApp [data-stale="true"] { opacity: 1; transition: none; }   /* no grey-out while Streamlit re-runs */
:root { --bg-w: min(120vh, 66vw); --bg-left: calc(var(--bg-w) * -.34); --bg-top: 50%; --bg-op: .42; --on-op: .62;
  --stage-w: min(58vh, 40vw); }
.sr-deck { position: fixed; z-index: -1; pointer-events: none; width: var(--bg-w); aspect-ratio: 1;
  left: var(--bg-left); top: var(--bg-top); translate: 0 -50%; opacity: var(--bg-op); }
.stApp:has(.sr-state.on) .sr-deck { opacity: var(--on-op); }
.sr-disc { position: absolute; inset: 0; animation: sr-spin 60s linear infinite; }
.sr-disc svg { display: block; width: 100%; height: 100%; }
@keyframes sr-spin { to { rotate: 360deg; } }
.sr-arm { position: absolute; inset: 0; width: 100%; height: 100%; overflow: visible; }
.sr-arm .arm { transform-box: view-box; transform-origin: 1060px 960px; transform: rotate(34deg); }
.stApp:has(.sr-state.on) .sr-arm .arm { transform: none; }
.sr-arm .lift, .sr-arm .shadow { transform-box: view-box; }
.sr-arm .shadow { filter: blur(6px); }
.stApp .sr-state { display: none; }
/* Result pieces stay hidden until the page fades back in, so nothing pops in mid-fade. */
@keyframes reveal { from { opacity: 0; } to { opacity: 1; } }
.sr-dial, .sr-caption, .sr-using, .sr-sleeve { animation: reveal .6s ease var(--in-at, 0s) both; }
.stApp:has(.sr-state.stage) { --in-at: 4.8s; }   /* the played marker keeps the stage class */
@keyframes deck-in-0 { from { left: var(--bg-left); top: var(--bg-top); width: var(--bg-w); translate: 0 -50%; opacity: var(--bg-op); z-index: 60; }
  to { left: 50%; top: 50%; width: var(--stage-w); translate: -56% -54%; opacity: 1; z-index: 60; } }
@keyframes deck-out-0 { 0% { left: 50%; top: 50%; width: var(--stage-w); translate: -56% -54%; opacity: 1; z-index: 60; }
  35% { z-index: 60; } 36% { z-index: -1; }
  100% { left: var(--bg-left); top: var(--bg-top); width: var(--bg-w); translate: 0 -50%; opacity: var(--on-op); z-index: -1; } }
@keyframes page-out-0 { to { opacity: 0; } }
@keyframes page-in-0 { from { opacity: 0; } to { opacity: 1; } }
@keyframes arm-in-0 { from { transform: rotate(34deg); } to { transform: none; } }
@keyframes arm-lower-0 { from { transform: translate(-8px, -18px); } to { transform: none; } }
@keyframes shadow-lower-0 { from { transform: translate(18px, 26px); opacity: .5; } to { transform: none; } }
@keyframes groove-light-0 { 0% { stroke: #7a323b; } 40% { stroke: #cab1e8; } 100% { stroke: #7a323b; } }
.stApp:has(.sr-state.stage.n0) .sr-deck { animation: deck-in-0 0.7s cubic-bezier(.65,0,.35,1) 0.15s both; }
.stApp:has(.sr-state.stage.n0) .sr-disc { animation-duration: 8s; }
.stApp:has(.sr-state.play.n0) .sr-deck { animation: deck-in-0 0.7s cubic-bezier(.65,0,.35,1) 0.15s both,
  deck-out-0 0.9s cubic-bezier(.65,0,.35,1) 4.1s forwards; }
.stApp:has(.sr-state.stage.n0) [data-testid="stMainBlockContainer"] > [data-testid="stVerticalBlock"] > :not(:has(.sr-deck)) { animation: page-out-0 0.35s ease both; }
.stApp:has(.sr-state.play.n0) [data-testid="stMainBlockContainer"] > [data-testid="stVerticalBlock"] > :not(:has(.sr-deck)) { animation: page-out-0 0.35s ease both,
  page-in-0 0.8s ease 4.8s both; }
.stApp:has(.sr-state.play.n0) .sr-arm .arm { animation: arm-in-0 1.6s cubic-bezier(.65,0,.35,1) 0.85s both; }
.stApp:has(.sr-state.play.n0) .sr-arm .lift { animation: arm-lower-0 0.9s cubic-bezier(.45,0,.55,1) 2.4s both; }
.stApp:has(.sr-state.play.n0) .sr-arm .shadow { animation: shadow-lower-0 0.9s cubic-bezier(.45,0,.55,1) 2.4s both; }
.stApp:has(.sr-state.play.n0) .sr-disc g[stroke] circle:nth-child(1) { animation: groove-light-0 .9s ease-out 3.30s both; }
.stApp:has(.sr-state.play.n0) .sr-disc g[stroke] circle:nth-child(2) { animation: groove-light-0 .9s ease-out 3.40s both; }
.stApp:has(.sr-state.play.n0) .sr-disc g[stroke] circle:nth-child(3) { animation: groove-light-0 .9s ease-out 3.50s both; }
.stApp:has(.sr-state.play.n0) .sr-disc g[stroke] circle:nth-child(4) { animation: groove-light-0 .9s ease-out 3.60s both; }
.stApp:has(.sr-state.play.n0) .sr-disc g[stroke] circle:nth-child(5) { animation: groove-light-0 .9s ease-out 3.70s both; }
.stApp:has(.sr-state.play.n0) .sr-disc g[stroke] circle:nth-child(6) { animation: groove-light-0 .9s ease-out 3.80s both; }
@keyframes deck-in-1 { from { left: var(--bg-left); top: var(--bg-top); width: var(--bg-w); translate: 0 -50%; opacity: var(--bg-op); z-index: 60; }
  to { left: 50%; top: 50%; width: var(--stage-w); translate: -56% -54%; opacity: 1; z-index: 60; } }
@keyframes deck-out-1 { 0% { left: 50%; top: 50%; width: var(--stage-w); translate: -56% -54%; opacity: 1; z-index: 60; }
  35% { z-index: 60; } 36% { z-index: -1; }
  100% { left: var(--bg-left); top: var(--bg-top); width: var(--bg-w); translate: 0 -50%; opacity: var(--on-op); z-index: -1; } }
@keyframes page-out-1 { to { opacity: 0; } }
@keyframes page-in-1 { from { opacity: 0; } to { opacity: 1; } }
@keyframes arm-in-1 { from { transform: rotate(34deg); } to { transform: none; } }
@keyframes arm-lower-1 { from { transform: translate(-8px, -18px); } to { transform: none; } }
@keyframes shadow-lower-1 { from { transform: translate(18px, 26px); opacity: .5; } to { transform: none; } }
@keyframes groove-light-1 { 0% { stroke: #7a323b; } 40% { stroke: #cab1e8; } 100% { stroke: #7a323b; } }
.stApp:has(.sr-state.stage.n1) .sr-deck { animation: deck-in-1 0.7s cubic-bezier(.65,0,.35,1) 0.15s both; }
.stApp:has(.sr-state.stage.n1) .sr-disc { animation-duration: 8s; }
.stApp:has(.sr-state.play.n1) .sr-deck { animation: deck-in-1 0.7s cubic-bezier(.65,0,.35,1) 0.15s both,
  deck-out-1 0.9s cubic-bezier(.65,0,.35,1) 4.1s forwards; }
.stApp:has(.sr-state.stage.n1) [data-testid="stMainBlockContainer"] > [data-testid="stVerticalBlock"] > :not(:has(.sr-deck)) { animation: page-out-1 0.35s ease both; }
.stApp:has(.sr-state.play.n1) [data-testid="stMainBlockContainer"] > [data-testid="stVerticalBlock"] > :not(:has(.sr-deck)) { animation: page-out-1 0.35s ease both,
  page-in-1 0.8s ease 4.8s both; }
.stApp:has(.sr-state.play.n1) .sr-arm .arm { animation: arm-in-1 1.6s cubic-bezier(.65,0,.35,1) 0.85s both; }
.stApp:has(.sr-state.play.n1) .sr-arm .lift { animation: arm-lower-1 0.9s cubic-bezier(.45,0,.55,1) 2.4s both; }
.stApp:has(.sr-state.play.n1) .sr-arm .shadow { animation: shadow-lower-1 0.9s cubic-bezier(.45,0,.55,1) 2.4s both; }
.stApp:has(.sr-state.play.n1) .sr-disc g[stroke] circle:nth-child(1) { animation: groove-light-1 .9s ease-out 3.30s both; }
.stApp:has(.sr-state.play.n1) .sr-disc g[stroke] circle:nth-child(2) { animation: groove-light-1 .9s ease-out 3.40s both; }
.stApp:has(.sr-state.play.n1) .sr-disc g[stroke] circle:nth-child(3) { animation: groove-light-1 .9s ease-out 3.50s both; }
.stApp:has(.sr-state.play.n1) .sr-disc g[stroke] circle:nth-child(4) { animation: groove-light-1 .9s ease-out 3.60s both; }
.stApp:has(.sr-state.play.n1) .sr-disc g[stroke] circle:nth-child(5) { animation: groove-light-1 .9s ease-out 3.70s both; }
.stApp:has(.sr-state.play.n1) .sr-disc g[stroke] circle:nth-child(6) { animation: groove-light-1 .9s ease-out 3.80s both; }

.stApp .sr-guide { list-style: none; counter-reset: step; margin: 0 0 .9rem; padding: 0; max-width: 48ch; }
.stApp .sr-guide li { counter-increment: step; position: relative; padding-left: 2rem; margin: 0 0 .45rem;
  color: var(--on-deep-2); font-size: .98rem; line-height: 1.4; }
.stApp .sr-guide li::before { content: counter(step); position: absolute; left: 0; top: -.15rem; font-family: 'Label', Georgia, serif;
  font-style: italic; font-weight: 600; font-size: 1.35rem; color: var(--lavender); font-variant-numeric: lining-nums; }
.stApp .sr-guide b { color: var(--cream); font-weight: 500; }
.stApp .sr-guide-note, .stApp .sr-side .sr-guide-note { color: var(--on-deep-2); font-size: .88rem; line-height: 1.4;
  opacity: .85; margin: 0 0 .9rem; max-width: 48ch; }

.sr-dial { border-radius: 14px; padding: 12px; background: var(--burgundy);
  box-shadow: 0 26px 50px -26px rgba(0,0,0,.85); }
.sr-dial svg { display: block; width: 100%; height: auto; border-radius: 6px; }
.sr-dial text { font-variant-numeric: lining-nums; }
.sr-dial svg.compact { display: none; }
.sr-needle { animation: sr-sweep 1.2s cubic-bezier(.16,1,.3,1) both; }
@keyframes sr-sweep { from { transform: translateX(var(--from)); } to { transform: none; } }
.stApp .sr-caption { color: var(--on-deep-2); font-size: 1.02rem; line-height: 1.45; margin: .9rem 0 0; min-height: 2.9em; }
.sr-caption b { color: var(--lavender); font-weight: 500; }
.stApp { --sr-song-range: #e2a2af; --sr-overlap-range: #d9bd8d; }
.sr-legend { display: flex; flex-wrap: wrap; gap: .35rem 1rem; margin-top: .65rem;
  color: var(--cream); font: .85rem 'Sleeve', sans-serif; }
.sr-legend span { display: inline-flex; align-items: center; gap: .35rem; }
.sr-legend i { width: .8em; height: .8em; border-radius: 2px; }
.sr-legend .voice { background: var(--lavender); }
.sr-legend .song { background: var(--sr-song-range); }
.sr-legend .overlap { background: var(--sr-overlap-range); }

.stApp .sr-side h2 { font-family: 'Label', Georgia, serif; font-weight: 600; font-size: 2.6rem; line-height: 1.05;
  color: var(--cream); margin: 1.6rem 0 .8rem; }
.stApp .sr-side h2 em { color: var(--lavender); font-style: italic; font-weight: 500; }
.stApp .sr-side p { color: var(--on-deep-2); font-size: 1.08rem; line-height: 1.5; margin: 0 0 1.8rem; max-width: 40ch; }
.stApp .sr-side .sr-step, .stApp .sr-step { font-family: 'Label', Georgia, serif; font-style: italic; font-weight: 600; font-size: 1.35rem;
  color: var(--cream); margin: 1.4rem 0 .5rem; }
.sr-step span { color: var(--lavender); margin-right: .5rem; }

[data-testid="stFileUploader"] [data-testid="stWidgetLabel"] { display: none; }
[data-testid="stFileUploaderDropzone"] { background: rgba(251,240,228,.06) !important; border: 1px dashed var(--groove) !important;
  border-radius: 999px !important; padding: .8rem 1rem !important; }
[data-testid="stFileUploaderDropzoneInstructions"] span { color: var(--on-deep-2) !important; }
[data-testid="stFileUploaderDropzone"] [data-testid="stBaseButton-secondary"] { background: var(--cream) !important;
  border: 0 !important; border-radius: 999px !important; padding: .4rem 1.1rem !important; }
[data-testid="stFileUploaderDropzone"] [data-testid="stBaseButton-secondary"] * { color: var(--deep) !important; font-weight: 500; }
[data-testid="stFileChip"] { background: var(--burgundy) !important; border: 0 !important; border-radius: 999px !important; }
[data-testid="stFileChip"] * { color: var(--cream) !important; }
[data-testid="stBaseButton-borderlessIcon"] { color: var(--on-deep-2) !important; }



.sr-sleeve { margin-top: 3.4rem; background: var(--cream); color: var(--ink); border-radius: 6px;
  padding: 3rem 3.2rem 2.6rem; box-shadow: 0 30px 60px -30px rgba(0,0,0,.75);
  display: grid; grid-template-columns: minmax(0, 1.7fr) minmax(0, 1fr); gap: 3.2rem; }
.stApp .sr-sleeve h2 { font-family: 'Label', Georgia, serif !important; font-weight: 600; font-size: 2.4rem; margin: 0 0 .2rem; color: var(--ink); }
.stApp .sr-sleeve h2 em { font-weight: 500; color: var(--purple); }
.sr-sleeve .lede { color: var(--ink-2); font-size: 1.02rem; margin: 0 0 1.4rem; }
.sr-tracks { list-style: none; margin: 0; padding: 0; }
.sr-track { display: grid; grid-template-columns: 2.6rem minmax(0, 1fr) auto; gap: 1rem; align-items: baseline;
  padding: 1rem 0; border-top: 1px solid #e3cdb9; }
.sr-track:last-child { border-bottom: 1px solid #e3cdb9; }
.sr-track .no { font-family: 'Label', Georgia, serif; font-style: italic; font-weight: 600; font-size: 1.7rem; color: var(--purple); }
.stApp .sr-track h3 { font-family: 'Label', Georgia, serif !important; font-weight: 600; font-size: 1.75rem; line-height: 1.1; margin: 0; color: var(--ink); }
.sr-track h3 small { white-space: nowrap; font-family: 'Sleeve', sans-serif; font-weight: 500; font-size: .85rem; letter-spacing: .12em;
  color: var(--ink-2); margin-left: .6rem; vertical-align: middle; }
.sr-track p { margin: .35rem 0 0; color: var(--ink-2); font-size: 1rem; line-height: 1.45; max-width: 58ch; }
.sr-fit { text-align: right; }
.sr-fit b { display: block; font-family: 'Label', Georgia, serif; font-weight: 600; font-size: 2rem; color: var(--ink);
  font-variant-numeric: lining-nums tabular-nums; }
.sr-fit span { font-size: .85rem; color: var(--ink-2); }
.stApp .sr-notes h3 { font-family: 'Label', Georgia, serif !important; font-style: italic; font-weight: 600; font-size: 1.6rem; margin: 0 0 .6rem; padding: 0 !important; color: var(--ink); }
.sr-more { grid-column: 1 / -1; color: var(--ink-2); font-size: .92rem; }
.sr-more summary { cursor: pointer; color: var(--ink); font-family: 'Sleeve', sans-serif; font-weight: 500; list-style: none;
  display: inline-flex; align-items: center; gap: .5rem; }
.sr-more summary::-webkit-details-marker { display: none; }
.sr-more summary::before { content: ""; width: .5rem; height: .5rem; border-right: 1.5px solid var(--purple); border-bottom: 1.5px solid var(--purple);
  transform: rotate(-45deg); transition: transform .2s ease-out; }
.sr-more[open] summary::before { transform: rotate(45deg); }
.sr-more li { font-family: 'Sleeve', sans-serif; }
.sr-more ul { margin: .5rem 0 0; padding-left: 1.2rem; }
.sr-notes dl { margin: 0; }
.sr-notes div { padding: .8rem 0; border-top: 1px solid #e3cdb9; }
.sr-notes dt { font-size: .82rem; letter-spacing: .14em; text-transform: uppercase; color: var(--ink-2); }
.sr-notes dd { margin: .2rem 0 0; font-family: 'Label', Georgia, serif; font-weight: 600; font-size: 1.9rem; color: var(--ink);
  font-variant-numeric: lining-nums; }
.sr-notes dd small { font-family: 'Sleeve', sans-serif; font-weight: 400; font-size: .95rem; color: var(--ink-2); margin-left: .4rem; }
.sr-notes svg { display: block; width: 100%; height: 56px; margin-top: .4rem; }
.sr-fine { grid-column: 1 / -1; margin: 0; padding-top: 1.2rem; border-top: 1px solid #e3cdb9; font-size: .92rem;
  line-height: 1.5; color: var(--ink-2); max-width: 95ch; }
.sr-fine b { color: var(--ink); font-weight: 500; }
.sr-alert { margin-top: 2rem; padding: 1.4rem 1.6rem; border-radius: 6px; background: var(--cream); color: var(--ink); }
.stApp .sr-alert h3 { font-family: 'Label', Georgia, serif !important; font-weight: 600; font-size: 1.8rem; margin: 0; }
.sr-alert p { margin: .3rem 0 0; color: var(--ink-2); }
[data-testid="stExpander"] details { border: 1px solid var(--groove) !important; border-radius: 6px; }
[data-testid="stExpander"] p { color: var(--on-deep-2) !important; }

/* Live recorder: the main input. */
[data-testid="stAudioInput"] [data-testid="stWidgetLabel"] { display: none; }
[data-testid="stAudioInput"] > div:last-child { background: rgba(251,240,228,.06) !important; border: 1px solid var(--groove) !important;
  border-radius: 999px !important; min-height: 84px; padding: 0 1.4rem 0 .8rem !important; gap: .9rem; }
[data-testid="stAudioInputActionButton"] { flex: none !important; width: 60px !important; min-width: 60px !important; height: 60px !important;
  padding: 0 !important; margin-right: .5rem; border-radius: 50% !important; display: grid !important; place-items: center;
  background: var(--lavender) !important; color: var(--deep) !important; transition: background-color .2s ease-out, transform .15s ease-out; }
[data-testid="stAudioInputActionButton"]:hover { background: #d8c3f0 !important; }
[data-testid="stAudioInputActionButton"] svg { width: 28px; height: 28px; }
[data-testid="stAudioInputActionButton"][aria-label="Stop recording"] { background: var(--cream) !important; color: var(--burgundy) !important;
  animation: sr-live 1.5s ease-out infinite; }
@keyframes sr-live { from { box-shadow: 0 0 0 0 rgba(202,177,232,.6); } to { box-shadow: 0 0 0 18px rgba(202,177,232,0); } }
[data-testid="stAudioInputActionButton"][aria-label="Play"], [data-testid="stAudioInputActionButton"][aria-label="Pause"] {
  width: 44px !important; min-width: 44px !important; height: 44px !important; background: transparent !important; border: 1.5px solid var(--lavender) !important;
  color: var(--lavender) !important; }
[data-testid="stAudioInputWaveSurfer"] { filter: sepia(1) saturate(2.4) hue-rotate(225deg) brightness(1.2); }
[data-testid="stAudioInputWaveformTimeCode"] { background: transparent !important; color: var(--lavender) !important; font-family: 'Label', Georgia, serif !important;
  font-weight: 600; font-size: 1.5rem !important; font-variant-numeric: lining-nums tabular-nums; }
[data-testid="stAudioInput"] [data-testid="stBaseButton-elementToolbar"] { color: var(--cream) !important; }
.stApp .sr-using { color: var(--on-deep-2); font-size: .98rem; line-height: 1.45; margin: .7rem 0 0 1rem; min-height: 2.9em; }
.stApp .sr-using b { color: var(--lavender); font-weight: 500; }
[data-testid="stPopover"] button { padding: .2rem 1rem !important; }
[data-testid="stPopover"] button p { color: var(--lavender) !important; text-decoration: underline; text-underline-offset: 4px; font-size: .95rem !important; }
[data-testid="stPopoverBody"] { background: var(--deep) !important; border: 1px solid var(--groove) !important; border-radius: 10px !important; }
[data-testid="stPopoverBody"] label p { color: var(--on-deep-2) !important; }
@media (max-width: 760px) {
  [data-testid="stMainBlockContainer"] { padding-left: 1rem; padding-right: 1rem; }
  .sr-head p { display: none; }
  :root { --bg-w: 130vw; --bg-left: -55vw; --bg-top: 40vh; --bg-op: .12; --on-op: .12; --stage-w: 78vw; }
  .stApp:not(:has(.sr-state.stage)) .sr-arm { display: none; }
  .sr-dial { margin-top: 1rem; padding: 8px; }
  .sr-dial svg.medium { display: none; }
  .sr-dial svg.compact { display: block; }
  .sr-sleeve { grid-template-columns: 1fr; padding: 2rem 1.3rem; gap: 2rem; }
  .sr-track { grid-template-columns: 2rem minmax(0, 1fr); }
  .sr-fit { grid-column: 2; text-align: left; }
  .stApp .sr-side h2 { margin-top: 1.6rem; }
}
@media (prefers-reduced-motion: reduce) { * { transition: none !important; animation: none !important; } }
"""

LOGO = shared.DialTheme(glass=("#fffaf4", "#fbf0e4", "#ead3bd"), ink="#3a0a13", ink_dim="#a77f86", hz_ink="#6e3a44",
                        label="#6e1728", band_glow="#cab1e8", band_fill="#e8dcf7", needle="#6f3e9d",
                        display="Label", display_weight=600, text="Sleeve", text_weight=500)


TOP_SONGS = 5   # the pipeline's maximum; fewer are listed when the catalog is smaller
SCROLL_AT_MS, SCROLL_MS = 4800, 1500   # the page is back and the record home when the scroll starts

# Tonearm in the record's own 0..1000 coordinates: pivot off the record, stylus on an outer groove.
TONEARM = (
    '<svg class="sr-arm" viewBox="0 0 1000 1000" aria-hidden="true"><g class="arm">'
    '<g class="shadow" opacity=".35"><path d="M1060 960 L851 776" stroke="#14030a" stroke-width="16" stroke-linecap="round"/>'
    '<g transform="translate(839 765) rotate(41.4)"><rect x="-8" y="-17" width="64" height="34" rx="6" fill="#14030a"/></g></g>'
    '<g class="lift"><path d="M1060 960 L851 776" stroke="#fbf0e4" stroke-width="14" stroke-linecap="round"/>'
    '<g transform="translate(839 765) rotate(41.4)"><rect x="-8" y="-17" width="64" height="34" rx="6" fill="#6f3e9d"/>'
    '<rect x="-15" y="-4" width="12" height="8" rx="2" fill="#cab1e8"/></g></g>'
    '<g transform="translate(1060 960) rotate(41.4)"><rect x="38" y="-27" width="74" height="54" rx="10" fill="#cab1e8"/></g>'
    '<circle cx="1060" cy="960" r="44" fill="#6e1728" stroke="#fbf0e4" stroke-width="5"/>'
    '<circle cx="1060" cy="960" r="13" fill="#fbf0e4"/></g></svg>')
DECK = f'<div class="sr-deck" aria-hidden="true"><div class="sr-disc">{MARK}</div>{TONEARM}</div>'


def deck_state(n: int, stage: bool = False, played: bool = False) -> str:
    """Hidden marker the CSS reads: stage = centre stage while analysing, played = needle dropped (n alternates)."""
    classes = " stage play on" if played else (" stage" if stage else "")
    return f'<span class="sr-state{classes} n{n}"></span>'


def scroll_to_tracklist(key: str) -> str:
    """Eased scroll to the tracklist once the record is home and the page is back; instant under reduced motion."""
    return f"""<script data-k="{esc(key)}">(() => {{
  const reduce = matchMedia('(prefers-reduced-motion: reduce)').matches;
  setTimeout(() => {{
    const target = document.querySelector('.sr-sleeve');
    if (!target) return;
    let box = target.parentElement;
    while (box && !(box.scrollHeight > box.clientHeight + 4 && /(auto|scroll)/.test(getComputedStyle(box).overflowY))) box = box.parentElement;
    if (!box || reduce) {{ target.scrollIntoView({{block: 'start'}}); return; }}
    const start = box.scrollTop;
    const end = start + target.getBoundingClientRect().top - box.getBoundingClientRect().top - 24;
    const ease = t => t < .5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2;
    const t0 = performance.now();
    const step = now => {{ const t = Math.min(1, (now - t0) / {SCROLL_MS}); box.scrollTop = start + (end - start) * ease(t);
      if (t < 1) requestAnimationFrame(step); }};
    requestAnimationFrame(step);
  }}, reduce ? 0 : {SCROLL_AT_MS});
}})();</script>"""


def dial(songs: list[Song], analysis: Analysis | None, selected_song: Song | None = None) -> str:
    svgs = "".join(shared.dial_svg(songs, analysis, layout, LOGO, "sr-needle", selected_song=selected_song)
                   for layout in ("medium", "compact"))
    if analysis and analysis.voice:
        caption = ("<b>Mock pitch:</b> the lavender band and needle are a fixed demo range and median, not measured "
                   "from your recording." if not analysis.pitch_measured else
                   f"The lavender band is the range you sang; the needle marks your typical note.")
    else:
        caption = "Low notes on the left, high notes on the right. Sing to light up your range."
    legend = ""
    if selected_song:
        legend = ('<div class="sr-legend" role="group" aria-label="Pitch dial legend">'
                  '<span><i class="voice" aria-hidden="true"></i>Voice Range</span>'
                  '<span><i class="song" aria-hidden="true"></i>Song Range</span>'
                  '<span><i class="overlap" aria-hidden="true"></i>Overlap</span></div>')
        caption += " Overlap shows the pitches both ranges share."
    return f'<div class="sr-dial">{svgs}</div>{legend}<p class="sr-caption">{caption}</p>'


def sleeve(analysis: Analysis) -> str:
    voice = analysis.voice
    if not analysis.recommended:
        if voice:
            return ('<div class="sr-alert"><h3>No tracks to compare</h3>'
                    '<p>No songs were recommended for this recording.</p></div>')
        return ('<div class="sr-alert"><h3>The needle found no melody</h3><p>The recording had no sung pitch, so no track '
                'can be matched. Sing a few seconds of steady notes and drop the needle again.</p></div>')
    tracks = "".join(
        f'<li class="sr-track"><span class="no">{s.rank}</span><div><h3>{esc(s.name)}<small>{esc(s.code)} · {esc(s.span)}</small></h3>'
        f'<p>{esc(s.reason or s.artist)}</p></div><div class="sr-fit"><b>{s.score:.2f}</b>'
        f'<span>{"fit" if s.reason else "demo score"}</span></div></li>'
        for s in analysis.recommended)
    tag = lambda measured: "" if measured else " · mock"
    notes = []
    if voice:
        notes += [f'<div><dt>Your range{tag(analysis.pitch_measured)}</dt><dd>{esc(voice.span)}'
                  f'<small>{voice.low_hz:.0f}–{voice.high_hz:.0f} Hz</small></dd></div>',
                  f'<div><dt>Typical note{tag(analysis.pitch_measured)}</dt><dd>{esc(voice.median_note)}'
                  f'<small>median, {voice.median_hz:.0f} Hz</small></dd></div>']
        if analysis.pitch_measured:
            notes.append(f'<div><dt>Sung</dt><dd>{voice.voiced_ratio:.0%}<small>of the recording</small></dd></div>')
    if analysis.centroid_hz and not analysis.timbre_measured:
        notes.append(f'<div><dt>Brightness · mock</dt><dd>{analysis.centroid_hz:,.0f} Hz<small>spectral centroid</small></dd></div>')
    elif analysis.centroid_hz:
        coeffs = analysis.mfcc[1:]
        peak = max(abs(c) for c in coeffs) or 1.0
        pts = " ".join(f"{i * 300 / (len(coeffs) - 1):.1f},{28 - c / peak * 24:.1f}" for i, c in enumerate(coeffs))
        notes += [f'<div><dt>Brightness · measured</dt><dd>{analysis.centroid_hz:,.0f} Hz<small>spectral centroid</small></dd></div>',
                  f'<div><dt>Timbre shape · MFCC 2–20</dt>'
                  f'<svg viewBox="0 0 300 56" preserveAspectRatio="none" role="img" aria-label="MFCC coefficients 2 to 20, relative">'
                  f'<polyline points="{pts}" fill="none" stroke="#6f3e9d" stroke-width="2"/></svg></div>']
    mock = ("<b>Everything on this sleeve is a demo fixture.</b> The range, tone and the five fictional songs come from "
            "the mock pipeline, not from your recording. " if not analysis.pitch_measured else "")
    seconds = f" Pressed in {analysis.seconds:.2f} s." if analysis.seconds is not None else ""
    warnings = ("" if not analysis.warnings else '<details class="sr-more"><summary>Analysis notes</summary><ul>'
                + "".join(f"<li>{esc(w)}</li>" for w in analysis.warnings) + "</ul></details>")
    return (f'<section class="sr-sleeve"><div><h2>Side A · <em>your tracklist</em></h2>'
            f'<p class="lede">{esc(analysis.caveat or "Ranked by the demo recommender.")}</p>'
            f'<ol class="sr-tracks">{tracks}</ol></div>'
            f'<aside class="sr-notes"><h3>Liner notes</h3><dl>{"".join(notes)}</dl></aside>'
            f'<p class="sr-fine">{mock}Timbre is not used for ranking.{seconds}</p>'
            f'{warnings}</section>')


st.html(f"<style>{FONTS}{shared.CHROME_CSS}{CSS}</style>")
st.markdown(f'<header class="sr-head">{MARK}<h1 class="sr-word">suara</h1>'
            '<p>Sing a few seconds. See which melodies sit inside your range.</p></header>', unsafe_allow_html=True)

st.markdown(DECK, unsafe_allow_html=True)   # identical every run, so it is never replaced
state_slot = st.empty()
disc, side = st.columns(2, gap="large", vertical_alignment="center")
with side:
    st.html('<div class="sr-side"><h2>Press your voice <em>against the catalogue</em></h2>'
            '<p class="sr-step">How to sing for a clear reading</p>'
            '<ol class="sr-guide">'
            '<li><b>Quiet room, mic close.</b> Sit about 30 cm from the microphone, with no music, TV or other voices.</li>'
            '<li><b>Glide like a siren.</b> On an open "ah", start on your lowest comfortable note and slide smoothly up '
            'to your highest, then back down.</li>'
            '<li><b>Hold both ends.</b> Rest a second on the lowest and highest notes. 10 to 20 seconds is plenty; '
            'stay comfortable, with no straining or shouting.</li></ol>'
            '<p class="sr-guide-note">The demo currently shows a fixed demo range; these steps decide the reading once '
            'real pitch analysis is switched on.</p></div>')
    # The live recorder is the main input; whichever input changed last is the one analysed.
    take = st.audio_input("Record your voice", key="take", label_visibility="collapsed",
                          on_change=lambda: st.session_state.update(source="take"))
    status = st.empty()
    with st.popover("or upload a WAV instead", type="tertiary"):
        st.html('<p class="sr-guide-note" style="margin:0 0 .6rem">Record the same way (glide low to high, voice only, '
                'no backing track) and save it as a WAV.</p>')
        upload = st.file_uploader("WAV file, 0.5–60 s", type=["wav"], key="upload",
                                  on_change=lambda: st.session_state.update(source="upload"))

source = st.session_state.get("source", "take")
audio = (take if source == "take" else upload) or take or upload
if audio is None:
    for name in ("sr", "sr_key"):
        st.session_state.pop(name, None)
    status.html('<p class="sr-using">Press the microphone, sing a steady line for a few seconds, then press stop. '
                'The dial updates as soon as you stop.</p>')
else:
    data = audio.getvalue()
    # Analyse automatically, once per new recording or upload.
    key = hashlib.sha256(data).hexdigest()
    if st.session_state.get("sr_key") != key:
        st.session_state.pop("sr_comparison_song", None)
        n = 1 - st.session_state.get("sr_n", 0)
        state_slot.markdown(deck_state(n, stage=True), unsafe_allow_html=True)   # centre stage while analysing
        try:
            st.session_state["sr"] = shared.analyze(data, TOP_SONGS)
        except PipelineError as error:
            st.session_state["sr"] = error.error
        st.session_state.update(sr_key=key, sr_n=n)
    seconds = shared.wav_seconds(data)
    length = f"{seconds:.1f} s" if seconds is not None else "length unknown"
    kind = "your recording" if audio is take else f"uploaded file {audio.name}"
    status.html(f'<p class="sr-using"><b>On the dial:</b> {esc(kind)} · {length}</p>')

state = st.session_state.get("sr")
analysis = state if isinstance(state, Analysis) else None
played = st.session_state.get("sr_key") if analysis and analysis.recommended else None
# Switch the marker before the result pieces are drawn, so they start hidden until the page returns.
state_slot.markdown(deck_state(st.session_state.get("sr_n", 0), played=bool(played)), unsafe_allow_html=True)
with disc:
    dial_slot = st.empty()
    selected_song = None
    if analysis and analysis.recommended:
        recommended = {song.song_id: song for song in analysis.recommended}
        selected = st.selectbox(
            "Compare a recommended song", list(recommended), key="sr_comparison_song",
            format_func=lambda song_id: f"{recommended[song_id].rank}. {recommended[song_id].name}",
        )
        selected_song = recommended[selected]
    dial_slot.markdown(dial(analysis.songs if analysis else shared.catalog_songs(), analysis, selected_song),
                       unsafe_allow_html=True)
if analysis:
    st.markdown(sleeve(analysis), unsafe_allow_html=True)
    if played:
        st.html(scroll_to_tracklist(played), unsafe_allow_javascript=True)
elif state is not None:
    st.html(f'<div class="sr-alert"><h3>The record would not play</h3><p>{esc(shared.error_text(state.code))}</p>'
            f'<p>{esc(state.message)} ({esc(state.code)})</p></div>')
