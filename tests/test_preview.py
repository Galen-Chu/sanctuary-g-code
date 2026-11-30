"""Preview JSON artifact (Phase 4): determinism, field parameters, CLI."""

from __future__ import annotations

import json
from pathlib import Path

from sanctuary.generate import generate
from sanctuary.noise import fbm2
from sanctuary.presets import PRESETS
from sanctuary.preview import world_preview
from sanctuary.systems import passable_fn

GOLDEN = Path(__file__).parent / "golden" / "preview_highlands_seed1.json"


def test_preview_is_deterministic() -> None:
    world = generate(1, PRESETS["highlands"])
    assert world_preview(world, PRESETS["highlands"]) == world_preview(
        generate(1, PRESETS["highlands"]), PRESETS["highlands"]
    )


def test_preview_carries_entities_and_identity() -> None:
    world = generate(2, PRESETS["highlands"])
    data = json.loads(world_preview(world, PRESETS["highlands"]))
    assert data["generator"] == "sanctuary-g-code"
    assert data["world"]["seed"] == 2 and data["world"]["preset"] == "highlands"
    assert len(data["entities"]["food"]) == len(world.food)
    assert len(data["entities"]["hazards"]) == len(world.hazards)
    assert "terrain" in data["world"]["systems"] and "elevation" in data["fields"]


def test_elevation_params_recompute_python_passability() -> None:
    """The JSON parameters are the field: recomputing fbm2 from them must
    reproduce the generator's own passability predicate for every food patch."""
    preset = PRESETS["highlands"]
    data = json.loads(world_preview(generate(3, preset), preset))
    params = data["fields"]["elevation"]
    assert params["offset"] == [113.7, 61.3] and params["octaves"] == 4
    for patch in data["entities"]["food"]:
        e = fbm2(
            patch["x"] * params["scale"] + params["offset"][0],
            patch["y"] * params["scale"] + params["offset"][1],
            params["octaves"],
        )
        assert e < params["impassable_threshold"], "a food patch sat on impassable ground in the recomputed field"
    # and the recomputed predicate agrees with the engine's own function
    predicate = passable_fn(preset)
    for patch in data["entities"]["food"]:
        assert predicate(patch["x"], patch["y"])


def test_non_terrain_world_omits_elevation() -> None:
    data = json.loads(world_preview(generate(4, PRESETS["meadow"]), PRESETS["meadow"]))
    assert "elevation" not in data["fields"]
    assert "terrain" not in data["world"]["systems"]


def test_seasonal_world_carries_the_cycle() -> None:
    data = json.loads(world_preview(generate(5, PRESETS["meadow-seasons"]), PRESETS["meadow-seasons"]))
    assert [s["name"] for s in data["seasons"]] == ["winter", "spring", "summer", "autumn"]


def test_preview_golden_is_byte_identical() -> None:
    world = generate(1, PRESETS["highlands"])
    assert world_preview(world, PRESETS["highlands"]) + "\n" == GOLDEN.read_text(encoding="utf-8")


def test_cli_preview_flag_writes_json(tmp_path: Path) -> None:
    from sanctuary.__main__ import main

    out = tmp_path / "world.json"
    assert main(["--seed", "1", "--preset", "highlands", "--preview", "--out", str(out)]) == 0
    data = json.loads(out.read_text(encoding="utf-8"))
    assert data["world"]["name"] == "highlands_s1"


def test_preview_page_exists_and_uses_webgpu() -> None:
    page = Path(__file__).parent.parent / "static" / "preview" / "index.html"
    text = page.read_text(encoding="utf-8")
    assert "navigator.gpu" in text and "math.js" in text
    math = (page.parent / "math.js").read_text(encoding="utf-8")
    assert "374761393" in math and "2.03" in math  # the lineage constants
