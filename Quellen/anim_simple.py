import bpy, numpy as np, json, math
from mathutils import Matrix, Vector, Quaternion, Euler
W='/tmp/opencode/work/'
bpy.ops.wm.open_mainfile(filepath=W+'rig.blend')
sc=bpy.context.scene; sc.render.fps=120
ao=bpy.data.objects['Skelett']; o=bpy.data.objects['Ritterin']; rj=json.load(open(W+'rig.json')); J={k:Vector(v) for k,v in rj['J'].items()}
print('Brust-Vertex-Gruppen:', 'breastR' in o.vertex_groups, 'breastL' in o.vertex_groups)
RB={b.name:b.matrix_local.copy() for b in ao.data.bones}; HD={b.name:b.head_local.copy() for b in ao.data.bones}; PA={b.name:(b.parent.name if b.parent else None) for b in ao.data.bones}
RB={b.name:b.matrix_local.copy() for b in ao.data.bones}; HD={b.name:b.head_local.copy() for b in ao.data.bones}; PA={b.name:(b.parent.name if b.parent else None) for b in ao.data.bones}
order=[b.name for b in ao.data.bones]
for pb in ao.pose.bones: pb.rotation_mode='QUATERNION'
def V(r,f,u,s=1): return Vector((-r*s,-f,u)) # s=1 rechts, -1 links (r=nach aussen)
def frame(d,ref):
    y=d.normalized(); zz=(ref-y*ref.dot(y)).normalized(); x=y.cross(zz); return Matrix((x,y,zz)).transposed()
rad=math.radians
def eul(p,yaw,roll): # p=vor, yaw=nach links(+), roll=nach rechts kippen(+)
    return Matrix.Rotation(rad(yaw),3,'Z')@Matrix.Rotation(rad(p),3,'X')@Matrix.Rotation(rad(-roll),3,'Y')
C_h=Matrix.Rotation(rad(-20),3,'Z'); C_c=Matrix.Rotation(rad(-13),3,'Z'); C_head=eul(0,0,-6)
FWD_leg=Vector((.26,-.966,0))
def flex(u,f): 
    p=f-u.normalized()*f.dot(u.normalized()); return p
REST={}
for s in 'RL':
    u=J['el'+s]-J['sh'+s]; f=J['wr'+s]-J['el'+s]; p=Vector((0.1,-1,0)); REST['ua'+s]=frame(u,p); REST['fa'+s]=frame(f,p)
    REST['th'+s]=frame(J['knee'+s]-J['hip'+s],FWD_leg); REST['sh'+s]=frame(J['ank'+s]-J['knee'+s],FWD_leg)
SW=Vector((-.504,-.42,.009))-Vector((-.335,-.185,.86)); REST['sw']=frame(SW,Vector((-1,0,0)))
LT={s:(J['knee'+s]-J['hip'+s]).length for s in 'RL'}; LS={s:(J['ank'+s]-J['knee'+s]).length for s in 'RL'}
BASE=dict(hip=(0,0,0),hr=(0,0,0),sp=(0,0,0),ch=(0,0,0),hd=(0,0,0),
 uR=(.28,-.05,-1),fR=(.3,.35,-1),sw=(.18,.5,-.85),ed=(1,0,0), uL=(.3,.05,-1),fL=(.45,.7,-.7),
 clR=0,clL=0, aR=(.075,-.03,0,0),aL=(.075,.05,0,0),wing=0,skirt=1.0)
