# Skin-modifier humans driven by a simple armature. Each skeleton vertex follows one bone rigidly.
import bpy, bmesh, math
from mathutils import Vector

# joint: (pos, radius)   pos for a 1.83 m male; scaled per character
J = {
 "pelvis":(0,0,0.98,0.13), "spine":(0,0,1.18,0.115), "chest":(0,0,1.36,0.135), "neck":(0,0,1.55,0.055), "head":(0,0,1.62,0.05),
 "shoulder.L":(0.19,0,1.47,0.06), "elbow.L":(0.24,0.02,1.18,0.045), "wrist.L":(0.27,0,0.94,0.035), "hand.L":(0.28,-0.01,0.84,0.04), "fing.L":(0.285,-0.01,0.76,0.025),
 "shoulder.R":(-0.19,0,1.47,0.06), "elbow.R":(-0.24,0.02,1.18,0.045), "wrist.R":(-0.27,0,0.94,0.035), "hand.R":(-0.28,-0.01,0.84,0.04), "fing.R":(-0.285,-0.01,0.76,0.025),
 "hip.L":(0.1,0,0.92,0.085), "knee.L":(0.11,0,0.5,0.055), "ankle.L":(0.11,0.02,0.08,0.04), "toe.L":(0.11,-0.13,0.03,0.035),
 "hip.R":(-0.1,0,0.92,0.085), "knee.R":(-0.11,0,0.5,0.055), "ankle.R":(-0.11,0.02,0.08,0.04), "toe.R":(-0.11,-0.13,0.03,0.035),
}
# edges: (a, b, bone that moves b)
E = [("pelvis","spine","spine"),("spine","chest","chest"),("chest","neck","neck"),("neck","head","head"),
     ("chest","shoulder.L","clav.L"),("shoulder.L","elbow.L","upper_arm.L"),("elbow.L","wrist.L","forearm.L"),("wrist.L","hand.L","hand.L"),("hand.L","fing.L","hand.L"),
     ("chest","shoulder.R","clav.R"),("shoulder.R","elbow.R","upper_arm.R"),("elbow.R","wrist.R","forearm.R"),("wrist.R","hand.R","hand.R"),("hand.R","fing.R","hand.R"),
     ("pelvis","hip.L","pelvis"),("hip.L","knee.L","thigh.L"),("knee.L","ankle.L","shin.L"),("ankle.L","toe.L","foot.L"),
     ("pelvis","hip.R","pelvis"),("hip.R","knee.R","thigh.R"),("knee.R","ankle.R","shin.R"),("ankle.R","toe.R","foot.R")]
# bones: name -> (head joint, tail joint, parent)
B = {"pelvis":("pelvis","spine",None),"spine":("pelvis","spine","pelvis"),"chest":("spine","chest","spine"),"neck":("chest","neck","chest"),"head":("neck","head","neck"),
     "clav.L":("chest","shoulder.L","chest"),"upper_arm.L":("shoulder.L","elbow.L","clav.L"),"forearm.L":("elbow.L","wrist.L","upper_arm.L"),"hand.L":("wrist.L","fing.L","forearm.L"),
     "clav.R":("chest","shoulder.R","chest"),"upper_arm.R":("shoulder.R","elbow.R","clav.R"),"forearm.R":("elbow.R","wrist.R","upper_arm.R"),"hand.R":("wrist.R","fing.R","forearm.R"),
     "thigh.L":("hip.L","knee.L","pelvis"),"shin.L":("knee.L","ankle.L","thigh.L"),"foot.L":("ankle.L","toe.L","shin.L"),
     "thigh.R":("hip.R","knee.R","pelvis"),"shin.R":("knee.R","ankle.R","thigh.R"),"foot.R":("ankle.R","toe.R","shin.R")}
OWNER = {"pelvis":"pelvis"}
for a, b, bone in E: OWNER.setdefault(b, bone)

def _P(j, s, fem):
    x, y, z, r = J[j]
    if fem:
        if j in ("chest",): r *= 0.9
        if j.startswith("shoulder"): x *= 0.88
        if j in ("pelvis",) or j.startswith("hip"): x *= 1.12; r *= 1.12
    return Vector((x*s, y*s, z*s)), r*s

