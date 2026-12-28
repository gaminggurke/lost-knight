import bpy, numpy as np, heapq
from mathutils import Vector
W='/tmp/opencode/work/'
bpy.ops.wm.open_mainfile(filepath=W+'base.blend')
o=bpy.data.objects['Ritterin']; me=o.data; nv=len(me.vertices)
co=np.empty(nv*3,np.float32); me.vertices.foreach_get('co',co); co=co.reshape(-1,3).astype(float)
e=np.empty(len(me.edges)*2,np.int32); me.edges.foreach_get('vertices',e); e=e.reshape(-1,2)
# farbe je vertex
nl=len(me.loops); lv=np.empty(nl,np.int32); me.loops.foreach_get('vertex_index',lv)
uv=np.empty(nl*2,np.float32); me.uv_layers[0].data.foreach_get('uv',uv); uv=uv.reshape(-1,2)
img=[i for i in bpy.data.images if i.name.startswith('Color')][0]; w,h=img.size
px=np.empty(w*h*4,np.float32); img.pixels.foreach_get(px); px=px.reshape(h,w,4)[:,:,:3]
s=px[np.clip((uv[:,1]*h).astype(int),0,h-1),np.clip((uv[:,0]*w).astype(int),0,w-1)]
col=np.zeros((nv,3)); cnt=np.zeros(nv); np.add.at(col,lv,s); np.add.at(cnt,lv,1); col/=np.maximum(cnt,1)[:,None]
orm=[i for i in bpy.data.images if i.name.startswith('ORM')][0]; orm.colorspace_settings.name='Non-Color'; w2,h2=orm.size
p2=np.empty(w2*h2*4,np.float32); orm.pixels.foreach_get(p2); p2=p2.reshape(h2,w2,4)
s2=p2[np.clip((uv[:,1]*h2).astype(int),0,h2-1),np.clip((uv[:,0]*w2).astype(int),0,w2-1),2]
met=np.zeros(nv); np.add.at(met,lv,s2); met/=np.maximum(cnt,1)
R,G,B=col.T; V=col.max(1); C=V-col.min(1); Sat=C/np.maximum(V,1e-6)
hue=np.where(C<1e-6,0,60*np.where(V==R,((G-B)/np.maximum(C,1e-6))%6,np.where(V==G,(B-R)/np.maximum(C,1e-6)+2,(R-G)/np.maximum(C,1e-6)+4)))
blond=(hue>30)&(hue<52)&(Sat>.22)&(Sat<.62)&(V>.6)
skin=(hue<28)&(Sat>.12)&(V>.6)
x,y,z=co.T
def seg(a,b):
    a=np.array(a);b=np.array(b);d=b-a;t=np.clip(((co-a)@d)/(d@d),0,1); return np.linalg.norm(co-a-t[:,None]*d,axis=1),t
J=dict(hipR=(-.065,-.06,.92),kneeR=(.02,-.165,.565),ankR=(.065,-.185,.18),toeR=(.09,-.29,.02),
 hipL=(.09,.0,.92),kneeL=(.085,-.0,.565),ankL=(-.05,.2,.18),toeL=(-.025,.12,.02),
 shR=(-.155,-.03,1.42),elR=(-.20,-.045,1.21),wrR=(-.308,-.145,1.0),haR=(-.327,-.172,.92),tip=(-.504,-.42,.009),
 shL=(.205,.055,1.42),elL=(.245,.06,1.19),wrL=(.35,.0,1.0),haL=(.37,-.02,.93),
 pel=(.02,-.02,.98),wai=(.06,-.03,1.09),che=(.055,-.02,1.28),nec=(.025,-.015,1.46),hea=(.005,-.01,1.55))