def pose(P):
    """liefert Rotation (Armatureraum, relativ zur Ruhe) je Knochen und Huftposition"""
    R={}; H=eul(*P['hr']); R['root']=Matrix.Identity(3); R['hips']=H@C_h
    sp=H@eul(*P['sp']); R['spine']=sp@Matrix.Rotation(rad(-16),3,'Z'); ch=sp@eul(*P['ch']); R['chest']=ch@C_c
    hd=eul(*P['hd']); R['neck']=Matrix(ch.to_quaternion().slerp(hd.to_quaternion(),.5).to_matrix())@Matrix.Rotation(rad(-8),3,'Z'); R['head']=hd@C_head
    for s,sg in (('R',1),('L',-1)):
        cl=Matrix.Rotation(rad(P['cl'+s])*sg,3,'Y'); R['clav'+s]=ch@cl@C_c
        u=ch@V(*P['u'+s],sg); f=ch@V(*P['f'+s],sg); u.normalize(); f.normalize(); p=flex(u,f)
        dflt=ch@Vector((0,-1,.0)); k=min(1,p.length/.35); p=(p.normalized()*k+(dflt-u*dflt.dot(u))*(1-k)) if p.length>1e-4 else dflt
        R['upperarm'+s]=frame(u,p)@REST['ua'+s].transposed(); R['forearm'+s]=frame(f,p)@REST['fa'+s].transposed(); R['hand'+s]=R['forearm'+s].copy()
    d=ch@V(*P['sw']); ed=ch@V(*P['ed']); R['handR']=frame(d,ed)@REST['sw'].transposed()
    pel=Vector((P['hip'][0]*-1,-P['hip'][1],J['pel'].z+P['hip'][2]-.012)) # Huftknochenkopf
    for s,sg in (('R',1),('L',-1)):
        hj=pel+R['hips']@(J['hip'+s]-J['pel']); ax,af,az,pit=P['a'+s]; an=Vector((-ax*sg,-af,.18+az)); D=an-hj; l=D.length; mx=(LT[s]+LS[s])*.998
        if l>mx: D*=mx/l; l=mx
        a=math.acos(max(-1,min(1,(LT[s]**2+l*l-LS[s]**2)/(2*LT[s]*l)))); dn=D.normalized(); fw=H@Vector((-.10*sg,-1,0)); fw=(fw-dn*fw.dot(dn)).normalized()
        td=dn*math.cos(a)+fw*math.sin(a); kn=hj+td*LT[s]; sd=(hj+D)-kn
        ref=lambda q:(fw-q.normalized()*fw.dot(q.normalized()))
        R['thigh'+s]=frame(td,ref(td))@REST['th'+s].transposed(); R['shin'+s]=frame(sd,ref(sd))@REST['sh'+s].transposed()
        R['foot'+s]=eul(pit,-6*sg,0)@Matrix.Rotation(rad(-15),3,'Z')
    w=P['wing']
    for s,sg in (('R',1),('L',-1)):
        R['wing%s1'%s]=ch@Matrix.Rotation(rad(w)*sg,3,'Y')@C_c; R['wing%s2'%s]=ch@Matrix.Rotation(rad(w*1.6)*sg,3,'Y')@C_c
    # Rock folgt den Oberschenkeln teilweise
    N=len(rj['rock'])
    for k in range(N):
        phi=k*2*math.pi/N; side=math.sin(phi) # + = links
        wl=.5+.5*max(-1,min(1,side*1.6)); amt=(.62 if math.cos(phi)>.3 else .42)*P['skirt']
        qh=R['hips'].to_quaternion(); q=[]
        for s in 'RL':
            t=(R['thigh'+s]); hd_=(J['knee'+s]-J['hip'+s]).normalized(); cur=(t@hd_); base=Vector((0,0,-1)); 
            hd2=Vector((cur.x*.4,cur.y,cur.z)).normalized(); q.append(base.rotation_difference(hd2))
        dq=q[0].slerp(q[1],wl); 
        fwdness=dq@Vector((0,0,-1)); front=math.cos(phi)
        a=amt if (-fwdness.y)*front>0 else amt*.25
        R[f'rock{k}_0']=(Quaternion().slerp(dq,a)@qh).to_matrix()
    return R,pel
def bake(name,n,fn,loop):
    act=bpy.data.actions.new(name); ao.animation_data_create(); ao.animation_data.action=act; prev={}
    for fr in range(n+1):
        t=fr/n; R,pel=pose(fn(t))
        for b in order:
            if b=='root' or b not in R: continue
            p=PA[b]; q=p
            while q and q not in R: q=PA[q]
            Rl=R[q].transposed()@R[b]; B=RB[b].to_3x3(); bq=(B.transposed()@Rl@B).to_quaternion()
            if b in prev and prev[b].dot(bq)<0: bq.negate()
            prev[b]=bq.copy(); pb=ao.pose.bones[b]; pb.rotation_quaternion=bq; pb.keyframe_insert('rotation_quaternion',frame=fr)
            if b=='hips': pb.location=B.transposed()@(pel-HD['hips']); pb.keyframe_insert('location',frame=fr)
    tr=ao.animation_data.nla_tracks.new(); tr.name=name; st=tr.strips.new(name,0,act); st.name=name; ao.animation_data.action=None; tr.mute=True
    for pb in ao.pose.bones: pb.matrix_basis=Matrix()
    return tr
S=lambda t,ph=0: math.sin(2*math.pi*(t+ph))
def mix(a,b,k):
    out={}
    for key in a:
        x,y=a[key],b[key]; out[key]=tuple(p+(q-p)*k for p,q in zip(x,y)) if isinstance(x,tuple) else x+(y-x)*k
    return out
