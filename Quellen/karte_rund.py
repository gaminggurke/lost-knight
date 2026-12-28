# Karte: Kanten abrunden (Bevel), weiche Normalen. Eingabe bak/v10/karte.glb (Original), Ausgabe work/karte_rund.glb
import bpy, bmesh, sys
T='/var/home/cornichon/Downloads/minigame/Quellen/bau/'
BREITE=float(sys.argv[-1]) if sys.argv[-1].replace('.','',1).isdigit() else 0.07
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=T+'bak/v10/karte.glb')
import math
from mathutils import Vector
def teile(bm):
    bm.verts.ensure_lookup_table(); da=set(); out=[]
    for v in bm.verts:
        if v.index in da: continue
        st=[v]; da.add(v.index); g=[]
        while st:
            a=st.pop(); g.append(a)
            for e in a.link_edges:
                b=e.other_vert(a)
                if b.index not in da: da.add(b.index); st.append(b)
        out.append(g)
    return out
def rundmachen(o): # Pilz-Plattformen in der Mitte (Platte + Stiele) rund machen
    bm=bmesh.new(); bm.from_mesh(o.data); bmesh.ops.remove_doubles(bm,verts=bm.verts[:],dist=0.002)
    ziele=[]; kanten=[]
    for g in teile(bm):
        xs=[a.co.x for a in g]; ys=[a.co.y for a in g]; zs=[a.co.z for a in g]
        dx=max(xs)-min(xs); dy=max(ys)-min(ys); dz=max(zs)-min(zs)
        platte=len(g)==55 and 4<dx<8 and abs(dz-.91)<.05
        stiel=len(g) in (20,36) and dx<2.6 and dy<2.6 and 19.5<dz<20.5
        if not (platte or stiel): continue
        c=Vector(((max(xs)+min(xs))/2,(max(ys)+min(ys))/2,0)); ring={}
        for v in g: ring.setdefault(round(v.co.z,2),[]).append((v.co.xy-c.xy).length)
        ziele.append((min(xs)-.05,max(xs)+.05,min(ys)-.05,max(ys)+.05,min(zs)-.05,max(zs)+.05,c,ring))
        kanten+=[e for v in g for e in v.link_edges if abs(e.verts[0].co.z-e.verts[1].co.z)<.03]
    bmesh.ops.subdivide_edges(bm,edges=list(set(kanten)),cuts=4)
    for v in bm.verts:
        p=v.co
        for x0,x1,y0,y1,z0,z1,c,ring in ziele:
            if not (x0<p.x<x1 and y0<p.y<y1 and z0<p.z<z1): continue
            z=round(p.z,2); rs=ring.get(z) or ring.get(round(z+.01,2)) or ring.get(round(z-.01,2))
            if not rs: break
            R=max(rs); d=(p.xy-c.xy).length
            if d<.55*R or d<1e-4: break
            au=[x for x in rs if x>.55*R]; zl=sum(au)/len(au)
            w=(p.xy-c.xy)/d*zl; p.x=c.x+w.x; p.y=c.y+w.y
            break
    bm.to_mesh(o.data); bm.free(); print('RUND Pilze',len(ziele))
for o in list(bpy.data.objects):
    if o.type!='MESH' or len(o.data.polygons)<10: continue
    bm=bmesh.new(); bm.from_mesh(o.data); bmesh.ops.remove_doubles(bm,verts=bm.verts[:],dist=0.002); bm.to_mesh(o.data); bm.free()
    if o.name=='SM_Corridor_04_00': rundmachen(o)
    for p in o.data.polygons: p.use_smooth=True
    b=o.modifiers.new('rund','BEVEL'); b.width=BREITE; b.segments=3; b.limit_method='ANGLE'; b.angle_limit=0.55; b.harden_normals=True; b.use_clamp_overlap=True; b.miter_outer='MITER_ARC'
    v0=len(o.data.polygons)
    bpy.context.view_layer.objects.active=o; bpy.ops.object.select_all(action='DESELECT'); o.select_set(True)
    bpy.ops.object.modifier_apply(modifier='rund')
    print('RUND',o.name,v0,'->',len(o.data.polygons))
bpy.ops.object.select_all(action='SELECT')
bpy.ops.export_scene.gltf(filepath=T+'work/karte_rund.glb',export_yup=True,export_animations=False,export_cameras=False,export_lights=False,export_image_format='AUTO')
print('RUND EXPORT ok')