def build_armature(name, coll, s, fem):
    arm = bpy.data.armatures.new(name+"_rig"); ob = bpy.data.objects.new(name+"_RIG", arm); coll.objects.link(ob)
    bpy.context.view_layer.objects.active = ob; bpy.ops.object.mode_set(mode="EDIT")
    for bn, (h, t, p) in B.items():
        eb = arm.edit_bones.new(bn); eb.head = _P(h, s, fem)[0]; eb.tail = _P(t, s, fem)[0]
        if bn == "pelvis": eb.tail = eb.head + Vector((0, 0, 0.1*s))
        eb.align_roll(Vector((0, 0, 1)) if bn.startswith("foot") else Vector((0, -1, 0)))
    for bn, (h, t, p) in B.items():
        if p: arm.edit_bones[bn].parent = arm.edit_bones[p]
    bpy.ops.object.mode_set(mode="OBJECT")
    for pb in ob.pose.bones: pb.rotation_mode = "XYZ"
    return ob

def skin_mesh(name, coll, rig, s, fem, mat, joints=None, grow=0.0, extra=None, subdiv=2):
    """joints: subset of joint names (and edges between them) to skin; grow adds radius; extra: list of (name,pos,r,bone, link_to)."""
    joints = joints or list(J.keys())
    me = bpy.data.meshes.new(name); ob = bpy.data.objects.new(name, me); coll.objects.link(ob)
    bm = bmesh.new(); idx = {}
    for j in joints:
        idx[j] = bm.verts.new(_P(j, s, fem)[0])
    for a, b, _ in E:
        if a in idx and b in idx: bm.edges.new((idx[a], idx[b]))
    ex = {}
    for nm, pos, r, bone, to in (extra or []):
        v = bm.verts.new(Vector(pos)*s); ex[nm] = (v, r, bone); bm.edges.new((v, idx[to] if to in idx else ex[to][0]))
    bm.to_mesh(me); bm.free()
    sk = ob.modifiers.new("skin", "SKIN"); sk.use_smooth_shade = True
    sv = me.skin_vertices[0].data
    order = joints + [e[0] for e in (extra or [])]
    for i, nm in enumerate(order):
        r = (_P(nm, s, fem)[1] if nm in J else ex[nm][1]*s) + grow
        sv[i].radius = (r, r*0.85)
    sv[0].use_root = True
    for i, nm in enumerate(order):
        bone = OWNER.get(nm, "pelvis") if nm in J else ex[nm][2]
        vg = ob.vertex_groups.get(bone) or ob.vertex_groups.new(name=bone); vg.add([i], 1.0, "REPLACE")
    am = ob.modifiers.new("arm", "ARMATURE"); am.object = rig
    bpy.context.view_layer.objects.active = ob
    while ob.modifiers[0].name != "arm": bpy.ops.object.modifier_move_up(modifier="arm")
    sub = ob.modifiers.new("sub", "SUBSURF"); sub.levels = 1; sub.render_levels = subdiv
    me.materials.append(mat); ob.parent = rig
    return ob

def bone_parent(ob, rig, bone):
    bpy.context.view_layer.update(); mw = ob.matrix_world.copy(); ob.parent = rig; ob.parent_type = "BONE"; ob.parent_bone = bone
    bpy.context.view_layer.update(); ob.matrix_world = mw

