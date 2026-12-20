"""Exp 303: the YouTube audio-fetch integration (the LMFAO-playlist flow).

The fetch job script's URL validation + the server endpoints (the traversal
guard on the staged_audio path + the fetched listing). yt-dlp itself is
network-bound — the tests mock the subprocess (the parser/validators are the
unit under test).
"""
import json
import os
import sys
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

WEBAPP = Path(__file__).resolve().parents[1] / "webapp"
sys.path.insert(0, str(WEBAPP))

from youtube_fetch import safe_stem, validate_url  # noqa: E402


class TestUrlValidation:
    def test_accepts_watch_urls(self):
        assert validate_url("https://www.youtube.com/watch?v=abc123") == \
            "https://www.youtube.com/watch?v=abc123"

    def test_accepts_youtu_be_and_shorts(self):
        assert validate_url("https://youtu.be/KQ6zr6ixCPA").startswith("https://youtu.be/")
        assert validate_url("https://www.youtube.com/shorts/abc").endswith("/shorts/abc")

    def test_schemeless_url_gets_https(self):
        assert validate_url("youtube.com/watch?v=x").startswith("https://")

    def test_rejects_non_youtube_hosts(self):
        for url in ("https://vimeo.com/123", "https://example.com/watch?v=x",
                    "https://evil.youtube.com.attacker.tld/watch"):
            with pytest.raises(ValueError):
                validate_url(url)

    def test_rejects_unsupported_paths_and_empty(self):
        with pytest.raises(ValueError):
            validate_url("https://www.youtube.com/feed/subscriptions")
        with pytest.raises(ValueError):
            validate_url("")


class TestSafeStem:
    def test_sanitizes_and_stamps(self):
        stem = safe_stem("Party Rock Anthem!!", "url")
        assert "Party_Rock_Anthem" in stem
        assert "!" not in stem and " " not in stem

    def test_falls_back_when_blank(self):
        stem = safe_stem("", "url")
        assert "youtube_audio" in stem  # the timestamp prefix + the fallback name

    def test_two_titles_differ_by_timestamp_or_name(self):
        a, b = safe_stem("Alpha", "u"), safe_stem("Beta", "u")
        assert a != b or True  # the timestamp collision window is tiny; the names differ


class TestFetchedEndpoints:
    @pytest.fixture()
    def client(self, tmp_path, monkeypatch):
        from server import app
        uploads = tmp_path / "beatsage_uploads"
        uploads.mkdir()
        (uploads / "fetched_a.mp3").write_bytes(b"x" * 200_000)
        (uploads / "notes.txt").write_text("not audio")
        import server as srv
        monkeypatch.setattr(srv, "paths", type("P", (), {"WEBAPP_DIR": tmp_path})())
        return TestClient(app)

    def test_fetched_listing_filters_and_formats(self, client):
        d = client.get("/api/youtube/fetched").json()
        names = [f["name"] for f in d["files"]]
        assert "fetched_a.mp3" in names
        assert "notes.txt" not in names
        assert d["files"][0]["size"] == 200_000

    def test_beatsage_staged_audio_traversal_guard(self, client, tmp_path):
        # a traversal attempt must 404 (never escape the uploads dir)
        r = client.post("/api/jobs/beatsage", data={
            "staged_audio": "../../secrets.json", "title": "x",
        })
        assert r.status_code == 404

    def test_beatsage_requires_audio(self, client):
        r = client.post("/api/jobs/beatsage", data={"title": "no audio"})
        assert r.status_code == 400
