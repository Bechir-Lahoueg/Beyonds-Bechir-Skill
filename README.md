# Beyond's Bechir Skill: the Beyond Familiar documentary system

A Claude Code skill set that turns **one subject** into a finished, verified vertical documentary Short. Beyond Familiar makes cinematic, historically grounded English documentaries for YouTube Shorts, TikTok and Instagram Reels, aimed at US and UK audiences.

```
/beyond-script The Pig That Was Hanged for Murder
```

That single line produces:
1. research with checked sources;
2. a tested hook;
3. the full script, with timing and pronunciation;
4. a storyboard;
5. a 3D production plan;
6. the 3D shots, rendered on your NVIDIA GPU;
7. the narration voice;
8. the edit, with captions, music and effects;
9. a verified MP4 at 1080×1920 and 24 fps.

The worked example in `projects/pig-hanged-for-murder-1386` went through this exact pipeline: 8 shots and 59.5 s, rendered in 86 s on an RTX 4050 and assembled and verified in 27 s.

## Requirements
- **Claude Code**, run inside this repository so it picks up `.claude/skills` and `CLAUDE.md`.
- **Google Chrome** (or Edge). Renders use a separate Chrome profile in `.cache/`, so your own browser is never touched.
- **An NVIDIA GPU**, recommended. The render stops if WebGL is not on NVIDIA; pass `--allow-any-gpu` to accept another GPU.
- **FFmpeg** with NVENC and libass:
  ```powershell
  winget install Gyan.FFmpeg
  ```
- **Python 3.10+**, standard library only.
- **Optional: an ElevenLabs API key**, for the narration voice. Set it once, then restart the terminal and Claude:
  ```powershell
  setx ELEVENLABS_API_KEY "your-key"
  ```

## Use it
```powershell
git clone <this repo>
cd <repo>
claude
```
| Command | What it does |
|---|---|
| `/beyond-script <subject>` | The full pipeline: research → hook → story → narration → storyboard → production plan → (production). |
| `/beyond-script <subject> --script-only` | Stops after the four documents and the readiness gate. |
| `/beyond-produce <slug>` | Production only, for a project whose script is ready: shots → GPU render → voice → edit → verify. |
| `/beyond-produce <slug> --only 05` | Re-render one shot, then re-assemble. |

Claude asks you only when it must:
- before spending paid credits (for example the vidIQ voice);
- when the ElevenLabs key is missing;
- when a subject is genuinely ambiguous.

## How the pieces connect
```
/beyond-script ─┬─ Stage 1 research.md      sources, claims checked (Documented / Reported / Disputed / Legend)
                ├─ Stage 2-4 script.md      3 hooks → best one; story; timing, emphasis, pronunciation
                │            narration.json lines tied to shots and timestamps (*keywords* → amber captions)
                ├─ Stage 5 storyboard.md    6-8 shots, every field: camera, light, animation, assets, transition
                ├─ Stage 6 production-plan.md  asset reuse, minimal new sets, shot table, sound cue sheet
                ├─ gate: tools/project.py check   ← production cannot start until this prints READY
                └─ Stage 7 → /beyond-produce
/beyond-produce ┬─ shots.js                 the project's shots on the shared engine (reuse first)
                ├─ tools/render_shots.py    Chrome on the NVIDIA GPU → out/shot_NN.mp4 + audio_bed.wav (per shot, resumable)
                ├─ tools/preview.py         contact sheet → fix → re-render only changed shots
                ├─ tools/voiceover.py       ElevenLabs "George" → vo/line_N.mp3 + real line lengths
                ├─ tools/assemble.py        xfades, captions, ducking, −14 LUFS, H.264 on NVENC
                └─ tools/verify.py          format, fps, duration, A/V sync, loudness, voice timing → VERIFIED
```

