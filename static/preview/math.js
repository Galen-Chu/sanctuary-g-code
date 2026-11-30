// Shared field math for the WebGPU preview — the lineage-verified port.
//
// These functions are the JavaScript twins of sanctuary/noise.py (which is
// itself the port of Noniv/abyssal-garden's math.js, MIT). The z=0 slice of
// the original 3D value noise equals the 2D port; scripts/test_preview_math.mjs
// pins fbm2/vnoise2 outputs against Python-printed goldens in CI.
//
// Do not "fix" anything here: bit-identity with Python is the whole point.
const mix = (a, b, t) => a + (b - a) * t;
const clamp = (x, lo, hi) => (x < lo ? lo : Math.min(x, hi));

const ihash2 = (x, y) => {
  // abyssal-garden's ihash(x, y, 0): the z term contributes Math.imul(0, k) = 0.
  let h = (Math.imul(x, 374761393) + Math.imul(y, 668265263)) | 0;
  h = Math.imul(h ^ (h >>> 13), 1274126177);
  return ((h ^ (h >>> 16)) >>> 0) / 4294967296;
};

const vnoise2 = (x, y) => {
  const ix = Math.floor(x), iy = Math.floor(y);
  let fx = x - ix, fy = y - iy;
  fx = fx * fx * (3 - 2 * fx); fy = fy * fy * (3 - 2 * fy);
  const a = mix(ihash2(ix, iy), ihash2(ix + 1, iy), fx);
  const b = mix(ihash2(ix, iy + 1), ihash2(ix + 1, iy + 1), fx);
  return mix(a, b, fy);
};

const fbm2 = (x, y, octaves) => {
  // Mirrors noise.py's fbm2 exactly, including the post-loop normalization
  // (amp has decayed one step past the last octave when the loop exits).
  let amp = 0.5, total = 0.0;
  for (let i = 0; i < octaves; i++) {
    total += amp * vnoise2(x, y);
    x = x * 2.03 + 17.1;
    y = y * 2.03 + 31.7;
    amp *= 0.5;
  }
  return total / (1.0 - amp * 2.0);
};

// Field factory from preview-JSON parameters — the browser twin of
// generate.py's _fertility/_wetness and systems.py's _elevation_field.
const field2d = (params) => (x, y) =>
  fbm2(x * params.scale + params.offset[0], y * params.scale + params.offset[1], params.octaves);

// Export for node (lineage tests) and the browser (window).
if (typeof module !== "undefined" && module.exports) {
  module.exports = { mix, clamp, ihash2, vnoise2, fbm2, field2d };
}
if (typeof window !== "undefined") {
  window.SanctuaryMath = { mix, clamp, ihash2, vnoise2, fbm2, field2d };
}
