# Loest das Schild als eigenes Teil ab (Knochen "schild") und baut eine linke Faust fuer den Zweihandgriff
import bpy, bmesh, numpy as np, math, json
from mathutils import Vector, Matrix
T='/var/home/cornichon/Downloads/minigame/Quellen/bau/'
bpy.ops.wm.open_mainfile(filepath='/var/home/cornichon/Downloads/minigame/Quellen/ritterin_animiert.blend')
o=bpy.data.objects['Ritterin']; ao=bpy.data.objects['Skelett']; sc=bpy.context.scene
for n in ('breastR','breastL'):
    if n in o.vertex_groups: o.vertex_groups.remove(o.vertex_groups[n])
C=Vector((.41844,-.0322,.98491)); N=Vector((.87662,-.47974,.03723)).normalized()
gl=o.vertex_groups['handL'].index; gr=o.vertex_groups['handR'].index
def gw(v,i):
    for g in v.groups:
        if g.group==i: return g.weight
    return 0
me=o.data
WL=ao.data.bones['handL'].head_local.copy(); HA=(ao.data.bones['handL'].tail_local-WL).normalized()
def scheibe(v):
    if gw(v,gl)+gw(v,gf)<.5: return False
    q=v.co-C; d=q.dot(N); f=q-N*d; r=f.length
    if r>.13: return d>-.075
    if d>(-.0235 if r<.085 else -.034): return True
    # Halteriemen gehoeren zum Schild, die Hand nicht
    h=v.co-WL; t=h.dot(HA); s=(h-HA*t).length
    return d>-.085 and s>RI and t<.06 and r<.2
RI=.045; gf=o.vertex_groups['forearmL'].index
S=[scheibe(v) for v in me.vertices]
fs=[p.index for p in me.polygons if sum(S[i] for i in p.vertices)*2>len(p.vertices)]
def rest(v):
    if gw(v,gl)+gw(v,gf)<.5: return False
    h=v.co-WL; t=h.dot(HA); s=(h-HA*t).length; d=(v.co-C).dot(N)
    return t>.030 or (d>-.10 and s>.043 and t>-.06)
RE=[rest(v) for v in me.vertices]; k_=set(fs); hs=[p.index for p in me.polygons if p.index not in k_ and all(RE[i] for i in p.vertices)]; print('HANDREST',len(hs))
# Schwertachse und Faust
A=Vector((-.335,-.185,.86)); a=(Vector((-.504,-.42,.009))-A).normalized(); WR=ao.data.bones['handR'].head_local.copy(); CF=A+a*(-(.915-.86)/abs(a.z))
def faust(v):
    if gw(v,gr)<.6: return False
    q=v.co-A; t=q.dot(a); r=(q-a*t).length
    return t<-.022 and not (r<.0165 and t>-.05)
FA=[faust(v) for v in me.vertices]; ff=[p.index for p in me.polygons if all(FA[i] for i in p.vertices)]
rs=[((me.vertices[i].co-C)-N*(me.vertices[i].co-C).dot(N)).length for i in range(0,1)]
q=[v for v in me.vertices if gw(v,gl)>.5]
for r0 in (0,.02,.04,.06,.08,.10,.12):
    l=sorted((v.co-C).dot(N) for v in q if r0<=((v.co-C)-N*(v.co-C).dot(N)).length<r0+.02); print('SCHILD r',r0,len(l),np.histogram(l,bins=np.arange(-.10,.08,.01))[0])
print('SCHILD',len(fs),'FAUST',len(ff))
def kopie(name,faces):
    n=o.copy(); n.data=me.copy(); n.name=name; n.data.name=name; sc.collection.objects.link(n); k=set(faces)
    bm=bmesh.new(); bm.from_mesh(n.data); bm.faces.ensure_lookup_table(); bmesh.ops.delete(bm,geom=[f for f in bm.faces if f.index not in k],context='FACES'); return n,bm
