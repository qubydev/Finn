# The user's preferences (read before making anything)

These are gathered from every review round of crush_roommate (2026-11-28 to 2026-12-01). Each line was a correction or a choice the user made. Details and dates are in `docs/learnings.md`. When the user says something new, add it here and in learnings.

## How to work with the user
- They review by **timestamps** ("5:51 the fall is weird"). Fix exactly those moments, plus the same problem anywhere else in the video, and say what else you fixed.
- **"Just render the part that needs changing and swap"**: re-render only the fixed shots, at the same quality as the cut they're going into, and swap them in frame-exact. Never re-render or re-encode the whole video.
- **Never lose or overwrite their files.** Write new files next to theirs; move things to the Trash, never `rm`. Their finished cut is precious ("we don't wanna lose that").
- Live progress for anything long: a progress file with percentages, plus the `watch -n 2 cat …` command.
- Show before keeping: when asked "show me the fixed first", send the clip and wait.
- Commit and push only when asked.
- Keys are private. The user once pasted keys in chat: never use, store or echo them; tell them to revoke.
- Plain, short answers. When something isn't possible (a missing API permission, a file that moved), say so plainly and say what they need to do.

## Story and voice
- All voices are **ElevenLabs**, never Fish Audio. The narrator is `a9ctrj1bOJsjnKNK157G`.
- **One part per chunk the user gives**; a full script is ONE part ("make the full"). Never split their chunk.
- Keep their wording. Only fix continuity, and tell them what changed.
- Cutting length means cutting whole sentences, lines or scenes (so cached clips survive). Check the remaining lines for orphans.
- "Spicy" means playful innuendo, the crush knowingly teasing; nothing explicit.
- Sounds are real effects, never read aloud ("BEEP" → `[SFX: alarm_beep]`).

## Visual style
- Reference: flat outlined toon characters, expressive **2D sprite faces**, realistic detailed sets, warm light, depth of field, dust, 2–3-word bold subtitles.
- Toon 3D everywhere; **no photo HDRI views** ("make it in 3d animation style, less details").
- **Hair matters most**: solid locks, nothing sticking straight up. Rosie is honey-blonde with a pink clip.
- An outfit change needs its own geometry, not a recolour.

## Faces and expressions
- Change expressions **within shots**, on every beat, and fit them to the beat:
  - listening on the phone = neutral
  - "No. Leo did not tell me it was you." = shy or blush
  - "three more weeks of this" = annoyed
- **No heart eyes** for a crush reaction: use `shy` (side glance + blush).
- **No 'cry' faces** where annoyance or embarrassment fits (Finn is flustered or annoyed, not crying).

## Acting and staging
- **Every narrated action is acted out literally.** "Closes the sketchbook, puts it on the desk" = the book in her hand, closed, then placed on the desk. "Video games" = show him gaming.
- Hands must really hold things:
  - a gamepad in both hands
  - a phone at the ear
  - a mug by its handle at the mouth
  - a spoon in the bowl
  - nothing floating, nothing inside a body
- A clean plain pose beats a broken contact pose.
- Nothing passes through anything:
  - furniture, doors (enter on the left half of the front door; never close a door on someone)
  - two characters (heads ≥ 0.45 m apart; side by side ≥ 0.45 m; lying together, the top one sits up on the chest, legs straight, never across the legs or with knees folded up)
- Getting up from bed or a couch happens in beats (sit up, scoot, stand), never as a plank flip.
- Blankets are soft sheets (`drape`), never boxes. No reach poses under a blanket.
- Cameras are never inside a head, hair, a wall or the ceiling ("white flash" = camera inside something white).

## Camera and pacing
- Every shot has eased camera life (push / truck / orbit / crane, slow, no jitter), plus a punch zoom on jokes.
- A cut every ~2 s; singles cut on speaker changes; literal inserts for narrated details.
- Black fade between scenes (`fade_out` + `fade_in`), never a white flash.

## Sound and music (the most-revised area: 5 versions were rejected first)
- **Real generated audio only** (ElevenLabs effects + music). Hand-synthesized music and effects were called "trash".
- **Lots of situation sounds**: sips, eating, steps, doors, phones, a party crowd, rain, city. "Give it life."
- **Music follows the situation and the story's arc:**
  - a playful opening theme that cuts dead before the first dialogue, comes back on "let's go back a little" and eases lower (not off)
  - dreamy for crush moments
  - comedic cues for chases and freak-outs
  - one continuous emotional score in the last third that grows, turns happy and romantic for the confession and kiss (the kiss is the loudest moment), sad on waking, and neutral at the very end
- **Music never pauses for dialogue** (the latest rule; an earlier "silence while characters speak" rule was reversed). It ducks ~6 dB under speech. Room sound keeps going softly under talk.
- Instruments: piano is fine but **not everywhere**, and no happy piano under sad scenes; not guitar everywhere either. Mix piano, strings, marimba, plucked strings and lo-fi by scene.
- No twinkle or sparkle stingers, no cartoon boings or sad trombones in emotional beats, no record scratches.
- A **normal phone ring**; it stops when the call is picked up.
- **Effects are only sounds, never words.**
- **Audible but not sharp:**
  - music ~19–23 dB under the voice
  - effects ~18–24 dB under, with harsh tops softened (a low-pass on eating sounds)
  - room sound ~30–34 dB under
  - "barely audible" and "too sharp" were both complaints
- Time effects to the **animation** (when the book lands), not to the narration word.
- No sounds that read wrong out of context: a TV laugh track read as "people still talking", and a tape gun read as "fzz footsteps".

## Delivery
- The finished cut stays untouched; the sound version is a new file next to it, picture bit-identical.
- 720p, 12 fps, ProRes from iMovie is the user's final format (chosen to fit Colab sessions).
- Titles follow the reference channel's formula (`docs/youtube_packaging.md`).
