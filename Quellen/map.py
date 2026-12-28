import bpy, json, numpy as np
from mathutils import Vector
W='/tmp/opencode/work/'
sc=bpy.context.scene
for m in bpy.data.materials:
    if not m.node_tree: continue
    nt=m.node_tree; b=next((n for n in nt.nodes if n.type=='BSDF_PRINCIPLED'),None)
    if not b: continue
    for n in list(nt.nodes):
        if n.type=='TEX_IMAGE' and (n.image is None or n.image.size[0]==0):
            nm=(n.image.name if n.image else ''); nt.nodes.remove(n)
            b.inputs['Base Color'].default_value=(.16,.085,.05,1) if 'Rust' in nm else (.17,.17,.16,1); b.inputs['Roughness'].default_value=.75
    tx=next((n for n in nt.nodes if n.type=='TEX_IMAGE'),None)
    if tx and m.name=='WireMesh': nt.links.new(tx.outputs['Alpha'],b.inputs['Alpha'])
    if tx and m.name in('LampsNeon','Material.002'):
        nt.links.new(tx.outputs['Color'],b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value=2.0 if m.name=='LampsNeon' else 1.0
vis=set()
def go(lc):
    if lc.exclude or lc.collection.hide_render: return
    for o in lc.collection.objects:
        if not o.hide_render: vis.add(o.name)
    for c in lc.children: go(c)
go(bpy.context.view_layer.layer_collection); hid=[o.name for o in sc.objects if o.name not in vis]; print('VERSTECKT',len(hid),hid)
dg=bpy.context.evaluated_depsgraph_get(); pts=[]
for o in sc.objects:
    if o.type!='MESH' or o.name not in vis: continue
    ix=[i for i,s in enumerate(o.material_slots) if s.material and s.material.name=='LampsNeon']
    if not ix: continue
    me=o.evaluated_get(dg).data
    for p in me.polygons:
        if p.material_index in ix: pts.append(((o.matrix_world@p.center),(o.matrix_world.to_3x3()@p.normal).normalized(),p.area))
cl=[]
for c,n,a in pts:
    for g in cl:
        if (g[0]/g[2]-c).length<2.0: g[0]+=c*a; g[1]+=n*a; g[2]+=a; break
    else: cl.append([c*a,n*a,a])
json.dump([[*(g[0]/g[2]),*(g[1]/g[2])] for g in cl],open(W+'lampen.json','w')); print("LAMPEN",len(cl),[[round(v,1) for v in g[0]/g[2]] for g in cl][:30])
for n in vis:
    o=bpy.data.objects[n]
    if o.parent: print('ELTERN',n,'<-',o.parent.name,o.parent.name in vis); mw=o.matrix_world.copy(); o.parent=None; o.matrix_world=mw
for n in hid: bpy.data.objects.remove(bpy.data.objects[n])
bpy.ops.export_scene.gltf(filepath=W+'karte.glb',export_apply=True,export_yup=True,export_animations=False,export_cameras=False,export_lights=False,export_image_format='AUTO')