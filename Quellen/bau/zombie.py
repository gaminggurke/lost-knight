# Baut Bodenzombie und Zombie-Engel aus dem freien MakeHuman-Grundkoerper (CC0)
import bpy, bmesh, json, math, sys, numpy as np, random
from mathutils import Vector, Matrix, noise
T='/var/home/cornichon/Downloads/minigame/Quellen/bau/'; M=T+'mh/'; ART=sys.argv[-1]; ENGEL=ART=='engel'
random.seed(7 if ENGEL else 3)
bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene
# ---------- Grundform
co=[];uv=[];F=[];g=''
for l in open(M+'base.obj'):
    p=l.split()
    if not p: continue
    if p[0]=='v': co.append([float(x) for x in p[1:4]])
    elif p[0]=='vt': uv.append([float(x) for x in p[1:3]])
    elif p[0]=='g': g=p[1]
    elif p[0]=='f': F.append((g,[tuple(int(x)-1 for x in q.split('/')[:2]) for q in p[1:]]))
co=np.array(co); uv=np.array(uv)
def ziel(n,w):
    for l in open(M+n+'.target'):
        if l[0]=='#' or not l.strip(): continue
        i,x,y,z=l.split(); co[int(i)]+=w*np.array([float(x),float(y),float(z)])
if ENGEL:
    ziel('caucasian-male-young',.7); ziel('caucasian-male-old',.3); ziel('universal-male-young-averagemuscle-minweight',.45); ziel('universal-male-young-maxmuscle-minweight',.55)
else:
    ziel('caucasian-male-old',1); ziel('universal-male-old-minmuscle-minweight',.85)
for n,w in json.load(open(M+'extra.json')): ziel(n,w)
sk=json.load(open(M+'default.mhskel')); WR=json.load(open(M+'default_weights.mhw'))['weights']
J0={k:co[v].mean(0) for k,v in sk['joints'].items()}
conv=lambda a: np.stack([a[...,0],-a[...,2],a[...,1]],-1)*.1
co=conv(co); H={b:conv(J0[d['head']]) for b,d in sk['bones'].items()}; E={b:conv(J0[d['tail']]) for b,d in sk['bones'].items()}
body=sorted({v for g,f in F if g=='body' for v,_ in f}); z0=co[body][:,2].min(); mx=co[body][:,2].max(); sca=(1.82 if ENGEL else 1.72)/(mx-z0)
co[:,2]-=z0; co*=sca
for D in (H,E):
    for k in D: D[k]=D[k].copy(); D[k][2]-=z0; D[k]*=sca
B=list(sk['bones']); par={b:sk['bones'][b]['parent'] for b in B}; bi={b:i for i,b in enumerate(B)}
WM=np.zeros((len(co),len(B)))
for b,l in WR.items():
    if b in bi:
        for i,w in l: WM[i,bi[b]]=w
WM/=np.maximum(WM.sum(1,keepdims=True),1e-6)
def nach(b):
    s=[b]; 
    for c in B:
        if par[c]==b: s+=nach(c)
    return s
def dreh(b,ax,deg):
    d=nach(b); w=WM[:,[bi[x] for x in d]].sum(1)[:,None]; R=np.array(Matrix.Rotation(math.radians(deg),3,Vector(ax))); h=H[b].copy()
    co[:]=co+w*((co-h)@R.T-(co-h))
    for x in d: H[x]=h+R@(H[x]-h); E[x]=h+R@(E[x]-h)
# ---------- Haende: rechts Faust um den Griff, links Kralle
nrm=lambda v: v/np.linalg.norm(v)
GR={}
for s,c in (('R',(62,75,45)),('L',(18,34,26))):
    n=nrm(np.cross(H['finger2-1.'+s]-H['wrist.'+s],H['finger5-1.'+s]-H['wrist.'+s])); n=n if n[2]<0 else -n
    for f in '5432':
        d=nrm(E['finger%s-3.%s'%(f,s)]-H['finger%s-1.%s'%(f,s)]); ax=nrm(np.cross(d,n))
        for k in (3,2,1): dreh('finger%s-%d.%s'%(f,k,s),ax,c[k-1]+(random.uniform(-9,9) if s=='L' else 0))
    d=nrm(E['finger1-3.'+s]-H['finger1-1.'+s]); ax=nrm(np.cross(d,n))
    for k in (3,2,1): dreh('finger1-%d.%s'%(k,s),ax,32 if s=='R' else 14)
    GR[s]=(n,(H['finger2-1.'+s]+H['finger3-1.'+s]+H['finger4-1.'+s]+H['finger5-1.'+s])/4,nrm(H['finger2-1.'+s]-H['finger5-1.'+s]))
