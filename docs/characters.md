# Characters

Six rigged, toon-shaded Blender characters (Blender 5.3, EEVEE). For the workspace overview see `GUIDE.md` (and `docs/PLAYBOOK.md` to make a video); sets and props are in `docs/library.md`. Every part is built by script, so any change is a code edit plus a rebuild.

| Character | File | Look |
|---|---|---|
| **Blonde Boy** (main male) | `blonde_boy/blonde_boy.blend` | Teal hoodie (hood up/down), black pants, solid stylized blonde hair |
| **Girl Lead** (main female) | `girl_lead/girl_lead.blend` | Green jacket, black pleated skirt, long wavy red hair with a gold clip and hair physics |
| **Leo** (best friend) | `leo/leo.blend` | Mustard hoodie, jeans, red sneakers, big curly brown hair, a bit rounder |
| **Jace** (the ex) | `jace/jace.blend` | Red varsity jacket with white sleeves, short side-swept dark hair, 1.12x scale (tallest) |
| **Mom** (Finn's mom) | `mom/mom.blend` | Coral cardigan over a cream top, navy trousers, brown bob, 1.08x scale |
| **Mrs. Hart** (Ivy's mom) | `mrs_hart/mrs_hart.blend` | Navy blazer, grey pencil skirt, glasses, red hair in a bun with a pencil through it, 1.08x scale |

**Background extras** (copies of the scripts above with new palettes / hair): Kai `student_kai` (sage hoodie, black curls), Max `student_max` (olive bomber, ginger), Mia `student_mia` (lilac sweater, black bob; female eyes).

`cast_lineup.jpg` shows everyone side by side. Adults and Jace use the same rig scaled up: the rig object's scale (`CHAR_SCALE` in the character file) sets the height, so keep it when you animate.

Each character folder also holds `turnaround.jpg` and `hair_closeups.jpg`. Finn and Ivy also have `motion_test.mp4`. The girl's folder also has `hair_physics_clip.mp4`, which compares physics off and on.

## Layout
- **Source:** the character scripts are in `../src/characters/` and the shared code is in `../src/lib/`. See `../GUIDE.md` for the full workspace structure.
- **Rebuild:** from the workspace root (`Finn/`), run `./build.sh characters`, or a single character with `./build.sh leo`.
- **Previews:** `src/tools/review.sh characters/<char>/<char>.blend <outdir>` writes body and head review sheets.
- **New character:** see `../GUIDE.md`, section "Extending the library".

## Faces (2D sprites)
Faces are drawn sprites projected onto the head (`Face_*` objects), driven by rig props:
- `eye_L`, `eye_R`, `brow_L`, `brow_R`, `mouth`: a sprite index; the names are in `assets/faces/atlas.json`
- `fx_blush`, `fx_dread`, `fx_sweat`, `fx_tear`, `fx_vein`, `fx_sparkle`: 0 / 1

Girls (`girl_lead`, `mom`, `mrs_hart`) use `eyes_f` (with lash flicks); the others use `eyes_m`. The old 3D eye / brow / mouth meshes are removed at build time, so their sliders (`mouth_open`, `blink_L`…) no longer do anything. Animate faces through `EXPR` presets in `src/tools/shot.py`.

**Outfit sliders:**
- Finn: `outfit` (0 teal hoodie / 1 short-sleeve t-shirt with bare arms), `duck_print` (white tee with the duck), `pajamas` (grey PJ pants), `hood_up`.
- Rosie: `outfit` (0 jacket + skirt / 1 Finn's oversized teal hoodie), `barefoot`, `dress` (the green dress; hides the jacket pieces and socks, shows `Dress*` objects).

## Using the rigs
- **Body:** a full Rigify rig with IK/FK arms and legs, foot roll, torso/hips/neck/head controls and mitten fingers. The bendy B-bone limbs give the smooth rubber-hose bends.
- **Face bones** (Face collection): eye.L/R, brow.L/R and mouth. Rotating an eye slides it across the face, and scaling squashes it.
- **Sliders** (select the rig → Object Properties → Custom Properties):
  - Face: `mouth_open`, `mouth_smile`, `mouth_frown`, `mouth_wide`, `mouth_small`, `blink_L`/`blink_R`, `squint_L`/`squint_R`, `eyes_wide`.
  - Blonde Boy: `hood_up` (0/1).
  - Girl Lead: `hair_physics` (0 to 1) and `hair_follow_head` (how much the long hair turns with the head; default 0.35).
- **Render settings:** keep EEVEE and the "Standard" view transform, or the toon colors wash out.

## Girl Lead's hair physics
- **How it works:** she has five posable hair chains (`hair_front.L/R`, `hair_back.L`, `hair_back`, `hair_back.R`) in the Hair collection. Each has a hidden soft-body guide strand (`PHYS_*` objects in the `HairPhysics` collection) that trails the motion and settles. The hair bones aim at those guides.
- **Playback:** it's a simulation, so play from frame 1. Before a final render, bake it: Scene Properties → Rigid Body / Physics → "Bake All Dynamics".
- **Stiffness:** change `HAIR_GOALS` and the `goal_spring` / `goal_friction` values in `../src/characters/girl_lead.py`. Use the tuning mode in `physics_clip.py` to measure a setting before rebuilding.

## Outlines
Outlines are an inverted hull: a Solidify modifier named "Outline" on each mesh. Change line weight per object in the `apply_outlines({...})` call in each character file.