## Repository layout
```
.claude/skills/beyond-script/     SKILL.md + templates/ (research, script, storyboard, production plan, narration.json)
.claude/skills/beyond-produce/    SKILL.md + reference/shots-js.md (the shot-file contract)
CLAUDE.md                         house rules: accuracy, GPU, reuse, approvals, secrets
engine/beyond-engine.html         the approved Three.js engine: sow, Falaise village, PBR materials, lighting, lens, post, recorder
engine/ASSETS.md                  catalogue of every reusable asset and helper
tools/                            build, render, preview, voice, assemble, verify, project gate, skill checker
projects/<slug>/                  one folder per film: the 4 documents, narration.json, shots.js
                                  (out/, vo/ and the .mp4 are generated and git-ignored)
projects/pig-hanged-for-murder-1386/approved/shot01-approved.html   the original approved Shot 01 page, untouched
```

### The engine and projects
The engine is a single ES-module page. `tools/build_page.py` injects a project's `shots.js` at the `/*@@PROJECT@@*/` marker, so a project can use every engine helper without imports. A project writes only:
- `PROJECT` and `SHOTS`;
- `buildShort()`, for its few new sets;
- `applyShot()`, for the per-frame camera, pose, lights and visibility;
- `renderAudioBed()`, the sound cues built with the seeded `audioKit`.

Everything approved (the sow, the village, the materials, the lighting and the post-processing) stays in the engine and is reused as it is.

## Manual commands
These are what the skills run, if you want to drive the pipeline by hand:
```powershell
python tools/project.py new "The Dancing Plague of 1518"
```
```powershell
python tools/project.py check the-dancing-plague-of-1518
```
```powershell
python tools/render_shots.py pig-hanged-for-murder-1386
```
```powershell
python tools/preview.py pig-hanged-for-murder-1386
```
```powershell
python tools/voiceover.py pig-hanged-for-murder-1386 --dry-run
```
```powershell
python tools/assemble.py pig-hanged-for-murder-1386
```
```powershell
python tools/project.py list
```
```powershell
python tools/check_skills.py
```

## Regression check (after any engine change)
Re-render the pig project, then compare it against a known-good render. When the engine was split out of the original Short, every shot matched the approved render at 44–56 dB PSNR, which is visually identical, and the audio bed matched within 1 LSB.

## GPU acceleration: what is verified, and how
- **3D render:** the page reports its WebGL renderer, for example `ANGLE (NVIDIA, NVIDIA GeForce RTX 4050 Laptop GPU …)`. `render_shots.py` stops if it is not the required GPU and saves the string in `out/render_report.json`.
- **Per-shot encode:** WebCodecs H.264 is configured with `prefer-hardware`. The browser does not confirm this back, so it is reported as "requested".
- **Final encode:** `h264_nvenc`. If NVENC fails, the edit falls back to libx264, and `out/assemble_report.json` says which encoder was used.
- **Hybrid laptops:** if WebGL lands on the integrated GPU, set Chrome to "High performance" in Windows Settings > System > Display > Graphics, close every Chrome window, and retry.

## Limitations
- **Voice:** it needs an ElevenLabs key. Without one, Claude offers the vidIQ voiceover (paid credits, only after you approve the quoted price) or exports with captions only. ElevenLabs costs come from your own plan.
- **Research:** it depends on Claude's web search and page fetching. Hard paywalls and archives that need a login cannot be read, and claims that rest only on them are marked as such.
- **3D vocabulary:** the engine is built around a medieval Normandy village and a sow. Other subjects reuse its lighting, lens, materials, props and people, but new eras or creatures need new sets. These are kept minimal and built from primitives, so a very different subject (a ship, a desert, a modern city) takes noticeably more work and will look simpler than the approved village.
- **Crowds and people:** they are stylised and only hold up beyond about 6 m and in fog.
- **Music:** it is synthesised in code, which makes it royalty-free but simple. Licensed or generated music would be a separate, approved step.
- **Publishing:** uploading to YouTube, TikTok or Instagram is not automated; you post the MP4 yourself.
- **Windows-first:** the tools are tested on Windows 11 with Chrome and an RTX 4050. On macOS and Linux they should work with Chrome and FFmpeg installed, but NVENC is NVIDIA-only (libx264 is the fallback), and the render must be allowed with `--allow-any-gpu` on non-NVIDIA machines.
