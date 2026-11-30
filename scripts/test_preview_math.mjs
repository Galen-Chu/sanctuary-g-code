// Preview math lineage test: static/preview/math.js against Python goldens.
//
// The goldens were printed by sanctuary.noise (fbm2/vnoise2, shortest
// round-trip repr) — JS String(number) formats the same doubles the same
// way, so equality is exact. Run: node scripts/test_preview_math.mjs
import { pathToFileURL } from "node:url";
import { fileURLToPath } from "node:url";
import { dirname, join } from "node:path";

const here = dirname(fileURLToPath(import.meta.url));
const { vnoise2, fbm2, field2d } = await import(
  pathToFileURL(join(here, "..", "static", "preview", "math.js")).href
);

let failures = 0;
const check = (label, actual, expected) => {
  const a = String(actual);
  if (a !== expected) {
    failures++;
    console.error(`FAIL ${label}: js=${a} py=${expected}`);
  }
};

check("vnoise2(0.3,7.9)", vnoise2(0.3, 7.9), "0.7835584939909279");
check("vnoise2(-12.4,3.1)", vnoise2(-12.4, 3.1), "0.6300746457389663");
check("vnoise2(25.0,-8.2)", vnoise2(25.0, -8.2), "0.896215538688004");
check("vnoise2(4.7,4.7)", vnoise2(4.7, 4.7), "0.6792962265173647");
check("vnoise2(0,0)", vnoise2(0.0, 0.0), "0");
check("fbm2(0.3,7.9,3)", fbm2(0.3, 7.9, 3), "0.7235382516240331");
check("fbm2(0.3,7.9,4)", fbm2(0.3, 7.9, 4), "0.6941095468325099");
check("fbm2(11.2,4.4,3)", fbm2(11.2, 4.4, 3), "0.3921831847921302");
check("fbm2(11.2,4.4,4)", fbm2(11.2, 4.4, 4), "0.4117373527669158");
check("fbm2(-5.5,-5.5,3)", fbm2(-5.5, -5.5, 3), "0.5171227471891757");
check("fbm2(-5.5,-5.5,4)", fbm2(-5.5, -5.5, 4), "0.5159047126643155");
check("fbm2(63.9,74.2,3)", fbm2(63.9, 74.2, 3), "0.625354046619003");
check("fbm2(63.9,74.2,4)", fbm2(63.9, 74.2, 4), "0.6308222356245313");
check("fbm2(113.7,61.3,3)", fbm2(113.7, 61.3, 3), "0.40108602900373086");
check("fbm2(113.7,61.3,4)", fbm2(113.7, 61.3, 4), "0.4073895676338303");
check("fbm2(120.1,65.0,3)", fbm2(120.1, 65.0, 3), "0.39331164076049024");
check("fbm2(120.1,65.0,4)", fbm2(120.1, 65.0, 4), "0.39566088901951074");

// field2d factory: the elevation field at the terrain offset must equal a
// direct fbm2 call with the same parameters (the preview's recompute path).
const elev = field2d({ scale: 0.055, offset: [113.7, 61.3], octaves: 4 });
const direct = fbm2(10.0 * 0.055 + 113.7, 10.0 * 0.055 + 61.3, 4);
check("field2d(elev)(10,10)", elev(10.0, 10.0), String(direct));

if (failures) {
  console.error(`${failures} lineage failures — static/preview/math.js drifted from Python`);
  process.exit(1);
}
console.log(`preview math lineage OK (${17 + 1} checks)`);
