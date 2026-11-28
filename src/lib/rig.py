"""
Shared Rigify rig: basic-human metarig refit to the character, mitten fingers, face control bones,
generation, and the distance-based skinning helpers (skin(), bone lists ARM_L, LEG_L, ...).
Hooks: EXTRA_EDIT_BONES (called in metarig edit mode, may use new_bone / eb) and EXTRA_POSE
(called in metarig pose mode, may use pb / arm / ensure_coll). Expects RIG_NAME.
"""
# ----------------------------------------------------------------------------
# RIG (Rigify basic human, refit to this character)
# ----------------------------------------------------------------------------
bpy.ops.preferences.addon_enable(module='rigify')
bpy.ops.object.armature_basic_human_metarig_add()
meta = bpy.context.object
meta.name = "metarig"
for c in meta.users_collection:
    c.objects.unlink(meta)
COL.objects.link(meta)
bpy.context.view_layer.objects.active = meta
bpy.ops.object.mode_set(mode='EDIT')
eb = meta.data.edit_bones
zaxes = {e.name: e.z_axis.copy() for e in eb}

def setb(name, h, t, z=None):
    e = eb[name]
    e.head = h; e.tail = t
    e.align_roll(z if z is not None else zaxes[name])

for nm in ('breast.L', 'breast.R', 'pelvis.L', 'pelvis.R'):
    eb.remove(eb[nm])

setb('spine', (0, 0.012, 0.67), (0, 0.012, 0.79))
setb('spine.001', (0, 0.012, 0.79), (0, 0.012, 0.90))
setb('spine.002', (0, 0.012, 0.90), (0, 0.012, 0.985))
setb('spine.003', (0, 0.012, 0.985), (0, 0.010, 1.075))
setb('spine.004', (0, 0.010, 1.075), (0, 0.006, 1.115))
setb('spine.005', (0, 0.006, 1.115), (0, 0.003, 1.16))
setb('spine.006', (0, 0.003, 1.16), (0, 0.003, 1.60))

for side, sfx in ((1, '.L'), (-1, '.R')):
    S, E, W, H, d = arm_points(side)
    setb('shoulder' + sfx, (0.025 * side, -0.005, 1.065), (0.150 * side, 0.010, 1.065))
    setb('upper_arm' + sfx, S, E)
    setb('forearm' + sfx, E, W)
    setb('hand' + sfx, W, W + d * 0.055)
    x = LEG_X * side
    setb('thigh' + sfx, (x, 0.0, HIP_Z), (x, -0.010, KNEE_Z))
    setb('shin' + sfx, (x, -0.010, KNEE_Z), (x, 0.004, ANKLE_Z))
    setb('foot' + sfx, (x, 0.004, ANKLE_Z), (x, -0.075, 0.022))
    setb('toe' + sfx, (x, -0.075, 0.022), (x, -0.125, 0.022))
    setb('heel.02' + sfx, (x - 0.035 * side, 0.040, 0.0), (x + 0.035 * side, 0.040, 0.0))

# Extra bones: mitten fingers + thumb, face controls (+ character hooks)
def new_bone(name, h, t, parent, connect=False, z=Vector((0, 0, 1))):
    e = eb.new(name)
    e.head = h; e.tail = t
    e.parent = eb[parent]; e.use_connect = connect
    e.align_roll(z)
    return e

for side, sfx in ((1, '.L'), (-1, '.R')):
    S, E, W, H, d = arm_points(side)
    pn = Vector((-math.sin(math.radians(ARM_DIR_DEG)) * side, 0, -math.cos(math.radians(ARM_DIR_DEG))))
    new_bone('fingers.01' + sfx, W + d * 0.055, W + d * 0.077, 'hand' + sfx, z=pn)
    new_bone('fingers.02' + sfx, W + d * 0.077, W + d * 0.100, 'fingers.01' + sfx, connect=True, z=pn)
    tb = W + d * 0.018 + Vector((0, -0.022, 0)) + pn * 0.006
    tdir = (d * 0.8 + Vector((0, -0.6, 0))).normalized()
    new_bone('thumb.01' + sfx, tb, tb + tdir * 0.020, 'hand' + sfx, z=pn)
    new_bone('thumb.02' + sfx, tb + tdir * 0.020, tb + tdir * 0.040, 'thumb.01' + sfx, connect=True, z=pn)

for side, sfx in ((1, '.L'), (-1, '.R')):
    p, n = surf(EYE_AZ * side, EYE_EL, 0.03)
    new_bone('eye' + sfx, HEAD_C, p, 'spine.006')
    p, n = surf(EYE_AZ * side, EYE_EL + 12.5, 0.03)
    new_bone('brow' + sfx, HEAD_C, p, 'spine.006')
p, n = surf(0, MOUTH_EL, 0.03)
new_bone('mouth', HEAD_C, p, 'spine.006')
for fn in EXTRA_EDIT_BONES:      # character-specific metarig bones
    fn()

bpy.ops.object.mode_set(mode='POSE')
pb = meta.pose.bones
arm = meta.data
colls = arm.collections_all if hasattr(arm, 'collections_all') else arm.collections

def ensure_coll(name, row):
    c = colls.get(name)
    if c is None:
        c = arm.collections.new(name)
    try:
        c.rigify_ui_row = row
    except Exception:
        pass
    return c

