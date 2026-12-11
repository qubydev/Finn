# Library reference

This is the detailed reference for the **shared library**: cast, sets with their cameras and markers, and props. For the workflow, folder structure and how to extend things, see `../GUIDE.md`. For rig controls, see `characters.md`.

## Cast
All characters share one rig type (Rigify) with the same face sliders. Details are in `characters.md`.

| Character | File | Rig object | Scale | Notes |
|---|---|---|---|---|
| Finn ("you") | `characters/blonde_boy/blonde_boy.blend` | `BlondeBoy_Rig` | 1.00 | `hood_up` toggle |
| Rosie (Ivy in the legacy script) | `characters/girl_lead/girl_lead.blend` | `GirlLead_Rig` | 1.00 | hair physics: play from frame 1, then bake |
| Leo | `characters/leo/leo.blend` | `Leo_Rig` | 0.98 | |
| Jace | `characters/jace/jace.blend` | `Jace_Rig` | 1.12 | tallest |
| Mom | `characters/mom/mom.blend` | `Mom_Rig` | 1.08 | |
| Mrs. Hart | `characters/mrs_hart/mrs_hart.blend` | `MrsHart_Rig` | 1.08 | glasses, pencil in bun |
| Kai (extra) | `characters/student_kai/student_kai.blend` | `StudentKai_Rig` | 1.03 | sage hoodie, tight black curls; usually `wear` `PROP_Acc_Headphones` |
| Max (extra) | `characters/student_max/student_max.blend` | `StudentMax_Rig` | 0.99 | olive bomber, ginger hair |
| Mia (extra) | `characters/student_mia/student_mia.blend` | `StudentMia_Rig` | 0.97 | lilac sweater, black bob |

Things to know about the rigs:
- **Face sliders:** select the rig, then Object Properties > Custom Properties.
  - mouth: `mouth_open`, `mouth_smile`, `mouth_frown`, `mouth_wide`, `mouth_small`
  - eyes: `blink_L/R`, `squint_L/R`, `eyes_wide`, `eyes_happy`, `eyes_half`
  - brows: `brow_raise_L/R`, `brow_angry`, `brow_sad`
  - extras: `sweat`, `blush`
