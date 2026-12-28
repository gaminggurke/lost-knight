# Ruinenlandschaft als Bilder: baut Truemmerbauten im Stil der Karte und fotografiert sie von der Kartenmitte aus.
# Ergebnis: ruinen.png (alle Bilder auf einem Blatt) und ruinen.json (wo jedes Bild steht und wie gross es ist)
import bpy, bmesh, math, random, json, sys, numpy as np
from mathutils import Vector, Matrix
T='/var/home/cornichon/Downloads/minigame/Quellen/bau/'; SP='/var/home/cornichon/Downloads/minigame/Spiel/'; PROBE='probe' in sys.argv
R=random.Random(11)
bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene
MITTE=Vector((13,9,8)); UNTEN=-46.0
# ---------- Material: Textur der Karte, wuerfelfoermig aufgelegt
def material(name,bild,sk,hell):
    m=bpy.data.materials.new(name); m.use_nodes=True; n=m.node_tree.nodes; l=m.node_tree.links; b=n.get('Principled BSDF') or n.new('ShaderNodeBsdfPrincipled')
    tc=n.new('ShaderNodeTexCoord'); mp=n.new('ShaderNodeMapping'); im=n.new('ShaderNodeTexImage'); im.image=bpy.data.images.load(SP+'modelle/'+bild,check_existing=True); im.projection='BOX'; im.projection_blend=.05
    mp.inputs['Scale'].default_value=(sk,)*3; l.new(tc.outputs['Object'],mp.inputs['Vector']); l.new(mp.outputs['Vector'],im.inputs['Vector'])
    # grosse dunkle Verfaerbungen, damit sich die Textur nicht sichtbar wiederholt
    no=n.new('ShaderNodeTexNoise'); no.inputs['Scale'].default_value=.09; no.inputs['Detail'].default_value=5; l.new(tc.outputs['Object'],no.inputs['Vector'])
    rm=n.new('ShaderNodeMapRange'); rm.inputs['From Min'].default_value=.35; rm.inputs['From Max'].default_value=.65; rm.inputs['To Min'].default_value=.62*hell; rm.inputs['To Max'].default_value=1.12*hell; l.new(no.outputs[0],rm.inputs['Value'])
    mu=n.new('ShaderNodeVectorMath'); mu.operation='SCALE'; l.new(im.outputs['Color'],mu.inputs[0]); l.new(rm.outputs['Result'],mu.inputs['Scale']); l.new(mu.outputs[0],b.inputs['Base Color']); b.inputs['Roughness'].default_value=1
    if 'Specular IOR Level' in b.inputs: b.inputs['Specular IOR Level'].default_value=0
    return m
BETON=material('beton','karte_T_Concrete_Planks_Worn00_BC.png',1/8,1.0); BRUCH=material('bruch','karte_T_ConcreteDirty_00_BC.png',1/5,.8)
# ---------- Bausteine
def kasten(bm,c,g,dreh=None,mi=0):
    r=bmesh.ops.create_cube(bm,size=1); M=Matrix.Translation(Vector(c))@(dreh.to_4x4() if dreh else Matrix())@Matrix.Diagonal((*g,1))
    bmesh.ops.transform(bm,matrix=M,verts=r['verts'])
    for v in r['verts']:
        for f in v.link_faces: f.material_index=mi
def bogen(bm,x,y0,y1,z,breit,hoch,ecken=10): # Durchgang mit Rundbogen, Ausschnitt entlang y
    r=breit/2; pts=[(x-r,z),(x+r,z)]+[(x+r*math.cos(math.pi*k/ecken),z+hoch-r+r*math.sin(math.pi*k/ecken)) for k in range(ecken+1)]
    v0=[bm.verts.new((a,y0,b)) for a,b in pts]; v1=[bm.verts.new((a,y1,b)) for a,b in pts]; n=len(pts)
    bm.faces.new(v0[::-1]); bm.faces.new(v1)
    for i in range(n): bm.faces.new((v0[i],v0[(i+1)%n],v1[(i+1)%n],v1[i]))