hn,bm=kopie('HandL',hs); bm.to_mesh(hn.data); bm.free()
sn,bm=kopie('Schild',fs)
# kleine lose Splitter weg, Loecher auf der Rueckseite schliessen
bmesh.ops.holes_fill(bm,edges=[e for e in bm.edges if e.is_boundary],sides=0); bm.to_mesh(sn.data); bm.free()
fn,bm=kopie('FaustL',ff)
side=Vector((1,0,0)); side=(side-a*side.dot(a)).normalized(); W2=(-a*math.cos(math.radians(62))+side*math.sin(math.radians(62))).normalized()
mir=Matrix.Identity(3)-2*Matrix([[side[i]*side[j] for j in range(3)] for i in range(3)])
rot=(-a).rotation_difference(W2).to_matrix(); C2=CF+a*.062
def abb(p): return C2+rot@(mir@(p-CF))
# Ruhelage: am linken Handgelenk, gespiegelt zur rechten Hand
hr_=(ao.data.bones['handR'].tail_local-WR).normalized(); m2=Matrix.Diagonal((-1,1,1)); r2=(m2@hr_).rotation_difference(HA).to_matrix()
def ruhe(p): return WL-HA*.004+r2@(m2@(p-WR))
X3=(rot@mir)@(r2@m2).inverted(); Xt=abb(WR)-X3@ruhe(WR); X=X3.to_4x4(); X.translation=Xt
for v in bm.verts: v.co=ruhe(v.co)
bmesh.ops.reverse_faces(bm,faces=bm.faces[:]); bmesh.ops.holes_fill(bm,edges=[e for e in bm.edges if e.is_boundary],sides=0); bm.to_mesh(fn.data); bm.free()
if fn.data.has_custom_normals: 
    with bpy.context.temp_override(object=fn,active_object=fn): bpy.ops.mesh.customdata_custom_splitnormals_clear()
# Schild aus dem Koerper entfernen, Armstumpf schliessen
bm=bmesh.new(); bm.from_mesh(me); bm.faces.ensure_lookup_table(); k=set(fs)|set(hs); alt={e.index for e in bm.edges if e.is_boundary}
cut=[e for e in bm.edges if len({f.index in k for f in e.link_faces})==2]; 
bmesh.ops.delete(bm,geom=[f for f in bm.faces if f.index in k],context='FACES'); cut=[e for e in cut if e.is_valid and e.is_boundary]
r=bmesh.ops.holes_fill(bm,edges=cut,sides=0); print('NAHT',len(cut),'gefuellt',len(r['faces'])); bm.to_mesh(me); bm.free()
bpy.context.view_layer.objects.active=ao; bpy.ops.object.mode_set(mode='EDIT'); e=ao.data.edit_bones.new('schild'); e.head=C; e.tail=C+Vector((0,0,.1)); e.parent=ao.data.edit_bones['handL']; e=ao.data.edit_bones.new('faustL'); e.head=WL; e.tail=ao.data.bones['handL'].tail_local; e.parent=ao.data.edit_bones['handL']; bpy.ops.object.mode_set(mode='OBJECT')
for ob,b in ((sn,'schild'),(fn,'faustL'),(hn,'handL')):
    ob.vertex_groups.clear(); ob.vertex_groups.new(name=b).add(list(range(len(ob.data.vertices))),1,'REPLACE'); ob.parent=ao
    for m in ob.modifiers:
        if m.type=='ARMATURE': m.object=ao
json.dump(dict(griff=list(CF),wrL=list(X@WL),X=[list(r) for r in X],n=list(N),c=list(C)),open(T+'work/zweihand.json','w'))
bpy.ops.wm.save_as_mainfile(filepath=T+'work/ritterin_basis.blend')
# Kontrollbilder
for t in ao.animation_data.nla_tracks: t.mute=True
for pb in ao.pose.bones: pb.matrix_basis.identity()
sc.render.engine='BLENDER_WORKBENCH'; sh=sc.display.shading; sh.color_type='TEXTURE'; sh.light='STUDIO'; sc.view_settings.view_transform='Standard'; sc.render.image_settings.file_format='PNG'
cam=bpy.data.cameras.new('c'); cc=bpy.data.objects.new('c',cam); sc.collection.objects.link(cc); sc.camera=cc; cam.type='ORTHO'; sc.render.resolution_x=sc.render.resolution_y=600
hr=Vector((-.32,-.17,.90)); 
def b(nm,ce,dv,sz):
    dv=Vector(dv).normalized(); cam.ortho_scale=sz; cc.location=Vector(ce)+dv*3; cc.rotation_euler=(-dv).to_track_quat('-Z','Y').to_euler(); sc.render.filepath=T+'work/i_%s.png'%nm; bpy.ops.render.render(write_still=True)
h=(.375,-.02,.95); sn.hide_render=True; hn.hide_render=True
b('a',h,(.6,-1,.15),.3); b('b',h,(1,.1,.15),.3); b('c',h,(-.3,-1,.1),.3); hn.hide_render=False; fn.hide_render=True; b('d',h,(.6,-1,.15),.3)
sn.hide_render=False; b('e',h,(.6,-1,.15),.7); b('f',h,(-.6,.8,.3),.5)
