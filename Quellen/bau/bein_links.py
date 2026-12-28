# Schliesst die fehlende Innenseite am linken Oberschenkel (wie bein.py rechts): glatte Flaeche knapp unter der vorhandenen Haut, eigene kleine Textur
import bpy, bmesh, numpy as np, math, sys
from mathutils import Vector
from mathutils.kdtree import KDTree
from mathutils.bvhtree import BVHTree
T='/var/home/cornichon/Downloads/minigame/Quellen/bau/'
bpy.ops.wm.open_mainfile(filepath=T+'work/ritterin_basis.blend'); o=bpy.data.objects['Ritterin']; me=o.data
if 'bein_links_repariert' in o: raise SystemExit('BEIN schon repariert')
n0=(len(me.vertices),len(me.polygons)); nm={g.index:g.name for g in o.vertex_groups}; gR=o.vertex_groups['thighL'].index
bi=[i for i in bpy.data.images if i.name.startswith('Color')][0]; bw,bh=bi.size; px=np.empty(bw*bh*4,np.float32); bi.pixels.foreach_get(px); px=px.reshape(bh,bw,4)
ul=me.uv_layers[0].data
dom=[max(v.groups,key=lambda g:g.weight).group if v.groups else -1 for v in me.vertices]
# nur grosse zusammenhaengende Haut-/Strumpfflaeche des rechten Beins
gH=o.vertex_groups['hips'].index
F=[p for p in me.polygons if .74<p.center.z<.985 and p.material_index==0 and (all(dom[i]==gR for i in p.vertices) or (p.center.z>.86 and p.center.x>.0 and all(dom[i] in (gR,gH) for i in p.vertices)))]
co=[v.co.copy() for v in me.vertices]; bv=BVHTree.FromPolygons(co,[p.vertices for p in F])
def farbe(p):
    u=sum((ul[i].uv for i in p.loop_indices),Vector((0,0)))/p.loop_total; return px[int(u.y%1*bh)%bh,int(u.x%1*bw)%bw,:3]
FA=np.array([farbe(p) for p in F]); FC=np.array([p.center[:] for p in F])
NUR=np.array([all(dom[i]==gR for i in p.vertices) for p in F])
def kreis(z):
    P=FC[(abs(FC[:,2]-z)<.012)&NUR][:,:2]; A=np.c_[P,np.ones(len(P))]
    for _ in range(4):
        s=np.linalg.lstsq(A,(P**2).sum(1),rcond=None)[0]; c=s[:2]/2; r=math.sqrt(s[2]+c@c); d=abs(np.hypot(*(P-c).T)-r); k=d<np.percentile(d,85); P,A=P[k],A[k]
    return (*c,r,len(P))
zz=np.arange(.78,.921,.02); K=np.array([kreis(z) for z in zz])
for z,k in zip(zz,K): print('BEIN Kreis %.2f'%z,k.round(3))
q=(zz>.79); px_=np.polyfit(zz[q],K[q,0],1); py_=np.polyfit(zz[q],K[q,1],1)
mitte=lambda z:Vector((np.polyval(px_,z),np.polyval(py_,z),z))
N=96; ZS=np.arange(.785,1.026,.005); H=len(ZS); R=np.full((H,N),np.nan)
for j,z in enumerate(ZS):
    c=mitte(z)
    for i in range(N):
        a=2*math.pi*i/N; d=Vector((math.cos(a),math.sin(a),0)); s=.0; best=None
        for _ in range(6):
            h=bv.ray_cast(c+d*s,d,.19-s)
            if h[0] is None: break
            s=(h[0]-c).dot(d)
            if h[1].dot(d)>.25 and s>.05: best=s if best is None else min(best,s)
            s+=1e-4
        if best: R[j,i]=best
kn=~np.isnan(R); med=np.nanmedian(R); print('BEIN bekannt',kn.sum(),'von',kn.size,'Radius',np.nanpercentile(R,[1,50,99]).round(3))
for j in range(0,H,4): print('BEIN %.3f '%ZS[j],''.join('#' if x else '.' for x in kn[j]))
# fehlende Radien glatt ergaenzen (biharmonisch, Winkel umlaufend)
import itertools
ix=np.arange(H*N).reshape(H,N); Lp=np.zeros((H*N,H*N),np.float32)
for j in range(H):
    for i in range(N):
        for jj,ii in ((j-1,i),(j+1,i),(j,(i-1)%N),(j,(i+1)%N)):
            if 0<=jj<H: Lp[ix[j,i],ix[jj,ii]]+=1; Lp[ix[j,i],ix[j,i]]-=1