def obj(name,bm):
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:]); me=bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); o=bpy.data.objects.new(name,me); sc.collection.objects.link(o); me.materials.append(BETON); me.materials.append(BRUCH); return o
def zdreh(a,b=0,c=0): return Matrix.Rotation(a,3,'Z')@Matrix.Rotation(b,3,'X')@Matrix.Rotation(c,3,'Y')
def abbruch(bm,x0,x1,d,z,tiefe,n): # kantige Bruchstuecke entlang der Oberkante wegnehmen
    for i in range(n):
        x=x0+(x1-x0)*(i+R.random())/n; h=tiefe*(.25+.75*R.random()**1.5); w=(x1-x0)/n*R.uniform(.9,1.9)
        kasten(bm,(x,R.uniform(-.3,.3)*d,z+h*.15),(w,d*R.uniform(1.2,2.4),h*2),zdreh(R.uniform(-.35,.35),R.uniform(-.25,.25),R.uniform(-.55,.55)),1)
def schneide(o,cb):
    c=obj('schnitt',cb); m=o.modifiers.new('b','BOOLEAN'); m.object=c; m.operation='DIFFERENCE'; m.solver='EXACT'; m.use_self=True
    dg=bpy.context.evaluated_depsgraph_get(); me=bpy.data.meshes.new_from_object(o.evaluated_get(dg)); o.modifiers.clear(); alt=o.data; o.data=me; bpy.data.objects.remove(c); lose(o); return o
def lose(o): # freischwebende Reste entfernen
    bm=bmesh.new(); bm.from_mesh(o.data); bm.verts.ensure_lookup_table(); da=set(); weg=[]
    for v in bm.verts:
        if v.index in da: continue
        st=[v]; da.add(v.index); g=[]
        while st:
            a=st.pop(); g.append(a)
            for e in a.link_edges:
                b=e.other_vert(a)
                if b.index not in da: da.add(b.index); st.append(b)
        if min(a.co.z for a in g)>-15: weg+=g
    bmesh.ops.delete(bm,geom=weg,context='VERTS'); bm.to_mesh(o.data); bm.free()
def turm(s=1):
    b=R.uniform(9,17)*s; d=R.uniform(9,15)*s; h=R.uniform(12,42)*s; bm=bmesh.new(); kasten(bm,(0,0,(h-90)/2),(b,d,h+90)); cb=bmesh.new()
    k=R.randint(1,3); xs=[(-b/2,b/2)]; top=[h]
    for i in range(k): # angesetzte, niedrigere Bloecke
        sg=R.choice((-1,1)); w=R.uniform(5,11)*s; hh=h*R.uniform(.25,.85); x=sg*(b/2+w/2-1); kasten(bm,(x,R.uniform(-2,2)*s,(hh-90)/2),(w,d*R.uniform(.6,1.1),hh+90)); xs.append((x-w/2,x+w/2)); top.append(hh)
    for x in (-b*.5,-b*.17,b*.17,b*.5): # senkrechte Rippen
        if R.random()<.7: hh=h*R.uniform(.7,1.0); kasten(bm,(x,-d/2-.6*s,(hh-90)/2),(1.3*s,1.8*s,hh+90))
    if R.random()<.7: z=h*R.uniform(.4,.75); kasten(bm,(0,0,z),(b+2.2*s,d+2.2*s,1.4*s))
    for z in np.arange(3*s,h-4*s,R.uniform(5,8)*s): # Fensterschlitze
        for x in np.arange(-b/2+2*s,b/2-1.5*s,3.4*s):
            if R.random()<.62: kasten(cb,(x,0,z+1.6*s),(1.2*s,d*1.6,R.uniform(2.2,3.6)*s))
    for (a,e),t in zip(xs,top): abbruch(cb,a,e,d*1.3,t,min(12*s,t*.55+3),R.randint(3,5))
    return schneide(obj('turm',bm),cb)
