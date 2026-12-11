"""
Sound design for <project> (the finished cut "<name>.mov"). How it works and the rules: docs/sound_design.md.
Everything is in SCRIPT time; src/tools/sound_mix.py maps it onto the finished cut with ../final_clock.json.

SOUNDS : id -> (prompt, seconds, loop)   new effects only: first check assets/sound_library/sounds.json and reuse ids
MUSIC  : (id, t0, t1, prompt, dB, fade_in, fade_out, hard_end)   one cue per scene/mood, made to length
BEDS   : (sound id, t0, t1, dB[, fade])          room sound for every location, keeps going softly under dialogue
HITS   : (sound id, t, dB, pan[, max_seconds])   one-off effects on actions (time them to the animation)
"""
from cuekit import L, LE, Wd, SH, NO, I

SOUNDS = {
    # 'kettle_boil': ('an electric kettle coming to the boil, kitchen' + NO, 6.0, False),
}

MUSIC = [
    # ('m01_opening', 0.0, L('first line of dialogue') - 0.08, 'Light, playful, curious cartoon-comedy underscore ... 100 BPM.' + I, -15, 1.5, 0, True),
]

BEDS = [
    # ('apt_day', 0.0, SH('s007'), -31),
]

HITS = [
    # ('coffee_sip', SH('s012', 1.2), -20, 0.15),
]

DIPS = {}          # music dips inside a cue: {'m01_opening': [(t0, t1, -8)]} or (t0, t1, 'ease-6')
SOFTEN = {}        # low-pass a harsh sound: {'cereal_eat': 5000}
ROOM_MUSIC = []    # music playing inside the scene (party speakers): ['m10_party']