def fuellen(W,gew,b=1.0):
    k=kn.ravel(); A=b*(Lp@Lp)-(1-b)*Lp; A=A+np.diag(np.where(k,gew,1e-6)); return np.linalg.solve(A.astype(np.float64),np.where(k,gew*np.nan_to_num(W).ravel(),1e-6*np.nanmedian(W))).reshape(H,N)
RR=fuellen(R,3.0,.35)
und=kn.astype(float)
for _ in range(3): und=(und+np.roll(und,1,1)+np.roll(und,-1,1)+np.vstack([und[:1],und[:-1]])+np.vstack([und[1:],und[-1:]]))/5
RR=np.where(kn,np.minimum(RR,R),RR)-.0003-.0013*und
RR*=(1-.30*np.clip((ZS-.965)/.06,0,1)**1.5)[:,None]
print('BEIN Radius neu',RR.min().round(3),RR.max().round(3))
# Textur: Farben der Umgebung weich einrechnen
r_=np.maximum(FA[:,0],.01); skin=((FA[:,0]-FA[:,2])/r_>.30)&((FA[:,1]-FA[:,2])/r_<.20)&(FA[:,0]>.33); print('BEIN Farbe',np.percentile(FA[skin],[5,50,95],axis=0).round(2).tolist()); weiss=(FA[:,0]-FA[:,2]<.09)&(FA[:,0]>.3); nutz=skin&(FC[:,2]>.845)&(FA[:,0]<.80)
# Strumpfkante je Winkel: Hoehe, an der Weiss in Haut uebergeht, fehlende Winkel ergaenzt
AW=np.array([math.atan2(*(c[:2]-np.array(mitte(c[2])[:2]))[::-1]) for c in FC])%(2*math.pi); ka=np.full(N,np.nan)
for i in range(N):
    n_=abs((AW-2*math.pi*i/N+math.pi)%(2*math.pi)-math.pi)<.09; s_=FC[n_&skin&NUR][:,2]; w_=FC[n_&weiss&NUR][:,2]
    if len(s_)>5 and len(w_)>5: s_=s_[s_>.82]; w_=np.sort(w_); ka[i]=(np.percentile(s_,4) if len(s_) else np.nan)
gi=np.where(~np.isnan(ka))[0]; print('BEIN Kante',np.round(ka,3).tolist())
ka=np.interp(np.arange(N),np.r_[gi-N,gi,gi+N],np.tile(ka[gi],3)); med_=np.array([np.median(np.take(ka,range(i-3,i+4),mode='wrap')) for i in range(N)]); ka=np.convolve(np.r_[med_[-4:],med_,med_[:4]],np.ones(9)/9,'valid')
WF=np.median(FA[weiss&NUR],0); print('BEIN Weiss',WF)
print('BEIN Haut',skin.sum(),'weiss',weiss.sum())
kd=KDTree(int(nutz.sum())); idx=np.where(nutz)[0]
for a,i in enumerate(idx): kd.insert(FC[i],a)
kd.balance()
C=np.zeros((H,N,3))
for j in range(H):
    for i in range(N):
        a=2*math.pi*i/N; p=mitte(ZS[j])+Vector((math.cos(a),math.sin(a),0))*RR[j,i]; s=0
        for _,k,d in kd.find_n(p,40): w=1/(d+.004)**3; C[j,i]+=w*FA[idx[k]]; s+=w
        C[j,i]/=s
