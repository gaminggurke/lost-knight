import bpy, bmesh, numpy as np, math
from mathutils import Vector
T='/var/home/cornichon/Downloads/minigame/Quellen/bau/'
bpy.ops.wm.open_mainfile(filepath=T+'work/ritterin_anim.blend')
o=bpy.data.objects['Ritterin']; ao=bpy.data.objects['Skelett']; sc=bpy.context.scene
nm={g.index:g.name for g in o.vertex_groups}; me=o.data
sc.render.engine='BLENDER_WORKBENCH'; sh=sc.display.shading; sh.color_type='TEXTURE'; sh.light='STUDIO'; sh.show_backface_culling=True; sc.view_settings.view_transform='Standard'; sc.render.image_settings.file_format='PNG'
sh.background_type='VIEWPORT'; sh.background_color=(1,0,1); cam=bpy.data.cameras.new('c'); cc=bpy.data.objects.new('c',cam); sc.collection.objects.link(cc); sc.camera=cc; cam.type='ORTHO'; sc.render.resolution_x=sc.render.resolution_y=660
for x in bpy.data.objects:
    if x.type=='MESH' and x.name!='Ritterin': x.hide_render=True

sc.render.resolution_x=sc.render.resolution_y=400
def bild(p):
    sc.render.filepath=T+'work/tmp.png'; bpy.ops.render.render(write_still=True); i=bpy.data.images.load(T+'work/tmp.png'); a=np.empty(400*400*4,np.float32); i.pixels.foreach_get(a); bpy.data.images.remove(i); return a.reshape(400,400,4)
E=[]
for n,f in (('idle',0),('walk',30),('walk',60),('run',20),('run',35),('run',50),('attack1',42),('attack3',52),('air',10),('fly',10)):
    for t in ao.animation_data.nla_tracks: t.mute=t.name!=n
    sc.frame_set(f); hp=(ao.matrix_world@ao.pose.bones['thighR'].head+ao.matrix_world@ao.pose.bones['thighL'].head)/2
    for k in range(10):
        for el in (-.05,.35):
            a=2*math.pi*k/10; d=Vector((math.sin(a),-math.cos(a),el)).normalized(); cam.ortho_scale=.5; cc.location=Vector((hp.x,hp.y,hp.z-.13))+d; cc.rotation_euler=(-d).to_track_quat('-Z','Y').to_euler()
            sh.show_backface_culling=True; A=bild(0); sh.show_backface_culling=False; B=bild(0); D=abs(A-B)[...,:3].max(2)>.12
            # nur Flecken, keine einzelnen Randpunkte
            G=D[1:-1,1:-1]&D[:-2,1:-1]&D[2:,1:-1]&D[1:-1,:-2]&D[1:-1,2:]; E.append((int(G.sum()),n,f,k,el,A,D))
E.sort(key=lambda x:-x[0]); print('SUCHE',[(e[:5]) for e in E[:24]]); print('SUCHE Summe',sum(e[0] for e in E),'Ansichten',len(E))
for i,e in enumerate(E[:15]):
    A=e[5].copy(); D=e[6]; A[D]=(0,1,0,1); im=bpy.data.images.new('x%d'%i,400,400); im.pixels.foreach_set(A.ravel()); im.filepath_raw=T+'work/j_%d.png'%i; im.file_format='PNG'; im.save()