face_c = ensure_coll('Face', 1)
fing_c = ensure_coll('Fingers', 2)
for side, sfx in ((1, '.L'), (-1, '.R')):
    for nm in ('fingers.01', 'thumb.01'):
        b_ = pb[nm + sfx]
        b_.rigify_type = 'limbs.super_finger'
        try:
            b_.rigify_parameters.make_extra_ik_control = False
        except Exception:
            pass
    for nm in ('fingers.01', 'fingers.02', 'thumb.01', 'thumb.02'):
        fing_c.assign(arm.bones[nm + sfx])
    for nm in ('eye', 'brow'):
        pb[nm + sfx].rigify_type = 'basic.super_copy'
        face_c.assign(arm.bones[nm + sfx])
pb['mouth'].rigify_type = 'basic.super_copy'
face_c.assign(arm.bones['mouth'])
for nm in ('eye.L', 'eye.R', 'brow.L', 'brow.R', 'mouth'):
    try:
        pb[nm].rigify_parameters.super_copy_widget_type = 'circle'
    except Exception:
        pass
for fn in EXTRA_POSE:            # character-specific rigify types / collections
    fn()
# smoother rubber-hose limbs: more bbone segments
for nm in ('upper_arm.L', 'upper_arm.R', 'thigh.L', 'thigh.R'):
    try:
        pb[nm].rigify_parameters.bbones = 12
    except Exception:
        pass
bpy.ops.object.mode_set(mode='OBJECT')

bpy.ops.object.select_all(action='DESELECT')
meta.select_set(True)
bpy.context.view_layer.objects.active = meta
bpy.ops.pose.rigify_generate()
rig = bpy.data.objects.get('rig') or [o for o in bpy.data.objects if o.type == 'ARMATURE' and o != meta][0]
rig.name = RIG_NAME
meta.hide_viewport = True; meta.hide_render = True
for c in list(rig.users_collection):
    if c != COL:
        c.objects.unlink(rig)
if rig.name not in COL.objects:
    COL.objects.link(rig)

DEF = [b_.name for b_ in rig.data.bones if b_.name.startswith('DEF-')]
print("DEF bones:", DEF)

# ----------------------------------------------------------------------------
# Skinning (distance-based smooth weights restricted per part)
# ----------------------------------------------------------------------------
def seg_dist(p, a, b_):
    ab = b_ - a
    t = max(0.0, min(1.0, (p - a).dot(ab) / max(ab.length_squared, 1e-12)))
    return (p - (a + ab * t)).length

def defs(*prefixes):
    out = []
    for pfx in prefixes:
        out += [n for n in DEF if n == pfx or n.startswith(pfx + '.0') or n == pfx]
    return out

def sided(lst, sfx):
    return [n for n in lst if n.endswith(sfx)]

def skin(ob, C=(), L=(), R=(), power=5.0, maxinf=3, falloff=None):
    ob.vertex_groups.clear()
    bones = rig.data.bones
    groups = {}
    for nm in set(list(C) + list(L) + list(R)):
        groups[nm] = ob.vertex_groups.new(name=nm)
    for v in ob.data.vertices:
        p = ob.matrix_world @ v.co
        if p.x > 0.004:
            elig = list(C) + list(L)
        elif p.x < -0.004:
            elig = list(C) + list(R)
        else:
            elig = list(C) + list(L) + list(R)
        ws = []
        for nm in elig:
            bb = bones[nm]
            d = seg_dist(p, bb.head_local, bb.tail_local)
            ws.append((1.0 / (d ** power + 1e-9), nm))
        ws.sort(reverse=True)
        ws = ws[:maxinf]
        tot = sum(w for w, _ in ws)
        for w, nm in ws:
            if w / tot > 0.01:
                groups[nm].add([v.index], w / tot, 'REPLACE')
    mod = ob.modifiers.new("Armature", 'ARMATURE')
    mod.object = rig
    ob.parent = rig

SPINE = defs('DEF-spine')
spine_low = [n for n in SPINE if n in ('DEF-spine', 'DEF-spine.001', 'DEF-spine.002', 'DEF-spine.003')]
neck = [n for n in SPINE if n in ('DEF-spine.004', 'DEF-spine.005')]
headb = ['DEF-spine.006']
print("spine", SPINE)

def limb(prefix, sfx):
    return [n for n in DEF if n.startswith(prefix) and (n.endswith(sfx) or (sfx + '.0') in n)]

ARM_L = limb('DEF-upper_arm', '.L') + limb('DEF-forearm', '.L')
ARM_R = limb('DEF-upper_arm', '.R') + limb('DEF-forearm', '.R')
HAND_L = limb('DEF-hand', '.L') + limb('DEF-fingers', '.L') + limb('DEF-thumb', '.L')
HAND_R = limb('DEF-hand', '.R') + limb('DEF-fingers', '.R') + limb('DEF-thumb', '.R')
LEG_L = limb('DEF-thigh', '.L') + limb('DEF-shin', '.L')
LEG_R = limb('DEF-thigh', '.R') + limb('DEF-shin', '.R')
FOOT_L = limb('DEF-foot', '.L') + limb('DEF-toe', '.L')
FOOT_R = limb('DEF-foot', '.R') + limb('DEF-toe', '.R')
print("ARM_L", ARM_L, "HAND_L", HAND_L, "LEG_L", LEG_L, "FOOT_L", FOOT_L)
