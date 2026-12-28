# Karte in Kacheln zerlegen, damit Godot ausserhalb des Blickfelds / hinter Waenden ganze Stuecke weglassen kann
import bpy, bmesh, math
from collections import defaultdict
T='/var/home/cornichon/Downloads/minigame/Quellen/bau/'
ZELLE=14.0
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=T+'work/karte_rund.glb')
gesamt=0
for o in list(bpy.data.objects):
    if o.type!='MESH' or len(o.data.polygons)<50000: continue
    mw=o.matrix_world
    zellen=defaultdict(list)
    for p in o.data.polygons:
        c=mw@p.center
        zellen[(math.floor(c.x/ZELLE),math.floor(c.y/ZELLE),math.floor(c.z/ZELLE))].append(p.index)
    print('TEIL',o.name,len(o.data.polygons),'->',len(zellen),'Kacheln')
    basis=o.name
    for n,(k,idx) in enumerate(sorted(zellen.items())):
        me=o.data.copy()
        bm=bmesh.new(); bm.from_mesh(me); bm.faces.ensure_lookup_table()
        behalten=set(idx)
        bmesh.ops.delete(bm,geom=[f for f in bm.faces if f.index not in behalten],context='FACES')
        bm.to_mesh(me); bm.free()
        q=bpy.data.objects.new('%s_k%02d'%(basis,n),me); q.matrix_world=mw.copy()
        for c in o.users_collection: c.objects.link(q)
        if o.parent: q.parent=o.parent; q.matrix_world=mw.copy()
        gesamt+=1
    bpy.data.objects.remove(o)
print('TEIL gesamt',gesamt)
bpy.ops.object.select_all(action='SELECT')
bpy.ops.export_scene.gltf(filepath=T+'work/karte_teile.glb',export_yup=True,export_animations=False,export_cameras=False,export_lights=False,export_image_format='AUTO')
print('TEIL EXPORT ok')
