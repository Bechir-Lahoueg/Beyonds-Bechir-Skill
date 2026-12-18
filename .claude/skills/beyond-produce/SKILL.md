---
name: beyond-produce
description: Beyond Familiar cinematic 3D production system. Takes a project in projects/<slug> whose research, script, storyboard and production plan are ready and produces the finished vertical documentary Short - writes the shots on the shared Three.js engine reusing the approved sow, village, materials and lighting, renders every shot at 1080x1920/24 fps on the NVIDIA RTX GPU (verified), generates the narration voice, assembles with captions, music and effects on NVENC, and verifies the MP4. Use after /beyond-script, or when the user runs /beyond-produce <slug> or asks to render, re-render a shot, re-voice, re-cut or export a Beyond Familiar Short.
argument-hint: "<project-slug> [--only 03,05] [--voice-only] [--assemble-only]"
---

# /beyond-produce: from storyboard to a verified MP4

Project: **$ARGUMENTS** (the slug is the first word; `python tools/project.py list` shows all projects).

Read `CLAUDE.md` first. Its production rules are mandatory. Work through every step without asking for approval between shots. Stop to ask the user only:
- before spending paid credits, or
- when something essential cannot be decided safely.

## 0. Gate: never start 3D before the script is ready
```powershell
python tools/project.py check <slug>
```
If it is not `READY`, finish the missing pieces with the **beyond-script** skill first. Do not improvise a storyboard here.

## 1. Inspect before you build
Read these, in this order:
1. `projects/<slug>/production-plan.md` and `storyboard.md`: what each shot must show.
2. `engine/ASSETS.md`: what already exists and is approved.
3. `reference/shots-js.md`: the file contract and the rules.
4. The `shots.js` of every other project under `projects/`: sets, cameras and sound cues to copy.
5. `projects/<slug>/shots.js` and `out/`, if they exist. That is the work done so far. Continue it; do not start over.

Speed matters. Reuse first. Build only the new sets the storyboard needs, from engine primitives and buckets. No external models.

## 2. Write `projects/<slug>/shots.js`
Write `PROJECT`, `SHOTS` (durations and transitions from the production plan), `buildShort()`, `applyShot()` and `renderAudioBed()` (the cue sheet), following `reference/shots-js.md`. Then build and run a quick syntax check:
```powershell
python tools/build_page.py <slug>
```

## 3. Render on the GPU
```powershell
python tools/render_shots.py <slug>
```
This opens a separate Chrome with its own profile, forced onto the high-performance GPU. It renders each shot to `out/shot_NN.mp4` and uploads each one as it finishes. It also writes `out/audio_bed.wav`, `out/timeline.json` and `out/render_report.json`.
- **GPU proof.** The script reads the WebGL renderer string from the page and stops unless it contains `NVIDIA`. Quote that string in your report.
  - If it stops, follow its message: set Chrome to "High performance" in Windows graphics settings, close every Chrome window, and retry.
  - Use `--allow-any-gpu` only if the user agrees, and say plainly that the RTX was not used.
- **Errors in the page** come back as `out/error.json`, and the script prints them. Fix `shots.js` and re-render.
- **Resuming.** Finished shots stay on disk. Use `--only 05,06` or `--from 5` to redo only what changed. Run `--only audio` if only the sound changed.

## 4. Look at it
```powershell
python tools/preview.py <slug>
```
Read `out/sheet_shots.png`, one column per shot. Check each one against the storyboard:
- the subject is readable and framed in the upper two-thirds;
- the camera is not inside geometry;
- nothing is floating, and the lighting matches the shot's intent;
- there are no anachronisms.

Fix the problems you find and re-render those shots with `--only`. Two passes is normal; then move on.

## 5. Voice
The house voice is George (ElevenLabs `JBFqnCBsd6RMkjVDRZzb`), set in `narration.json`.
```powershell
python tools/voiceover.py <slug>
```
- Run `--dry-run` first to see the exact text and character count.
- The script writes `vo/line_N.mp3` and `vo/timing.json`, and warns about any line that overruns its window. If a line overruns, shorten the text in `narration.json` and in `script.md` (keep both in sync) and re-run with `--lines N`.
- If `ELEVENLABS_API_KEY` is not set, the script exits with code 3. Never ask the user to paste the key into the chat. Instead, ask them one question with three choices:
  - set the key (`setx ELEVENLABS_API_KEY "<key>"`, then restart);
  - use the vidIQ voiceover tool, if it is connected: first get a free quote (`quoteOnly`), then spend credits only after the user says yes to that price. Save each `lines[].audioUrl` as `vo/line_N.mp3`, then run `python tools/voiceover.py <slug> --dry-run`. To write `vo/timing.json`, measure each file with ffprobe;
  - export with captions only. `assemble.py` does this automatically when `vo/` is incomplete.

## 6. Assemble and verify
```powershell
python tools/assemble.py <slug>
```
This:
- cross-fades each shot into the next using its `tin` transition;
- burns in the captions (2–3 words at a time, `*keywords*` in amber), timed to the real voice;
- ducks the music and effects under the voice and normalises to −14 LUFS;
- encodes H.264 on NVENC (libx264 only if NVENC fails, and it says so);
- then runs `tools/verify.py`.

`verify.py` checks: H.264, 1080×1920, 24 fps, duration equal to the timeline, AAC stereo 48 kHz, audio length equal to video length, a 45–60 s runtime, loudness between −17 and −13 LUFS, true peak at or below −1 dBTP, and each voice line starting within 0.3 s of its planned time. It also writes `out/verify.json` and `out/sheet_final.png`. Read the sheet.

**Only `VERIFIED` means exported.** If any check fails, fix the cause and re-run `assemble.py`, which takes about 30 s. Never say "exported" or "done" for a file that did not pass.

## 7. Report
Give the user:
- a link to `projects/<slug>/<slug>.mp4` (send it with SendUserFile if that tool is available);
- the verify results: resolution, fps, duration, loudness;
- the GPU string from `render_report.json`, the render time per shot and in total, and the final encoder;
- any shot you would still improve, and anything that needed the user (credits, key).

If the user wants changes, re-render only the affected shots and re-assemble.