dreh('jaw',(1,0,0),11 if ENGEL else 15)
# ---------- einfaches Skelett mit denselben Namen wie bei der Ritterin
names=['hips','spine','chest','neck','head','jaw']+[p+s for s in 'RL' for p in('clav','upperarm','forearm','hand','thigh','shin','foot')]
def zuo(b):
    s=b[-1] if b[-2:] in('.L','.R') else ''; r=b[:-2] if s else b
    if r in('root','pelvis'): return 'hips'
    if r in('spine05','spine04'): return 'spine'
    if r.startswith(('spine','breast')): return 'chest'
    if r.startswith('neck'): return 'neck'
    if r in('clavicle','shoulder01'): return 'clav'+s
    if r.startswith('upperarm'): return 'upperarm'+s
    if r.startswith('lowerarm'): return 'forearm'+s
    if r.startswith(('wrist','metacarpal','finger')): return 'hand'+s
    if r.startswith('upperleg'): return 'thigh'+s
    if r.startswith('lowerleg'): return 'shin'+s
    if r.startswith(('foot','toe')): return 'foot'+s
    if r.startswith(('jaw','tongue','oris01','oris02','oris06','oris07','special04')): return 'jaw'
    return 'head'
W2=np.zeros((len(co),len(names)))
for b in B: W2[:,names.index(zuo(b))]+=WM[:,bi[b]]
Jt=dict(pel=(H['upperleg01.R']+H['upperleg01.L'])/2+[0,.0,.05])
for s in 'RL': Jt.update({'sh'+s:H['upperarm01.'+s],'el'+s:H['lowerarm01.'+s],'wr'+s:H['wrist.'+s],'hip'+s:H['upperleg01.'+s],'knee'+s:H['lowerleg01.'+s],'ank'+s:H['foot.'+s]})
bones=dict(root=((0,0,0),(0,0,.2),None),hips=(Jt['pel'],H['spine04'],'root'),spine=(H['spine04'],H['spine02'],'hips'),chest=(H['spine02'],H['neck01'],'spine'),neck=(H['neck01'],H['head'],'chest'),head=(H['head'],H['head']+[0,0,.18],'neck'),jaw=(H['jaw'],E['jaw'],'head'))
for s in 'RL':
    bones.update({'clav'+s:(H['clavicle.'+s],Jt['sh'+s],'chest'),'upperarm'+s:(Jt['sh'+s],Jt['el'+s],'clav'+s),'forearm'+s:(Jt['el'+s],Jt['wr'+s],'upperarm'+s),'hand'+s:(Jt['wr'+s],GR[s][1],'forearm'+s),
     'thigh'+s:(Jt['hip'+s],Jt['knee'+s],'hips'),'shin'+s:(Jt['knee'+s],Jt['ank'+s],'thigh'+s),'foot'+s:(Jt['ank'+s],E['foot.'+s],'shin'+s)})
def netz(name,V,Fc,mat=None): 
    me=bpy.data.meshes.new(name); me.from_pydata([tuple(v) for v in V],[],Fc); me.update(); o=bpy.data.objects.new(name,me); sc.collection.objects.link(o)
    for p in me.polygons: p.use_smooth=True
    return o
def gew(o,wm,nm):
    for j,n in enumerate(nm):
        ix=np.nonzero(wm[:,j]>.004)[0]
        if len(ix)==0: continue
        g=o.vertex_groups.get(n) or o.vertex_groups.new(name=n)
        for i in ix: g.add([int(i)],float(wm[i,j]),'REPLACE')
def teil(name,test):
    fs=[f for g,f in F if test(g)]; ids=sorted({v for f in fs for v,_ in f}); mp={v:i for i,v in enumerate(ids)}
    o=netz(name,co[ids],[[mp[v] for v,_ in f] for f in fs]); l=o.data.uv_layers.new(name='UV'); k=0
    for f in fs:
        for _,t in f: l.data[k].uv=uv[t]; k+=1
    gew(o,W2[ids],names); return o
haut=teil('Haut',lambda g:g=='body')
augen=teil('Augen',lambda g:g in('helper-l-eye','helper-r-eye')); zahn=teil('Zaehne',lambda g:g in('helper-upper-teeth','helper-lower-teeth'))
# ---------- zerrissene Kleidung
def rau(p,f): return noise.fractal(Vector(p)*f,1.0,2.0,3)
def stoff(name,quelle,behalten,abstand,sub=2):
    o=teil(name,lambda g:g==quelle); bm=bmesh.new(); bm.from_mesh(o.data)
    bmesh.ops.subdivide_edges(bm,edges=bm.edges[:],cuts=sub,use_grid_fill=True); bm.normal_update()
    weg=[f for f in bm.faces if not behalten(f.calc_center_median())]; bmesh.ops.delete(bm,geom=weg,context='FACES')
    for _ in range(3): bmesh.ops.smooth_vert(bm,verts=[v for v in bm.verts if v.is_boundary],factor=.5,use_axis_x=True,use_axis_y=True,use_axis_z=True)
    for _ in range(2): bmesh.ops.smooth_vert(bm,verts=[v for v in bm.verts if not v.is_boundary],factor=.4,use_axis_x=True,use_axis_y=True,use_axis_z=True)
    bm.normal_update()
    for v in bm.verts: v.co+=v.normal*(abstand+.006*rau(v.co,9)+.004*math.sin(v.co.z*60+8*rau(v.co,3)))
    bm.to_mesh(o.data); bm.free(); m=o.modifiers.new('d','SOLIDIFY'); m.thickness=.004; m.offset=-1
    bpy.context.view_layer.objects.active=o; bpy.ops.object.modifier_apply(modifier='d')
    m=o.modifiers.new('r','DECIMATE'); m.ratio=.38; bpy.ops.object.modifier_apply(modifier='r')
    for p in o.data.polygons: p.use_smooth=True
    return o