def arkade(s=1):
    n=R.randint(4,7); f=R.uniform(6,8)*s; d=R.uniform(3.5,5)*s; st=R.randint(1,3); hs=R.uniform(9,12)*s; L=n*f; h=st*hs+2*s; bm=bmesh.new(); kasten(bm,(0,0,(h-90)/2),(L,d,h+90)); cb=bmesh.new()
    for j in range(st):
        for i in range(n): bogen(cb,-L/2+f*(i+.5),-d*2,d*2,j*hs+(.8*s if j else -50),f*.62,hs*.82+(50 if j==0 else 0))
        kasten(bm,(0,0,(j+1)*hs+.3*s),(L+1.2*s,d+1.4*s,1.0*s))
    for i in range(n+1): kasten(bm,(-L/2+f*i,-d/2-.4*s,(h*.8-90)/2),(1.6*s,1.6*s,h*.8+90))
    e=R.uniform(.25,.6)*L; sg=R.choice((-1,1)) # ein Ende ist weggebrochen, stufig
    for k in range(4): kasten(cb,(sg*(L/2-e*k/6),0,h*(1.05-.0*k)+hs*.0+ (k)*hs*.35+hs*.2),(e*.9,d*3,hs*1.5),zdreh(R.uniform(-.2,.2),0,sg*R.uniform(.15,.5)),1)
    abbruch(cb,-L/2,L/2,d*1.4,h,5*s,R.randint(4,7)); return schneide(obj('arkade',bm),cb)
def mauer(s=1):
    L=R.uniform(22,40)*s; d=R.uniform(4,6)*s; h=R.uniform(10,24)*s; bm=bmesh.new(); kasten(bm,(0,0,(h-90)/2),(L,d,h+90)); cb=bmesh.new()
    for x in np.arange(-L/2+2*s,L/2,R.uniform(6,9)*s): kasten(bm,(x,-d/2-1.2*s,(h*.75-90)/2),(1.6*s,3.0*s,h*.75+90)); kasten(bm,(x,-d/2-2.6*s,h*.42),(1.2*s,6*s,1.2*s),zdreh(0,.7,0))
    bogen(cb,R.uniform(-.25,.25)*L,-20*s,20*s,-50,R.uniform(6,9)*s,50+h*R.uniform(.4,.65))
    for x in np.arange(-L/2+4*s,L/2-3*s,4.6*s):
        if R.random()<.55: kasten(cb,(x,0,h*.72),(2.0*s,d*3,3.2*s))
    abbruch(cb,-L/2,L/2,d*1.6,h,h*.6,R.randint(6,9)); return schneide(obj('mauer',bm),cb)
def halle(s=1): # wie das grosse Gebaeude: Unterbau, offene Halle, Dach auf Pfeilern
    b=R.uniform(20,30)*s; d=12*s; h1=R.uniform(6,14)*s; h2=h1+R.uniform(9,14)*s; bm=bmesh.new(); kasten(bm,(0,0,(h1-90)/2),(b,d,h1+90)); kasten(bm,(0,d*.4,(h1+h2)/2),(b,d*.18,h2-h1)); kasten(bm,(0,0,h2+1.2*s),(b+2*s,d+2*s,2.4*s)); cb=bmesh.new()
    n=R.randint(3,5)
    for i in range(n+1): kasten(bm,(-b/2+b*i/n,-d*.35,(h1+h2)/2),(2*s,3*s,h2-h1)); 
    for i in range(n+1): 
        if R.random()<.5: kasten(bm,(-b/2+b*i/n,R.uniform(-.3,.3)*d,h2+5*s),(1.8*s,2.4*s,R.uniform(5,14)*s))
    for i in range(n): bogen(cb,-b/2+b*(i+.5)/n,-d*2,-d*.1,h1*.1-12*s,b/n*.55,h1*.8+12*s)
    sg=R.choice((-1,1)); e=b*R.uniform(.25,.5)
    for k in range(3): kasten(cb,(sg*(b/2-e*k*.28),0,h2+3*s-k*2.5*s),(e,d*3,R.uniform(9,16)*s),zdreh(R.uniform(-.4,.4),R.uniform(-.2,.2),sg*R.uniform(.2,.6)),1)
    abbruch(cb,-b/2,b/2,d*1.5,h2+2.4*s,5*s,R.randint(3,5)); return schneide(obj('halle',bm),cb)
