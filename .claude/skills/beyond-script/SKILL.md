---
name: beyond-script
description: Beyond Familiar documentary writer and pipeline entry point. Turns a bare subject into a researched, sourced, 45-60 second English documentary Short for YouTube Shorts, TikTok and Reels (US/UK audience) - research notes with checked claims, a tested hook, the full narration with timing, pronunciation and delivery, a shot-by-shot storyboard and a 3D production plan - then hands the project to beyond-produce to render, voice, assemble and verify the video. Use when the user types /beyond-script <subject>, or asks for a Beyond Familiar script, Short, or documentary about a historical subject.
argument-hint: "<subject> [--script-only] [--duration 45-60]"
---

# /beyond-script: from a subject to a production-ready documentary Short

The user's request: **$ARGUMENTS**

The subject is all you need. Read `CLAUDE.md` at the repository root first: its house rules (accuracy, privacy, GPU, credits) apply to every step. Do not ask the user for scenes, sources or wording. Make sensible creative decisions yourself. Ask only if something essential cannot be decided safely or accurately, for example a subject that is ambiguous between two different events.

Flags:
- `--script-only`: stop after Stage 6. Without it, continue straight into production (Stage 7).
- `--duration N-M`: change the 45–60 s target. Only do this when the story truly needs it, and write `duration-override: <reason>` in `production-plan.md`.

## Stage 0: Project folder
```powershell
python tools/project.py new "<subject>"
```
This prints the slug and creates `projects/<slug>/` from `templates/`. It never overwrites an existing file. If the folder already has files, read them first and continue from them: improve them in place, and never blindly replace work that is already there. Run `python tools/project.py list` to see what exists.

## Stage 1: Research (→ `research.md`)
Research before writing a single line of narration.
1. Search widely. Use WebSearch with `standard` mode first and `extended` for niche or obscure subjects, and fetch the best pages.
   - Prefer primary sources: court records, chronicles, archives, digitised books.
   - Then scholarly work (books, journals, university pages), then museum or official sources, then reputable press.
   - Use encyclopedias and listicles only to find leads, never as the only support for a claim.
2. Establish the chronology, the people (with pronunciations), the places, the period, and the material culture the 3D scenes will need: buildings, clothing, objects, light sources.
3. Classify every claim:
   - **Documented**: a primary source, or a scholarly source citing one.
   - **Reported**: secondary sources only.
   - **Disputed**: sources disagree.
   - **Legend**: no early source.
4. A detail can go in the script only if it is Documented. A Reported detail goes in only with a qualifier ("reportedly", "according to…"). Disputed and Legend details go in only when framed as such, and usually not at all.
5. **Never invent** quotations, dialogue, names, numbers, events or motives. Never present a reconstruction as the real object: say "reimagined" in the notes.
6. Fill `research.md`: the sources table (ID, citation, link, date accessed, which claims it supports), the claims table, and what was left out and why.

## Stage 2: Hook (→ `script.md`)
Write three different hooks, each 1–3 sentences that can be spoken in about 3 seconds. Open on the most arresting true fact, such as a reversal, a stake, or an image.
- Banned openers: "Did you know", "Have you ever wondered", "In this video", "Let me tell you", "Imagine…" (unless it is followed at once by a hard fact), and any opener built on a rhetorical question.
- Score each hook on curiosity, specificity, accuracy and the 3-second test: would someone scrolling stop? Keep the strongest one.
- Record all three in the "Hook candidates" table, and the chosen hook under "Hook (selected)".

## Stage 3: The story (→ `script.md`)
Structure, in this order:
1. Hook
2. Context (who, where, when, in one or two lines)
3. Main events, in chronological order
4. Escalation and turning points
5. Climax
6. A memorable final line: an echo of the hook, a reversal, or the fact that lingers

Style:
- Spoken English for US/UK ears: short sentences, concrete nouns, active verbs, no filler, no throat-clearing, no "fascinating" or "mysterious".
- Every sentence moves the story forward. No repeated facts, no encyclopedia tone, no list-reading.
- Budget: about 2.4 words per second, so 110–145 words for 45–60 s.

Also give three titles under 60 characters.

## Stage 4: Narration and timing (→ `script.md` and `narration.json`)
- In `script.md`, add the section table with timestamps, pauses (`…` is about 0.4 s, `[pause 0.8]` is longer), emphasis (`*word*`), delivery notes (default voice: George on ElevenLabs, low and measured), and the pronunciation table.
- In `narration.json`, add one entry per spoken line: `shot`, `start`, `end`, and `text`. Mark keywords with `*asterisks*`, because they become amber caption highlights. Add an optional `say` field with a phonetic spelling the voice should read.
- Timing rules:
  - Lines start at least 0.3 s into their shot.
  - Leave at least 0.3 s of silence between lines.
  - The last line ends at least 1 s before the end of the video.
  - Keep each line at 2.9 words per second or less.

## Stage 5: Storyboard (→ `storyboard.md`)
Plan 6–8 shots for 45–60 s, usually one shot per narration line.
- For each shot, fill every field in the template: duration, the exact narration it covers, subject, environment and period, camera angle and move, lighting and atmosphere, animation, visual details, reused versus new assets, sound cues, and the transition with the reason for it.
- Each shot must show what the narration says. No decorative filler footage.
- Show violence by implication, not graphically: an empty noose, not a hanging body.
- Plan the shots to reuse the approved assets. Before choosing sets, read `engine/ASSETS.md` and the existing `projects/*/storyboard.md`.

## Stage 6: Production plan (→ `production-plan.md`)
Fill the template:
- the asset reuse table;
- the smallest possible list of new assets, each with how it will be built from the engine kit;
- the shot list `shots.js` needs (id, duration, transition in, set, camera p0→p1 and target, sun, pose offset);
- the sound cue sheet;
- the render commands;
- the risks.

Then run the gate:
```powershell
python tools/project.py check <slug>
```
Fix everything it reports until it prints `READY`. This gate is how "the script and storyboard are ready" is decided. Production must not start before it passes.

## Stage 7: Production (default, unless `--script-only`)
Invoke the **beyond-produce** skill with the slug, using the Skill tool and `args: "<slug>"`. That skill:
1. writes `shots.js` on the shared engine, reusing the approved models, materials and environments;
2. renders every shot on the NVIDIA GPU and checks the GPU;
3. generates the narration;
4. assembles the shots with captions, music and effects;
5. verifies the export.

Do not render, voice or assemble from this skill; leave that to beyond-produce.

## Finish
Report:
- the project folder and the files written, as links;
- the selected hook and the final line;
- the estimated duration;
- the number of sources and how many claims were left out.

If production ran, add what beyond-produce reports: the verified file, GPU proof, and render and export times. Never say a video is exported unless `tools/verify.py` printed `VERIFIED` for it.