gear=[]; zp=Jt['pel'][2]; zk=Jt['kneeR'][2]; zs=Jt['shR'][2]
if ENGEL:
    def rock(c):
        return c.z<zp+.10 and c.z>zk-.10+.24*rau((c.x*1.5,c.y*1.5,0),5)+.05*rau(c,16) and rau(c,7)<.46
    gear.append(('stoff',stoff('Rock','helper-skirt',rock,.010)))
    def scherpe(c): # Schaerpe schraeg ueber der Brust
        d=c.x*.72+(c.z-(zp+.33))*.70; return abs(d+.02*rau(c,14))<.065+.03*rau(c,6) and c.z>zp+.02 and abs(c.x)<.21 and rau(c,8)<.5
    gear.append(('stoff',stoff('Schaerpe','helper-tights',scherpe,.012,3)))
else:
    def hose(c):
        lg='R' if c.x<0 else 'L'; cut=(zk-.02 if lg=='R' else zk-.27)+.13*rau(c,8)
        return c.z<zp+.07 and c.z>cut and rau(c,6)<.42
    gear.append(('stoff2',stoff('Hose','helper-tights',hose,.010)))
    def hemd(c):
        return c.z>zp-.02+.12*rau((c.x,c.y,0),9) and c.z<zs+.075 and abs(c.x)<(.30 if c.x>0 else .235)+.05*rau(c,9) and rau(c*1.0+Vector((3,1,5)),5)<.33 and not (c.z>zs+.0 and abs(c.x)<.07 and c.y<0)
    gear.append(('stoff',stoff('Hemd','helper-tights',hemd,.018)))
# ---------- kleines rostiges Schwert
n,kn,ga=GR['R']; vor=nrm(kn-Jt['wrR']); mitte=kn+n*.032-vor*.004
ax=nrm(ga); quer=nrm(vor-ax*vor.dot(ax)); dk=np.cross(ax,quer)
def schwert():
    V=[];Fc=[];mi=[]
    def ring(z,w,t,k,dx=0):
        s=len(V)
        for i in range(k): a=2*math.pi*i/k; V.append(mitte+ax*z+quer*(math.cos(a)*w+dx)+dk*math.sin(a)*t)
        return s
    def rohr(rs,k,m):
        st=[ring(*r[:3],k,*(r[3:] or (0,))) for r in rs]
        for a,b in zip(st,st[1:]):
            for i in range(k): Fc.append([a+i,a+(i+1)%k,b+(i+1)%k,b+i]); mi.append(m)
        Fc.append([st[0]+i for i in range(k)][::-1]); mi.append(m); Fc.append([st[-1]+i for i in range(k)]); mi.append(m)
    rohr([(-.085,.012,.012),(-.075,.021,.019),(-.058,.017,.016),(-.054,.013,.012)],8,0)
    rohr([(-.054,.0125,.0115),(-.02,.0145,.0125),(.02,.0145,.0125),(.055,.0125,.0115)],10,1)
    rohr([(.053,.055,.010),(.060,.066,.013),(.070,.060,.010)],8,0)
    L=.46 if not ENGEL else .54; bl=[]
    for i in range(16): # schartige Klinge, vier Kanten
        k=i/15; w=(.0235-.005*k)*(1 if k<.84 else max(.03,(1-k)/.16)); bl.append((.068+L*k,w*(1+.13*random.uniform(-1,.35)),.0048*(1-.45*k),random.uniform(-.0016,.0016)))
    rohr(bl,4,0)
    o=netz('Schwert',V,Fc); 
    for p in o.data.polygons: p.use_smooth=False
    o.data.materials.clear(); o['mi']=mi; o.vertex_groups.new(name='handR').add(list(range(len(V))),1,'REPLACE'); return o,mi