def pilze(s=1):
    bm=bmesh.new(); cb=bmesh.new()
    for i in range(R.randint(3,6)):
        x=R.uniform(-13,13)*s; y=R.uniform(-9,9)*s; h=R.uniform(2,20)*s; r=R.uniform(3,5.5)*s
        for r1,r2,z0,z1 in ((r*.30,r*.30,-60,h-r*.8),(r*.30,r*.96,h-r*.8,h-.5*s),(r,r,h-.5*s,h+.5*s)):
            q=bmesh.ops.create_cone(bm,cap_ends=True,segments=10,radius1=r1,radius2=r2,depth=z1-z0); bmesh.ops.translate(bm,verts=q['verts'],vec=(x,y,(z0+z1)/2))
        if R.random()<.7: a=R.uniform(0,6.3); kasten(cb,(x+math.cos(a)*r,y+math.sin(a)*r,h),(r*1.3,r*1.5,4*s),zdreh(a+R.uniform(-.4,.4),R.uniform(-.2,.2),0),1)
    kasten(cb,(200,0,0),(1,1,1)); return schneide(obj('pilze',bm),cb)
def bruecke(s=1):
    L=R.uniform(26,40)*s; d=5*s; h=R.uniform(5,18)*s; bm=bmesh.new(); cb=bmesh.new()
    for x,t in ((-L/2,R.uniform(1.2,2.4)),(L/2,R.uniform(1.0,2.0))): kasten(bm,(x,0,(h*t-90)/2),(R.uniform(6,9)*s,d*1.7,h*t+90)); abbruch(cb,x-4.5*s,x+4.5*s,d*2,h*t,6*s,3)
    kasten(bm,(0,0,h-1*s),(L,d,2.2*s)); kasten(bm,(-L*.25,0,h-6*s),(1.6*s,d*.8,14*s),zdreh(0,0,.75)); kasten(bm,(L*.25,0,h-6*s),(1.6*s,d*.8,14*s),zdreh(0,0,-.75))
    x=R.uniform(-.15,.2)*L
    for k in range(3): kasten(cb,(x+R.uniform(-2,2)*s,0,h-1*s),(R.uniform(4,8)*s,d*3,7*s),zdreh(R.uniform(-.4,.4),0,R.uniform(-.5,.5)),1)
    return schneide(obj('bruecke',bm),cb)
def schief(s=1):
    o=turm(s*R.uniform(.7,.9)); a=R.choice((-1,1))*R.uniform(.10,.24); o.data.transform(Matrix.Rotation(a,4,'Y')@Matrix.Rotation(R.uniform(-.1,.1),4,'X')); return o
# ---------- Teile der echten Karte
bpy.ops.import_scene.gltf(filepath=SP+'modelle/karte.glb'); KA=[o for o in sc.objects if o.type=='MESH']; KN=[]
for o in KA:
    for m in o.data.materials:
        if m and m.use_nodes:
            for n in m.node_tree.nodes:
                if n.type=='BSDF_PRINCIPLED' and 'Specular IOR Level' in n.inputs: n.inputs['Specular IOR Level'].default_value=0; n.inputs['Roughness'].default_value=1
