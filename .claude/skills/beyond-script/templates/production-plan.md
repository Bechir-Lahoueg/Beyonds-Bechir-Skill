# {{SUBJECT}}: production plan

Project: `{{SLUG}}` · Engine: `engine/beyond-engine.html` · Output: `projects/{{SLUG}}/{{SLUG}}.mp4`

## Status
- [x] Research, script, storyboard, and timed narration are done: `python tools/project.py check {{SLUG}}` passes.
- [ ] `shots.js` written
- [ ] Shots rendered on the GPU
- [ ] Voice generated
- [ ] Final cut assembled and verified

## Asset reuse
These come from `engine/ASSETS.md`. Never rebuild them.

| Asset | Used in shots | How |
|---|---|---|
| {{the sow: body, skin, hair, pose rig}} | {{01, 03}} | {{applyPose(tau + offset)}} |
| {{village street, ground, fog, sky}} | {{all exteriors}} | {{as built}} |

## New assets
Keep this list as small as the story allows.

| Asset | Shot | Built from | Est. cost |
|---|---|---|---|
| {{e.g. palisade of stakes}} | {{03}} | {{bucketSet + put(B.bark, CylinderGeometry)}} | {{~15 draw calls}} |

## Shot list for `shots.js`
| id | dur (s) | tin | Set / where | Camera (p0 → p1, target) | Sun | Pose |
|---|---|---|---|---|---|---|
| 01 | {{8.0}} | – | {{street}} | {{applyCine: approved}} | {{2.8}} | {{applyPose(tau)}} |

## Sound cue sheet
Cues are timed in seconds from the start of their shot. Everything is synthesised in `renderAudioBed()` with `audioKit`.

| Shot | Music (chord, MIDI) | Effects |
|---|---|---|
| 01 | {{Dm [38,50,53,57]}} | {{boom 0.05; grunt 1.3; sniffs 2.5–4.1}} |

## Narration timing
The timing lives in `narration.json`, at about 2.4 words per second. Each line starts at least 0.3 s into its shot and ends at least 0.3 s before the next line.

## Render and delivery
```powershell
python tools/build_page.py {{SLUG}}
python tools/render_shots.py {{SLUG}}
python tools/preview.py {{SLUG}}
python tools/voiceover.py {{SLUG}}
python tools/assemble.py {{SLUG}}
```
- `render_shots.py` renders on the NVIDIA GPU and checks that the GPU really is the NVIDIA one.
- `preview.py` makes a contact sheet to inspect before the edit.
- `voiceover.py` uses ElevenLabs and needs `ELEVENLABS_API_KEY` set.
- `assemble.py` does the cut, captions and mix, encodes with NVENC, and runs `verify.py`.

## Risks and fallbacks
- {{e.g. the crowd reads as doll-like up close: keep it beyond 6 m and in the fog}}