schw,smi=schwert(); gear.append(('metall',schw))
# ---------- zerfledderte Fluegel (Armknochen + einzelne Federn)
if ENGEL:
    halo=[];hf=[]; hc=H['head']+np.array([0,.02,.26]); hz=Matrix.Rotation(rad:=math.radians(14),3,'X')@Matrix.Rotation(math.radians(9),3,'Y'); NS=44; k0=0
    segs=[i for i in range(NS) if not 30<=i<=35]
    for i in range(NS):
        a=2*math.pi*i/NS; r=.135; cc=Vector((math.cos(a)*r,math.sin(a)*r,0)); t=.009*(1+.35*rau((math.cos(a),math.sin(a),2),3))
        for j in range(6): b=2*math.pi*j/6; halo.append(Vector(hc)+hz@(cc+Vector((math.cos(a),math.sin(a),0))*math.cos(b)*t+Vector((0,0,1))*math.sin(b)*t*1.5))
    for i in segs:
        if i+1 in segs or i==NS-1:
            i2=(i+1)%NS
            for j in range(6): hf.append([i*6+j,i2*6+j,i2*6+(j+1)%6,i*6+(j+1)%6])
    ho=netz('Halo',halo,hf); ho.vertex_groups.new(name='head').add(list(range(len(halo))),1,'REPLACE'); gear.append(('halo',ho))
    for s,sg in (('R',-1),('L',1)):
        zt=zs+.02; P0=Vector((.055*sg,Jt['shR'][1]+.10,zt-.05)); P1=Vector((.36*sg,P0.y+.09,zt+.24)); P2=Vector((.74*sg,P0.y+.12,zt+.13)); P3=Vector((.98*sg,P0.y+.13,zt+.10))
        bones['wing%s1'%s]=(P0,P1,'chest'); bones['wing%s2'%s]=(P1,P2,'wing%s1'%s); bones['wing%s3'%s]=(P2,P3,'wing%s2'%s)
        V=[];Fc=[];Wg=[]
        def rohr(a,b,r1,r2,g,k=7,seg=6):
            d=(b-a).normalized(); x=d.orthogonal().normalized(); y=d.cross(x); st=[]
            for i in range(seg+1):
                q=i/seg; c=a.lerp(b,q); r=(r1+(r2-r1)*q)*(1+.35*abs(2*q-1)**4)*(1+.15*rau(c,30)); st.append(len(V))
                for j in range(k): w=2*math.pi*j/k; V.append(c+(x*math.cos(w)+y*math.sin(w))*r); Wg.append(g if not callable(g) else g(q))
            for u,v in zip(st,st[1:]):
                for j in range(k): Fc.append([u+j,u+(j+1)%k,v+(j+1)%k,v+j])
        w1,w2,w3=('wing%s%d'%(s,i) for i in(1,2,3))
        rohr(P0,P1,.034,.024,{w1:1}); rohr(P1,P2,.024,.017,{w2:1}); rohr(P2,P3,.017,.007,{w3:1})
        def feder(p,d,L,B,g,hoch,nr):
            d=d.normalized(); nv=Vector((0,1,0)); sd=d.cross(nv).normalized(); nv=sd.cross(d); NL=9; st=[]; br=random.random()<.22; ende=random.uniform(.55,.8) if br else 1
            for i in range(NL+1):
                q=i/NL*ende; w=B*(min(1,q*5+.25))*(1-max(0,(q-.72)/.28)**2*.93); w*=1+.22*random.uniform(-1,.4); c=p+d*L*q-nv*(.10*L*q*q)+nv*hoch+sd*sg*.05*L*q*q
                st.append(len(V))
                for e,dz in ((-1,-.004),(0,.004),(1,-.004)): V.append(c+sd*w*e+nv*dz*(1-q)); Wg.append(g)
            for a_,b_ in zip(st,st[1:]):
                for e in (0,1): Fc.append([a_+e,a_+e+1,b_+e+1,b_+e])
        # Handschwingen, Armschwingen, zwei Lagen Deckfedern; einige fehlen
        for i in range(9):
            q=i/8; 
            if random.random()<.13: continue
            a=math.radians(-78+66*q); feder(P2.lerp(P3,q),Vector((math.cos(a)*sg,.05,math.sin(a))),.60+.10*math.sin(q*3)+random.uniform(-.06,.03),.040,{w3:1},.012*(i%2),i)
        for i in range(11):
            q=i/11
            if random.random()<.16: continue
            a=math.radians(-104+26*q); feder(P1.lerp(P2,q),Vector((math.cos(a)*sg,.06,math.sin(a))),.50+.08*q+random.uniform(-.09,.03),.044,{w2:1},.010*(i%2),i)
        for i in range(6):
            q=i/6; a=math.radians(-112+8*q); feder(P0.lerp(P1,.25+.75*q),Vector((math.cos(a)*sg,.05,math.sin(a))),.34+.12*q+random.uniform(-.06,.02),.042,{w1:1},.01*(i%2),i)
        for lage,(LL,bb,off) in enumerate(((.24,.032,-.016),(.13,.026,-.028))):
            for i in range(26):
                q=i/25; 
                if random.random()<.12: continue
                if q<.34: p=P0.lerp(P1,q/.34); gg={w1:1}; aa=-108
                elif q<.74: p=P1.lerp(P2,(q-.34)/.4); gg={w2:1}; aa=-100+30*(q-.34)
                else: p=P2.lerp(P3,(q-.74)/.26); gg={w3:1}; aa=-80+55*(q-.74)/.26
                a=math.radians(aa+random.uniform(-7,7)); feder(p,Vector((math.cos(a)*sg,.03,math.sin(a))),LL*random.uniform(.8,1.1),bb,gg,off,i)
        fl=netz('Fluegel'+s,V,Fc)
        for i,g in enumerate(Wg):
            for k,w in g.items(): (fl.vertex_groups.get(k) or fl.vertex_groups.new(name=k)).add([i],w,'REPLACE')
        gear.append(('feder',fl))
