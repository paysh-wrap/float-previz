import bpy,math,os
from mathutils import Vector
S=bpy.context.scene; F0,F1=293,378
h=bpy.data.objects['HERO']; a=bpy.data.objects['COSTAR_A']; cam=bpy.data.objects['CAM_05']
legs={'thigh.L':(1.5,0,0.6),'shin.L':(-2.4,0,-0.5),'thigh.R':(1.5,0,-0.6),'shin.R':(-2.4,0,0.5),'foot.L':(0.6,0,0),'foot.R':(0.6,0,0)}
def keep(o,f):  # key current state at boundary so outside range is untouched
    S.frame_set(f); o.keyframe_insert('location',frame=f); o.keyframe_insert('rotation_euler',frame=f)
    for b in o.pose.bones: b.keyframe_insert('rotation_euler',frame=f)
for o in (h,a): keep(o,F0-1); keep(o,F1+1)
S.frame_set(F0+20); mid=(h.matrix_world.translation+a.matrix_world.translation)/2; mid.z=0
tocam=(cam.matrix_world.translation-mid); tocam.z=0; tocam.normalize()
side=Vector((1,0,0))   # they face each other along X
gap=0.42
def yaw(v): return math.atan2(-v.x, v.y)  # armature forward = local +Y? derive from data: HERO yaw 1.57 faces +X
def face(d): return math.atan2(d.y,d.x)-math.pi/2+math.pi  # hero: d=(1,0)->1.57
spots={h:(mid-side*gap, side, -0.53-0.99), a:(mid+side*gap, -side, -0.53-0.92)}
for f in range(F0,F1+1,6):
    for o,(p,d,z) in spots.items():
        dd=(d*0.75+tocam*0.65).normalized()
        o.location=(p.x,p.y,z); o.rotation_euler=(0,0,face(dd))
        o.keyframe_insert('location',frame=f); o.keyframe_insert('rotation_euler',frame=f)
        for n,r in legs.items():
            pb=o.pose.bones[n]; pb.rotation_euler=r; pb.keyframe_insert('rotation_euler',frame=f)
        t=(f-F0)/24
        sp=o.pose.bones['spine']; sp.rotation_euler=(0.12+0.04*math.sin(t*2.1),0,0.05*math.sin(t*1.3)); sp.keyframe_insert('rotation_euler',frame=f)
        hd=o.pose.bones['head']; look=0.25*math.sin(t*0.9+(0 if o==h else 1.5))
        hd.rotation_euler=(0.1,0,look); hd.keyframe_insert('rotation_euler',frame=f)
for o in (h,a):
    ad=o.animation_data.action
    fcs=list(ad.fcurves) if hasattr(ad,'fcurves') else [fc for l in ad.layers for s in l.strips for cb in s.channelbags for fc in cb.fcurves]
    for fc in fcs:
        for k in fc.keyframe_points:
            if F0-1<=k.co[0]<=F1+1: k.interpolation='BEZIER'
bpy.ops.wm.save_mainfile()
# preview
cd=bpy.data.cameras.new('tp'); c=bpy.data.objects.new('tp',cd); S.collection.objects.link(c)
c.location=mid+tocam*3.2+Vector((0,0,0.5)); t=c.constraints.new('TRACK_TO'); t.target=h; t.track_axis='TRACK_NEGATIVE_Z'; t.up_axis='UP_Y'; cd.lens=30
for m in S.timeline_markers:
    if m.camera: m.camera=c
S.camera=c; S.render.engine='BLENDER_WORKBENCH'; S.render.resolution_percentage=40
for f in (300,340):
    S.frame_set(f); S.render.filepath=os.path.join(os.environ['TEMP'],'sv_%d.png'%f); bpy.ops.render.render(write_still=True)
print("INFO ok")
