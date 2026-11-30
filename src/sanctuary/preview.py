"""World JSON for the WebGPU preview (Phase 4) — the complete-world artifact.

DESIGN section 4 promised the complete world JSON "with the Phase 4 WebGPU
preview": entities plus the *field parameters*, not sampled fields — the
browser recomputes fertility / wetness / elevation with the same noise
constants (the JS lineage tests pin them bit-for-bit), so a world ships in
a few hundred bytes and the seed is truly shared across languages for the
first time.

Determinism: ``json.dumps`` with sorted keys and fixed separators — same
world, same bytes, golden-pinned. ``systems`` records the composition so
the preview knows which fields exist (elevation only for terrain
archetypes; seasons when the cycle is in).
"""

from __future__ import annotations

import json

from . import __version__
from .generate import FERTILITY_OFFSET, WETNESS_OFFSET, WETNESS_SCALE
from .presets import Preset
from .systems import ELEVATION_OFFSET
from .world import World


def world_preview(world: World, preset: Preset) -> str:
    """Render ``world`` as the preview JSON artifact (deterministic bytes)."""
    payload: dict[str, object] = {
        "generator": "sanctuary-g-code",
        "version": __version__,
        "world": {
            "name": world.name,
            "preset": world.preset,
            "preset_version": world.preset_version,
            "seed": world.seed,
            "width": world.width,
            "height": world.height,
            "start": list(world.start),
            "systems": list(world.systems),
        },
        "fields": {
            "fertility": {
                "scale": preset.fertility_scale,
                "offset": list(FERTILITY_OFFSET),
                "octaves": 4,
            },
            "wetness": {
                "scale": WETNESS_SCALE,
                "offset": list(WETNESS_OFFSET),
                "octaves": 3,
            },
        },
        "entities": {
            "food": [{"x": f.x, "y": f.y} for f in world.food],
            "water": [{"x": w.x, "y": w.y} for w in world.water],
            "shelters": [{"x": s.x, "y": s.y, "radius": s.radius} for s in world.shelters],
            "hazards": [{"x": h.x, "y": h.y, "radius": h.radius} for h in world.hazards],
        },
    }
    if "terrain" in world.systems:
        payload["fields"]["elevation"] = {  # type: ignore[index]
            "scale": preset.terrain_scale,
            "offset": list(ELEVATION_OFFSET),
            "octaves": 4,
            "impassable_threshold": preset.impassable_threshold,
        }
    if world.seasons:
        payload["seasons"] = [
            {"name": s.name, "duration_h": s.duration_h, "regrow_multiplier": s.regrow_multiplier}
            for s in world.seasons
        ]
    return json.dumps(payload, ensure_ascii=False, sort_keys=True, separators=(",", ":"))


__all__ = ["world_preview"]