json.dump(dict(J={k:list(map(float,v)) for k,v in Jt.items()},sw=list(map(float,ax)),swq=list(map(float,quer)),klinge=[list(map(float,mitte+ax*.07)),list(map(float,mitte+ax*(.61 if ENGEL else .53)))],bones={k:[list(map(float,a)),list(map(float,b)),p] for k,(a,b,p) in bones.items()}),open(T+'work/%s.json'%ART,'w'))
# ---------- Oberflaechen (prozedural, danach gebacken)
def mat(name):
    m=bpy.data.materials.new(name); m.use_nodes=True; return m,m.node_tree
class N:
    def __init__(s,nt): s.nt=nt; s.co=s.n('ShaderNodeTexCoord').outputs['Object']
    def n(s,t,**k):
        x=s.nt.nodes.new(t)
        for a,b in k.items(): setattr(x,a,b)
        return x
    def ln(s,a,i):
        if hasattr(a,'is_output'): s.nt.links.new(a,i)
        else: i.default_value=a
    def noise(s,sc,det=5,rough=.55,off=0,v=None):
        x=s.n('ShaderNodeTexNoise'); x.inputs['Scale'].default_value=sc; x.inputs['Detail'].default_value=det; x.inputs['Roughness'].default_value=rough
        mp=s.n('ShaderNodeMapping'); mp.inputs['Location'].default_value=(off,off*1.7,off*.6); s.ln(v or s.co,mp.inputs[0]); s.ln(mp.outputs[0],x.inputs['Vector']); return x.outputs[0]
    def m(s,op,a,b=0,c=0):
        x=s.n('ShaderNodeMath',operation=op); s.ln(a,x.inputs[0]); s.ln(b,x.inputs[1]); s.ln(c,x.inputs[2]); return x.outputs[0]
    def st(s,x,lo,hi,a=0,b=1):
        q=s.n('ShaderNodeMapRange',interpolation_type='SMOOTHSTEP'); s.ln(x,q.inputs[0]); 
        for i,v in enumerate((lo,hi,a,b)): q.inputs[i+1].default_value=v
        return q.outputs[0]
    def mix(s,f,a,b):
        x=s.n('ShaderNodeMix',data_type='RGBA'); s.ln(f,x.inputs[0]); s.ln(a if hasattr(a,'is_output') else (*a,1),x.inputs[6]); s.ln(b if hasattr(b,'is_output') else (*b,1),x.inputs[7]); return x.outputs[2]
    def dist(s,p):
        x=s.n('ShaderNodeVectorMath',operation='DISTANCE'); s.ln(s.co,x.inputs[0]); x.inputs[1].default_value=tuple(p); return x.outputs['Value']
    def ao(s,d):
        x=s.n('ShaderNodeAmbientOcclusion',samples=16); x.inputs['Distance'].default_value=d; return x.outputs['AO']
    def xyz(s): x=s.n('ShaderNodeSeparateXYZ'); s.ln(s.co,x.inputs[0]); return x.outputs
    def adern(s,sc):
        w=s.n('ShaderNodeVectorMath',operation='ADD'); s.ln(s.co,w.inputs[0]); nn=s.n('ShaderNodeTexNoise'); nn.inputs['Scale'].default_value=9; s.ln(s.co,nn.inputs['Vector']); mm=s.n('ShaderNodeVectorMath',operation='SCALE'); s.ln(nn.outputs[1],mm.inputs[0]); mm.inputs['Scale'].default_value=.10; s.ln(mm.outputs[0],w.inputs[1])
        v=s.n('ShaderNodeTexVoronoi',feature='DISTANCE_TO_EDGE'); v.inputs['Scale'].default_value=sc; s.ln(w.outputs[0],v.inputs['Vector']); return v.outputs[0]
    def fertig(s,col,rough,hoehe,metal=0,stark=.4):
        b=next(x for x in s.nt.nodes if x.type=='BSDF_PRINCIPLED'); s.ln(col,b.inputs['Base Color']); s.ln(rough,b.inputs['Roughness']); s.ln(metal,b.inputs['Metallic'])
        u=s.n('ShaderNodeBump'); u.inputs['Strength'].default_value=stark; u.inputs['Distance'].default_value=.01; s.ln(hoehe,u.inputs['Height']); s.ln(u.outputs[0],b.inputs['Normal'])
        e=s.n('ShaderNodeEmission'); s.nt.nodes['Material Output']; s.e=e; s.b=b; s.col=col; s.rough=rough; s.metal=metal
