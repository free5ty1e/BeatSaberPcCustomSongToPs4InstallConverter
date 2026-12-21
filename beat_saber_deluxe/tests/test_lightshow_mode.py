"""M14: the lightshow-mode feature — the event generation, the follow
conversion, the energy analysis, and the bundle application (a mocked cab).
The native format under test: basicEvents = [{b, i}], basicEventsData =
[{t, i, f}] (the indexed stream the stock lightshows use)."""
import gzip
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
import full_custom_song_pipeline as fcp  # noqa: E402


class TestGenerateEvents:
    def test_force_off_is_empty(self):
        events, data = fcp._generate_lightshow_events("force-off", [], {})
        assert events == [] and data == []

    def test_force_on_generates_pulse_stream(self):
        events, data = fcp._generate_lightshow_events("force-on",
            [{"sb": 0, "eb": 4, "si": 0, "ei": 0}], {})
        assert events and data
        for e in events:
            assert set(e.keys()) == {"b", "i"}
            assert 0 <= e["i"] < len(data)
        for d in data:
            assert d["i"] == 1  # all groups on

    def test_auto_modulates_with_energy(self):
        # the loud beat vs the quiet beat → the different float values
        regions = [{"sb": 0, "eb": 4, "si": 0, "ei": 0}]
        energy = {0.0: 0.95, 0.5: 0.9, 1.0: 0.1, 1.5: 0.15, 2.0: 0.5, 2.5: 0.6,
                  3.0: 0.3, 3.5: 0.4}
        events, data = fcp._generate_lightshow_events("auto", regions, energy)
        assert events
        # the drop (the 0.95 energy): the accent burst = the multiple events at one beat
        at_drop = [e for e in events if e["b"] == 0.0]
        assert len(at_drop) > 1  # the multi-group burst
        fvals = [d["f"] for d in data]
        assert max(fvals) <= 1.0 and min(fvals) >= 0.0

    def test_auto_without_energy_uses_uniform_grid(self):
        regions = [{"sb": 0, "eb": 2, "si": 0, "ei": 0}]
        events, data = fcp._generate_lightshow_events("auto", regions, {})
        assert events  # the uniform beat-grid fallback

    def test_events_reference_valid_data_indices(self):
        events, data = fcp._generate_lightshow_events("auto",
            [{"sb": 0, "eb": 4, "si": 0, "ei": 0}],
            {i * 0.5: 0.3 + 0.1 * (i % 5) for i in range(8)})
        for e in events:
            assert 0 <= e["i"] < len(data)


class TestFollowEvents:
    def test_map_events_convert_to_native_format(self, tmp_path):
        src = tmp_path / "ExpertStandard.dat"
        src.write_text(json.dumps({"basicBeatmapEvents": [
            {"b": 4, "et": 3, "i": 5, "f": 1},
            {"b": 8.5, "et": 1, "i": 0, "f": 0.5}]}))
        events, data = fcp._follow_events(str(tmp_path), fallback_on=False, bpm_regions=[])
        assert len(events) == 2 and len(data) == 2
        assert events[0]["b"] == 4.0 and events[0]["i"] == 0
        assert data[0]["t"] == 3 and data[0]["i"] == 5 and data[0]["f"] == 1.0

    def test_no_map_events_fallback_on_generates(self, tmp_path):
        src = tmp_path / "ExpertStandard.dat"
        src.write_text(json.dumps({"basicBeatmapEvents": []}))
        events, data = fcp._follow_events(str(tmp_path), fallback_on=True, bpm_regions=[])
        assert events  # the lights-on fallback generated

    def test_no_map_events_fallback_off_stays_dark(self, tmp_path):
        src = tmp_path / "ExpertStandard.dat"
        src.write_text(json.dumps({"basicBeatmapEvents": []}))
        events, data = fcp._follow_events(str(tmp_path), fallback_on=False, bpm_regions=[])
        assert events == [] and data == []


class TestBeatEnergy:
    def test_loud_beats_outrank_quiet(self):
        # 4 beats of 0.5s at 44100Hz: the loud, the quiet, the loud, the quiet
        sr = 44100
        samples = []
        for beat in range(4):
            amp = 30000 if beat % 2 == 0 else 3000
            samples += [amp] * (sr // 2)
        regions = [{"sb": 0.0, "eb": 2.0, "si": 0, "ei": len(samples)}]
        energy = fcp._beat_energy(samples, 1, regions, sr)
        assert energy
        vals = sorted(energy.values())
        assert vals[-1] > 3 * max(vals[0], 0.01)  # the loud >> the quiet
        assert all(0 <= v <= 1.0 for v in energy.values())

    def test_empty_samples_returns_empty(self):
        assert fcp._beat_energy([], 2, [{"sb": 0, "eb": 1, "si": 0, "ei": 0}], 44100) == {}


class TestApplyMode:
    class FakeReader:
        def __init__(self, name, payload):
            self.class_id = 49
            self._name = name
            self.tt = {"m_Name": name, "m_Script": payload}
        def peek_name(self):
            return self._name
        def read_typetree(self):
            return dict(self.tt)
        def save_typetree(self, tt):
            self.tt = tt

    class FakeCab:
        def __init__(self, readers):
            self.objects = {i: r for i, r in enumerate(readers)}
            self.files = {}

    @staticmethod
    def _payload(events, data):
        meta = {"version": "4.0.0", "basicEvents": events, "basicEventsData": data}
        import gzip
        return gzip.compress(json.dumps(meta).encode())

    def _make_cab(self):
        reader = self.FakeReader("SongEasy.lightshow.gz",
                                 self._payload([{"b": 1, "i": 0}], [{"t": 4, "i": 1, "f": 1.0}]))
        beat_reader = self.FakeReader("SongExpert.beatmap.gz",
                                      self._payload([], []))  # not a lightshow
        return self.FakeCab([reader, beat_reader]), reader

    def test_stock_is_noop(self):
        cab, reader = self._make_cab()
        before = reader.tt["m_Script"]
        assert fcp.apply_lightshow_mode(cab, "", "stock", [], 10.0) == 0
        assert reader.tt["m_Script"] is before  # the payload untouched

    def test_force_off_empties_events(self):
        cab, reader = self._make_cab()
        assert fcp.apply_lightshow_mode(cab, "", "force-off", [], 10.0) == 1
        meta = json.loads(gzip.decompress(reader.tt["m_Script"].encode("utf-8", "surrogateescape")).decode())
        assert meta["basicEvents"] == [] and meta["basicEventsData"] == []

    def test_force_on_writes_pulse_stream(self):
        cab, reader = self._make_cab()
        assert fcp.apply_lightshow_mode(cab, "", "force-on",
                                        [{"sb": 0, "eb": 2, "si": 0, "ei": 0}], 10.0) == 1
        meta = json.loads(gzip.decompress(reader.tt["m_Script"].encode("utf-8", "surrogateescape")).decode())
        assert meta["basicEvents"] and meta["basicEventsData"]

    def test_non_lightshow_assets_untouched(self):
        cab, _ = self._make_cab()
        beat_reader = cab.objects[1]
        fcp.apply_lightshow_mode(cab, "", "force-off", [], 10.0)
        raw = beat_reader.tt["m_Script"]
        raw = raw.decode("utf-8", "surrogateescape") if isinstance(raw, str) else raw
        meta = json.loads(gzip.decompress(raw).decode())
        assert meta == {"version": "4.0.0", "basicEvents": [], "basicEventsData": []}

    def test_unknown_mode_is_noop(self):
        cab, reader = self._make_cab()
        assert fcp.apply_lightshow_mode(cab, "", "bogus-mode", [], 10.0) == 0