# ---- poses: dict bone -> (x,y,z) radians. Arms hang ~A pose at rest.
POSES = {
 "rest": {},
 "T": {"upper_arm.L":(0,0,1.25),"upper_arm.R":(0,0,-1.25)},
 "palm_out_R": {"upper_arm.R":(1.3,0,-0.2),"forearm.R":(0.4,0,0),"hand.R":(-1.2,0,0)},
 "two_hand_lift": {"upper_arm.L":(1.0,0,0.4),"upper_arm.R":(1.0,0,-0.4),"forearm.L":(1.0,0,0),"forearm.R":(1.0,0,0),"hand.L":(-0.6,0,0),"hand.R":(-0.6,0,0)},
 "rap_R": {"upper_arm.R":(0.9,0,-0.35),"forearm.R":(1.3,0,0.2),"hand.R":(-0.3,0,0.3),"upper_arm.L":(0.2,0,0.15),"forearm.L":(0.4,0,0)},
 "rap_L": {"upper_arm.L":(0.9,0,0.35),"forearm.L":(1.3,0,-0.2),"hand.L":(-0.3,0,-0.3),"upper_arm.R":(0.2,0,-0.15),"forearm.R":(0.4,0,0)},
 "point_lens": {"upper_arm.R":(1.45,0,-0.1),"forearm.R":(0.15,0,0),"hand.R":(0,0,0),"upper_arm.L":(0.1,0,0.1)},
 "temple_tap": {"upper_arm.R":(1.1,0,-0.9),"forearm.R":(2.2,0,0),"hand.R":(0,0,0)},
 "waveoff": {"upper_arm.R":(0.8,0,-0.6),"forearm.R":(0.9,0,0.6),"hand.R":(0,0,-0.8)},
 "toast": {"upper_arm.R":(1.2,0,-0.3),"forearm.R":(1.2,0,0),"hand.R":(0,0,0),"upper_arm.L":(0.2,0,0.1)},
 "arms_wide": {"upper_arm.L":(0.2,0,1.0),"upper_arm.R":(0.2,0,-1.0),"forearm.L":(0.3,0,0),"forearm.R":(0.3,0,0)},
 "kneel": {"thigh.L":(1.5,0,0),"shin.L":(-1.5,0,0),"thigh.R":(-0.1,0,0),"shin.R":(-1.45,0,0),"foot.R":(0.6,0,0),"head":(-0.45,0,0),"upper_arm.R":(2.6,0,-0.2),"forearm.R":(0.2,0,0)},
 "sit_cross": {"thigh.L":(1.5,0,0.6),"thigh.R":(1.5,0,-0.6),"shin.L":(-2.4,0,-0.5),"shin.R":(-2.4,0,0.5),"upper_arm.L":(0.3,0,0.2),"upper_arm.R":(0.3,0,-0.2),"forearm.L":(0.9,0,0),"forearm.R":(0.9,0,0)},
 "sit_edge": {"thigh.L":(1.55,0,0),"thigh.R":(1.55,0,0),"shin.L":(-1.4,0,0),"shin.R":(-1.4,0,0),"upper_arm.L":(-0.3,0,0.2),"upper_arm.R":(-0.3,0,-0.2)},
 "lounge": {"thigh.L":(1.2,0,0.1),"thigh.R":(1.0,0,-0.1),"shin.L":(-0.4,0,0),"shin.R":(-0.6,0,0),"upper_arm.L":(2.6,0,0.3),"upper_arm.R":(2.6,0,-0.3),"forearm.L":(1.8,0,0),"forearm.R":(1.8,0,0)},
 "lean_shoulder": {"spine":(0,0.15,0),"head":(0,0.25,0),"upper_arm.L":(0.6,0,0.6),"forearm.L":(1.2,0,0)},
 "hair_flip": {"head":(0.5,0.3,0),"chest":(0.15,0,0),"upper_arm.R":(2.4,0,-0.5),"forearm.R":(1.5,0,0)},
 "walk_a": {"thigh.L":(0.35,0,0),"thigh.R":(-0.3,0,0),"shin.R":(-0.4,0,0),"upper_arm.L":(-0.25,0,0.1),"upper_arm.R":(0.3,0,-0.1)},
 "walk_b": {"thigh.R":(0.35,0,0),"thigh.L":(-0.3,0,0),"shin.L":(-0.4,0,0),"upper_arm.R":(-0.25,0,-0.1),"upper_arm.L":(0.3,0,0.1)},
}

def pose(rig, f, name, extra=None, clear=True):
    p = dict(POSES[name]); p.update(extra or {})
    for pb in rig.pose.bones:
        if pb.name in p or clear:
            pb.rotation_euler = p.get(pb.name, (0,0,0)); pb.keyframe_insert("rotation_euler", frame=f)