SH={}
def haut_mat():
    m,nt=mat('haut'); s=N(nt); x,y,z=s.xyz(); ao=s.ao(.09)
    a,b,c=((.33,.34,.33),(.21,.23,.26),(.40,.39,.36)) if ENGEL else ((.235,.255,.165),(.135,.165,.115),(.34,.315,.22))
    col=s.mix(s.st(s.noise(5,6,.6),.35,.65),a,b); col=s.mix(s.st(s.noise(11,5,.6,4),.52,.72,0,.8),col,c)
    col=s.mix(s.st(s.noise(7,4,.5,9),.56,.72,0,.55),col,(.16,.085,.12))                       # Bluterguesse
    av=s.adern(7); vm=s.m('MULTIPLY',s.st(av,.0,.045,1,0),s.st(s.noise(4,2,.5,2),.42,.6)); col=s.mix(s.m('MULTIPLY',vm,.75 if ENGEL else .45),col,(.045,.05,.085) if ENGEL else (.07,.08,.07))
    wn=s.noise(4.2,6,.62,13); wu=s.st(wn,.635,.665); rand=s.st(wn,.59,.64); col=s.mix(s.m('MULTIPLY',rand,.75),col,(.075,.04,.035)); col=s.mix(wu,col,s.mix(s.noise(60,3),(.20,.022,.016),(.055,.008,.008)))
    ey=(H['eye.L'],H['eye.R'])
    for p in ey: col=s.mix(s.st(s.dist(p),.018,.050,.88,0),col,(.045,.028,.034))
    mu=(H['jaw']+E['jaw'])/2+np.array([0,-.035,.005]); mo=E['oris01'] if 'oris01' in E else mu
    bl=s.m('MULTIPLY',s.st(s.dist(mo),.025,.075,1,0),s.st(s.noise(26,4,.6,3),.40,.58)); col=s.mix(bl,col,(.085,.010,.008))
    col=s.mix(s.st(s.dist(np.array(mo)+[0,.045,-.004]),.026,.040,1,0),col,(.02,.004,.004))
    dreck=s.m('MULTIPLY',s.st(z,.05,.55,1,0),s.st(s.noise(9,6,.6,21),.35,.62)); col=s.mix(s.m('MULTIPLY',dreck,.8),col,(.055,.045,.034))
    for h in 'RL': col=s.mix(s.m('MULTIPLY',s.st(s.dist(GR[h][1]),.03,.17,.85,0),s.st(s.noise(17,4,.6,5),.3,.6)),col,(.045,.03,.026))
    col=s.mix(s.st(ao,.25,.9,.72,0),col,(.03,.028,.026))
    # Rippen: Wellen nur an Brustkorbseite und -front
    dz=zs-zp; w=s.m('SINE',s.m('MULTIPLY',s.m('ADD',z,s.m('MULTIPLY',s.m('ABSOLUTE',x),.75)),2*math.pi/.036)); mk=s.m('MULTIPLY',s.m('MULTIPLY',s.st(z,zp+.17,zp+.24),s.st(z,zs-.10,zs-.03,1,0)),s.m('MULTIPLY',s.st(s.m('ABSOLUTE',x),.02,.05),s.st(s.m('ABSOLUTE',x),.17,.20,1,0)))
    h=s.m('ADD',s.m('MULTIPLY',s.noise(38,6,.6),.35),s.m('ADD',s.m('MULTIPLY',s.m('MULTIPLY',w,mk),.55 if ENGEL else .3),s.m('ADD',s.m('MULTIPLY',wu,-.9),s.m('ADD',s.m('MULTIPLY',vm,.22),s.m('MULTIPLY',rand,.3)))))
    s.fertig(col,s.m('SUBTRACT',.68,s.m('ADD',s.m('MULTIPLY',wu,.38),s.m('MULTIPLY',bl,.2))),h,0,.55); SH['haut']=s; return m
def stoff_mat(nm,a,b):
    m,nt=mat(nm); s=N(nt); x,y,z=s.xyz(); ao=s.ao(.06)
    col=s.mix(s.st(s.noise(6,6,.6),.35,.65),a,b); col=s.mix(s.st(s.noise(4.5,5,.6,8),.55,.68,0,.85),col,(.075,.018,.014)); col=s.mix(s.st(s.noise(8,6,.65,15),.5,.7,0,.8),col,(.05,.042,.03)); col=s.mix(s.st(ao,.2,.9,.75,0),col,(.02,.018,.017))
    f1=s.m('SINE',s.m('MULTIPLY',z,2600)); f2=s.m('SINE',s.m('MULTIPLY',s.m('ADD',x,y),2600)); h=s.m('ADD',s.m('MULTIPLY',s.m('MULTIPLY',f1,f2),.03),s.m('ADD',s.noise(14,5,.6),s.m('MULTIPLY',s.noise(90,3),.3)))
    s.fertig(col,.93,h,0,.6); SH[nm]=s; return m
