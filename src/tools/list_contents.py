"""Print a set/prop file's rooms, cameras and markers as markdown:  blender -b <file> -P src/tools/list_contents.py"""
import bpy
root = [c for c in bpy.context.scene.collection.children][0]
for c in root.children:
    obs = list(c.all_objects)
    cams = sorted(o.name for o in obs if o.type == 'CAMERA')
    marks = sorted(o.name for o in obs if o.name.startswith('MARK_'))
    print('ROOM|%s|%s|%s' % (c.name, ', '.join(cams), ', '.join(m[5:] for m in marks)))