def mk(base=BASE,**k): d=dict(base); d.update(k); return d
def idle(t):
    b=S(t); return mk(hip=(.012,0,-.022+.005*b),hr=(1,6,1.5),sp=(-1+.8*b,2,-1),ch=(-1+.8*b,2,0),hd=(1-.8*S(t,-.1),0,1),aR=(.095,-.05,0,0),aL=(.085,.07,0,0),
      uR=(.30,-.06+.01*b,-1),uL=(.32,.02+.01*b,-1),clR=.6*b,clL=.6*b,wing=3*S(t,-.15))
def gait(t,st,xf,xb,lift,toe,heel):
    t%=1
    if t<st:
        k=t/st; f=xf+(xb-xf)*k; pit=0; az=0
        if k<.18: pit=-heel*(1-k/.18); 
        if k>.62: j=(k-.62)/.38; pit=toe*j*j; az=.075*j*j*toe/40
        return f,az,pit
    k=(t-st)/(1-st); e=k*k*(3-2*k); f=xb+(xf-xb)*e; az0=.075*toe/40*(1-k)**2; az=az0+lift*math.sin(math.pi*min(1,k*1.05))**1.2; pit=toe*(1-k)**1.5*(1)+(-heel)*max(0,(k-.6)/.4); return f,az,pit
def walk(t):
    fR,zR,pR=gait(t,.6,.33,-.35,.07,38,14); fL,zL,pL=gait(t+.5,.6,.33,-.35,.07,38,14); c=math.cos(2*math.pi*(t-.06)); d=math.cos(4*math.pi*(t-.06))
    return mk(hip=(.015*S(t,-.05),0,-.045-.016*d),hr=(3,8*c,2*S(t,-.05)),sp=(0,-7*c,-1.5*S(t,-.05)),ch=(0,-7*c,0),hd=(2,0,0),aR=(.055,fR,zR,pR),aL=(.055,fL,zL,pL),
      uR=(.28,-.08-.30*c,-1),fR=(.32,.30-.32*c,-1),sw=(.22,.42-.30*c,-.85),uL=(.3,.05+.18*c,-1),fL=(.42,.72+.14*c,-.62),wing=3*d)
def run(t):
    fR,zR,pR=gait(t,.36,.34,-.44,.26,58,6); fL,zL,pL=gait(t+.5,.36,.34,-.44,.26,58,6); c=math.cos(2*math.pi*(t-.02)); d=math.cos(4*math.pi*(t-.16))
    return mk(hip=(.01*S(t),.02,-.075-.028*d),hr=(11,11*c,1.5*S(t)),sp=(3,-11*c,0),ch=(2,-9*c,0),hd=(5,0,0),aR=(.045,fR,zR,pR),aL=(.045,fL,zL,pL),
      uR=(.38,-.42-.42*c,-1),fR=(.42,.35-.45*c,-.8),sw=(.42,-.42-.18*c,-.62),uL=(.34,.02+.32*c,-1),fL=(.30,.95+.1*c,-.25),wing=-10+4*d,skirt=.9)
def air(t):
    b=S(t); return mk(hip=(0,0,.0),hr=(5,4,0),sp=(-2,0,0),ch=(-3,0,0),hd=(4,0,0),aR=(.07,.20,.26,18),aL=(.07,-.20,.10,42),
      uR=(.75,-.15,-.6),fR=(.7,.3,-.45),sw=(.75,.15,-.35),uL=(.7,.15,-.55),fL=(.55,.8,.0),wing=-22+9*b,skirt=.8)
def keyed(keys):
    ts=[k[0] for k in keys]
    def f(t):
        for i in range(len(ts)-1):
            if t<=ts[i+1]:
                k=(t-ts[i])/(ts[i+1]-ts[i]); m=keys[i+1][2] if len(keys[i+1])>2 else 's'
                k={'s':k*k*(3-2*k),'in':k**1.8,'lin':k,'out':1-(1-k)**2.2}[m]; return mix(keys[i][1],keys[i+1][1],k)
        return keys[-1][1]
    return f