def metall_mat(nm,a,b,rost=.5):
    m,nt=mat(nm); s=N(nt); ro=s.st(s.noise(26,7,.65),rost-.08,rost+.08); ao=s.ao(.02)
    col=s.mix(s.st(s.noise(60,4),.3,.7),a,b); col=s.mix(ro,col,s.mix(s.noise(90,4),(.16,.055,.02),(.06,.024,.014))); col=s.mix(s.st(ao,.2,.9,.6,0),col,(.02,.014,.01))
    s.fertig(col,s.m('ADD',.36,s.m('MULTIPLY',ro,.5)),s.m('ADD',s.noise(50,6,.7),s.m('MULTIPLY',ro,.4)),s.m('SUBTRACT',.9,s.m('MULTIPLY',ro,.75)),.5); SH[nm]=s; return m
def feder_mat():
    m,nt=mat('feder'); s=N(nt); ao=s.ao(.07); uvn=s.n('ShaderNodeUVMap'); 
    col=s.mix(s.st(s.noise(7,5,.6),.35,.65),(.085,.08,.085),(.028,.026,.032)); col=s.mix(s.st(s.noise(5,6,.6,6),.55,.7,0,.75),col,(.20,.18,.155)); col=s.mix(s.st(s.noise(6,5,.6,17),.6,.7,0,.8),col,(.10,.014,.012)); col=s.mix(s.st(ao,.15,.85,.8,0),col,(.008,.008,.01))
    v=s.n('ShaderNodeMapping'); v.inputs['Scale'].default_value=(160,20,55); s.ln(s.co,v.inputs[0]); fa=s.noise(1,2,.5,0,v.outputs[0]); s.fertig(col,.82,s.m('ADD',fa,s.noise(30,4)),0,.5); SH['feder']=s; return m
MA={'haut':haut_mat()}
haut.data.materials.append(MA['haut'])
def einf(nm,c,r,em=0):
    m,nt=mat(nm); b=next(x for x in nt.nodes if x.type=='BSDF_PRINCIPLED'); b.inputs['Base Color'].default_value=(*c,1); b.inputs['Roughness'].default_value=r
    if em: b.inputs['Emission Color'].default_value=(*c,1); b.inputs['Emission Strength'].default_value=em
    return m
augen.data.materials.append(einf('augen',(.62,.80,1.0) if ENGEL else (1.0,.62,.16),.25,3.0)); zahn.data.materials.append(einf('zahn',(.36,.29,.17),.5))
for art,o in gear:
    if art not in MA:
        MA[art]={'stoff':lambda:stoff_mat('stoff',(.20,.19,.18) if ENGEL else (.15,.13,.10),(.11,.105,.11) if ENGEL else (.085,.08,.065)),'stoff2':lambda:stoff_mat('stoff2',(.07,.065,.07),(.04,.042,.05)),'metall':lambda:metall_mat('metall',(.33,.32,.31),(.17,.165,.16)),'halo':lambda:metall_mat('halo',(.42,.29,.10),(.16,.105,.04),.55),'feder':feder_mat}[art]()
    o.data.materials.append(MA[art])
    if art=='metall':
        o.data.materials.append(einf('griff',(.045,.028,.018),.9))
        for p,i in zip(o.data.polygons,smi): p.material_index=i
# Kleidung/Waffe zu einem Teil verbinden und abwickeln
def nur(l):
    bpy.ops.object.select_all(action='DESELECT')
    for o in l: o.select_set(True)
    bpy.context.view_layer.objects.active=l[0]
for _,o in gear:
    if not o.data.uv_layers: o.data.uv_layers.new(name='UV')
nur([o for _,o in gear]); bpy.ops.object.join(); G=bpy.context.object; G.name='Ausruestung'
nur([G]); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.smart_project(angle_limit=math.radians(66),island_margin=.003); bpy.ops.object.mode_set(mode='OBJECT')
sc.render.engine='CYCLES'; sc.cycles.samples=8; sc.cycles.use_denoising=False; sc.render.bake.margin=8
try:
    pr=bpy.context.preferences.addons['cycles'].preferences; pr.compute_device_type='CUDA'; pr.get_devices(); 
    for d in pr.devices: d.use=True
    sc.cycles.device='GPU'
