# Beyond Familiar: house rules for Claude

This repository produces **Beyond Familiar**: cinematic, historically grounded, English-language documentary Shorts for YouTube Shorts, TikTok and Instagram Reels, aimed at US and UK audiences.

- `/beyond-script <subject>` covers research, the hook, the script, narration timing, the storyboard and the production plan, then hands over to production.
- `/beyond-produce <slug>` covers the shots on the 3D engine, the GPU render, the voice, the edit and verification.

## Accuracy
- Never invent quotations, dialogue, names, numbers, events or motives. Exclude or qualify anything uncertain. Record every source in `research.md`.
- A reconstruction (a lost fresco, an illustrative cradle) is labelled as such in the project notes.
- Show violence by implication, not graphically.

## Production (mandatory)
1. **Use the GPU first.** Render through `tools/render_shots.py`, which forces the NVIDIA RTX 4050 and verifies the WebGL renderer. Encode with NVENC (`tools/assemble.py`).
   - Never claim GPU acceleration unless `render_report.json` shows the NVIDIA renderer. Never claim hardware encoding unless `assemble_report.json` says `h264_nvenc`.
   - WebCodecs reports hardware encoding only as "requested", so say exactly that.
2. **Reuse, never rebuild.** The approved sow, village, materials, lighting and post-processing live in `engine/beyond-engine.html` (see `engine/ASSETS.md`). Approved shots are frozen.
   - `projects/pig-hanged-for-murder-1386` Shot 01 is the original approved shot. `approved/shot01-approved.html` is the untouched approved page.
3. **Inspect before every new shot.** Read the storyboard, `ASSETS.md` and the existing projects' `shots.js` before writing geometry.
4. **Keep it lean:**
   - merge geometry with buckets;
   - build once in `buildShort` and allocate nothing per frame;
   - use canvas textures of 2k or less;
   - cast shadows only where they read;
   - no external models, no extra post passes.
5. **Fast path:** render every shot to its own file, look at the contact sheet, re-render only the shots that changed (`--only`), then assemble (about 30 s). Skip unnecessary complexity.
6. **Output spec:** 9:16, 1080×1920, 24 fps, H.264 + AAC, 45–60 s unless the story needs otherwise. A video is "exported" only when `tools/verify.py` prints `VERIFIED`.

## Autonomy and approvals
- Given only a subject, run the whole chain without asking for scenes or approvals between shots. Ask only when an essential decision cannot be made safely or accurately.
- **Paid credits** (vidIQ voice, music or video) need the user's explicit yes to a quoted price, every time.
- **Secrets:** the ElevenLabs key comes only from the `ELEVENLABS_API_KEY` environment variable. Never ask for it in chat, never print it, never write it to a file.
- Before overwriting an existing project file, read it. Prefer improving it in place.

## Environment notes (Windows)
- FFmpeg: `winget install Gyan.FFmpeg`. The tools find it even when PATH is stale.
- Chrome: the render uses a separate profile in `.cache/chrome-render`. It never touches the user's own browser.
- Python 3.10+ with the standard library only. No pip installs.
