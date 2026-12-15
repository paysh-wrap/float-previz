# human motion: smooth keys, add breathing/sway noise on spine/chest/neck/head
import bpy,random
random.seed(11); n=0
for o in bpy.data.objects:
    if o.type!='ARMATURE' or not o.animation_data or not o.animation_data.action: continue
    a=o.animation_data.action
    fcs=list(a.fcurves) if hasattr(a,'fcurves') else [fc for l in a.layers for s in l.strips for cb in s.channelbags for fc in cb.fcurves]
    for fc in fcs:
        if 'pose.bones' not in fc.data_path: continue
        for k in fc.keyframe_points:
            if k.interpolation=='LINEAR': k.interpolation='BEZIER'; k.handle_left_type=k.handle_right_type='AUTO_CLAMPED'
        if fc.data_path.split('"')[1] in('spine','chest','neck','head','hips') and 'rotation' in fc.data_path and fc.array_index>0:
            m=fc.modifiers.new('NOISE'); m.scale=random.uniform(30,50); m.strength=0.04; m.phase=random.uniform(0,100); n+=1
print("INFO human noise",n)
