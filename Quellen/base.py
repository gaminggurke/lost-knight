import bpy, sys, numpy as np
from mathutils import Matrix, Vector
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=sys.argv[-1])
sc=bpy.context.scene
o=[x for x in sc.objects if x.type=='MESH'][0]
for x in list(sc.objects):
    if x is not o: bpy.data.objects.remove(x)
bpy.context.view_layer.objects.active=o; o.select_set(True)
S=1.75
T=Matrix.Translation((0,0,0.5*S))@Matrix.Scale(S,4)@Matrix.Rotation(-np.pi/2,4,'Z')
o.data.transform(T@o.matrix_world); o.matrix_world=Matrix(); o.rotation_mode='XYZ'
o.name='Ritterin'; o.data.name='Ritterin'
bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.mesh.remove_doubles(threshold=1e-6); bpy.ops.object.mode_set(mode='OBJECT')
m=o.modifiers.new('d','DECIMATE'); m.ratio=330000/len(o.data.polygons); bpy.ops.object.modifier_apply(modifier='d')
print("TRIS",len(o.data.polygons),"V",len(o.data.vertices))
bpy.ops.wm.save_as_mainfile(filepath='/tmp/opencode/work/base.blend')
sc.render.image_settings.file_format='PNG'
sc.render.engine='BLENDER_WORKBENCH'; sh=sc.display.shading; sh.color_type='TEXTURE'; sh.light='STUDIO'
sc.view_settings.view_transform='Standard'
sc.world=bpy.data.worlds.new('w'); sc.world.color=(.35,.35,.4)
cam=bpy.data.cameras.new('c'); co=bpy.data.objects.new('c',cam); sc.collection.objects.link(co); sc.camera=co; cam.type='ORTHO'
sc.render.resolution_x=sc.render.resolution_y=1000
def shot(n,d,c,s,cs=0.01):
    c=Vector(c); co.location=c+Vector(d)*5; co.rotation_euler=(-Vector(d)).to_track_quat('-Z','Y').to_euler(); cam.ortho_scale=s; cam.clip_start=cs; cam.clip_end=20
    sc.render.filepath='/tmp/opencode/work/'+n; bpy.ops.render.render(write_still=True)
shot('v_back',(0,1,0),(0,0,.9),2)
shot('v_legs',(0,-1,0),(0,0,.45),1)
shot('v_legsR',(-1,0,0),(0,0,.45),1)
shot('v_legsL_cut',(1,0,0),(0,0,.45),1,4.78)
shot('v_top',(0,0,1),(0,0,1),1.2)
shot('v_under',(0,0,-1),(0,0,1),1.2)