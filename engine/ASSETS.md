# Beyond Familiar engine: approved assets and the shot kit

`engine/beyond-engine.html` is a single self-contained Three.js r160 page (WebGL2, PBR, ACES Filmic). `tools/build_page.py` injects a project's `shots.js` into it, so **everything below is in scope in `shots.js`** without imports.

> **Approved = frozen.** Do not change the engine's sow, village, materials, lighting or post-processing to suit one project. A new project adds sets in its own `shots.js`. If a change would really help every project, make it in the engine, then re-render the pig project and compare it against the approved shots (see "Regression check" in the README).

## World and coordinates
| Name | What |
|---|---|
| `PHI`, `SB`, `SLT`, `ORG` | Street frame. `SB` points down the street; `SLT` points across it, to the left. |
| `toW(s, t, y)` / `toS(x, z)` | Street coordinates (s = along, t = across) to world coordinates, and back. |
| `cen(s)`, `hwid(s)` | The street's centre line and half-width at `s`. |
| `gAt(s, t)`, `wAt(x, z)`, `groundAt(s,t).h` | Ground height (mud, ruts and puddles are in the heightfield). |
| `GROUND` | The sow's ground level at the origin. |
| `camClamp(p)` | Keeps a free-orbit camera out of walls. Per shot: `freeCam: true` turns it off. |
| `wr()`, `wrr(a,b)`, `wpick(arr)` | Seeded random numbers for the world. Use these, never `Math.random`, so renders repeat exactly. |

**The village of Falaise, 1386.** A muddy street of timber-framed houses with jetties, thatch, tile and slate roofs, and a church tower in the distance. It also holds a cart, barrels, a bench, woodpiles, a hay pile at about s = −1.2, and fog and sky. Everything is built once by `buildWorld`.

Interiors and far-off sets go away from the street. The church set sits at `O = (40, 120, 40)`. Set `sun: 0` in `SH[i]` for those shots.

## Materials (procedural PBR, triplanar, with AO)
Use them through buckets:
```js
const B = bucketSet();          // one merged mesh per material: few draw calls
put(B.timber, UB, pos, quat, new V(sx, sy, sz), { sd: wr(), oc: [1e4, gy] });
setFromBuckets(B, shotIndex);    // a group visible only in that shot
```
Material keys: `plaster timber stone tile slate thatch plank dark iron straw barrel wicker cloth skin bark pebble`.
- `put` options:
  - `sd`: the variation seed.
  - `oc: [radius, groundY]`: ground contact AO.
  - `ax`: the grain axis.
  - `raw: V(r, g, b)`: a cloth albedo.
- Geometry already made: `UB` (unit box), `UB8`, `CYL_T`, `CYL_R`, `LOG`, `STRAND`, `PEBS[k]`, `BARREL`, `HOOP`, `BUCKET`, `BASKET`, and `lathe(points, seg)`.
- Raw material access: `wMat(name, opts)` / `smat(name)` (cached).

## Props and people
| Function | Makes |
|---|---|
| `barrel(B, s, t, yaw, lying, gy)`, `cart(...)`, `bench(...)`, `woodpile(...)`, `hayPile(...)` | Street props |
| `strand(B, a, b, seed, gy)` | A straw or hay strand |
| `person(B, s, t, yaw, {sex:'m'\|'f', body, hose, hood})` | A 14th-century figure in hood, tunic and hose, or a woman's gown and veil. Colours come from `COL` (`russet brown grey blue green madder dark`). Reads well only beyond about 6 m and in fog. |
| `buildHouse`, `houseRow` | Timber-framed houses, as used by the street |
| `flame(h)`, `candle(B, pos, height, gy)` | An emissive flame (animate its scale) and a candle that returns its flame |
| `parchmentTex()` | An aged document: ruled book-hand, a red initial, a wax seal |
| `canvasTex(w, h, draw)`, `blotches`, `scriptLines` | Make your own canvas textures (fresco, sign, map) |

## The sow (approved)
| Name | What |
|---|---|
| `pig` | Root group: body, skin shader with deformation, hair, ears, tail, eyes |
| `applyPose(t)` | The approved 8 s performance: breathing, a sniff at 2.3–5 s, a look toward the lens at 5.2–7.2 s, ear flicks, tail, weight shifts. Re-use it by offset, e.g. `applyPose(tau + 8.5)` gives a calm idle. |
| `headGroup`, `U` | Head rotation and shader uniforms (`uBreath`, `uShift`, `uHeadRot`, `uJacket`) |
| `eyeWorld()` | World position of the eye, for macro shots |
| `PIG_BODY`, `buildJacket()` | A cloth shell over the body (a man's jacket). Set `U.uJacket.value = 1` in that shot to hide the hair under it. |

Place her by showing or hiding `pig` per shot. She stands at the origin, facing +x. Build sets around her rather than moving her.

## Light, lens and atmosphere
| Name | What |
|---|---|
| `sun` | Low, warm, overcast key light (`SUND`, `SUNC`), intensity 2.8. Set it per shot with `SH[i].sun`. |
| `LENS`, `setFocus(d)`, `FOCUS.d` | 50 mm, f/2.4 thin-lens depth of field, focused at `FOCUS.d` metres |
| `DRIFT_FOG.near = t`, `SKY_U.uTime` | Fog drift and cloud drift on the timeline clock |
| Post chain | Depth of field → bloom (0.10) → ACES output → grade, vignette, grain. Approved; do not touch. |
| `THREE.PointLight` | For practical lights: candle 0xffa451 at about 0.16; church lamp 0xffc58a at 1.9 |

## Camera
| Name | What |
|---|---|
| `camera`, `camTgt` | 9:16, 50 mm |
| `applyCine(t)` | The approved Shot 01 move: a low three-quarter push-in to a face close-up |
| `camMove(i, tau, SH[i], hh)` | Eased p0→p1 and t0→t1 dolly with deterministic handheld sway. `hh`: 1 is normal, 0.6 is calmer. |
| `hand(t, a, b, c)`, `ease`, `lerp`, `clamp` | Motion helpers |

## Sound kit (`audioKit`)
`const K = audioKit(TOTAL + 0.6, seed)`, then `const bus = K.bus(gain, reverbWet)`. Every cue takes its bus first:
- `pad(bus, t0, t1, midiNotes, cutoff)`, `drone(bus, midi, lvl, t0, t1)`
- `boom`, `beat` (heartbeat), `bell(bus, t, f0, lvl)`, `wind(bus, total, quietFn)`
- `grunt`, `sniff`
- `creak`, `quill(bus, t0, t1)`, `knock`, `rustle`, `crowd(bus, t0, t1)`

Finish with `return K.render()`, which gives a WAV blob. The kit is seeded, so the same inputs give a bit-identical bed.

## Performance notes (RTX 4050, Chrome with ANGLE/D3D11)
- About 0.02–0.07 s per 1080×1920 frame with full post-processing. An 8-shot, 60 s Short renders in 1–1.5 minutes, scene build included.
- Merge geometry by material with buckets. One `Mesh` per prop is the slow path.
- Canvas textures: 1–2k at most, and build them once in `buildShort`.
- Shadows: the sun's shadow map is shared. Set `castShadow` only where it reads; `setFromBuckets(B, i, false)` turns casting off for a whole set.
- Never allocate in `applyShot` (it runs every frame). Build everything in `buildShort`, then animate transforms or uniforms.
