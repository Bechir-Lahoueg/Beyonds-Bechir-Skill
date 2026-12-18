# The Pig That Was Hanged for Murder: production plan

Project: `pig-hanged-for-murder-1386` · Engine: `engine/beyond-engine.html` · Output: `projects/pig-hanged-for-murder-1386/pig-hanged-for-murder-1386.mp4`

## Status
- [x] Research, script, storyboard, and timed narration are done: `python tools/project.py check pig-hanged-for-murder-1386` passes.
- [x] `shots.js` written
- [x] Shots rendered on the GPU (RTX 4050)
- [x] Voice generated (George)
- [x] Final cut assembled and verified

## Asset reuse
| Asset | Used in shots | How |
|---|---|---|
| The sow: body, skin, hair, ears, tail, eyes | 01, 03, 05, 08 | `applyPose(tau)`, `+1`, `+8.5`, `+9` |
| Village street, ground, fog, sky | 01–06, 08 | as built |
| Procedural materials | all sets | buckets via `smat()` |
| `person()` townsfolk | 06 | 10 figures at s 13.4–15.4 |
| `parchmentTex`, `candle`, `flame` | 04, 07 | kit helpers |

## New assets
| Asset | Shot | Built from | Est. cost |
|---|---|---|---|
| Cradle and blanket | 02 | plank and timber boxes, two torus rockers, cloth | ~6 draw calls |
| Palisade | 03 | 15 bark cylinders and 2 rails | 1 draw call |
| Table, quill, inkpot | 04 | boxes, cylinders, ellipsoid vane | ~5 draw calls |
| Jacket shell | 05 | subset of body triangles, offset 1.1 cm, cloth shader | 1 draw call |
| Gallows, ladder, rope | 06 | timber boxes and cylinders, a torus noose | ~6 draw calls |
| Church wall and fresco | 07 | stone and plaster boxes, a 2048×1280 canvas texture | ~6 draw calls |

## Shot list for `shots.js`
| id | dur (s) | tin | Set / where | Camera | Sun | Pose |
|---|---|---|---|---|---|---|
| 01 | 8.0 | – | street | `applyCine`: approved | 2.8 | `applyPose(tau)` |
| 02 | 7.5 | fade | s −4.3 by the wall | p0 (s−1.55, t+1.35, +0.38) → p1 (s−0.9, t+0.9, +0.3) | 2.8 | hidden |
| 03 | 6.0 | fade | palisade, 0.62 m in front of the camera | lateral 0.32 m | 2.8 | `tau + 1` |
| 04 | 9.0 | fadeblack | table at s 1.0 | overhead tilt | 0.55 | hidden |
| 05 | 7.0 | fade | street | (2.55, 0.46, 1.05) → (2.2, 0.5, −0.1) | 2.8 | `tau + 8.5`, jacket |
| 06 | 9.5 | fadeblack | gallows at s 16.5 | rise from s 7.0 | 2.8 | hidden |
| 07 | 6.5 | fade | church, O = (40, 120, 40) | push in | 0 | hidden |
| 08 | 6.0 | fadeblack | street | eye macro, 0.56 → 0.42 m | 2.8 | `tau + 9` |

## Sound cue sheet
| Shot | Music | Effects |
|---|---|---|
| 01 | Dm | boom 0.05; grunts 1.3, 6.4; sniffs 2.55–4.1 |
| 02 | B♭ | creaks +1.0, +4.6 |
| 03 | Gm | creak +0.5; grunts +1.6, +4.1 |
| 04 | A (open 900 Hz) | quill +1.2–5.0; knocks +2.25, +2.55; heartbeat starts +0.4 |
| 05 | Dm (open) | rustles +0.15, +0.9; grunt +2.4 |
| 06 | B♭ (open) | boom 0; bells +0.3, +4.3, +8.3; creaks every 2.3 s; crowd |
| 07 | Gm | bell +0.2; wind low |
| 08 | Dm | heartbeats +0.6, +2.1, +3.9; sniff +1.2; grunt +2.8; final boom |

## Render and delivery
```powershell
python tools/render_shots.py pig-hanged-for-murder-1386
python tools/preview.py pig-hanged-for-murder-1386
python tools/assemble.py pig-hanged-for-murder-1386
```
Measured on 2026-12-18:
- **Render:** all 8 shots plus the sound bed took 86 s on the NVIDIA GeForce RTX 4050 Laptop GPU (ANGLE D3D11).
- **Assemble and verify:** 27 s on `h264_nvenc`.
- **Checks:** all passed.

## Risks and fallbacks
- **Crowd:** it reads as doll-like close up, so it is kept beyond 6 m and in the fog.
- **Cradle:** it reads partly as a crate. Acceptable, because the shot is illustrative.
