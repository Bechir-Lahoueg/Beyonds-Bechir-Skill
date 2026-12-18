# Writing `projects/<slug>/shots.js`

`tools/build_page.py` injects this file into the engine. It must define five things: `PROJECT`, `SHOTS`, `buildShort()`, `applyShot()` and `renderAudioBed()`. Start from the closest existing project, which is `projects/pig-hanged-for-murder-1386/shots.js` until there are others. Copy what you can reuse and replace the rest. Read `engine/ASSETS.md` for everything that is already available.

```js
const PROJECT = { slug: 'my-slug', title: 'Title (Place, Year)', note: 'One line shown under the player.', xf: 0.5 };

// One entry per storyboard shot. dur in seconds. tin: the transition INTO the shot (fade | fadeblack | any ffmpeg xfade name).
const SHOTS = [
  { id: '01', dur: 8.0, name: 'Opening' },
  { id: '02', dur: 7.0, name: 'Second', tin: 'fade' },
  { id: '03', dur: 6.5, name: 'Interior', tin: 'fadeblack', freeCam: true },
];
// Derived by the engine: SHOTS[i].start, TOTAL, shotLen(i) (= dur + xf except the last shot), shotAt(t).

async function buildShort() {          // runs once, after the village is built
  // a street set for shot index 1
  { const s = 3.0, t = cen(s) + 1.2, gy = gAt(s, t), B = bucketSet();
    put(B.timber, UB, toW(s, t, gy + 0.4), null, new V(0.1, 0.8, 0.1), { sd: wr(), oc: [1e4, gy] });
    setFromBuckets(B, 1);
    SH[1] = { p0: toW(s - 2, t + 1, gy + 0.5), p1: toW(s - 1.4, t + 0.7, gy + 0.45), t0: toW(s, t, gy + 0.4), t1: toW(s, t, gy + 0.42) };
  }
  // an interior, built far from the street; no sun there
  { const O = new V(40, 120, 40), B = bucketSet(); /* walls, floor, practicals ... */ setFromBuckets(B, 2, false);
    SH[2] = { p0: ..., p1: ..., t0: ..., t1: ..., sun: 0 };
  }
}

const PIG_SHOTS = [0];                  // shot indexes where the sow is visible
function applyShot(i, tau, gt, cam) {   // runs every frame: no allocation, transforms and uniforms only
  pig.visible = PIG_SHOTS.includes(i);
  for (const g of SETS) g.visible = g.userData.shot === i;
  const d = SH[i] || {};
  sun.intensity = d.sun ?? 2.8;
  if (i === 0) applyPose(tau);          // the approved performance; other shots: applyPose(tau + offset)
  DRIFT_FOG.near = gt; if (SKY_U) SKY_U.uTime.value = gt;
  if (!cam) return;                     // free-orbit mode: leave the camera to the user
  if (i === 0) { applyCine(tau); FOCUS.d = camera.position.distanceTo(camTgt); return; }
  camMove(i, tau, d);                   // eased dolly p0->p1 looking t0->t1, handheld sway, focus on target
}

async function renderAudioBed() {
  const K = audioKit(TOTAL + 0.6, 2024), st = i => SHOTS[i].start;
  const music = K.bus(0.55, 0.45), fx = K.bus(0.9, 0.35), amb = K.bus(1.0, 0.1);
  SHOTS.forEach((s, i) => K.pad(music, Math.max(0, st(i) - 0.8), i < SHOTS.length - 1 ? st(i + 1) + 0.8 : TOTAL + 0.4, [38, 50, 53, 57]));
  K.drone(music, 26, 0.16, 0, TOTAL);
  K.boom(fx, 0.05, 1); K.boom(fx, TOTAL - 1.3, 1.2);
  K.wind(amb, TOTAL, t => t > st(2) - 0.2);
  return K.render();
}
```

## Rules
- **Shot 01 of an approved project is frozen.** Never change its entry, its camera or its pose.
- **Reuse before you build.** If a set exists in another project's `shots.js` (cradle, palisade, desk with parchment, gallows and crowd, church interior), copy it as it is and move it.
- **Keep new geometry minimal.** Use primitives and lathes from the buckets, and procedural canvas textures. Do not import models or load external textures.
- **Camera paths** are vectors made once in `buildShort` (in `SH[i]`). Keep cameras out of props: the hay pile sits at s ≈ −1.2, `cen − hwid + 0.7`, radius about 1.
- **Framing for 9:16:** put the subject on the upper third, and keep the lower 30% calm, because the captions sit there (MarginV 500 of 1920).
- **Determinism:** use only `wr()` and `K.rnd()`. Everything in `applyShot` must depend on `(i, tau, gt)` only, so any single shot can be re-rendered on its own and still match.
- **Check:** after rendering, run `python tools/preview.py <slug>` and look at the sheet. Fix a shot, then re-render just that shot with `--only NN`.
