
import bpy, math
W='/tmp/opencode/work/'
bpy.ops.wm.open_mainfile(filepath=W+'rig.blend')
ao=bpy.data.objects['Skelett']; o=bpy.data.objects['Ritterin']
# Brust-Vertex-Gruppen erstellen
for name in ('breastR','breastL'):
    if name not in o.vertex_groups:
        o.vertex_groups.new(name=name)
# Brust-Vertices zuweisen: Bereich um die Brust
for v in o.data.vertices:
    q=v.co
    if .45<q.z<.85 and abs(q.x)<.18 and q.y>-.02:
        if q.x>0:
            o.vertex_groups['breastR'].add([v.index], 1.0, 'REPLACE')
        else:
            o.vertex_groups['breastL'].add([v.index], 1.0, 'REPLACE')
# Dämpfung über benachbarte Vertices
from collections import defaultdict
nb=defaultdict(list)
for p in o.data.polygons:
    verts=list(p.vertices)
    for i,j in zip(verts,verts[1:]+[verts[0]]):
        nb[i].append(j)
for vg in ('breastR','breastL'):
    vg_obj=o.vertex_groups[vg]
    verts=[v.index for v in o.data.vertices if any(g.group==vg_obj.index and g.weight>0 for g in v.groups)]
    for vi in verts:
        for nbv in nb[vi]:
            has=False
            for g in o.data.vertices[nbv].groups:
                if g.group==vg_obj.index: has=True; break
            if not has:
                o.vertex_groups[vg].add([nbv], 0.3, 'ADD')
bpy.ops.wm.save_as_mainfile(filepath=W+'rig.blend')
print('Brust-Vertices erstellt:', len([v for v in o.data.vertices if any(g.group in (o.vertex_groups['breastR'].index,o.vertex_groups['breastL'].index) and g.weight>0 for g in v.groups)]))