I0=idle(0)
# ---- Hiebe: Kraftkette Huefte -> Brust -> Arm -> Klinge, Zeiten in Sekunden
LEAD=dict(hip=.035,hr=.035,aR=.035,aL=.035,sp=.022,ch=.012,clR=.008,uR=.0,fR=-.008)
def qf(sw,ed): return frame(Vector(sw),Vector(ed)).to_quaternion()
def hieb(keys,T,sA,sM,t0,th1,d1,d2):
    f=keyed(keys); a=Vector(sA).normalized(); n=a.cross(Vector(sM)).normalized(); b=n.cross(a); ex=1.7
    sg=1 if n.cross(a)[0]>0 else -1; v1=ex*th1/d1; t2=t0+d1+d2; th2=th1+v1*d2/2
    def th(s):
        if s<=t0: return 0
        if s<t0+d1: return th1*((s-t0)/d1)**ex          # Beschleunigung bis zum Treffer
        k=min(s-t0-d1,d2); return th1+v1*k-v1*k*k/(2*d2) # gleichmaessig abbremsen
    def bl(s):
        r=rad(th(s)); sw=a*math.cos(r)+b*math.sin(r); return qf(sw,n.cross(sw)*sg)
    qi=qf(I0['sw'],I0['ed']); sm=lambda k:(lambda k:k*k*(3-2*k))(max(0,min(1,k)))
    def one(s):
        P=dict(f(max(0,min(T,s)))); 
        for c,l in LEAD.items(): P[c]=f(max(0,min(T,s+l*(1 if .02<s<t2 else 0))))[c]
        if s<t0: q=qi.slerp(bl(0),sm(s/t0))
        elif s<=t2: q=bl(s)
        else: q=bl(t2).slerp(qi,sm((s-t2)/(T-t2)))
        m=q.to_matrix(); P['sw']=tuple(m.col[1]); P['ed']=tuple(m.col[2]); return P
    def g(t):
        s=t*T; w=[.1,.2,.4,.2,.1]; e=.010*min(1,s/.02,(T-s)/.02); Q=[one(s+(i-2)*e) for i in range(5)]; out={}
        for c in Q[0]:
            out[c]=tuple(sum(w[i]*Q[i][c][j] for i in range(5)) for j in range(len(Q[0][c]))) if isinstance(Q[0][c],tuple) else sum(w[i]*Q[i][c] for i in range(5))
        return out
    print('HIEB Grad/s',round(v1),'gesamt',round(th2)); return g
B0=dict(aR=(.12,-.16,.0,8),aL=(.09,.10,.075,-6)); B1=dict(aR=(.13,-.27,.04,26),aL=(.11,.27,0,0))
T1=.64
A1=[(0,I0),
 (.15,mk(hip=(.03,-.06,-.075),hr=(-3,-24,2),sp=(-3,-15,3),ch=(-4,-15,3),hd=(3,-6,0),uR=(.9,-.05,.18),fR=(.35,-.25,1),uL=(.3,.6,-.7),fL=(.0,1,.05),clR=15,wing=-16,**B0),'out'),
 (.18,mk(hip=(.02,-.04,-.08),hr=(-2,-24,2),sp=(-3,-17,3),ch=(-4,-17,3),hd=(3,-6,0),uR=(.9,-.08,.2),fR=(.35,-.3,1),uL=(.3,.6,-.7),fL=(.0,1,.05),clR=16,wing=-17,**B0),'lin'),
 (.345,mk(hip=(0,.10,-.11),hr=(9,12,0),sp=(7,10,-1),ch=(7,9,-1),hd=(4,0,0),uR=(.25,.95,-.12),fR=(.0,1,-.08),uL=(.6,-.1,-.8),fL=(.6,.7,-.35),clR=4,wing=6,**B1),'in'),
 (.47,mk(hip=(-.02,.13,-.125),hr=(12,26,-1),sp=(9,17,-2),ch=(8,17,-2),hd=(4,4,0),uR=(-.4,.75,-.65),fR=(-.72,.5,-.5),uL=(.75,-.4,-.7),fL=(.7,.4,-.4),clR=0,wing=16,**B1),'out'),
 (.49,mk(hip=(-.02,.13,-.12),hr=(11,26,-1),sp=(9,16,-2),ch=(8,16,-2),hd=(4,4,0),uR=(-.4,.72,-.68),fR=(-.72,.48,-.52),uL=(.75,-.38,-.7),fL=(.7,.42,-.4),clR=0,wing=14,**B1),'lin'),
 (T1,I0)]
