"""Phase 6: 3D density field — per-vertex normals, specular lighting, interleaved buffers."""

from pathlib import Path

PAGE = Path(__file__).parent.parent / "static" / "preview" / "index.html"


def test_per_vertex_normals_computed():
    """buildMesh computes normals via central differences (not flat up-facing)."""
    text = PAGE.read_text(encoding="utf-8")
    assert "normals" in text
    assert "central differences" in text or "sample(Math.max" in text
    # The terrain vertex shader passes the mesh normal (in.n), not a hardcoded up-vector
    assert "out.n = normalize(in.n)" in text
    # The old flat assignment is gone
    assert "out.n = vec3f(0.0, 1.0, 0.0)" not in text


def test_specular_highlight_in_shader():
    """The terrain shader includes a specular component (Phase 6 lighting upgrade)."""
    text = PAGE.read_text(encoding="utf-8")
    assert "spec" in text
    assert "reflect" in text
    assert "pow(" in text


def test_interleaved_buffer_includes_normals():
    """The vertex buffer packs position + color + normal (9 floats = 36 bytes)."""
    text = PAGE.read_text(encoding="utf-8")
    assert "arrayStride: 36" in text
    assert "mesh.normals" in text


def test_shader_declares_normal_input():
    """VSIn has @location(2) for the normal."""
    text = PAGE.read_text(encoding="utf-8")
    assert "@location(2) n: vec3f" in text
