import bpy, json
FARBE=(.74,.72,.76)
W='/tmp/opencode/work/'
bpy.ops.wm.open_mainfile(filepath=W+'rig.blend')
ao=bpy.data.objects['Skelett']; d=json.load(open(W+'stoff.json')); n=d['nu']
F=[(i*n+k,i*n+k+1,(i+1)*n+k+1,(i+1)*n+k) for i in range(d['na']-1) for k in range(n-1)]
me=bpy.data.meshes.new('Innenstoff'); me.from_pydata(d['v'],[],F); me.update()
ob=bpy.data.objects.new('Innenstoff',me); bpy.context.scene.collection.objects.link(ob)
mat=bpy.data.materials.new('Innenstoff'); mat.use_nodes=True
pr=next(x for x in mat.node_tree.nodes if x.type=='BSDF_PRINCIPLED'); pr.inputs['Base Color'].default_value=(*FARBE,1); pr.inputs['Roughness'].default_value=.9
mat.diffuse_color=(*FARBE,1); me.materials.append(mat)
R=bpy.data.objects['Ritterin'].data
# punktgenau in die Koerpertextur malen
import numpy as np
def srgb(v): return 12.92*v if v<.0031308 else 1.055*v**(1/2.4)-.055
img=next(i for i in bpy.data.images if i.name.startswith('Color')); w,h=img.size
px=np.empty(w*h*4,np.float32); img.pixels.foreach_get(px); px=px.reshape(h,w,4); uvl=R.uv_layers[0].data; F0=[srgb(v) for v in FARBE]; cnt=0
for fi,P in d['f']:
    po=R.polygons[fi]; uv=np.array([uvl[l].uv[:] for l in po.loop_indices])*[w,h]-.5; P=np.array(P)
    lo=np.floor(uv.min(0)-1).astype(int); hi=np.ceil(uv.max(0)+1).astype(int)
    if (hi-lo).max()>200: continue
    X,Y=np.meshgrid(np.arange(lo[0],hi[0]+1),np.arange(lo[1],hi[1]+1)); a,b,c=uv; e1=b-a; e2=c-a; D=e1[0]*e2[1]-e1[1]*e2[0]
    if abs(D)<1e-6: continue
    u=((X-a[0])*e2[1]-(Y-a[1])*e2[0])/D; v=(e1[0]*(Y-a[1])-e1[1]*(X-a[0]))/D; t=1-u-v
    m_=1.0/np.sqrt(abs(D)); ins=(u>-m_)&(v>-m_)&(t>-m_)
    q=P[0]*t[...,None]+P[1]*u[...,None]+P[2]*v[...,None]; ax=np.abs(q[...,0])
    lim=np.where(q[...,1]<0,-.072+2.4*ax,-.095+.9*ax); k=np.clip((q[...,2]-lim)/.0015+.5,0,1)*ins
    k*=(q[...,2]<.06); Yi=Y%h; Xi=X%w
    for ch in range(3): px[Yi,Xi,ch]=px[Yi,Xi,ch]*(1-k)+F0[ch]*k
    cnt+=int((k>.5).sum())
img.pixels.foreach_set(px.ravel()); img.update(); img.pack(); print('PIXEL',cnt)
for p in me.polygons: p.use_smooth=True
ob.vertex_groups.new(name='hips').add(list(range(len(me.vertices))),1.0,'REPLACE')
ob.parent=ao; ob.modifiers.new('Skelett','ARMATURE').object=ao
bpy.ops.wm.save_as_mainfile(filepath=W+'liner.blend'); print('STOFF',len(me.vertices))