L=['kopf','haare','rumpf','armR','armL','schwert','schild','rock','beinR','beinL','fluegelL','fluegelR']
lab=-np.ones(nv,int); K={n:i for i,n in enumerate(L)}
def put(n,m): lab[m&(lab<0)]=K[n]
d,t=seg((-.335,-.185,.86),J['tip']); put('schwert',(d<.035)&(t>.05)); put('schwert',(z>.73)&(z<.85)&(y<-.15)&(x<-.2))
n=np.array([.844,-.537]); sd=(x-.384)*n[0]+(y+.048)*n[1]
put('schild',(sd>-.03)&(x>.2)&(z>.7)&(z<1.27)&(y<.2))
dr1,_=seg(J['shR'],J['elR']); dr2,_=seg(J['elR'],J['wrR']); dr3,_=seg(J['wrR'],J['haR'])
dl1,_=seg(J['shL'],J['elL']); dl2,_=seg(J['elL'],J['wrL']); dl3,_=seg(J['wrL'],J['haL'])
nb=~blond
rad=np.hypot(x-.03,y+.02)
put('rumpf',(z>1.03)&(z<1.13)&(rad<.17)&(np.minimum(dr2,dl2)>.075))
put('armR',nb&((dr1<.05)|(dr2<.045)|(dr3<.05))); put('armL',nb&((dl1<.05)|(dl2<.045)|(dl3<.05)))
put('armL',(dl2<.075)&(z>1.02)&(z<1.22)&(rad>.17)&(x>.2)); put('armR',(dr2<.075)&(z>1.02)&(z<1.24)&(rad>.17)&(y<0))
white=(Sat<.15)&(V>.7)
put('fluegelL',white&(y>.13)&(z>1.24)&(x>.03)); put('fluegelR',white&(y>.13)&(z>1.24)&(x<-.0))
put('haare',blond&(z>1.02)&(y>.09)&((z>1.16)|(rad>.21))&(np.minimum(dl1,dl2)>.07)); 
dh=np.linalg.norm(co-np.array([0,-.02,1.62]),axis=1); put('kopf',dh<.15)
d1,_=seg(J['hipR'],J['kneeR']); d2,_=seg(J['kneeR'],J['ankR']); d3,_=seg(J['ankR'],J['toeR'])
g1,_=seg(J['hipL'],J['kneeL']); g2,_=seg(J['kneeL'],J['ankL']); g3,_=seg(J['ankL'],J['toeL'])
dR=np.minimum(np.minimum(d1,d2),d3); dL=np.minimum(np.minimum(g1,g2),g3)
low=z<.84
put('beinR',skin&(z<.97)&(dR<.16)&(dR<dL)); put('beinL',skin&(z<.97)&(dL<.16)&(dL<=dR))
put('beinR',low&(z>.6)&(dR<.105)&(dR<dL-.01)); put('beinL',low&(z>.6)&(dL<.105)&(dL<dR-.01))
put('beinR',low&(dR<.085)&(dR<dL-.015)); put('beinL',low&(dL<.085)&(dL<dR-.015))
put('beinR',(z<.33)&(dR<dL)&(y<0)); put('beinL',(z<.33)&(dL<dR)&(y>0))
put('rock',(z<.75)&(np.minimum(dR,dL)>.12)&(np.abs(x-.02)>.08)); put('rock',(z>.86)&(z<1.0)&(np.hypot(x-.02,y+.0)>.17)&(np.minimum(dr3,dl3)>.09)&(np.minimum(dr2,dl2)>.08))
put('rumpf',(z>1.05)&(z<1.44)&(np.hypot(x-.06,(y+.03))<.11)&nb)
seeds=lab.copy(); zh=blond&(y>.12)&(z<1.4)&(z>1.1)&(rad>.2); gt=blond&(z<.7)
print('METALL haar',np.percentile(met[zh],[5,25,50,75,95]).round(2),'gold',np.percentile(met[gt],[5,25,50,75,95]).round(2)); print('FARBE haar',col[zh].mean(0).round(2),col[zh].std(0).round(2),'gold',col[gt].mean(0).round(2),col[gt].std(0).round(2)); print("SEEDS",{n:int((lab==i).sum()) for n,i in K.items()},"frei",int((lab<0).sum()))
# geodaetische Ausbreitung mit Farbkosten
ln=np.linalg.norm(co[e[:,0]]-co[e[:,1]],axis=1); cd=np.linalg.norm(col[e[:,0]]-col[e[:,1]],axis=1)
wt=ln*(1+12*cd)
nbh=[[] for _ in range(nv)]
for (a,b),c in zip(e.tolist(),wt.tolist()): nbh[a].append((b,c)); nbh[b].append((a,c))
dist=np.where(lab>=0,0.,1e9).tolist(); lb=lab.tolist(); q=[(0.,i) for i in range(nv) if lb[i]>=0]; heapq.heapify(q)
while q:
    d_,i=heapq.heappop(q)
    if d_>dist[i]: continue
    for j,c in nbh[i]:
        if d_+c<dist[j]: dist[j]=d_+c; lb[j]=lb[i]; heapq.heappush(q,(d_+c,j))
lab=np.array(lb); print("LABELS",{n:int((lab==i).sum()) for n,i in K.items()},"frei",int((lab<0).sum()))
np.savez(W+'seg.npz',met=met,lab=lab,col=col,seeds=seeds)
pal=np.array([[1,.5,.5],[1,.9,.1],[.6,.6,.6],[1,.1,.1],[.1,.3,1],[0,1,1],[0,.5,.4],[.1,.9,.1],[1,.4,0],[.6,0,1],[1,1,1],[.4,.2,.1],[0,0,0]])
for nm,arr in (('seed',seeds),('lab',lab)):
    a=me.color_attributes.new(nm,'FLOAT_COLOR','POINT'); c=np.ones((nv,4),np.float32); c[:,:3]=pal[arr]; a.data.foreach_set('color',c.ravel())
sc=bpy.context.scene; sc.render.image_settings.file_format='PNG'; sc.render.engine='BLENDER_WORKBENCH'; sh=sc.display.shading; sh.color_type='VERTEX'; sh.light='STUDIO'; sc.view_settings.view_transform='Standard'
sc.world=bpy.data.worlds.new('w'); sc.world.color=(.35,.35,.4)
cam=bpy.data.cameras.new('c'); cc=bpy.data.objects.new('c',cam); sc.collection.objects.link(cc); sc.camera=cc; cam.type='ORTHO'; cam.ortho_scale=1.85
sc.render.resolution_x=600; sc.render.resolution_y=1000
fs=[]
for nm in ('seed','lab'):
    me.color_attributes.active_color=me.color_attributes[nm]
    for v,dv in (('f',(0,-1,0)),('r',(-1,0,0)),('b',(0,1,0)),('l',(1,0,0))):
        dv=Vector(dv); cc.location=Vector((0,0,.9))+dv*5; cc.rotation_euler=(-dv).to_track_quat('-Z','Y').to_euler()
        f=W+f's_{nm}_{v}.png'; sc.render.filepath=f; bpy.ops.render.render(write_still=True); fs.append(f)
for nm in ('seed','lab'):
    ims=[]
    for v in 'frbl':
        i=bpy.data.images.load(W+f's_{nm}_{v}.png'); a=np.empty(600*1000*4,np.float32); i.pixels.foreach_get(a); ims.append(a.reshape(1000,600,4))
    a=np.concatenate(ims,1); i=bpy.data.images.new('sheet'+nm,2400,1000); i.pixels.foreach_set(a.ravel()); i.filepath_raw=W+f'sheet_{nm}.png'; i.file_format='PNG'; i.save()