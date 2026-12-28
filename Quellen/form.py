# Misst die Koerperform in Standpose und legt duennen Stoff direkt darauf (Ergebnis in Ruhepose der Huefte)
import bpy, json, math, numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
W='/tmp/opencode/work/'
bpy.ops.wm.open_mainfile(filepath=W+'anim.blend')
ao=bpy.data.objects['Skelett']; o=bpy.data.objects['Ritterin']; sc=bpy.context.scene
for t in ao.animation_data.nla_tracks: t.mute=t.name!='idle'
sc.frame_set(0); dg=bpy.context.evaluated_depsgraph_get(); em=o.evaluated_get(dg).data
ok={g.index for g in o.vertex_groups if g.name in('hips','thighR','thighL','spine')}
good=[sum(g.weight for g in v.groups if g.group in ok)>.93 for v in o.data.vertices]
vs=[v.co.copy() for v in em.vertices]; fs=[tuple(p.vertices) for p in em.polygons if all(good[i] for i in p.vertices)]
bvh=BVHTree.FromPolygons(vs,fs)
pb=ao.pose.bones['hips']; D=pb.matrix@ao.data.bones['hips'].matrix_local.inverted()
hj=[ao.pose.bones[n].head for n in('thighR','thighL')]; c=(hj[0]+hj[1])/2; print('MITTE',[round(v,3) for v in c])
gn={g.index:g.name for g in o.vertex_groups}; xr=[];xl=[]
for v0,v in zip(o.data.vertices,vs):
    q=v-c
    if not -.13<q.z<-.10 or not v0.groups: continue
    g=gn[max(v0.groups,key=lambda g:g.weight).group]
    if g=='thighR': xr.append(q.x)
    if g=='thighL': xl.append(q.x)
x0=float((np.percentile(xr,99)+np.percentile(xl,1))/2); print('MITTE x0',round(x0,3),np.percentile(xr,99).round(3),np.percentile(xl,1).round(3)); c=c+Vector((x0,0,0))
sel=[]
for p in em.polygons:
    if not all(good[i] for i in p.vertices): continue
    P=[list(vs[i]-c) for i in p.vertices]
    if max(q[2] for q in P)<-.11 or min(q[2] for q in P)>.06 or min(abs(q[0]) for q in P)>.17: continue
    sel.append([p.index,P])
print('FLAECHEN',len(sel))
# Verschluss von innen, liegt unter der Oberflaeche
NA,NU=25,9; V=[]; Di=D.inverted()
for i in range(NA):
    a=math.radians(10+160*i/(NA-1)); d=Vector((0,-math.cos(a),-math.sin(a)))
    for k in range(NU):
        u=(k/(NU-1)*2-1)*.032; h=bvh.ray_cast(c+Vector((u,0,0)),d,.3); r=.062 if d.y<-.3 else .075
        if h[0] is not None: r=min(r,h[3]-.004)
        V.append(list(Di@(c+Vector((u,0,0))+d*max(r,.03))))
json.dump(dict(v=V,na=NA,nu=NU,f=sel),open(W+'stoff.json','w'))
