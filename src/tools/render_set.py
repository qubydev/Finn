"""
Preview renders for set / prop files.
  blender -b sets/house/house.blend -P src/tools/render_set.py -- <outdir> cams [WxH] [CAM_a,CAM_b]
      renders every CAM_* camera in the file (or only the listed ones)
  blender -b props/props.blend -P src/tools/render_set.py -- <outdir> props [WxH]
      one 3/4 close-up per PROP_* collection (others hidden)
"""
import bpy, math, sys, os
from mathutils import Vector

argv = sys.argv[sys.argv.index('--') + 1:]
OUT, MODE = argv[0], argv[1]
W, H = (int(v) for v in (argv[2] if len(argv) > 2 else '960x540').split('x'))
ONLY = argv[3].split(',') if len(argv) > 3 else None
os.makedirs(OUT, exist_ok=True)
sc = bpy.context.scene
sc.render.resolution_x, sc.render.resolution_y = W, H
sc.render.resolution_percentage = 100
try:
    sc.eevee.taa_render_samples = 16
except Exception:
    pass

def shoot(cam, path):
    sc.camera = cam
    sc.render.filepath = path
    bpy.ops.render.render(write_still=True)

if MODE == 'cams':
    for ob in sorted([o for o in sc.objects if o.type == 'CAMERA' and o.name.startswith('CAM_')], key=lambda o: o.name):
        if ONLY and ob.name not in ONLY:
            continue
        shoot(ob, os.path.join(OUT, ob.name + '.png'))
else:
    colls = [c for c in bpy.data.collections if c.name.startswith('PROP_')]
    vl = bpy.context.view_layer
    def lc(name, root=None):
        root = root or vl.layer_collection
        if root.collection.name == name:
            return root
        for ch in root.children:
            r = lc(name, ch)
            if r:
                return r
    cd = bpy.data.cameras.new('PropCam'); cd.lens = 50; cd.clip_start = 0.01
    cam = bpy.data.objects.new('PropCam', cd); sc.collection.objects.link(cam)
    for c in colls:
        for o in colls:
            lc(o.name).hide_viewport = False
            o.hide_render = (o != c)
        vl.update()
        pts = []
        for ob in c.all_objects:
            if ob.type == 'MESH':
                pts += [ob.matrix_world @ Vector(b) for b in ob.bound_box]
        if not pts:
            continue
        lo = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
        hi = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
        ctr = (lo + hi) / 2; rad = max((hi - lo).length / 2, 0.03)
        d = rad / math.tan(math.atan(18 / 50)) * 1.25
        a, e = math.radians(30), math.radians(24)
        cam.location = ctr + Vector((math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e))) * d
        cam.rotation_euler = (ctr - cam.location).to_track_quat('-Z', 'Y').to_euler()
        cd.clip_start = d * 0.02
        shoot(cam, os.path.join(OUT, c.name[5:] + '.png'))
print("DONE")