def karte(s=1):
    out=[]; a=R.choice((0,math.pi/2,math.pi,-math.pi/2))+R.uniform(-.3,.3); bm=bmesh.new(); mats=[]
    teil=R.choice(((-34,42,-28,-6),(-34,42,-12,6),(-12,40,6,42),(-34,42,-28,42)))
    for o in KA:
        k=len(mats); mats+=list(o.data.materials); me=o.data.copy(); me.transform(o.matrix_world); b2=bmesh.new(); b2.from_mesh(me)
        for co,no in (((teil[0],0,0),(-1,0,0)),((teil[1],0,0),(1,0,0)),((0,teil[2],0),(0,-1,0)),((0,teil[3],0),(0,1,0))): bmesh.ops.bisect_plane(b2,geom=b2.verts[:]+b2.edges[:]+b2.faces[:],plane_co=co,plane_no=no,clear_outer=True)
        for f in b2.faces: f.material_index+=k
        b2.to_mesh(me); b2.free(); bm.from_mesh(me); bpy.data.meshes.remove(me)
    c=Vector(((teil[0]+teil[1])/2,(teil[2]+teil[3])/2,0)); bmesh.ops.transform(bm,matrix=Matrix.Diagonal((s,s,s,1))@Matrix.Rotation(a,4,'Z')@Matrix.Translation(-c+Vector((0,0,R.uniform(-14,0)))),verts=bm.verts[:])
    me=bpy.data.meshes.new('kt'); bm.to_mesh(me); bm.free(); o=bpy.data.objects.new('kt',me); sc.collection.objects.link(o)
    for m in mats: me.materials.append(m)
    lose(o); return o
# ---------- Licht wie im Spiel, Kamera, Renderer
su=bpy.data.lights.new('s','SUN'); su.energy=1.5*math.pi; su.color=(1,.86,.65); su.angle=.01; so=bpy.data.objects.new('s',su); sc.collection.objects.link(so); so.rotation_euler=Vector((-.304,.434,-.848)).to_track_quat('-Z','Y').to_euler()
sc.world=bpy.data.worlds.new('w'); sc.world.use_nodes=True; bg=sc.world.node_tree.nodes.get('Background') or sc.world.node_tree.nodes.new('ShaderNodeBackground'); bg.inputs[0].default_value=(.26,.31,.36,1); bg.inputs[1].default_value=1
sc.render.engine='CYCLES'; sc.cycles.samples=32 if PROBE else 64; sc.cycles.use_denoising=True; sc.render.film_transparent=True; sc.view_settings.view_transform='Standard'; sc.render.image_settings.file_format='PNG'; sc.render.image_settings.color_mode='RGBA'; sc.render.resolution_percentage=100
try:
    pr=bpy.context.preferences.addons['cycles'].preferences
    for typ in ('OPTIX','CUDA','HIP','ONEAPI'):
        try: pr.compute_device_type=typ; pr.refresh_devices()
        except Exception: continue
        if any(d.type==typ for d in pr.devices):
            for d in pr.devices: d.use=d.type==typ
            sc.cycles.device='GPU'; print('RUINE Geraet',typ); break
except Exception as e: print('RUINE CPU',e)
cam=bpy.data.cameras.new('c'); cam.sensor_fit='HORIZONTAL'; cam.clip_end=2000; cc=bpy.data.objects.new('c',cam); sc.collection.objects.link(cc); sc.camera=cc; cc.location=MITTE
# ---------- Verteilung in drei Ringen
P=[]
def ring(n,d0,d1,s0,s1,arten,ph):
    for i in range(n): P.append((2*math.pi*(i+ph+R.uniform(-.32,.32))/n,R.uniform(d0,d1),R.uniform(s0,s1),arten[i%len(arten)]))
