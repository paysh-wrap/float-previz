import bpy,math,os
S=bpy.context.scene; H=bpy.data.objects['HERO']; A=bpy.data.objects['COSTAR_A']; B=bpy.data.objects['COSTAR_B']
def kb(o,bone,f,rot):
    pb=o.pose.bones[bone]; S.frame_set(f); pb.rotation_euler=rot; pb.keyframe_insert('rotation_euler',frame=f)
def hold(o,bone,f0,f1):  # protect pose outside a block
    for f in (f0,f1):
        S.frame_set(f); o.pose.bones[bone].keyframe_insert('rotation_euler',frame=f)
def clear(o,bones,a,b):
    ad=o.animation_data.action
    fcs=list(ad.fcurves) if hasattr(ad,"fcurves") else [fc for l in ad.layers for s in l.strips for cb in s.channelbags for fc in cb.fcurves]
    for fc in fcs:
        if any('"%s"'%n in fc.data_path for n in bones) and "rotation" in fc.data_path:
            for k in [k for k in fc.keyframe_points if a<=k.co[0]<=b][::-1]: fc.keyframe_points.remove(k)
def block(o,bones,f0,f1):
    clear(o,bones,f0-2,f1+2)
    for b in bones: hold(o,b,f0-3,f1+3)
# waterfall "rock": head nods on the beat (8-frame pulse)
block(H,['head'],124,171)
for f in range(124,172,8): kb(H,'head',f,(0.25,0,0)); kb(H,'head',f+4,(-0.1,0,0))
# "talk to God": look up, palms together
block(H,['head','upper_arm.L','upper_arm.R','forearm.L','forearm.R'],210,262)
for f in (214,258):
    kb(H,'head',f,(-0.55,0,0)); kb(H,'upper_arm.L',f,(1.1,0,0.45)); kb(H,'upper_arm.R',f,(1.1,0,-0.45))
    kb(H,'forearm.L',f,(1.3,0,-0.5)); kb(H,'forearm.R',f,(1.3,0,0.5))
# "tantric with your mind": heads lean in until foreheads nearly touch
for o,s in ((H,1),(A,-1)):
    block(o,["spine"],318,343)
    kb(o,'spine',320,(0.3,0,0)); kb(o,'spine',340,(0.45,0,0))
# "physicals just one side": palm up to the mirror
block(H,['upper_arm.R','forearm.R'],381,429)
for f in (388,425): kb(H,'upper_arm.R',f,(1.45,0,-0.1)); kb(H,'forearm.R',f,(0.15,0,0))
# "no chicken": head shake + hand wave-off
block(H,['head','upper_arm.L','forearm.L'],444,514)
for i,f in enumerate(range(450,512,5)): kb(H,'head',f,(0,0,0.35*(1 if i%2 else -1)))
for i,f in enumerate(range(452,512,6)):
    kb(H,'upper_arm.L',f,(1.2,0,0.3)); kb(H,'forearm.L',f,(0.4,0,0.5*(1 if i%2 else -1)))
# "image past your eyes": shades slide down the nose to show the eyes
sh=[c for c in H.children if c.material_slots and c.material_slots[0].name in('shade_lens','shade_frame')]
for c in sh:
    S.frame_set(540); c.keyframe_insert('location',frame=540)
    z=c.location.copy(); c.location.z-=0.035; c.location.y-=0.01; c.keyframe_insert('location',frame=556)
    c.keyframe_insert('location',frame=596); c.location=z; c.keyframe_insert('location',frame=603)
bpy.ops.wm.save_mainfile()
print("INFO ok")
