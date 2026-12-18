# The Pig That Was Hanged for Murder: storyboard

Project: `pig-hanged-for-murder-1386` · Format: 9:16 at 1080×1920, 24 fps · 8 shots, 59.5 s · Cross-fade handle: 0.5 s

| Shot | Time | Narration (short) | Picture | Reuses | New |
|---|---|---|---|---|---|
| 01 | 0.0–8.0 | arrested… for murder | The sow in the street; push-in to her face | sow, village (approved shot) | none |
| 02 | 8.0–15.5 | attacked a baby boy | An overturned cradle and blanket by a wall | village, materials | cradle |
| 03 | 15.5–21.5 | held in custody | The sow seen through a stake palisade | sow, village | palisade |
| 04 | 21.5–30.5 | the sentence | The sealed sentence on a table, by candlelight | parchment, candle | table, quill |
| 05 | 30.5–37.5 | in a man's clothes | The sow in a dark jacket | sow | jacket shell |
| 06 | 37.5–47.0 | hanged before a crowd | Gallows, an empty noose, the crowd in fog | village, `person()` | gallows, ladder, rope |
| 07 | 47.0–53.5 | painted in Holy Trinity | Candlelit wall painting, partly whitewashed | materials, candles | church wall, fresco texture |
| 08 | 53.5–59.5 | even a pig could hang | Extreme close-up of the eye; fade to black | sow | none |

## Shot 01: The sow of Falaise (approved, frozen)
- **Duration:** 8.0 s (0.0–8.0)
- **Narration:** "In 1386, in the Norman town of Falaise, a sow was arrested… for murder."
- **Subject:** the sow, in the muddy street.
- **Environment and period:** Falaise, 1386; overcast late afternoon, with warm light breaking through; ground mist.
- **Camera:** low three-quarter front, 50 mm, f/2.4. A push-in from 3.5 m to 1 m, ending on a face close-up, with light handheld (`applyCine`).
- **Lighting and atmosphere:** a low warm side key and a weak fill; fog drifting, bloom kept restrained.
- **Animation:** breathing, a sniff toward the ground, a head lift and a look toward the lens, ear flicks, tail, weight shifts.
- **Visual details:** wet snout, bristles against the light, mud on the trotters.
- **Assets:** reuses the approved sow and village · new: none.
- **Sound:** low hit at 0.05 s; grunts at 1.3 and 6.4 s; sniffs at 2.5–4.1 s; D minor pad; wind.
- **Transition:** cross-fade to Shot 02 (the crime follows the hook directly).

## Shot 02: The cradle
- **Duration:** 7.5 s (8.0–15.5)
- **Narration:** "She had attacked a baby boy, tearing at his face and arms. The child died."
- **Subject:** an overturned wooden cradle, its blanket spilled into the mud. This is illustrative: no child is shown.
- **Environment:** by a house wall at s = −4.3.
- **Camera:** low, slow push from 1.55 m to 0.9 m, slightly to the side.
- **Lighting:** the same overcast key.
- **Animation:** fog drift only.
- **Visual details:** straw strands from the tick, curved rockers.
- **Assets:** reuses plank, timber and cloth materials · new: the cradle (primitives).
- **Sound:** two wooden creaks.
- **Transition:** cross-fade.

## Shot 03: Held for trial
- **Duration:** 6.0 s (15.5–21.5)
- **Narration:** "She was held in custody, just like a human suspect, to await trial."
- **Subject:** the sow behind a palisade of bark-covered stakes.
- **Camera:** a lateral track along the stakes, so she slides between them.
- **Lighting:** exterior key; the stakes are in soft foreground focus.
- **Animation:** the approved idle (`applyPose(tau + 1)`).
- **Assets:** reuses the sow and bark material · new: 15 stakes and 2 rails.
- **Sound:** a creak; two low grunts.
- **Transition:** fade through black (time passes before the court).

## Shot 04: The sentence
- **Duration:** 9.0 s (21.5–30.5)
- **Narration:** "A court heard the case. Its sentence: maim her head and legs, as she had maimed the child… then hang her."
- **Subject:** the written sentence (illegible book-hand, with a red initial and a wax seal) on a table, a quill and an inkpot.
- **Camera:** a slow overhead tilt-down, calm handheld.
- **Lighting:** the sun lowered to 0.55; a flickering candle (point light 0xffa451).
- **Animation:** the candle flame flickers.
- **Assets:** reuses plank, timber, iron and plaster materials and `parchmentTex` · new: table, quill.
- **Sound:** the quill scratching, two knocks at +2.25 s and +2.55 s, and a heartbeat that begins.
- **Transition:** cross-fade.

## Shot 05: In a man's clothes
- **Duration:** 7.0 s (30.5–37.5)
- **Narration:** "On execution day, they dressed her in a man's clothes, to die as a person would."
- **Subject:** the sow wearing a dark wool jacket with a belt.
- **Camera:** an arc from her front three-quarter to her profile.
- **Animation:** idle (`applyPose(tau + 8.5)`); the hair under the jacket is hidden (`uJacket`).
- **Assets:** reuses the sow · new: the jacket shell (offset body mesh, cloth shader).
- **Sound:** cloth rustle; a grunt.
- **Transition:** fade through black (into the execution).

## Shot 06: The gallows
- **Duration:** 9.5 s (37.5–47.0)
- **Narration:** "In the town square, before a crowd, she was hanged. The hangman's fee: ten sous, ten deniers… and a new pair of gloves."
- **Subject:** a wooden gallows with a ladder and an empty noose swaying, and ten townspeople in fog. Implied, not shown.
- **Camera:** from behind the crowd, rising from 1.45 m to 1.9 m.
- **Lighting:** full exterior key; thick fog.
- **Animation:** the rope sways.
- **Assets:** reuses the village and `person()` · new: gallows, ladder, rope.
- **Sound:** a low hit, three bell tolls, creaks, crowd murmur, a heartbeat that quickens.
- **Transition:** cross-fade.

## Shot 07: The fresco
- **Duration:** 6.5 s (47.0–53.5)
- **Narration:** "The scene was painted inside Falaise's Holy Trinity church, where it survived for centuries."
- **Subject:** a reimagined wall painting of the execution in earth pigments, partly lost under whitewash. It is labelled a reconstruction.
- **Environment:** a stone interior built away from the street, at O = (40, 120, 40), with no sun.
- **Camera:** a slow push toward the painting.
- **Lighting:** candle stand (0xffc58a at 1.9) and a cool fill at 0.7.
- **Assets:** reuses stone, plaster, iron and candles · new: the wall and the fresco canvas texture.
- **Sound:** one distant bell; the wind drops.
- **Transition:** fade through black.

## Shot 08: The eye
- **Duration:** 6.0 s (53.5–59.5)
- **Narration:** "In medieval France… even a pig could hang for murder."
- **Subject:** an extreme close-up of the sow's eye.
- **Camera:** a macro push from 0.56 m to 0.42 m, nearly side-on.
- **Animation:** idle (`applyPose(tau + 9)`): blink-free stillness and breath.
- **Assets:** reuses the sow · new: none.
- **Sound:** three heartbeats, a sniff, a low grunt, and a final hit at 58.2 s.
- **Transition:** fade out to black.