except Exception as e: print('CPU',e)
def backe(o,gr,name):
    ims={}
    for k in ('farbe','orm','normal'):
        im=bpy.data.images.new(name+'_'+k,gr,gr); im.colorspace_settings.name='sRGB' if k=='farbe' else 'Non-Color'; ims[k]=im
        for ms in o.material_slots:
            nt=ms.material.node_tree; t=nt.nodes.get('BK') or nt.nodes.new('ShaderNodeTexImage'); t.name='BK'; t.image=im; nt.nodes.active=t; out=next(x for x in nt.nodes if x.type=='OUTPUT_MATERIAL'); s=SH.get(ms.material.name); b=next(x for x in nt.nodes if x.type=='BSDF_PRINCIPLED')
            if k!='normal':
                e=nt.nodes.get('EM') or nt.nodes.new('ShaderNodeEmission'); e.name='EM'
                if k=='farbe': src=s.col if s else tuple(b.inputs['Base Color'].default_value)
                else:
                    c=nt.nodes.new('ShaderNodeCombineColor'); c.inputs[0].default_value=1
                    for i,v in ((1,s.rough if s else b.inputs['Roughness'].default_value),(2,s.metal if s else 0.0)):
                        if hasattr(v,'is_output'): nt.links.new(v,c.inputs[i])
                        else: c.inputs[i].default_value=v
                    src=c.outputs[0]
                if hasattr(src,'is_output'): nt.links.new(src,e.inputs[0])
                else: e.inputs[0].default_value=src
                nt.links.new(e.outputs[0],out.inputs[0])
            else: nt.links.new(b.outputs[0],out.inputs[0])
        nur([o]); bpy.ops.object.bake(type='NORMAL' if k=='normal' else 'EMIT'); im.pack()
    m,nt=mat(name); b=next(x for x in nt.nodes if x.type=='BSDF_PRINCIPLED')
    t=nt.nodes.new('ShaderNodeTexImage'); t.image=ims['farbe']; nt.links.new(t.outputs[0],b.inputs['Base Color'])
    t=nt.nodes.new('ShaderNodeTexImage'); t.image=ims['orm']; c=nt.nodes.new('ShaderNodeSeparateColor'); nt.links.new(t.outputs[0],c.inputs[0]); nt.links.new(c.outputs[1],b.inputs['Roughness']); nt.links.new(c.outputs[2],b.inputs['Metallic'])
    t=nt.nodes.new('ShaderNodeTexImage'); t.image=ims['normal']; q=nt.nodes.new('ShaderNodeNormalMap'); nt.links.new(t.outputs[0],q.inputs[1]); nt.links.new(q.outputs[0],b.inputs['Normal'])
    m.use_backface_culling=False; o.data.materials.clear(); o.data.materials.append(m)
    for p in o.data.polygons: p.material_index=0
backe(haut,2048,'zhaut'); backe(G,2048,'zgear')
# ---------- Skelett und Verbinden
ar=bpy.data.armatures.new('Skelett'); ao=bpy.data.objects.new('Skelett',ar); sc.collection.objects.link(ao); nur([ao]); bpy.ops.object.mode_set(mode='EDIT')
for k,(a,b,p) in bones.items(): e=ar.edit_bones.new(k); e.head=Vector(a); e.tail=Vector(b)
for k,(a,b,p) in bones.items():
    if p: ar.edit_bones[k].parent=ar.edit_bones[p]
bpy.ops.object.mode_set(mode='OBJECT')
nur([haut,G,augen,zahn]); bpy.ops.object.join(); haut.name='Zombie'; haut.parent=ao; haut.modifiers.new('Skelett','ARMATURE').object=ao
print('FERTIG',ART,len(haut.data.vertices),len(haut.data.polygons),{k:[round(float(q),2) for q in v] for k,v in Jt.items()})
bpy.ops.wm.save_as_mainfile(filepath=T+'work/%s.blend'%ART)
# Vorschau
sc.render.engine='BLENDER_EEVEE'; w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.5,.52,.55,1); w.node_tree.nodes['Background'].inputs[1].default_value=.7
l=bpy.data.lights.new('l','SUN'); l.energy=3.5; lo=bpy.data.objects.new('l',l); lo.rotation_euler=(.8,.2,.5); sc.collection.objects.link(lo)
cam=bpy.data.cameras.new('c'); cc=bpy.data.objects.new('c',cam); sc.collection.objects.link(cc); sc.camera=cc; cam.type='ORTHO'; sc.view_settings.view_transform='Standard'; sc.render.image_settings.file_format='PNG'
for i,(dv,ce,os,rx) in enumerate((((-.35,-1,.1),(0,0,.98),2.1,900),((.4,1,.15),(0,0,.98),2.1,900),((-.4,-1,.0),tuple(H['head']),.5,900))):
    dv=Vector(dv).normalized(); cam.ortho_scale=os if not (ENGEL and i<2) else 2.5; cc.location=Vector(ce)+dv*5; cc.rotation_euler=(-dv).to_track_quat('-Z','Y').to_euler(); sc.render.resolution_x=sc.render.resolution_y=rx; sc.render.filepath=T+'work/%s_%d.png'%(ART,i); bpy.ops.render.render(write_still=True)