ring(13,92,128,.75,1.05,[turm,arkade,pilze,mauer,schief,halle,bruecke],.2); ring(17,150,215,1.1,1.6,[halle,turm,arkade,karte,schief,mauer,turm,bruecke],.6); ring(20,260,430,2.0,3.2,[turm,karte,mauer,halle,schief,turm,arkade],.1)
if PROBE: P=[P[i] for i in (0,1,2,3,4,5,6,13,16)]
for o in KA: o.hide_render=True
bilder=[]
for i,(az,D,s,fn) in enumerate(P):
    o=fn(s); ort=MITTE+Vector((math.cos(az),math.sin(az),0))*D; ort.z=R.uniform(-7,2)
    o.matrix_world=Matrix.Translation(ort)@Matrix.Rotation(az+math.pi/2+math.pi+R.uniform(-.55,.55),4,'Z'); bpy.context.view_layer.update()
    vor=Vector((math.cos(az),math.sin(az),0)); re=Vector((vor.y,-vor.x,0)); lo=[1e9,1e9]; hi=[-1e9,-1e9]
    for v in o.data.vertices:
        q=o.matrix_world@v.co-MITTE; t=q.dot(vor)
        if t<5: continue
        x=q.dot(re)*D/t; z=q.z*D/t
        if q.z+MITTE.z<UNTEN-5: x0=x
        lo[0]=min(lo[0],x); hi[0]=max(hi[0],x); hi[1]=max(hi[1],z)
    x0,x1=lo[0]-.5,hi[0]+.5; z1=hi[1]+.8; z0=(UNTEN-MITTE.z); W=x1-x0; H=z1-z0; ppm=(8 if PROBE else 14)*100/D*(1 if D<240 else 1.15)
    rx=max(16,int(W*ppm)); ry=max(16,int(H*ppm)); f=min(1,1500/max(rx,ry)); rx=int(rx*f); ry=int(ry*f)
    sc.render.resolution_x=rx; sc.render.resolution_y=ry; cam.angle=2*math.atan(W/2/D); cam.shift_x=(x0+x1)/2/W; cam.shift_y=(z0+z1)/2/W; cc.rotation_euler=vor.to_track_quat('-Z','Y').to_euler()
    sc.render.filepath=T+'work/ruine_%02d.png'%i; bpy.ops.render.render(write_still=True)
    p=MITTE+vor*D+re*(x0+x1)/2; bilder.append(dict(datei='ruine_%02d.png'%i,x=p.x,z=-p.y,unten=MITTE.z+z0,b=W,h=H,px=[rx,ry],d=D,art=fn.__name__)); print('RUINE',i,fn.__name__,round(D),rx,ry,len(o.data.polygons)); bpy.data.objects.remove(o)
# ---------- Alles auf ein Blatt
B=4096 if not PROBE else 2048; x=y=zeile=2; hz=0; A=np.zeros((B,B,4),np.float32); x=2; y=2
for q in sorted(bilder,key=lambda q:-q['px'][1]):
    w,h=q['px']
    if x+w+3>B: x=2; y+=hz+4; hz=0
    if y+h+2>B: print('RUINE Blatt voll',q['datei']); q['uv']=None; continue
    im=bpy.data.images.load(T+'work/'+q['datei']); im.colorspace_settings.name='Non-Color'; a=np.empty(w*h*4,np.float32); im.pixels.foreach_get(a); a=a.reshape(h,w,4); bpy.data.images.remove(im)
    # Farbe unter durchsichtige Raender ziehen
    for _ in range(3):
        leer=a[...,3]<.02; 
        for ax,st in ((0,1),(0,-1),(1,1),(1,-1)):
            r=np.roll(a,st,ax); k=leer&(r[...,:3].sum(-1)>0)&(a[...,:3].sum(-1)==0); a[k,:3]=r[k,:3]
    A[y:y+h,x:x+w]=a; q['uv']=[x/B,1-(y+h)/B,w/B,h/B]; x+=w+4; hz=max(hz,h)
im=bpy.data.images.new('blatt',B,B,alpha=True); im.colorspace_settings.name='Non-Color'; im.pixels.foreach_set(A.ravel()); im.filepath_raw=T+'work/ruinen.png'; im.file_format='PNG'; im.save(); json.dump([q for q in bilder if q['uv']],open(T+'work/ruinen.json','w')); print('RUINE fertig',len(bilder),'hoehe',y+hz)