T2=.63
A2=[(0,I0),
 (.15,mk(hip=(-.03,-.03,-.085),hr=(5,25,-1),sp=(4,16,-1),ch=(3,17,-1),hd=(3,5,0),uR=(-.4,.9,-.25),fR=(-.92,.25,.1),uL=(.75,-.25,-.7),fL=(.6,.55,-.4),wing=-12,**B0),'out'),
 (.18,mk(hip=(-.02,-.02,-.09),hr=(5,26,-1),sp=(4,17,-1),ch=(3,18,-1),hd=(3,5,0),uR=(-.42,.88,-.25),fR=(-.95,.2,.1),uL=(.75,-.25,-.7),fL=(.6,.55,-.4),wing=-13,**B0),'lin'),
 (.335,mk(hip=(0,.10,-.11),hr=(7,-6,0),sp=(5,-5,0),ch=(4,-5,0),hd=(3,0,0),uR=(.3,.95,-.12),fR=(.1,1,.03),uL=(.5,.2,-.8),fL=(.4,.85,-.3),wing=6,**B1),'in'),
 (.46,mk(hip=(.03,.12,-.115),hr=(5,-25,1),sp=(2,-16,1),ch=(1,-17,1),hd=(3,-5,0),uR=(.97,.2,-.05),fR=(1,.05,.08),uL=(.3,.55,-.75),fL=(.1,1,-.1),wing=16,**B1),'out'),
 (.48,mk(hip=(.03,.12,-.11),hr=(5,-25,1),sp=(2,-15,1),ch=(1,-16,1),hd=(3,-5,0),uR=(.97,.16,-.08),fR=(1,.0,.05),uL=(.3,.55,-.75),fL=(.1,1,-.1),wing=14,**B1),'lin'),
 (T2,I0)]
H1=hieb(A1,T1,(.38,-.42,.85),(.12,1,.08),.185,108,.165,.12)
H2=hieb(A2,T2,(-.95,.05,.1),(.0,1,.12),.175,92,.16,.12)
trs=[bake('idle',360,idle,1),bake('walk',120,walk,1),bake('run',72,run,1),bake('air',120,air,1),bake('attack1',round(T1*120),H1,0),bake('attack2',round(T2*120),H2,0)]
bpy.ops.wm.save_as_mainfile(filepath=W+'anim.blend')
# --- Kontrollbilder
sc.render.image_settings.file_format='PNG'; sc.render.engine='BLENDER_WORKBENCH'; sh=sc.display.shading; sh.color_type='TEXTURE'; sh.light='STUDIO'; sc.view_settings.view_transform='Standard'
sc.world=bpy.data.worlds.new('w'); sc.world.color=(.35,.35,.4)
cam=bpy.data.cameras.new('c'); cc=bpy.data.objects.new('c',cam); sc.collection.objects.link(cc); sc.camera=cc; cam.type='ORTHO'; cam.ortho_scale=2.7; rs=400; sc.render.resolution_x=sc.render.resolution_y=rs
def sheet(nm,items,views):
    rows=[]
    for dv in views:
        dv=Vector(dv).normalized(); cc.location=Vector((0,0,1.05))+dv*6; cc.rotation_euler=(-dv).to_track_quat('-Z','Y').to_euler(); ro=[]
        for tn,fr in items:
            for t in ao.animation_data.nla_tracks: t.mute=t.name!=tn
            sc.frame_set(fr); sc.render.filepath=W+'tmp.png'; bpy.ops.render.render(write_still=True)
            i=bpy.data.images.load(W+'tmp.png'); a=np.empty(rs*rs*4,np.float32); i.pixels.foreach_get(a); ro.append(a.reshape(rs,rs,4)); bpy.data.images.remove(i)
        rows.append(np.concatenate(ro,1))
    a=np.concatenate(rows[::-1],0); i=bpy.data.images.new(nm,a.shape[1],a.shape[0]); i.pixels.foreach_set(a.ravel()); i.filepath_raw=W+nm+'.png'; i.file_format='PNG'; i.save()
cam.ortho_scale=2.1; rs=800; sc.render.resolution_x=sc.render.resolution_y=rs
rs=600; sc.render.resolution_x=sc.render.resolution_y=rs; cam.ortho_scale=2.2
sheet('u1',[('idle',0),('run',20),('attack1',43)],[(-.2,-1,.05),(.2,1,.05)])
for t in ao.animation_data.nla_tracks: t.mute=False
bpy.ops.object.select_all(action='DESELECT'); ao.select_set(True); o.select_set(True)
if 'Innenstoff' in bpy.data.objects: bpy.data.objects['Innenstoff'].select_set(True)
for c in list(o.data.color_attributes): o.data.color_attributes.remove(c)
bpy.ops.export_scene.gltf(filepath=W+'ritterin.glb',use_selection=True,export_animation_mode='NLA_TRACKS',export_yup=True,export_image_format='AUTO',export_force_sampling=True,export_optimize_animation_size=False,export_tangents=False)