- **Outfit sliders:**
  - Finn: `outfit` (0 hoodie / 1 sleep tee), `duck_print`, `pajamas`, `hood_up`
  - Rosie: `outfit` (0 jacket + skirt / 1 Finn's hoodie), `barefoot`, `dress` (1 = the green dress: emerald bodice, sash, knee-length skirt, bare arms, necklace; wins over `outfit`)
- **Arms:** FK arms are `upper_arm_fk.L/R`, `forearm_fk.L/R` and `hand_fk.L/R`. Set `IK_FK` = 1 on `upper_arm_parent.L/R` to use them.
- **Waving:** rotate around Z, as in the `wave` pose in `src/tools/render_previews.py`. Don't rotate the forearm around X; that bends it the wrong way.
- **Scale:** keep each rig's object scale. It sets the character's height.

## How to put a scene together in Blender (by hand)
Normally `src/tools/shot.py` does all of this from `shots.py`. These steps are for working manually in the Blender UI.

1. Open (or link) the set file, e.g. `sets/house/house.blend`. Each room is its own collection, and the rooms sit side by side as separate stages. Hide the rooms you don't need.
2. **Characters:** File > Link > `characters/<name>/<name>.blend` > Collection. Snap the character's rig to a **`MARK_*` empty**: select the rig, then the marker, and use *Copy Transforms*, or just copy its location and Z rotation.
   - A marker's arrow points the way the character faces. Rotation 0 means facing −Y, toward the default cameras.
   - Markers that say "rotate 180" mean the character faces away from camera.
3. **Props:** File > Link > `props/props.blend` > Collection > `PROP_<name>`. The instance lands at its own origin. Move it there, or parent it to a hand bone (`DEF-hand.L/R`).
4. **Cameras:** pick a **`CAM_*`** camera from the room (they're listed below), or add your own. All cameras are parented to their room, so moving the room moves them.
5. **Doors** are hinged. Rotate the `<door>_Hinge` empty around Z to open one.
6. **Render:** EEVEE with the AgX view transform plus the compositor look. Both are already set in every file by `src/lib/look.py`; keep them.
7. **Previews:** to check a whole file, run:
   ```
   blender -b <file> -P src/tools/render_set.py -- <outdir> cams 1920x1080
   ```

## Sets, cameras and markers

### `sets/apartment/apartment.blend`: Finn's one-bedroom apartment (current main set, reference-quality detail)

**Layout** (metres):
- main room: x 0–7, y 0–5. The kitchen is the left part, with an island at (2.0, 2.85). The living room is the right part. The front door is at (1.0, 0).
- bedroom: x 7.1–11.4. Its door is at x 7.06, y 1.05. The bed is centred at x 9.35 with the headboard on the back wall.

**Collections:**
- `Apartment` (geometry)
- `Light_Day` and `Light_Night` (shot.py switches them with `light='day'` / `'night'`)
- `Marks`, `Cameras`

| Kind | Names |
|---|---|
| Markers (`MARK_` + name) | Kit_Island_Front, Kit_CounterSit, Kit_Hallway, Kit_FacingIsland, Kit_TopShelf, Kit_BehindTopShelf, Liv_Sofa_L, Liv_Sofa_R, Liv_Center, Front_Door_In, Bed_Door, Bed_Desk, Bed_SitEdge, Bed_LieLeft, Bed_LieRight, Bed_Foot |
| Cameras | CAM_Kitchen_Wide, CAM_Kitchen_Island, CAM_Living_Wide, CAM_Bedroom_Wide, CAM_Bedroom_Bed |

**Named objects that shots use:**
- `K_CerealBowl`, `K_Milk` (has an "EXP" date label), `K_FinnMug`, `K_TopMug0-5` (the top shelf)
- `B_Sketchbook`, `B_Phone`, `Door_Front_Hinge`, `Door_Bed_Hinge` (open at -75 by default; a shot closes it with `set_rot={'Door_Bed_Hinge': 0}`)
- Seats for `legs='sit'`: sofa `Liv_Sofa_L/R` (z 0.45), counter `Kit_CounterSit` (z 0.9), bed edge `Bed_SitEdge` (z 0.5–0.53). Lying in bed: `rx=-90`, `rz=0`, feet at y 3.3, z 0.74, x 8.6–9.8 (8.38 = half off the left edge).
- The open bedroom door leaf fills the area just outside the doorway: stand characters at x ≤ 6.6 or close the door.

- **Air vent** low in the bedroom wall at y 1.95, z 0.62: `L_Vent` (living-room side, next to the couch's right arm) and `B_Vent` (bedroom side). Finn sleeping on the couch: `pos` [4.62, 1.3, 0.62], `rz` -90, `rx` -90 (head by the vent). Top-down cutaway of both rooms: `hide` ['Ceiling', 'L_Fan', 'E_Lamp', 'K_Pendant0', 'K_Pendant1'].
- **Bathroom corner** x 14–16.6 (insert shots: shelf of bottles). **Parking lot** x 20–38, y 0–16: brick facade with MAPLE COURT entrance at y 15, outside stairs (landing (30.4, 14.4, 2.25) → bottom (34.6, 14.4)), cars incl. `PK_RosieCar` (28, 3.4) + `PK_Suitcase`; marks PK_RosieCar, PK_StairsBottom.
- **Building corridor** outside the front door (y −1.9…0): neighbour door, "4B" plate, lamp. Open the front door with `set_rot={'Door_Front_Hinge': -80}` or animate it with `rot_keys`.

### `sets/college/college.blend`: Holloway College (reference-quality detail)
- **Commons / campus café** x 0–12, y 0–8 (H 3.4): food counter + "CAMPUS CAFE" menu on the left wall, doors / notice board / vending machine on the right, three big windows on the back wall. Long tables (2.2 × 0.85, top z 0.765) at rows y 2.7 / 4.85 / 6.9 and columns x 2.4 / 6.0 / 9.6, shell chairs (seat z 0.45) at x ±0.7 / 0 and y ±0.62.
- **Hallway** x 16–27, y 0–3.6 (H 3.2): classroom doors B204 (x 18.4) / B206 (x 24.4), teal lockers, notice board ("PARTY SAT 9PM"), windows on the front wall.
- Markers: Caf_FinnSeat (5.3, 3.32, 0.45), Caf_LeoSeat, Caf_BehindSeat (back to back with Finn), Caf_SideSeat, Caf_RosieStop, Caf_AisleL/R, Caf_Door, Hall_ClassDoor, Hall_Finn, Hall_Jace.
- **Party loft** x 30–42, y 0–9 (night: string lights, GOOD VIBES neon, DJ table, sofas, snack table, balloons; party lights in Light_Night). **Art classroom** B204 x 46–54 (desks + whiteboard; Class_FinnSeat). **Night street** x 58–80 (sidewalk y 2.2–4.8, street lamps, brick buildings, parked car; Street_Walk).
- Cameras: CAM_Caf_Wide, CAM_Caf_Table, CAM_Caf_Reverse, CAM_Hall_Wide, CAM_Hall_Doors, CAM_Party_Wide, CAM_Class_Wide, CAM_Street_Wide. Named: C_FinnTray, C_LeoTray, C_FinnNotebook.

The legacy sets below (house, school, gym, street) use the older, simpler style.


### `sets/house/house.blend` (Finn's house)

| Room | Cameras | Markers (`MARK_` + name) |
|---|---|---|
| **Kitchen** | `CAM_Kitchen_Wide`, `CAM_Kitchen_Counter`, `CAM_Kitchen_Table` | `Kitchen_CounterSit` (Ivy on the counter), `Kitchen_Doorway`, `Kitchen_Floor` (flour war), `Kitchen_TableSeat0-2` |
| **LivingRoom** | `CAM_Living_Wide`, `CAM_Living_Game`, `CAM_Living_Couch` | `Living_CouchLeft`, `Living_CouchRight`, `Living_FloorByTable`, `Living_FloorBehindTable` |
| **Entry** | `CAM_Entry_Wide`, `CAM_Entry_Door`, `CAM_Entry_Porch` (open the door first) | `Entry_DoorInside`, `Entry_Porch` (Jace), `Entry_StairsBottom`, `Entry_Hall` |
| **Bedrooms** | `CAM_Bedrooms_Split` (both rooms with the shared wall and vent in the middle; the vent-talk shot), `CAM_FinnRoom_Wide`, `CAM_FinnRoom_Vent`, `CAM_FinnRoom_Desk`, `CAM_GuestRoom_Wide`, `CAM_GuestRoom_Vent` | `FinnRoom_BedLying`, `FinnRoom_VentFace`, `FinnRoom_Desk`, `FinnRoom_Door`, `FinnRoom_Center`, `GuestRoom_BedLying`, `GuestRoom_VentFace`, `GuestRoom_Desk`, `GuestRoom_Center` |
| **Hallway** (upstairs + bathroom) | `CAM_Hallway_Wide`, `CAM_Hallway_BathDoor`, `CAM_Hallway_OverFinn` | `Hall_BathDoor` (Finn knocking), `Hall_BathDoorway` (Ivy in the face mask), `Hall_Center` |

What's already dressed in the house:
- **Kitchen:** cereal bowl and spoon, CRUNCH O's box, the *World's Okayest Artist* mug, pancakes, flour, mixing bowl, eggs, two suitcases.
- **Living room:** board game, candles that give off light, flashlight, chips.
- **Finn's desk:** clip jar with 8 clips, closed sketchbook, markers, pencil case, backpack on the floor (Leo trips on it).
- **Guest room desk:** comic pages, markers, suitcase.
- **Air vents:** one on each side of the shared wall, at the head of each bed.

### `sets/school/school.blend`

| Room | Cameras | Markers |
|---|---|---|
| **SchoolHallway** | `CAM_SchoolHall_Wide`, `CAM_SchoolHall_Locker`, `CAM_SchoolHall_Heart` | `Hall_FinnLocker` (the locker with the heart and "F + I ?"), `Hall_Walk_L`, `Hall_Walk_R` |
| **Cafeteria** | `CAM_Caf_Wide`, `CAM_Caf_FinnTable`, `CAM_Caf_Jace`, `CAM_Caf_Reverse` (unhide `C_WallFront` first) | `Caf_FinnSeat`, `Caf_IvySeat` (far bench, facing camera), `Caf_LeoSeat` (back to camera), `Caf_JaceStand` |

The hallway also has a SPRING DANCE poster, a bulletin board and a 12:15 clock. The cafeteria menu reads "TODAY: PIZZA / PUDDING CUP", and Finn's tray has the pudding.

### `sets/gym/gym.blend` (dance night; night lighting is already set)

| Room | Cameras | Markers |
|---|---|---|
| **GymSteps** (outside, night) | `CAM_Steps_Wide`, `CAM_Steps_TwoShot`, `CAM_Steps_Close`, `CAM_Steps_Doors` | `Steps_IvySit`, `Steps_FinnSit`, `Steps_DoorsOut` |
| **GymInterior** (the dance) | `CAM_GymIn_Wide`, `CAM_GymIn_Booth` | `GymIn_PhotoBooth` (Leo with the inflatable guitar), `GymIn_DanceFloor`, `GymIn_Snacks`, `GymIn_DJ`, `GymIn_ExitDoors` |

The steps have a streetlight (the key light), glowing doors, a SPRING DANCE banner, and a comic lying on the step.

### `sets/street/street.blend` (outside Finn's house, daytime)

| Room | Cameras | Markers |
|---|---|---|
| **Outside** | `CAM_Street_Wide`, `CAM_Drive_TwoShot`, `CAM_Drive_CarLeaving`, `CAM_Porch` | `Drive_Ivy`, `Drive_Finn`, `Drive_Moms`, `Car_PassengerWindow` (Ivy yells "FRIDAY! SEVEN!"), `Porch_Door` (Jace with the poster), `Neighbour_Mowing` |

The street has the Harts' packed blue car (`ST_HartCar`, animate its root empty to drive away), moving boxes, the red front door (the same door as the Entry set), and the neighbour's house with a lawn mower.

## Props library (`props/props.blend`, collections `PROP_*`)
- **Motifs:** `HairClip` (gold, Ivy), `HairClip_Pink` (Rosie), `ClipJar_Few` (8 clips), `ClipJar_Full` (43 clips, for the ending), `AirVent`, `Sketchbook_Closed`, `Sketchbook_Open` (Ivy drawing), `Comic_Blank` (page 8 with empty bubbles), `Comic_Answered` (stick figures, heart, "I like you." / "Took you long enough."), `Mug_OkayestArtist`, `Phone`, `Phone_Call` (screen up: "Leo" incoming call), `Phone_Text` (screen up: Leo "You're welcome, bro."), `Gamepad`, `GamingPC` (desk setup, screen facing -Y: glowing platformer monitor, RGB keyboard + mouse, fan tower, blue screen area light; place at a desk top with rz 180), `Pillow`, `Keys` (Rosie's key ring with a strawberry charm), `FryingPan` (two eggs), `Fries`, `Phone_Call_Landlord`, `Phone_Emoji` (Rosie: flashlight emoji), `Phone_Blocked`, `DecoPillows` (six cushions), `HotSauce`, `RedCup`, `MovingBox_Rosie`, `Sketch_Window/Laugh/Hoodie/Dance/Sleep` (open sketchbook with a pencil drawing from `assets/sketches/` drawn ON the right page: same tilt and paper shading as the page, lines multiplied in, edges feathered into the paper (packed image `sketchink_<name>`); Sleep has the caption "I wish she'd stay.").
- **Kitchen:** `CerealBowl`, `CerealBox`, `Spoon`, `Pancakes`, `Fork`, `FlourBag`, `FlourBag_Spilled`, `MixingBowl`, `Egg`, `PizzaBox`, `Suitcase_Purple`, `Suitcase_Teal`.
- **School:** `LunchTray`, `PuddingCup`, `Backpack`, `Markers`, `PencilCase`, `Pen`, `PromposalPoster` ("IVY + JACE = DANCE?" with the potato ball), `ChipsBag`, `ChipsBag_Crushed` (after "The chips are dust").
- **Storm night:** `BoardGame` (dog token, dice, money), `Candle` (gives off light), `Flashlight`, `Blanket`.
- **Outside:** `MovingBox`, `Car`, `Tree`, `InflatableGuitar`.
- **Accessories, already sized to the characters' heads:** link one, then parent it to the rig's `head` bone (Object > Parent > Bone, keep transform).
  - `Acc_FaceMask` (Ivy's green clay mask)
  - `Acc_TowelTurban` (Ivy, bathroom scene)
  - `Acc_ClayStripe` (green stripe down Finn's nose)
  - `Acc_Headphones` (over-ear; in shots use `wear` instead of parenting by hand)

### shot.py additions (2026-11-29, crush_roommate review round)
- `hold: {"L": {"prop": name, "at": t}}`: the held prop appears in the hand at t; item `"until": t` hides a set prop from t (pick-ups).
- Poses `reach_down` (kneeling, hands down in front), `take_hand` (+ `@girl_lead`: facing each other 0.54 m apart, his R meets her L). Legs `kneel` needs pos z -0.29.
- EXPR `determined`. Edit-only `fade_out` (sec): the shot's last seconds fade to black (pair with `fade_in` on the next shot).

- Set `city` (src/sets/city.py): toon city for aerials, centre (0, 0), blocks every 30 m, downtown towers near the centre, outskirts to 660 m, green fields beyond, sky dome + clouds, sun toward -X -Y (look `morning`). Cameras: fstop 0, clip_start 1, clip_end 3000, `move` [x, y, z] metres per shot for the fly-over.
- setkit: `SET_LOOK_KW` (dict) passes bloom / vignette / warm / haze to apply_look; shot.py cam keys `clip_start` / `clip_end`.

### shot.py additions (2026-11-30)
- Legs `sit_long`: sitting up in bed, legs straight out on the mattress (a seat preset: pos z = seat, root lowered by the hip height).
- Key option `legs_ease` (frames, default 6): how long a `legs` change takes. Set it to the move's length so the legs bend together with the body (sit-up, stand-up).
- Getting out of bed: `sit_up(feet, t0, t1)` in crush_roommate part1/shots.py pivots on the hips (rx -90 -> 0, legs -> sit_long), then scoot to the foot edge with `legs='sit'` (seat z 0.62, hips y 3.2), then `legs='stand'` on the floor at y 2.68. Hip joint height of both rigs: 0.70 m.
- Timed props for put-downs: `hold: {"L": {"prop": ..., "until": t}}` leaves the hand at t; an item with `"at": t` appears at t (pair them: the book goes from her hand onto the desk). Item `path` points may carry a rotation: `[t, [x, y, z], [rx, ry, rz]]`.

### shot.py additions (2026-12-01)
- `POSES['gamepad@blonde_boy']`: both fists on the controller in front of the chest, elbows out (wrists +-0.125, -0.235, 0.93). `attach()` puts a held `PROP_Gamepad` BETWEEN the two hands, tilted 30 deg toward the face, whenever the pose brings the hands within 0.3 m (otherwise the old one-hand grip).
- `POSES['phone_ear@leo']`: right hand up at the side of the head, elbow out and forward. `attach()` stands a held `PROP_Phone*` upright on the ear (screen to the head, bottom toward the mouth) when the shot's opening pose is `phone_ear` and the model has a solved `phone_ear@<model>` (other models keep the old placement until solved).
- `key_pose()` stores the shot's opening pose in `rig['_pose0']` (attach() reads it).
- Solve new contact poses with `src/tools/solve_pose.py` (FK search on the real rig; prints the POSES line).

## Sound library (`assets/sound_library/`)
- `sounds.json`: every shared sound effect / room sound with its ElevenLabs prompt, seconds and loop flag; `sfx/<id>.wav` the files (48 kHz mono, not in git); `_rejected/` bad takes.
- Made by `src/tools/sound_gen.py` from a project's `soundtrack/cues.py`; reuse an id by just using it in BEDS / HITS.
- Groups (94 sounds, 2026-12-01):
  - breakfast / kitchen: cereal_eat, spoon_clink, milk_shake, carton_down, coffee_sip, coffee_pour, cabinet_mug, mug_handoff, sizzle, pan_wobble
  - phones / games: phone_ring, phone_answer, phone_hangup, phone_vibrate, text_tone, gamepad, game_pc
  - steps / doors: barefoot_steps, man_steps, rush_steps, sneaker_steps, heels_steps, run_wood, run_stairs, run_stop_out, shuffle_back, door_home, door_open, door_bang, door_thud_body, door_burst, bedroom_door, front_door_open, front_door_close
  - bed / couch / cloth: bed_sit_bounce, bed_roll, mattress_pat, blanket_rustle, blanket_pull, covers_off, jump_out_bed, pillow_hug, pillow_face, pillow_throw, pillow_hit, couch_stand, couch_fall, chase_run, hoodie_grab, fabric_change, dress_swish, shoulder_grab, cloth_turn, book_clutch
  - things: keys_drop, headphones_off, pizza_boxes, match_candle, tape_gun, box_lift, book_fall, page_flutter, page_turn, book_close, book_desk, hairclip, trunk, suitcase_roll, pencil_sketch, noodle_slurp, chewing, legs_swing
  - weather / transitions / comedy: thunder, thunder_far, heartbeat, clock_tick, whoosh_soft, whoosh_memory, whoosh_quick, tension_rise, reveal_hit, duck_squeak, party_door
  - room beds (30 s loops): apt_day, apt_night, birds, cafeteria, party_crowd, rain, rain_soft, parking_lot, city_morning, school_hall, tv_murmur (reads as "people talking": avoid)
