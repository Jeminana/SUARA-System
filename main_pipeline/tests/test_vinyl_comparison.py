from importlib.util import find_spec
import re
import unittest
from unittest.mock import patch
from xml.etree import ElementTree

from helpers import ROOT, SyntheticTestCase
from test_demo_shared import shared
from suara.audio.preprocessing import preprocess_audio
from suara.catalog import load_song_catalog
from suara.contracts import PipelineDependencies, PitchFeatures
from suara.pipeline import run_pipeline
from suara.recommender import recommend_songs
from suara.timbre import analyze_timbre


@unittest.skipUnless(find_spec("streamlit"), "install the demo requirements to test the UI")
class VinylComparisonTests(SyntheticTestCase):
    def start_app(self):
        from streamlit.testing.v1 import AppTest

        app = AppTest.from_file(str(ROOT / "demo" / "redesigns" / "vinyl.py")).run()
        self.assertFalse(app.exception)
        self.assertFalse(app.selectbox)
        return app

    def submit(self, app, wav_bytes):
        app.get("file_uploader")[0].upload("recording.wav", wav_bytes).run()
        self.assertFalse(app.exception)

    def assert_html(self, app, text):
        self.assertTrue(any(text in element.proto.body for element in app.get("html")), text)

    def dial_svgs(self, app):
        markup = next(element.value for element in app.markdown if '<div class="sr-dial">' in element.value)
        self.assertNotIn("sr-range-track", markup)
        svgs = [ElementTree.fromstring(svg) for svg in re.findall(r"<svg.*?</svg>", markup)]
        self.assertEqual([svg.get("class") for svg in svgs], ["medium", "compact"])
        return svgs

    def test_mock_wav_and_song_selection(self):
        app = self.start_app()
        self.submit(app, self.wav(duration=1).read_bytes())
        self.assertEqual(len(app.selectbox[0].options), 5)
        deck_before = next(item.value for item in app.markdown if 'class="sr-state' in item.value)
        with patch.object(shared, "analyze", wraps=shared.analyze) as analyze:
            app.selectbox[0].select("mock-002").run()
            analyze.assert_not_called()
        self.assertFalse(app.exception)
        self.assertEqual(app.selectbox[0].value, "mock-002")
        self.assertIn(deck_before, [item.value for item in app.markdown])
        for svg in self.dial_svgs(app):
            labels = [text.text for text in svg.findall("text")]
            self.assertIn("Voice range · 110.00–330.00 Hz", labels)
            self.assertIn("Song melody range unavailable.", labels)
            self.assertIsNotNone(svg.find("./g[@class='sr-needle']/text"))
            self.assertIn("Mock pitch", svg.get("aria-label"))
            self.assertIn("Median pitch A3, 220.00 Hz", svg.get("aria-label"))
            self.assertIn("131 Hz", labels)
            self.assertIsNone(svg.find("./rect[@class='sr-song-band']"))
        legend = next(element.value for element in app.markdown if 'class="sr-legend"' in element.value)
        for name in ("Voice Range", "Song Range", "Overlap"):
            self.assertIn(name, legend)

    def test_microphone_and_upload_switch_comparison_to_new_analysis(self):
        app = self.start_app()
        take = self.wav(duration=1).read_bytes()
        upload = self.wav(duration=1.5).read_bytes()
        with patch.object(shared, "analyze", wraps=shared.analyze) as analyze:
            app.get("audio_input")[0].upload("recording.wav", take).run()
            self.assertFalse(app.exception)
            analyze.assert_called_once_with(take, 5)
            self.assert_html(app, "<b>On the dial:</b> your recording")
            self.assertEqual(app.selectbox[0].value, "mock-001")
            app.selectbox[0].select("mock-002").run()
            self.submit(app, upload)
            self.assertEqual(analyze.call_count, 2)
            self.assertEqual(analyze.call_args.args, (upload, 5))
            self.assert_html(app, "<b>On the dial:</b> uploaded file recording.wav")
            self.assertEqual(app.selectbox[0].value, "mock-001")

    def test_invalid_and_silent_wav(self):
        app = self.start_app()
        for data, error in ((b"invalid WAV", "invalid_audio"),
                            (self.wav(amplitude=0).read_bytes(), "silent_audio")):
            with self.subTest(error=error):
                self.submit(app, data)
                self.assertFalse(app.selectbox)
                self.assert_html(app, f"({error})")

    def test_real_mode_output_and_empty_recommendations(self):
        audio_path = self.wav(duration=1)
        catalog = load_song_catalog(ROOT.parent / "experiments" / "E3" / "handoff" / "song_features.json")
        for bounds in ((130.0, 230.0), (350.0, 400.0), None):
            with self.subTest(bounds=bounds):
                low, high = bounds or (None, None)
                pitch = PitchFeatures(
                    min_pitch_hz=low, max_pitch_hz=high,
                    median_pitch_hz=(low + high) / 2 if bounds else None,
                    voiced_ratio=0.8 if bounds else 0.0, confidence=None,
                    mode="real", model_version="test fixture", warnings=[],
                )
                deps = PipelineDependencies(
                    preprocess_audio=preprocess_audio, analyze_pitch=lambda _: pitch,
                    analyze_timbre=analyze_timbre, recommend_songs=recommend_songs,
                )
                result = run_pipeline(audio_path, mode="real", song_catalog=catalog, dependencies=deps)
                analysis = shared.analysis_from_result(result, catalog)
                app = self.start_app()
                with patch.object(shared, "analyze", return_value=analysis):
                    self.submit(app, audio_path.read_bytes())
                if bounds is None:
                    self.assertFalse(app.selectbox)
                    self.assertTrue(any("The recording had no sung pitch" in element.value
                                        for element in app.markdown))
                    continue
                app.selectbox[0].select("E3-S01").run()
                self.assertFalse(app.exception)
                for svg in self.dial_svgs(app):
                    labels = [text.text for text in svg.findall("text")]
                    self.assertNotIn("Mock pitch", svg.get("aria-label"))
                    self.assertIn("Song melody range · 146.83–220.00 Hz", labels)
                    voice_band = svg.find("./rect[@class='sr-voice-band']")
                    song_band = svg.find("./rect[@class='sr-song-band']")
                    overlap = svg.find("./rect[@class='sr-overlap-band']")
                    self.assertLess(int(voice_band.get("y")), int(song_band.get("y")))
                    if low == 130.0:
                        self.assertIn("Overlap · 146.83–220.00 Hz", labels)
                        self.assertEqual(overlap.get("x"), song_band.get("x"))
                        self.assertEqual(overlap.get("width"), song_band.get("width"))
                    else:
                        self.assertIsNone(overlap)
                        self.assertIn("The ranges do not overlap.", labels)
                if low == 130.0:
                    app.selectbox[0].select("E3-S02").run()
                    self.assertFalse(app.exception)
                    for svg in self.dial_svgs(app):
                        self.assertIn("Overlap · 130.00–230.00 Hz", [text.text for text in svg.findall("text")])
