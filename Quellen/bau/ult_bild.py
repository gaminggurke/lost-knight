import bpy, math, sys
from mathutils import Vector
T='/var/home/cornichon/Downloads/minigame/Quellen/bau/'
bpy.ops.wm.open_mainfile(filepath=T+'work/ult_entwurf.blend'); sc=bpy.context.scene; ao=bpy.data.objects['Skelett']
for x in bpy.data.objects:
    if x.type=='MESH': x.hide_render=(x.name not in('Ritterin','HandL')) if sys.argv[-1]=='alt' else x.name in('Ritterin','Schild','FaustL')
for t in ao.animation_data.nla_tracks: t.mute=t.name!=('ult' if sys.argv[-1]=='ult' else 'idle')
sc.frame_set(200 if sys.argv[-1]=='ult' else 0)
sc.render.engine='CYCLES'; sc.cycles.device='CPU'; sc.cycles.samples=40; sc.cycles.use_denoising=True; sc.view_settings.view_transform='Standard'
w=bpy.data.worlds.new('w'); nt=w.node_tree; nt.nodes.clear(); bg=nt.nodes.new('ShaderNodeBackground'); ou=nt.nodes.new('ShaderNodeOutputWorld'); nt.links.new(bg.outputs[0],ou.inputs[0]); bg.inputs[0].default_value=(.33,.36,.40,1); bg.inputs[1].default_value=.75; sc.world=w
for loc,e,c in (((-2.2,-3,3),170,(1,.95,.88)),((3,-2,2),60,(.8,.88,1)),((0,3.5,3),170,(1,1,1))):
    l=bpy.data.lights.new('l','AREA'); l.energy=e; l.size=1.5; l.color=c; q=bpy.data.objects.new('l',l); sc.collection.objects.link(q); q.location=loc; q.rotation_euler=(Vector((0,0,1))-Vector(loc)).to_track_quat('-Z','Y').to_euler()
cam=bpy.data.cameras.new('c'); cc=bpy.data.objects.new('c',cam); sc.collection.objects.link(cc); sc.camera=cc; cam.lens=78; sc.render.resolution_x=620; sc.render.resolution_y=900; sc.render.image_settings.file_format='PNG'
for i,a in enumerate((-.25,.9,math.pi-.3)):
    d=Vector((math.sin(a),-math.cos(a),.06)); cc.location=Vector((.02,0,.93+(.25 if sys.argv[-1]=='ult' else 0)))+d*(5.4 if sys.argv[-1]=='ult' else 4.3); cc.rotation_euler=(-d).to_track_quat('-Z','Y').to_euler(); sc.render.filepath=T+'work/%s_%d.png'%('a' if sys.argv[-1]=='alt' else 'u',i); bpy.ops.render.render(write_still=True)