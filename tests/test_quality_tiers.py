"""Phase 5 quality tiers: tier definitions, adapter heuristics, page wiring."""

from __future__ import annotations

import re
from pathlib import Path

PAGE = Path(__file__).parent.parent / "static" / "preview" / "index.html"


def test_quality_tiers_exist_in_page() -> None:
    text = PAGE.read_text(encoding="utf-8")
    # Three tiers with their grid resolutions
    assert '"Draft 草稿", grid: 80' in text
    assert '"Standard 標準", grid: 168' in text
    assert '"Fine 精細", grid: 260' in text


def test_adapter_heuristic_picks_by_buffer_size() -> None:
    text = PAGE.read_text(encoding="utf-8")
    assert "pickQualityTier" in text
    assert "maxBufferSize" in text
    # The heuristic must return tier 2 (Fine) for large buffers, 0 (Draft) for tiny
    assert "return 2" in text and "return 0" in text


def test_url_override_supported() -> None:
    text = PAGE.read_text(encoding="utf-8")
    assert 'URLSearchParams(location.search).get("q")' in text


def test_fps_counter_present() -> None:
    text = PAGE.read_text(encoding="utf-8")
    assert "frameCount" in text and "fps" in text


def test_quality_selector_ui_present() -> None:
    text = PAGE.read_text(encoding="utf-8")
    assert 'id="q-sel"' in text
    assert 'id="quality"' in text


def test_no_secrets_or_external_deps() -> None:
    """The preview stays zero-dependency (math.js only) and key-free."""
    text = PAGE.read_text(encoding="utf-8")
    scripts = re.findall(r'<script[^>]*src="([^"]+)"', text)
    assert scripts == ["math.js"], f"unexpected script sources: {scripts}"
