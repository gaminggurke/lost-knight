# Holt das fehlende Stueck des rechten Strumpfband-Riemens aus dem Originalmodell zurueck (sonst wird nichts veraendert)
import bpy, bmesh, numpy as np, sys, math
from mathutils import Vector, Matrix
from mathutils.kdtree import KDTree
from mathutils.bvhtree import BVHTree
T='/var/home/cornichon/Downloads/minigame/Quellen/bau/'; ORI='/var/home/cornichon/Downloads/minigame/w3-12_sf.glb'; NUR_ZEIGEN='zeigen' in sys.argv
bpy.ops.wm.open_mainfile(filepath=T+'work/ritterin_basis.blend'); o=bpy.data.objects['Ritterin']; me=o.data; vor=set(bpy.data.objects); bilder=set(bpy.data.images); mats=set(bpy.data.materials)
if 'riemen_repariert' in o: raise SystemExit('RIEMEN schon repariert')
n0=(len(me.vertices),len(me.polygons))
bpy.ops.import_scene.gltf(filepath=ORI); neu=[x for x in bpy.data.objects if x not in vor]; q=[x for x in neu if x.type=='MESH'][0]
M=Matrix.Translation((0,0,.875))@Matrix.Scale(1.75,4)@Matrix.Rotation(-math.pi/2,4,'Z')@q.matrix_world
bv=BVHTree.FromPolygons([v.co for v in me.vertices],[p.vertices for p in me.polygons])
bm=bmesh.new(); bm.from_mesh(q.data); bm.transform(M); uv=bm.loops.layers.uv.active
KA=((-.058,.0),(-.25,-.12),(.850,.935))
def drin(c): return all(a<=x<=b for x,(a,b) in zip(c,KA))
cand=[]
for f in bm.faces:
    c=f.calc_center_median()
    if not drin(c): continue
    h=bv.find_nearest(c)
    if h[3]>.0006: cand.append((f,h[3]))
print('RIEMEN Kandidaten',len(cand))
P=np.array([f.calc_center_median()[:] for f,_ in cand]); print('RIEMEN Bereich',P.min(0).round(3),P.max(0).round(3))
k={f for f,_ in cand}; k={f for f,_ in cand}
# Rand um drei Reihen vergroessern und minimal unter die Oberflaeche legen, damit keine Ritzen bleiben
# Riemen nach oben unter den Rock verlaengern: angrenzende weisse Flaechen des Originals dazunehmen
bi=[i for i in bilder if i.name.startswith('Color')][0]; bw,bh=bi.size; px=np.empty(bw*bh*4,np.float32); bi.pixels.foreach_get(px); px=px.reshape(bh,bw,4)
def weiss(f):
    u=sum((l[uv].uv for l in f.loops),Vector((0,0)))/len(f.loops); c=px[int(u.y%1*bh)%bh,int(u.x%1*bw)%bw]; return c[0]-c[2]<.13
kern=set(k); st=list(k); oben=set()
while st:
    x=st.pop()
    for e in x.edges:
        for f in e.link_faces:
            c=f.calc_center_median()
            if f in kern or f in oben or not (.885<c.z<.968) or not (-.062<c.x<-.012) or c.y>-.165: continue
            if weiss(f): oben.add(f); st.append(f)
Q=np.array([f.calc_center_median()[:] for f in oben]); print('RIEMEN oben',len(oben),Q.min(0).round(3),Q.max(0).round(3))
g_=set(k)|oben
for _ in range(3): g_|={f for x in list(g_-oben) for v in x.verts for f in v.link_faces if drin(f.calc_center_median()) and abs(f.calc_center_median().x-x.calc_center_median().x)<.02}
kv={v for f in kern for v in f.verts}
bmesh.ops.delete(bm,geom=[f for f in bm.faces if f not in g_],context='FACES')
bm.normal_update()
for v in bm.verts:
    if v not in kv: v.co-=v.normal*(.0006+.0016*max(0,min(1,(v.co.z-.905)/.03)))
    elif any(f not in kern for f in v.link_faces): v.co-=v.normal*.0002
bmesh.ops.remove_doubles(bm,verts=bm.verts[:],dist=1e-6)
for f in bm.faces: f.smooth=True; f.material_index=0
r=bpy.data.meshes.new('Riemen'); bm.to_mesh(r); ro=bpy.data.objects.new('Riemen',r); bpy.context.scene.collection.objects.link(ro); r.materials.append(me.materials[0])
print('RIEMEN Flaechen',len(r.polygons),r.uv_layers.keys())
r.uv_layers[0].name=me.uv_layers[0].name
for x in neu: bpy.data.objects.remove(x)
# Gewichte von den naechsten vorhandenen Punkten uebernehmen
nm={g.index:g.name for g in o.vertex_groups}
def haut(v): return max(v.groups,key=lambda g:g.weight).group==o.vertex_groups['thighR'].index if v.groups else False
nah=[v for v in me.vertices if -.08<v.co.x<.02 and -.26<v.co.y<-.10 and .82<v.co.z<.98 and haut(v)]; kd=KDTree(len(nah)); [kd.insert(v.co,i) for i,v in enumerate(nah)]; kd.balance()
def gewichte(co_):
    W={}; s=0
    for co,i,d in kd.find_n(co_,6):
        w=1/(d+.0005)
        for g in nah[i].groups: W[nm[g.group]]=W.get(nm[g.group],0)+g.weight*w
        s+=w
    return {n:w/s for n,w in W.items() if w/s>.002}
for v in r.vertices:
    for n,w in gewichte(v.co).items(): (ro.vertex_groups.get(n) or ro.vertex_groups.new(name=n)).add([v.index],w,'REPLACE')
# Alter Riemenrest, der am Rocksaum haengt und jetzt doppelt vorhanden ist, entfernen
neu_bv=BVHTree.FromPolygons([v.co for v in r.vertices],[p.vertices for p in r.polygons]); ul=me.uv_layers[0].data; weg=[]
for p in me.polygons:
    c=p.center
    if not(-.056<c.x<-.014 and c.y<-.165 and .895<c.z<.955): continue
    if all(haut(me.vertices[i]) for i in p.vertices): continue
    u=sum((ul[i].uv for i in p.loop_indices),Vector((0,0)))/p.loop_total; c_=px[int(u.y%1*bh)%bh,int(u.x%1*bw)%bw]
    h=neu_bv.find_nearest(c)
    if h[0] is not None and h[3]<.0045 and c_[0]-c_[2]<.13: weg.append(p.index)
print('RIEMEN Rest entfernt',len(weg))
b3=bmesh.new(); b3.from_mesh(me); b3.faces.ensure_lookup_table(); bmesh.ops.delete(b3,geom=[b3.faces[i] for i in weg],context='FACES'); b3.to_mesh(me); b3.free()

bpy.ops.object.select_all(action='DESELECT'); ro.select_set(True); o.select_set(True); bpy.context.view_layer.objects.active=o; bpy.ops.object.join()
n1=(len(o.data.vertices),len(o.data.polygons)); print('RIEMEN vorher',n0,'nachher',n1,'Material',len(o.data.materials),'Gruppen',len(o.vertex_groups))
for x in list(bpy.data.images):
    if x not in bilder: bpy.data.images.remove(x)
o['riemen_repariert']=True
bpy.ops.wm.save_as_mainfile(filepath=T+'work/ritterin_basis.blend')