for _ in range(6): C=(C*2+np.roll(C,1,1)+np.roll(C,-1,1)+np.vstack([C[:1],C[:-1]])+np.vstack([C[1:],C[-1:]]))/6
TW,TH=N*4,H*4; tx=np.ones((TH,TW,4),np.float32)
yy=np.clip((np.arange(TH)+.5)/TH*(H-1),0,H-1); xx=(np.arange(TW)+.5)/TW*N; y0=np.minimum(yy.astype(int),H-2); fy=(yy-y0)[:,None,None]; x0=xx.astype(int)%N; fx=(xx-xx.astype(int))[None,:,None]
tx[...,:3]=(C[y0][:,x0]*(1-fx)+C[y0][:,(x0+1)%N]*fx)*(1-fy)+(C[y0+1][:,x0]*(1-fx)+C[y0+1][:,(x0+1)%N]*fx)*fy
kk=ka[x0]*(1-fx[0,:,0])+ka[(x0+1)%N]*fx[0,:,0]; hz=ZS[0]+yy*(ZS[1]-ZS[0]); mx=np.clip((kk[None,:]-hz[:,None])/.004+.5,0,1)[...,None]; tx[...,:3]=tx[...,:3]*(1-mx)+WF*mx
im=bpy.data.images.new('Haut_Bein_L',TW,TH); im.colorspace_settings.name=bi.colorspace_settings.name; im.pixels.foreach_set(tx.ravel()); im.update(); im.pack()
mt=bpy.data.materials.new('Haut_Bein_L'); mt.use_nodes=True; mt.use_backface_culling=True; nt=mt.node_tree; bs=[n for n in nt.nodes if n.type=='BSDF_PRINCIPLED'][0]; t_=nt.nodes.new('ShaderNodeTexImage'); t_.image=im; nt.links.new(t_.outputs[0],bs.inputs['Base Color']); nt.nodes.active=t_
orm=[i for i in bpy.data.images if i.name.startswith('ORM')][0]; op=np.empty(orm.size[0]*orm.size[1]*4,np.float32); orm.pixels.foreach_get(op); op=op.reshape(orm.size[1],orm.size[0],4)
ro=[]
for a in np.where(skin)[0][::5]:
    p=F[a]; u=ul[p.loop_indices[0]].uv; ro.append(op[int(u.y%1*orm.size[1])%orm.size[1],int(u.x%1*orm.size[0])%orm.size[0],:3])
ro=np.median(ro,0); print('BEIN ORM',ro); bs.inputs['Roughness'].default_value=float(ro[1]); bs.inputs['Metallic'].default_value=float(ro[2])
b2=bmesh.new(); uvl=b2.loops.layers.uv.new(me.uv_layers[0].name)
V=[[b2.verts.new(mitte(ZS[j])+Vector((math.cos(2*math.pi*i/N),math.sin(2*math.pi*i/N),0))*RR[j,i]) for i in range(N)] for j in range(H)]
for j in range(H-1):
    for i in range(N):
        i2=(i+1)%N
        # ganz bekannte Bereiche brauchen keine zweite Haut
        if und[max(0,j-2):j+4][:,[(i+q) %N for q in range(-2,4)]].min()>.999: continue
        f=b2.faces.new((V[j][i],V[j][i2],V[j+1][i2],V[j+1][i])); f.smooth=True
        for l,(a,b) in zip(f.loops,((i,j),(i+1,j),(i+1,j+1),(i,j+1))): l[uvl].uv=(a/N,((b/(H-1))*(TH-1)+.5)/TH)
bmesh.ops.delete(b2,geom=[v for v in b2.verts if not v.link_faces],context='VERTS')
m_=bpy.data.meshes.new('Haut_Bein_L'); b2.to_mesh(m_); fo=bpy.data.objects.new('Haut_Bein_L',m_); bpy.context.scene.collection.objects.link(fo); m_.materials.append(mt)
nah=sorted({i for p in F for i in p.vertices}); k2=KDTree(len(nah)); [k2.insert(co[i],a) for a,i in enumerate(nah)]; k2.balance()
for v in m_.vertices:
    W={}; s=0
    for _,a,d in k2.find_n(v.co,16):
        w=1/(d+.002)**2; s+=w
        for g in me.vertices[nah[a]].groups: W[nm[g.group]]=W.get(nm[g.group],0)+g.weight*w
    W={n:w/s for n,w in W.items() if w/s>.004 and not n.startswith('rock')}; s=sum(W.values())
    for n,w in W.items(): (fo.vertex_groups.get(n) or fo.vertex_groups.new(name=n)).add([v.index],w/s,'REPLACE')
nf=len(m_.polygons)
bpy.ops.object.select_all(action='DESELECT'); fo.select_set(True); o.select_set(True); bpy.context.view_layer.objects.active=o; bpy.ops.object.join()
print('BEIN vorher',n0,'neu',nf,'nachher',(len(o.data.vertices),len(o.data.polygons)),'Material',len(o.data.materials),'Gruppen',len(o.vertex_groups))
o['bein_links_repariert']=True; bpy.ops.wm.save_as_mainfile(filepath=T+'work/ritterin_basis.blend')