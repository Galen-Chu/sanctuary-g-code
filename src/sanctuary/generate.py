"""World generation: run an archetype's systems over a fresh accumulation.

The pipeline distilled from abyssal-garden (docs/DESIGN.md §3) lives in
``systems.py`` as five registered systems; ``generate`` validates the
archetype's composition, runs it in canonical order, and assembles the
immutable ``World``. Pure: same (seed, preset), same world, same bytes —
the per-system streams mean one system can be added, dropped, or edited
without shifting any other system's draws.
"""

from __future__ import annotations

from collections.abc import Callable

from .noise import fbm2
from .presets import Preset
from .rng import Streams
from .strategies import validate_strategy
from .systems import SYSTEMS, Generation, validate_composition
from .world import World

Field = Callable[[float, float], float]

# Field constants (Phase 4: the preview JSON ships these so the browser
# recomputes the exact same fields — see preview.py / static/preview).
FERTILITY_OFFSET = (3.7, 9.1)
WETNESS_SCALE = 0.045
WETNESS_OFFSET = (47.3, 21.9)


def _fertility(preset: Preset) -> Field:
    def field(x: float, y: float) -> float:
        return fbm2(
            x * preset.fertility_scale + FERTILITY_OFFSET[0], y * preset.fertility_scale + FERTILITY_OFFSET[1], 4
        )

    return field


def _wetness() -> Field:
    def field(x: float, y: float) -> float:
        return fbm2(x * WETNESS_SCALE + WETNESS_OFFSET[0], y * WETNESS_SCALE + WETNESS_OFFSET[1], 3)

    return field


def generate(seed: int, preset: Preset) -> World:
    """Generate one world from (seed, preset). Pure: same input, same world."""
    selection = validate_composition(preset.systems)
    validate_strategy(preset.patrol_strategy)
    gen = Generation(
        seed=seed,
        preset=preset,
        streams=Streams(seed),
        fertility=_fertility(preset),
        wetness=_wetness(),
    )
    for name in selection:
        SYSTEMS[name].apply(gen)

    # The organism wakes at home; a shelterless archetype starts at the centre.
    if gen.shelters:
        start = (gen.shelters[0].x, gen.shelters[0].y)
    else:
        start = (preset.width / 2, preset.height / 2)
    return World(
        name=f"{preset.name}_s{seed}",
        preset=preset.name,
        preset_version=preset.version,
        seed=seed,
        width=preset.width,
        height=preset.height,
        start=start,
        systems=selection,
        food=tuple(gen.food),
        water=tuple(gen.water),
        shelters=tuple(gen.shelters),
        hazards=tuple(gen.hazards),
        seasons=tuple(gen.seasons),
    )
