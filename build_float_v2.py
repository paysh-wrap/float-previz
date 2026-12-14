# Float previz builder. Run: blender -b -P build_float.py -- full|seedance
import bpy, math, sys, random
from mathutils import Vector

MODE = sys.argv[sys.argv.index("--") + 1] if "--" in sys.argv else "full"
SEED = MODE == "seedance"
OUT = bpy.path.abspath("//") or "C:/Users/plati/Documents/Float_Previz/"
OUT = "C:/Users/plati/Documents/Float_Previz/"
random.seed(7)

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.name = "FLOAT_" + MODE.upper()
sc.render.resolution_x, sc.render.resolution_y = 1080, 1920
sc.render.fps = 24
sc.frame_start, sc.frame_end = 0, 695
try:
    sc.render.engine = "BLENDER_EEVEE_NEXT"
except Exception:
    sc.render.engine = "BLENDER_EEVEE"
ee = sc.eevee
for a, v in (("use_raytracing", True), ("use_shadows", True), ("use_volumetric_shadows", True)):
    if hasattr(ee, a): setattr(ee, a, v)
sc.render.use_motion_blur = True
sc.render.motion_blur_shutter = 0.5
try:
    sc.view_settings.view_transform = "AgX"
    sc.view_settings.look = "AgX - Punchy" if not SEED else "AgX - Medium High Contrast"
except Exception:
    pass

# ---------- markers ----------
MK = [(0,"HOOK1"),(34,"L1_float"),(48,"BEAT"),(122,"L2_waterfall"),(132,"BEAT"),(189,"HOLD_ON_1"),
      (209,"L4_God"),(218,"BEAT"),(272,"HOLD_ON_2"),(293,"L6_mind"),(302,"BEAT"),(359,"HOLD_ON_3"),
      (379,"L8_physical"),(391,"BEAT"),(442,"L9_chicken"),(478,"BEAT"),(528,"L10_image"),(562,"BEAT"),
      (614,"L11_bun"),(646,"BEAT"),(680,"LOOP_MATCH"),(695,"END")]
for f, n in MK:
    sc.timeline_markers.new(n, frame=f)

# ---------- materials ----------
VITAL = set()
def mat(name, col, rough=0.5, metal=0.0, emit=0.0, alpha=1.0, trans=0.0, vital=False, sss=0.0):
    m = bpy.data.materials.get(name)
    if m: return m
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    if SEED and not vital:
        g = sum(col[:3]) / 3 * 0.8 + 0.12
        col = (g, g, g); emit = emit * 0.4
    b.inputs["Base Color"].default_value = (*col[:3], 1)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    if trans and "Transmission Weight" in b.inputs: b.inputs["Transmission Weight"].default_value = trans
    if sss and not SEED and "Subsurface Weight" in b.inputs: b.inputs["Subsurface Weight"].default_value = sss
    if emit:
        b.inputs["Emission Color"].default_value = (*col[:3], 1)
        b.inputs["Emission Strength"].default_value = emit
    if alpha < 1:
        b.inputs["Alpha"].default_value = alpha
    if not SEED:  # add procedural bump detail in full version
        nt = m.node_tree; n = nt.nodes.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = 60
        bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.08
        nt.links.new(n.outputs["Fac"], bp.inputs["Height"]); nt.links.new(bp.outputs["Normal"], b.inputs["Normal"])
    return m

M = {
 "tile": mat("tile", (0.85,0.9,0.92), 0.25), "tileblue": mat("tile_blue", (0.1,0.45,0.75), 0.2),
 "water": mat("water", (0.15,0.65,0.8), 0.02, trans=0.85, vital=True),
 "conc": mat("concrete", (0.7,0.68,0.64), 0.8), "grey": mat("clay", (0.5,0.5,0.5), 0.7),
 "bldg": mat("building", (0.55,0.58,0.62), 0.6), "glass": mat("glass_bldg", (0.4,0.6,0.75), 0.1, 0.6),
 "skin": mat("skin_hero", (0.28,0.16,0.1), 0.45, sss=0.15),
 "skinA": mat("skin_A", (0.45,0.28,0.18), 0.45, sss=0.15), "skinB": mat("skin_B", (0.3,0.18,0.11), 0.45, sss=0.15),
 "hair": mat("hair", (0.03,0.02,0.02), 0.6),
 "durag": mat("durag", (0.01,0.01,0.012), 0.2, vital=True), "frame": mat("shade_frame", (0.95,0.95,0.95), 0.3, vital=True),
 "lens": mat("shade_lens", (1.0,0.82,0.05), 0.05, emit=0.3, vital=True), "tank": mat("tank_sage", (0.55,0.65,0.5), 0.8, vital=True),
 "shorts": mat("shorts", (0.02,0.02,0.02), 0.7, vital=True), "silver": mat("silver", (0.85,0.85,0.88), 0.2, 1.0, vital=True),
 "gold": mat("gold", (1.0,0.75,0.3), 0.2, 1.0, vital=True), "slides": mat("slides", (0.95,0.95,0.95), 0.5, vital=True),
 "red": mat("swim_red", (0.75,0.03,0.05), 0.5, vital=True), "print": mat("swim_print", (0.1,0.25,0.8), 0.5, vital=True),
 "shell": mat("shell", (0.95,0.9,0.8), 0.4, vital=True), "flute": mat("flute", (1.0,0.7,0.25), 0.05, trans=0.6, vital=True),
 "bun": mat("cinnamon_bun", (0.8,0.5,0.25), 0.6, vital=True), "icing": mat("icing", (0.97,0.95,0.9), 0.3, vital=True),
 "umb": mat("umbrella", (0.9,0.3,0.2), 0.6), "wood": mat("wood", (0.45,0.3,0.18), 0.7),
 "chrome": mat("chrome", (0.9,0.9,0.9), 0.1, 1.0), "mirror": mat("mirror", (0.95,0.95,0.95), 0.0, 1.0),
 "neonC": mat("neon_cyan", (0.0,0.9,1.0), 0.3, emit=8), "neonR": mat("neon_red", (1.0,0.05,0.1), 0.3, emit=8),
 "bulb": mat("bulb", (1.0,0.85,0.5), 0.3, emit=12), "fire": mat("fire", (1.0,0.4,0.05), 0.3, emit=20),
 "candle": mat("candle", (1.0,0.7,0.3), 0.3, emit=15), "chicken": mat("chicken", (0.7,0.4,0.15), 0.6),
 "ring": mat("ring_float", (1.0,0.3,0.4), 0.4), "leaf": mat("leaf", (0.2,0.45,0.15), 0.7),
 "black": mat("billboard_black", (0.02,0.02,0.02), 0.6), "steel": mat("steel", (0.4,0.4,0.42), 0.4, 0.8),
 "stencil": mat("stencil", (0.95,0.1,0.1), 0.6), "moon": mat("moon", (0.9,0.9,1.0), 0.5, emit=4),
 "violet": mat("mind_ring", (0.6,0.2,1.0), 0.3, emit=6),
}

# ---------- helpers ----------
def coll(name):
    c = bpy.data.collections.new(name); sc.collection.children.link(c); return c
CUR = [sc.collection]
def link(o):
    for c in o.users_collection: c.objects.unlink(o)
    CUR[0].objects.link(o); return o
def prim(kind, loc=(0,0,0), scale=(1,1,1), rot=(0,0,0), m=None, name=None, sub=0, **kw):
    getattr(bpy.ops.mesh, "primitive_%s_add" % kind)(location=loc, rotation=rot, **kw)
    o = bpy.context.active_object; o.scale = scale
    if name: o.name = name
    if m: o.data.materials.append(m)
    if sub:
        md = o.modifiers.new("sub", "SUBSURF"); md.levels = sub; md.render_levels = sub
        bpy.ops.object.shade_smooth()
    return link(o)
def text(s, loc, size=1, m=None, rot=(math.pi/2,0,0)):
    bpy.ops.object.text_add(location=loc, rotation=rot); o = bpy.context.active_object
    o.data.body = s; o.data.size = size; o.data.align_x = "CENTER"; o.data.extrude = 0.02
    if m: o.data.materials.append(m)
    return link(o)
def key(o, attr, f, v):
    setattr(o, attr, v); o.keyframe_insert(attr, frame=f)
def vis(objs, f0, f1):
    """show only in frames f0..f1"""
    for o in objs:
        for f, h in ((f0-1, True), (f0, False), (f1+1, True)):
            if f < 0: continue
            o.hide_render = h; o.hide_viewport = h
            o.keyframe_insert("hide_render", frame=f); o.keyframe_insert("hide_viewport", frame=f)
        for fc in (o.animation_data.action.fcurves if hasattr(o.animation_data.action, "fcurves") else []):
            for k in fc.keyframe_points: k.interpolation = "CONSTANT"
def all_in(c):
    return list(c.all_objects)

def limb(p0, p1, r, m, sub=1):
    p0, p1 = Vector(p0), Vector(p1); d = p1 - p0
    o = prim("cylinder", loc=(p0+p1)/2, m=m, vertices=10, radius=r, depth=d.length, sub=sub)
    o.rotation_mode = "QUATERNION"; o.rotation_quaternion = d.to_track_quat("Z", "Y")
    return o
def rig_fcurves(o, pose=False):
    ad = o.animation_data
    if not ad or not ad.action: return []
    act = ad.action
    if hasattr(act, "fcurves") and len(act.fcurves): return list(act.fcurves)
    out = []
    for layer in getattr(act, "layers", []):
        for st in layer.strips:
            for cb in st.channelbags: out += list(cb.fcurves)
    return out
# ---------- characters (v2: skin-modifier bodies on armatures) ----------
sys.path.insert(0, "C:/Users/plati/Documents/Float_Previz")
import importlib, rig; importlib.reload(rig)

def person(name, h, skin, kind):
    s = h / 1.83; fem = kind != "hero"; col = CUR[0]
    R = rig.build_armature(name, col, s, fem); R.name = name
    body = rig.skin_mesh(name+"_body", col, R, s, fem, skin)
    hj = rig._P("head", s, fem)[0]
    def onb(o, bone="head"): link(o); rig.bone_parent(o, R, bone); return o
    head = onb(prim("uv_sphere", hj+Vector((0,-0.01*s,0.1*s)), (0.1*s,0.115*s,0.125*s), m=skin, sub=2, segments=24, ring_count=12, name=name+"_head"))
    jaw = onb(prim("uv_sphere", hj+Vector((0,-0.035*s,0.03*s)), (0.075*s,0.08*s,0.045*s), m=skin, sub=2, segments=16, ring_count=8, name=name+"_jaw"))
    for sx in (-1,1):  # hands as soft mittens with thumbs
        hp = rig._P("hand.L" if sx>0 else "hand.R", s, fem)[0]
        onb(prim("uv_sphere", hp+Vector((0,-0.01*s,-0.03*s)), (0.03*s,0.045*s,0.06*s), m=skin, sub=1, segments=12, ring_count=8), "hand.L" if sx>0 else "hand.R")
        onb(prim("uv_sphere", hp+Vector((-0.02*s*sx,-0.04*s,0.0)), (0.015*s,0.015*s,0.035*s), m=skin, sub=1, segments=8, ring_count=6), "hand.L" if sx>0 else "hand.R")
    T = lambda j: rig._P(j, s, fem)[0]/s
    if kind == "hero":
        rig.skin_mesh(name+"_tank", col, R, s, fem, M["tank"], ["pelvis","spine","chest","shoulder.L","shoulder.R"], grow=0.014*s)
        rig.skin_mesh(name+"_shorts", col, R, s, fem, M["shorts"], ["pelvis","hip.L","hip.R"], grow=0.02*s,
                      extra=[("mtL",T("hip.L")*0.4+T("knee.L")*0.6,0.07,"thigh.L","hip.L"),("mtR",T("hip.R")*0.4+T("knee.R")*0.6,0.07,"thigh.R","hip.R")])
        onb(prim("uv_sphere", hj+Vector((0,0.0,0.15*s)), (0.108*s,0.124*s,0.1*s), m=M["durag"], sub=2, segments=16, ring_count=8))
        for t in (-0.03, 0.03): onb(prim("cube", hj+Vector((t*s,0.14*s,0.0)), (0.025*s,0.01*s,0.14*s), m=M["durag"], sub=1))
        for sx in (-1,1):
            onb(prim("cube", hj+Vector((0.048*s*sx,-0.118*s,0.12*s)), (0.04*s,0.006*s,0.026*s), m=M["lens"], sub=1))
            onb(prim("cube", hj+Vector((0.048*s*sx,-0.121*s,0.12*s)), (0.046*s,0.004*s,0.032*s), m=M["frame"], sub=1))
            onb(prim("cube", hj+Vector((0.1*s*sx,-0.06*s,0.125*s)), (0.004*s,0.06*s,0.006*s), m=M["frame"]))
        onb(prim("cylinder", T("chest")*s+Vector((0,-0.15*s,0.0)), (0.025*s,0.004*s,0.025*s), rot=(math.pi/2,0,0), m=M["silver"], vertices=16), "chest")
        for sx in (-1,1):
            ap = rig._P("ankle.L" if sx>0 else "ankle.R", s, fem)[0]
            onb(prim("cube", ap+Vector((0,-0.06*s,-0.06*s)), (0.05*s,0.12*s,0.015*s), m=M["slides"], sub=1), "foot.L" if sx>0 else "foot.R")
    elif kind == "A":
        rig.skin_mesh(name+"_suit", col, R, s, fem, M["red"], ["pelvis","spine","chest","hip.L","hip.R","shoulder.L"], grow=0.006*s)
        for i in range(22):
            a = i/22*math.tau; z = random.uniform(0.02,0.2)*s
            onb(prim("uv_sphere", hj+Vector((0.115*s*math.cos(a),0.11*s*math.sin(a)+0.025*s,z)), (0.045*s,)*3, m=M["hair"], sub=1, segments=8, ring_count=6))
        onb(prim("uv_sphere", hj+Vector((0,0.01*s,0.2*s)), (0.12*s,0.13*s,0.07*s), m=M["hair"], sub=1, segments=12, ring_count=6))
        for sx in (-1,1): onb(prim("torus", hj+Vector((0.1*s*sx,-0.01*s,0.04*s)), (0.022*s,)*3, rot=(0,math.pi/2,0), m=M["gold"], major_radius=1, minor_radius=0.15))
    else:
        rig.skin_mesh(name+"_top", col, R, s, fem, M["print"], ["chest"], grow=0.008*s)
        rig.skin_mesh(name+"_bottom", col, R, s, fem, M["print"], ["pelvis","hip.L","hip.R"], grow=0.006*s)
        for i in range(24):
            a = i/24*math.tau; x, y = 0.105*s*math.cos(a), 0.1*s*math.sin(a)+0.02*s
            o = limb(hj+Vector((x,y,0.2*s)), hj+Vector((x*1.35,y*1.3+0.03*s,-0.12*s)), 0.014*s, M["hair"], sub=0); onb(o)
        onb(prim("uv_sphere", hj+Vector((0,0.01*s,0.2*s)), (0.115*s,0.125*s,0.06*s), m=M["hair"], sub=1, segments=12, ring_count=6))
        for i in range(11):
            a = math.pi*(0.15+0.7*i/10); cp = T("neck")*s
            onb(prim("uv_sphere", cp+Vector((0.085*s*math.cos(a),-0.085*s*math.sin(a),-0.05*s*math.sin(a))), (0.013*s,0.01*s,0.016*s), m=M["shell"], segments=8, ring_count=4), "chest")
    if not SEED or kind != "hero":
        if not SEED:
            eye = mat("eye_white",(0.9,0.9,0.88),0.2); iris = mat("iris",(0.04,0.025,0.02),0.1)
            for sx in (-1,1):
                if kind != "hero":
                    onb(prim("uv_sphere", hj+Vector((0.038*s*sx,-0.105*s,0.12*s)), (0.016*s,0.008*s,0.011*s), m=eye, segments=12, ring_count=8))
                    onb(prim("uv_sphere", hj+Vector((0.038*s*sx,-0.112*s,0.12*s)), (0.008*s,0.004*s,0.008*s), m=iris, segments=8, ring_count=6))
                onb(prim("cube", hj+Vector((0.04*s*sx,-0.11*s,0.155*s)), (0.026*s,0.006*s,0.005*s), rot=(0,-0.15*sx,0), m=M["hair"], sub=1))
            onb(prim("uv_sphere", hj+Vector((0,-0.122*s,0.085*s)), (0.02*s,0.022*s,0.028*s), m=skin, sub=1, segments=10, ring_count=8))
            lipc = (0.2,0.08,0.06) if kind=="hero" else (0.45,0.1,0.12)
            onb(prim("uv_sphere", hj+Vector((0,-0.112*s,0.045*s)), (0.03*s,0.01*s,0.008*s), m=mat("lip_"+kind,lipc,0.35), sub=1, segments=12, ring_count=6))
            ll = onb(prim("uv_sphere", hj+Vector((0,-0.11*s,0.03*s)), (0.028*s,0.011*s,0.009*s), m=mat("lip_"+kind,lipc,0.35), sub=1, segments=12, ring_count=6)); bpy.context.view_layer.update(); mw = ll.matrix_world.copy(); ll.parent_type = "OBJECT"; ll.parent = jaw; bpy.context.view_layer.update(); ll.matrix_world = mw
            if kind == "hero":
                bd = onb(prim("uv_sphere", hj+Vector((0,-0.05*s,0.02*s)), (0.085*s,0.075*s,0.035*s), m=M["hair"], sub=1, segments=14, ring_count=8)); bpy.context.view_layer.update(); mw = bd.matrix_world.copy(); bd.parent_type = "OBJECT"; bd.parent = jaw; bpy.context.view_layer.update(); bd.matrix_world = mw
    return R, jaw, head

# ---------- lip sync from the vocal (amplitude per frame) ----------
LINES = [(34,105),(124,171),(189,201),(210,262),(272,286),(295,343),(359,372),(381,429),(444,514),(529,600),(616,688)]
def envelope():
    try:
        import aud, numpy as np
        snd = aud.Sound(OUT + "audio.wav"); d = snd.data(); rate = snd.specs[0]
        mono = d.mean(axis=1) if d.ndim > 1 else d
        hop = int(rate / 24); env = []
        for f in range(696):
            seg = mono[f*hop:(f+1)*hop]; env.append(float(np.sqrt((seg**2).mean())) if len(seg) else 0.0)
        env = np.array(env); sm = np.convolve(env, np.ones(12)/12, "same"); e = np.clip(env - sm*0.85, 0, None)
        return list(e / (e.max() or 1))
    except Exception as ex:
        print("envelope fallback", ex); return None
ENV = envelope()
def lipsync(jaw, head, amount):
    base = jaw.location.copy(); key(jaw, "location", 0, base)
    for f0, f1 in LINES:
        jaw.location = base; jaw.keyframe_insert("location", frame=max(0,f0-2))
        for f in range(f0, f1+1, 2):
            v = ENV[f] if ENV else (0.5 + 0.5*math.sin(f*1.7))
            jaw.location = base - Vector((0,0,amount*min(1.0, v*1.6))); jaw.keyframe_insert("location", frame=f)
        jaw.location = base; jaw.keyframe_insert("location", frame=f1+2)

# ---------- world / light ----------
w = bpy.data.worlds.new("W"); sc.world = w; w.use_nodes = True
w.node_tree.nodes["Background"].inputs[0].default_value = (0.45,0.7,0.95,1) if not SEED else (0.6,0.6,0.6,1)
w.node_tree.nodes["Background"].inputs[1].default_value = 0.45
bpy.ops.object.light_add(type="SUN", rotation=(0.7,0.2,0.6)); sun = link(bpy.context.active_object); sun.data.energy = 4
sun.data.color = (1,0.95,0.85)

# ---------- ATLANTA skyline (shared) ----------
CUR[0] = coll("ATLANTA")
def skyline(z=0, inv=False):
    sgn = -1 if inv else 1; objs = []
    objs.append(prim("cylinder",(30,80,z+sgn*36),(6,6,36),m=M["glass"],vertices=32))          # Westin
    for i in range(10): objs.append(prim("torus",(30,80,z+sgn*(4+i*7)),(6.1,6.1,6.1),m=M["bldg"],major_radius=1,minor_radius=0.02))
    objs.append(prim("cube",(-25,95,z+sgn*45),(7,7,45),m=M["bldg"]))                          # BoA
    objs.append(prim("cone",(-25,95,z+sgn*100),(7,7,10),rot=(0 if not inv else math.pi,0,0),m=M["gold"],vertices=4))
    objs.append(prim("cylinder",(-25,95,z+sgn*118),(0.4,0.4,8),m=M["gold"]))
    wh = prim("torus",(5,60,z+sgn*20),(16,16,16),rot=(math.pi/2,0,0),m=M["steel"],major_radius=1,minor_radius=0.03); objs.append(wh)
    for i in range(16):
        a = i/16*math.tau; g = prim("cube",(5+16*math.cos(a),60,z+sgn*20+16*math.sin(a)),(1,1,1),m=M["umb"]); objs.append(g)
    objs.append(prim("cylinder",(-60,110,z+sgn*10),(30,30,10),m=M["bldg"],vertices=8))         # MB stadium
    for i in range(30):
        x = random.uniform(-120,120); y = random.uniform(70,170); hh = random.uniform(10,60)
        if abs(x) < 35 and y < 100: continue
        objs.append(prim("cube",(x,y,z+sgn*hh),(random.uniform(4,9),random.uniform(4,9),hh),m=M["bldg"] if i%3 else M["glass"]))
    return objs
SKY_UP = skyline(0)
spin = prim("cube",(5,60,20),(0.1,0.1,0.1),name="wheel_spin")  # placeholder

# ---------- pool (shots 1, 9, also 7/8 backdrop) ----------
CUR[0] = coll("SET_POOL")
def pool(cx=0, cy=0):
    objs = [prim("cube",(cx,cy,-1),(6,12.5,1),m=M["tileblue"]),
            prim("plane",(cx,cy,-0.02),(6,12.5,1),m=M["water"],name="pool_water")]
    wm = objs[-1]; wm.modifiers.new("sub","SUBSURF").levels = 4
    wv = wm.modifiers.new("wave","WAVE"); wv.height = 0.03; wv.width = 1.2; wv.speed = 0.05
    for x in (-7,7): objs.append(prim("cube",(cx+x,cy,0),(1,14,0.08),m=M["conc"]))
    for y in (-13.5,13.5): objs.append(prim("cube",(cx,cy+y,0),(8,1,0.08),m=M["conc"]))
    objs.append(prim("cube",(cx,cy,-0.04),(0.15,12,0.01),m=M["tile"]))
    t = text("NO DIVING",(cx,cy-13.2,0.09),0.6,M["stencil"],rot=(0,0,0)); objs.append(t)
    for i in range(4):  # loungers + umbrellas
        y = -9 + i*6
        objs.append(prim("cube",(cx+9.5,cy+y,0.35),(0.4,1,0.08),m=M["wood"]))
        objs.append(prim("cube",(cx+9.5,cy+y+0.6,0.45),(0.38,0.3,0.04),m=M["umb"]))
        objs.append(prim("cone",(cx+11,cy+y,2.5),(1.6,1.6,0.4),m=M["umb"],vertices=12))
        objs.append(prim("cylinder",(cx+11,cy+y,1.2),(0.04,0.04,1.2),m=M["chrome"]))
    for sx in (-1,1):
        for z in (0.0,): objs.append(prim("torus",(cx+5.8*sx,cy+11,0.6),(0.3,0.3,0.6),rot=(0,math.pi/2,0),m=M["chrome"],major_radius=1,minor_radius=0.06))
    for i in range(12): objs.append(prim("uv_sphere",(cx+random.uniform(-5,5),cy+random.uniform(-11,11),0.0),(0.12,0.08,0.01),m=M["leaf"],segments=6,ring_count=3))
    for y in range(-13,14,2): objs.append(prim("cube",(cx-13,cy+y,1),(0.6,0.9,1),m=M["leaf"],sub=1))       # hedge
    for y in (-10,0,10):
        objs.append(prim("cylinder",(cx-15,cy+y,4),(0.25,0.25,4),m=M["wood"]))
        objs.append(prim("uv_sphere",(cx-15,cy+y,8.3),(2,2,0.6),m=M["leaf"],segments=8,ring_count=4))
    for i in range(10): objs.append(prim("cylinder",(cx,cy-11+i*2.4,0),(0.12,0.12,0.06),rot=(0,math.pi/2,0),m=M["ring"]))  # lane floats
    objs.append(prim("cube",(cx+8,cy-12,0.5),(0.3,0.3,0.5),m=M["black"]))  # deck speaker
    return objs
POOL = pool()

# ---------- cast, blocking and performance (v2) ----------
CUR[0] = coll("CAST")
HERO, HJAW, HHEAD = person("HERO", 1.83, M["skin"], "hero")
A, AJ, AH = person("COSTAR_A", 1.70, M["skinA"], "A")
B, BJ, BH = person("COSTAR_B", 1.72, M["skinB"], "B")
if SEED:
    flat = mat("hero_flat_grey", (0.45,0.45,0.45), 1.0)
    for o in HERO.children_recursive:
        if o.type == "MESH" and o.data.materials and o.data.materials[0] and o.data.materials[0].name == "skin_hero":
            o.data.materials[0] = flat
else:
    lipsync(HJAW, HHEAD, 0.028)
    for j in (AJ, BJ): key(j, "location", 0, j.location.copy())

FLOAT_LOC, FLOAT_ROT = (0,-0.95,0.06), (-math.pi/2,0,0)
def place(o, f, loc, rot=(0,0,0)):
    key(o, "location", f, Vector(loc)); key(o, "rotation_euler", f, Vector(rot))
def hold(o, f0, f1, loc, rot=(0,0,0)):
    place(o, f0, loc, rot); place(o, f1, loc, rot)
HIDE = (0, 300, -200)
SHOTS = [(0,33),(34,121),(122,208),(209,292),(293,378),(379,441),(442,527),(528,613),(614,695)]

# root blocking per shot
hold(HERO,0,33,FLOAT_LOC,FLOAT_ROT); hold(A,0,33,HIDE); hold(B,0,33,HIDE)
place(HERO,34,(0,0,60)); place(HERO,90,(0,0,60.2)); place(HERO,105,(0,0,61)); place(HERO,121,(0,0,61.1))
place(A,34,(-0.55,0.5,59.7),(0,0,2.6)); place(A,121,(-0.55,0.5,61.3),(0,0,4.2))
place(B,34,(0.55,0.5,59.5),(0,0,-2.6)); place(B,121,(0.55,0.5,61.1),(0,0,-1.0))
hold(HERO,122,208,(200,0.45,30.0)); hold(A,122,208,(199.15,0.1,29.55)); hold(B,122,208,(200.85,0.1,29.55))
hold(HERO,209,292,(400,0,-0.83)); hold(A,209,292,(395.6,3.2,-0.4),(0,0,0.5)); hold(B,209,292,(404.4,3.2,-0.4),(0,0,-0.5))
hold(HERO,293,378,(599.42,0,-1.45),(0,0,math.pi/2)); hold(A,293,378,(600.58,0,-1.4),(0,0,-math.pi/2)); hold(B,293,378,HIDE)
place(HERO,379,(800,3.5,0)); place(HERO,441,(800,-0.8,0))
place(A,379,(797.2,5,0)); place(A,441,(797.2,0.6,0)); place(B,379,(802.8,5,0)); place(B,441,(802.8,0.6,0))
hold(HERO,442,527,(1000,0,0)); hold(A,442,527,(1001.8,7,-0.95),(0,0,0.3)); hold(B,442,527,(998.4,8,-0.95),(0,0,-0.4))
hold(HERO,528,613,(1200,-5.2,0)); hold(A,528,613,(1199.55,-5.1,0),(0,0,-0.25)); hold(B,528,613,(1200.45,-5.1,0),(0,0,0.25))
place(HERO,614,(0,-11.9,-0.95)); place(HERO,660,(0,-11.9,-0.95)); place(HERO,680,FLOAT_LOC,FLOAT_ROT); place(HERO,695,FLOAT_LOC,FLOAT_ROT)
place(A,614,(-0.62,-11.85,-1.0),(0,0,0.35)); place(B,614,(0.62,-11.85,-1.0),(0,0,-0.35))
place(A,662,(-0.8,-11.6,-1.0),(0,0,0.35)); place(B,662,(0.8,-11.6,-1.0),(0,0,-0.35))
place(A,690,(-4,-9,-1.0),(0,0,1.2)); hold(A,691,695,HIDE); place(B,690,(4,-9,-1.0),(0,0,-1.2)); hold(B,691,695,HIDE)
# hard cuts: constant interpolation on the frame before each shot
for o in (HERO, A, B):
    for fc in rig_fcurves(o):
        for k in fc.keyframe_points:
            if any(k.co.x == e for _, e in SHOTS): k.interpolation = "CONSTANT"

# ---- performance ----
P = rig.pose
LINE_SHOT = {34:1,124:2,210:3,295:4,381:5,444:6,529:7,616:8}
# hero raps every line with alternating hand gestures, then specials
P(HERO,0,"T"); P(HERO,30,"T")
for f0, f1 in LINES:
    for k, f in enumerate(range(f0, f1, 12)):
        P(HERO, f, "rap_R" if k % 2 == 0 else "rap_L", {"head":(0.08*(k%2),0.05*((k%3)-1),0)})
P(HERO,70,"two_hand_lift"); P(HERO,104,"two_hand_lift")
for a, b in ((189,201),(272,286),(359,372)): P(HERO,a,"palm_out_R"); P(HERO,b,"palm_out_R")
P(HERO,209,"kneel"); P(HERO,262,"kneel"); P(HERO,272,"kneel",{"upper_arm.R":(1.3,0,-0.2),"forearm.R":(0.4,0,0),"hand.R":(-1.2,0,0),"head":(0,0,0)}); P(HERO,292,"kneel",{"head":(0,0,0)})
P(HERO,293,"sit_cross"); P(HERO,343,"sit_cross",{"head":(0,0,-0.6)}); P(HERO,358,"sit_cross")
for k, f in enumerate(range(379, 412, 6)): P(HERO, f, "walk_a" if k % 2 == 0 else "walk_b")
P(HERO,415,"temple_tap"); P(HERO,429,"temple_tap"); P(HERO,441,"rest")
for f in (452,474,496): P(HERO,f,"waveoff",{"head":(0,0,0.35)}); P(HERO,f+8,"waveoff",{"head":(0,0,-0.35)})
P(HERO,560,"point_lens"); P(HERO,600,"point_lens"); P(HERO,613,"rest")
P(HERO,640,"toast"); P(HERO,662,"toast"); P(HERO,672,"arms_wide"); P(HERO,680,"T"); P(HERO,695,"T")
# co-stars (B offset 3 frames so they never move as clones)
for o, off in ((A,0),(B,3)):
    P(o,0,"rest"); P(o,34+off,"arms_wide"); P(o,121,"arms_wide",{"head":(-0.3,0,0)})
    P(o,122,"sit_edge"); P(o,185+off,"sit_edge"); P(o,192+off,"sit_edge",{"head":(0.5,0.3,0),"chest":(0.15,0,0),"upper_arm.R":(2.4,0,-0.5),"forearm.R":(1.5,0,0)}); P(o,208,"sit_edge",{"head":(0.5,0.3,0),"upper_arm.R":(2.4,0,-0.5),"forearm.R":(1.5,0,0)})
    P(o,209,"rest",{"head":(-0.3,0,0)}); P(o,292,"rest",{"head":(-0.3,0,0)})
    P(o,293,"sit_cross"); P(o,378,"sit_cross")
    for k, f in enumerate(range(379+off, 441, 6)): P(o, f, "walk_a" if k % 2 == 0 else "walk_b")
    P(o,442,"lounge"); P(o,500+off,"lounge",{"head":(0.2,0,0.3)}); P(o,527,"lounge")
    P(o,528,"lean_shoulder" if o is B else "lean_shoulder",{"spine":(0,-0.15 if o is A else 0.15,0)}); P(o,613,"lean_shoulder")
    P(o,614,"rest"); P(o,636+off,"toast"); P(o,662,"toast"); P(o,690,"rest")
# A mirrors the lean the other way
P(A,528,"lean_shoulder",{"spine":(0,-0.15,0),"head":(0,-0.25,0),"upper_arm.R":(0.6,0,-0.6),"forearm.R":(1.2,0,0),"upper_arm.L":(0,0,0),"forearm.L":(0,0,0)})
P(A,613,"lean_shoulder",{"spine":(0,-0.15,0),"head":(0,-0.25,0),"upper_arm.R":(0.6,0,-0.6),"forearm.R":(1.2,0,0),"upper_arm.L":(0,0,0),"forearm.L":(0,0,0)})
for o in (HERO, A, B):
    for fc in rig_fcurves(o, pose=True):
        for k in fc.keyframe_points:
            if any(k.co.x == e for _, e in SHOTS): k.interpolation = "CONSTANT"

# beat bounce + shoulder rock (delta transforms, skip the float shots)
BEATS = [48,132,218,302,391,478,562,646]
for o, off in ((HERO,0),(A,2),(B,4)):
    for f in range(34, 612, 12):
        o.delta_rotation_euler = (0, 0.04 * (1 if (f//12) % 2 else -1), 0); o.keyframe_insert("delta_rotation_euler", frame=f+off)
    o.delta_rotation_euler = (0,0,0); o.keyframe_insert("delta_rotation_euler", frame=620); o.keyframe_insert("delta_rotation_euler", frame=0); o.keyframe_insert("delta_rotation_euler", frame=33)
    for b in BEATS:
        o.delta_location = (0,0,0.04); o.keyframe_insert("delta_location", frame=b+off)
        o.delta_location = (0,0,0); o.keyframe_insert("delta_location", frame=b+off+5)

# hero rim + key light travel with him (rim on him in every shot)
def area(name, loc, rot, energy, col, size):
    bpy.ops.object.light_add(type="AREA", location=loc, rotation=rot); l = link(bpy.context.active_object); l.name = name
    l.data.energy = energy; l.data.color = col; l.data.size = size; l.parent = HERO; return l
area("RIM", (0.6, 1.6, 2.6), (math.radians(-130), 0, math.radians(20)), 260, (1.0,0.9,0.75) if not SEED else (1,1,1), 0.8)
area("KEY", (-1.2, -2.2, 2.0), (math.radians(60), 0, math.radians(-30)), 180, (1,1,1), 1.5)

# aim target on the hero's neck for every tracked camera
AIM = bpy.data.objects.new("AIM", None); link(AIM)
AIM.location = rig._P("neck", 1.0, False)[0] + Vector((0,0,0.05)); rig.bone_parent(AIM, HERO, "chest")

# ---------- S2 inverted pool ceiling ----------
CUR[0] = coll("SET_S2_INVERTED")
ceil = prim("plane",(0,0,66),(40,40,1),rot=(math.pi,0,0),m=M["water"],name="pool_ceiling")
ceil.modifiers.new("sub","SUBSURF").levels = 4; wv = ceil.modifiers.new("wave","WAVE"); wv.height = 0.15; wv.speed = 0.03
inv = skyline(z=140, inv=True)
for i in range(40):
    bb = prim("uv_sphere",(random.uniform(-3,3),random.uniform(-3,3),55),(0.05,)*3,m=M["water"],segments=8,ring_count=4)
    key(bb,"location",34,bb.location.copy()); bb.location.z = 66; bb.keyframe_insert("location",frame=random.randint(90,121))
for i in range(6): prim("torus",(random.uniform(-8,8),random.uniform(-8,8),65.6),(0.5,)*3,m=M["ring"],major_radius=1,minor_radius=0.3)

# ---------- S3 waterfall slab ----------
CUR[0] = coll("SET_S3_WATERFALL")
prim("cube",(200,6,29),(4,6,1),m=M["tileblue"]); prim("plane",(200,6,29.95),(3.8,5.8,1),m=M["water"])
fall = prim("cube",(200,-0.2,10),(3.8,0.15,20),m=M["water"],name="waterfall")
fall.modifiers.new("wave","WAVE").height = 0.2
prim("cube",(200,0,30.05),(4,0.15,0.05),m=M["tile"]); prim("cube",(203.5,-0.1,28),(0.05,0.05,2),m=M["chrome"])
for i in range(25): prim("cube",(200+random.uniform(-60,60),random.uniform(10,80),random.uniform(-20,0)),(4,4,random.uniform(3,12)),m=M["bldg"])
for i in range(8): prim("cylinder",(200+random.uniform(-50,50),random.uniform(10,60),random.uniform(-6,4)),(1,1,1.5),m=M["wood"],vertices=10)
for i in range(12): prim("uv_sphere",(200+random.uniform(-80,80),random.uniform(30,120),random.uniform(5,40)),(8,4,2),m=mat("cloud",(0.95,0.95,0.97),1),segments=10,ring_count=6)
DROPS = []
for i in range(60):
    d = prim("uv_sphere",(200+random.uniform(-3,3),random.uniform(-1.5,-0.2),30),(0.04,)*3,m=M["water"],segments=8,ring_count=4); DROPS.append(d)
    key(d,"location",122,d.location.copy()); fz = random.uniform(5,25)
    d.location.z = fz; d.keyframe_insert("location",frame=189)
    d.keyframe_insert("location",frame=201)  # bullet-time freeze on Hold on
    d.location.z = fz - 6; d.keyframe_insert("location",frame=208)

# ---------- S4 tile chapel ----------
CUR[0] = coll("SET_S4_CHAPEL")
prim("cube",(400,10,-0.5),(8,20,0.1),m=M["tile"])
for y in range(0,28,4):
    for sx in (-1,1):
        prim("cube",(400+5*sx,y,6),(0.6,0.6,6.5),m=M["tile"])
        prim("torus",(400+5*sx,y+2,12),(2,2,2),rot=(0,math.pi/2,0),m=M["tileblue"],major_radius=1,minor_radius=0.15)
        prim("cube",(400+7.6*sx,y+2,8),(0.1,1.2,3),m=mat("stained",(0.2,0.6,0.9),0.2,emit=2))
        prim("cube",(400+2.8*sx,y+1,0.0),(1.6,0.3,0.4),m=M["tile"])  # pews
        c = prim("cylinder",(400+4.4*sx,y,0.4),(0.08,0.08,0.3),m=M["candle"])
for i in range(8): prim("cylinder",(400-3.5+i,26,5),(0.2,0.2,4+i%3*1.5),m=M["chrome"])  # pipe organ
prim("cylinder",(400,22,-0.35),(2,2,0.2),m=M["water"])
ch_ceil = prim("plane",(400,10,14),(8,20,1),rot=(math.pi,0,0),m=M["water"]); ch_ceil.modifiers.new("wave","WAVE").height = 0.1
bpy.ops.object.light_add(type="SPOT",location=(400,4,13),rotation=(0.3,0,0)); gr = link(bpy.context.active_object)
gr.data.energy = 6000; gr.data.spot_size = 0.6; gr.data.color = (1,0.75,0.4)
key(gr.data,"energy",271,6000); key(gr.data,"energy",274,20000); key(gr.data,"energy",286,20000)
vol = prim("cube",(400,10,6),(8,20,8),name="godray_volume")
vm = bpy.data.materials.new("haze"); vm.use_nodes = True; nt = vm.node_tree; nt.nodes.remove(nt.nodes["Principled BSDF"])
pv = nt.nodes.new("ShaderNodeVolumePrincipled"); pv.inputs["Density"].default_value = 0.004
nt.links.new(pv.outputs[0], nt.nodes["Material Output"].inputs["Volume"]); vol.data.materials.append(vm)

# ---------- S5 mindscape ----------
CUR[0] = coll("SET_S5_MIND")
prim("plane",(600,0,-0.75),(40,40,1),m=M["mirror"])
RINGS = []
for i in range(6):
    r = prim("torus",(600,0,4+i*0.5),(2+i*1.5,)*3,m=M["violet"],major_radius=1,minor_radius=0.01); RINGS.append(r)
    r.rotation_euler = (0,0,0); r.keyframe_insert("rotation_euler",frame=293); r.rotation_euler = (0.3*i,0.2,math.pi*(i%2*2-1)); r.keyframe_insert("rotation_euler",frame=378)
    for b in (302,): r.scale = (2+i*1.5,)*3; r.keyframe_insert("scale",frame=b-1); r.scale = (2.6+i*1.9,)*3; r.keyframe_insert("scale",frame=b+4)
for i in range(30): prim("ico_sphere",(600+random.uniform(-15,15),random.uniform(-15,15),random.uniform(1,10)),(0.15,)*3,m=M["violet"],subdivisions=1)
prim("uv_sphere",(600,60,4),(4,4,4),m=M["moon"],segments=24,ring_count=12)
for i in range(10): prim("cone",(600+random.uniform(-10,10),random.uniform(-10,10),-0.7),(0.4,0.4,0.2),m=M["neonC"],vertices=8)

# ---------- S6 mirror walk ----------
CUR[0] = coll("SET_S6_MIRRORS")
prim("plane",(800,0,0),(20,20,1),m=M["conc"])
for sx in (-1,1):
    for y in (2,-3):
        p = prim("cube",(800+2*sx,y,1.5),(0.05,1,1.5),m=M["mirror"]); key(p,"rotation_euler",379,(0,0,0)); p.rotation_euler = (0,0,0.6*sx); p.keyframe_insert("rotation_euler",frame=391)
        prim("cube",(800+2*sx,y,1.5),(0.08,1.05,1.55),m=M["wood"]).scale.x = 0.04
for i in range(20): prim("uv_sphere",(800+random.uniform(-8,8),random.uniform(-6,10),3.5+random.uniform(0,0.3)),(0.06,)*3,m=M["bulb"],segments=6,ring_count=3)
for sx in (-1,1): prim("cube",(800+9.5*sx,6,1.5),(1.5,1.5,1.5),m=M["umb"])
hero_glass = mat("water_glass", (0.6,0.85,1.0), 0.0, trans=1.0, vital=True)

# ---------- S7 cookout ----------
CUR[0] = coll("SET_S7_COOKOUT")
pool(1000, 16)
prim("cube",(1001.5,-1,0.9),(0.5,0.35,0.1),m=M["steel"]); prim("cylinder",(1001.5,-1,0.45),(0.05,0.05,0.45),m=M["steel"])
flame = prim("cone",(1001.5,-1,1.05),(0.3,0.2,0.2),m=M["fire"])
prim("cube",(998.8,-0.8,0.75),(0.8,0.4,0.03),m=M["wood"])
CHICK = []
for i in range(6):
    c = prim("uv_sphere",(998.4+i*0.15,-0.8,0.82),(0.06,0.04,0.04),m=M["chicken"],segments=8,ring_count=4); CHICK.append(c)
    key(c,"location",470+i*4,c.location.copy()); key(c,"scale",470+i*4,c.scale.copy())
    c.location = (998+i*1.2,8+i,0.05); c.keyframe_insert("location",frame=500+i*3); c.scale = (0.5,0.5,0.15); c.keyframe_insert("scale",frame=490+i*3)
prim("cube",(1003,-0.5,0.3),(0.4,0.3,0.3),m=M["ring"])
for x in range(-12,13,2): prim("cube",(1000+x,-6,1),(1,0.05,1),m=M["wood"])
for i in range(15): prim("uv_sphere",(1000+random.uniform(-12,12),-4,3),(0.05,)*3,m=M["bulb"],segments=6,ring_count=3)
SPARKS = []
for i in range(20):
    s = prim("uv_sphere",(1001.5+random.uniform(-.2,.2),-1,1.1),(0.015,)*3,m=M["fire"],segments=4,ring_count=3)
    key(s,"location",476,s.location.copy()); s.location.z += random.uniform(1,2.5); s.keyframe_insert("location",frame=490)

# ---------- S8 billboard ----------
CUR[0] = coll("SET_S8_BILLBOARD")
pool(1200, 8)
bb = prim("cube",(1200,30,14),(8,0.3,12),m=M["black"])
prim("uv_sphere",(1200,29.6,20),(3,0.2,3.6),m=M["durag"]); prim("cube",(1200,29.5,17),(4,0.15,1),m=M["lens"])
prim("cube",(1200,29.6,8),(5,0.2,6),m=M["tank"])
for i in range(20):
    bl = prim("uv_sphere",(1192+i*0.85,29.5,26.3),(0.25,)*3,m=M["neonC"] if i%2 else M["neonR"],segments=6,ring_count=3)
    bl.hide_render = True; bl.keyframe_insert("hide_render",frame=561+i//4); bl.hide_render = False; bl.keyframe_insert("hide_render",frame=562+i//4)
for x in (-8,8): prim("cube",(1200+x,31,8),(0.1,0.1,8),m=M["steel"])
prim("cube",(1200,29,2),(8.5,0.8,0.05),m=M["steel"])
prim("cube",(1212,26,2),(1,2,2),m=M["umb"])

# ---------- S9 props ----------
CUR[0] = coll("SET_S9_TOAST")
BUN = prim("torus",(4,-9,0.1),(1.6,1.6,1.4),m=M["bun"],major_radius=1,minor_radius=0.35)
prim("torus",(4,-9,0.35),(1.4,1.4,0.5),m=M["icing"],major_radius=1,minor_radius=0.25).parent = BUN
tag = text("PRICELESS",(4,-10.8,0.2),0.35,M["icing"]); tag.parent = BUN
key(BUN,"location",614,(5,-8,0.1)); key(BUN,"rotation_euler",614,(0,0,0)); BUN.location = (-8,-10,0.1); BUN.keyframe_insert("location",frame=690); BUN.rotation_euler.z = 6; BUN.keyframe_insert("rotation_euler",frame=690)
FLUTES = []
for o in (HERO, A, B):
    hp = o.matrix_world @ o.pose.bones["hand.R"].tail; f = prim("cone",hp+Vector((0,-0.03,0.1)),(0.035,0.035,0.12),rot=(math.pi,0,0),m=M["flute"],vertices=12); rig.bone_parent(f, o, "hand.R"); FLUTES.append(f)
    f.hide_render = True; f.keyframe_insert("hide_render",frame=613); f.hide_render = False; f.keyframe_insert("hide_render",frame=614); f.hide_render = True; f.keyframe_insert("hide_render",frame=672)

# ---------- cameras v2: every shot tracks the hero ----------
CAMS = []
def cam(name, f0, keys, lens=35, target=None, track=(0, 99999), fstop=2.0):
    bpy.ops.object.camera_add(); c = link(bpy.context.active_object); c.name = name
    c.data.lens = lens; c.data.dof.use_dof = True; c.data.dof.aperture_fstop = fstop; c.data.dof.focus_object = target or AIM
    for f, loc, *rest in keys:
        key(c, "location", f, Vector(loc))
        if rest and rest[0] is not None: key(c, "rotation_euler", f, Vector(rest[0]))
        if len(rest) > 1: key(c.data, "lens", f, rest[1])
    t = c.constraints.new("DAMPED_TRACK"); t.target = target or AIM; t.track_axis = "TRACK_NEGATIVE_Z"
    if track != (0, 99999):
        t.influence = 1.0; t.keyframe_insert("influence", frame=track[0]); t.keyframe_insert("influence", frame=track[1]-12)
        t.influence = 0.0; t.keyframe_insert("influence", frame=track[1])
        t.influence = 0.0 if track[0] > 0 else 1.0
    m = sc.timeline_markers.new(name, frame=f0); m.camera = c; CAMS.append(c); return c

R = math.radians
c1 = bpy.data.objects.new("CAM_01", bpy.data.cameras.new("CAM_01")); link(c1); c1.data.lens = 24
c1.data.dof.use_dof = True; c1.data.dof.focus_distance = 5.8; c1.data.dof.aperture_fstop = 4
key(c1, "location", 0, Vector((0,0,6))); key(c1, "rotation_euler", 0, Vector((0,0,0)))
key(c1, "location", 33, Vector((0,0,5.2))); key(c1, "rotation_euler", 33, Vector((0,0,R(8))))
sc.timeline_markers.new("CAM_01", frame=0).camera = c1; CAMS.append(c1)

# S2: dive through the surface with a roll, then a rising 270 orbit at 2.6 m
k2 = [(34,(0,-0.3,64.5),(0,0,R(180)),24),(44,(0,-1.2,62.2),None,24),(48,(0,-2.4,61.4),None,35)]
for i in range(1, 10):
    a = R(-90 + i*30); f = 48 + i*8
    k2.append((min(f,121),(3.3*math.cos(a),3.3*math.sin(a),61.0+i*0.22),None,35))
cam("CAM_02", 34, k2)
# S3: FPV behind him at the lip, punch on 132, dive down the falls, bullet-time arc on Hold on
cam("CAM_03", 122, [(122,(200.3,3.2,31.9),None,24),(132,(200.2,1.6,31.6),None,28),(160,(200.6,-1.8,31.2),None,24),
                    (180,(200,-2.6,30.0),None,24),(189,(198.4,-2.4,30.3),None,30),(201,(201.6,-2.4,30.3),None,30),(208,(200.3,-2.2,29.4),None,30)])
# S4: low wide dolly-zoom, whip-tilt on Hold on
cam("CAM_04", 209, [(209,(400.2,-2.0,0.1),None,18),(260,(400.1,-5.0,0.3),None,40),(271,(400.1,-5.0,0.3),None,40),(286,(400.1,-3.6,0.0),None,55)])
# S5: overhead crane rotating 90 over the pair, aiming between them, then whip pan
MID5 = bpy.data.objects.new("AIM_MIND", None); link(MID5); MID5.location = (600,0,-0.95)
cam("CAM_05", 293, [(293,(600.02,0.6,2.4),(0,0,0),50),(302,(600.02,0.5,1.9),(0,0,R(30)),40),(358,(600.4,0.3,2.0),(0,0,R(90)),40),(372,(603,-1.8,0.2),None,35)], target=MID5)
# S6: 180 arc around him as he walks, radius 2.6
k6 = []
for i in range(7):
    f = 379 + i*10; a = R(-90 + i*30); hy = 3.5 - 4.3*(f-379)/62
    k6.append((min(f,441),(800+1.5*math.cos(a), hy+1.9*math.sin(a), 1.55),None,24))
cam("CAM_06", 379, k6)
# S7: low fisheye push at knee height
cam("CAM_07", 442, [(442,(1000.1,-2.6,0.5),None,18),(478,(1000.1,-1.7,0.55),None,18),(527,(1000.1,-1.25,0.6),None,18)])
# S8: tight on the shades, fast pull-out to hero vs billboard, then aerial
cam("CAM_08", 528, [(528,(1200.05,-6.1,1.74),None,50),(560,(1200.1,-9,2.2),None,40),(580,(1200.2,-18,5),None,28),(613,(1200.4,-36,18),None,24)])
# S9: side angle on the coping, crane up and over to the exact Shot 1 frame (tracking fades off by 680)
cam("CAM_09", 614, [(614,(-3.2,-13.6,0.4),None,35),(646,(-2.2,-11.5,2.6),None,30),(668,(-0.6,-4,5.0),(R(30),0,R(-20)),24),(680,(0,0,6),(0,0,0),24),(695,(0,0,6),(0,0,0),24)], track=(614,680))
sc.camera = c1

# full-version extras: grade per shot via world color + caption
if not SEED:
    GR = [(0,(0.45,0.75,0.95)),(122,(1.0,0.8,0.5)),(209,(0.9,0.6,0.3)),(293,(0.4,0.2,0.6)),(379,(0.9,0.4,0.3)),
          (442,(1.0,0.6,0.35)),(528,(0.1,0.6,0.8)),(614,(1.0,0.7,0.4)),(680,(0.45,0.75,0.95))]
    bg = w.node_tree.nodes["Background"].inputs[0]
    for f, cl in GR:
        bg.default_value = (*cl,1); bg.keyframe_insert("default_value", frame=f)
cap = text("when the beat makes you float",(0,0,5.0),0.12,mat("caption",(1,1,1),0.5,emit=2,vital=True),rot=(0,0,0))
cap.location = (0,0.55,5.0)
cap.hide_render = False; cap.keyframe_insert("hide_render",frame=0); cap.hide_render = True; cap.keyframe_insert("hide_render",frame=30)
cap.hide_render = False; cap.keyframe_insert("hide_render",frame=680)

# ---------- FX v2: transitions, beat inserts, extra set life, finish ----------
CUR[0] = coll("FX")
CAMD = {c.name: c for c in CAMS}

def flash_card(cam, keys, col=(1,1,1), name="flash"):
    """Plane glued in front of the lens; keys = [(frame, alpha)]."""
    m = bpy.data.materials.new(name+"_"+cam.name); m.use_nodes = True; nt = m.node_tree
    b = nt.nodes["Principled BSDF"]; b.inputs["Base Color"].default_value = (*col,1)
    b.inputs["Emission Color"].default_value = (*col,1); b.inputs["Emission Strength"].default_value = 3
    m.blend_method = "BLEND" if hasattr(m, "blend_method") else None
    a = b.inputs["Alpha"]
    for f, v in keys: a.default_value = v; a.keyframe_insert("default_value", frame=f)
    bpy.ops.mesh.primitive_plane_add(size=1); p = link(bpy.context.active_object); p.name = name+"_"+cam.name
    p.data.materials.append(m); p.parent = cam; p.location = (0,0,-0.12); p.scale = (0.3,0.5,1)
    p.visible_shadow = False
    return p

def burst(cam, f0, f1, n, m, size=0.012, spread=0.09, out=True, shape="ico_sphere", name="burst"):
    """Shards / bubbles / droplets that fly across the lens between f0 and f1."""
    objs = []
    for i in range(n):
        x, y = random.uniform(-spread, spread), random.uniform(-spread*1.6, spread*1.6)
        if shape == "ico_sphere":
            o = prim("ico_sphere", (0,0,0), (size,)*3, m=m, subdivisions=2)
        else:
            o = prim("plane", (0,0,0), (size*random.uniform(0.6,1.6), size*random.uniform(0.6,1.6), 1), rot=(random.uniform(0,3),random.uniform(0,3),0), m=m)
        o.parent = cam; o.visible_shadow = False
        sx, sy = (x*0.2, y*0.2) if out else (x*2.2, y*2.2)
        ex, ey = (x*2.2, y*2.2) if out else (x*0.2, y*0.2)
        o.scale = (0,0,0); o.keyframe_insert("scale", frame=f0-1)
        o.scale = (size,)*3 if shape == "ico_sphere" else o.scale
        key(o, "location", f0, Vector((sx, sy, -0.3)))
        o.scale = (size,)*3; o.keyframe_insert("scale", frame=f0)
        key(o, "location", f1, Vector((ex, ey, -0.22)))
        o.rotation_euler.z += random.uniform(-2,2); o.keyframe_insert("rotation_euler", frame=f1)
        o.keyframe_insert("scale", frame=f1); o.scale = (0,0,0); o.keyframe_insert("scale", frame=f1+1)
        objs.append(o)
    return objs

shard = mat("shard_mirror", (0.9,0.95,1.0), 0.02, 1.0, vital=True)
bubble = mat("bubble", (0.75,0.95,1.0), 0.0, trans=1.0, vital=True)
gold_leak = (1.0, 0.72, 0.35)
# Shot 1 -> 2: droplet on lens, white caustic flash, through-surface crown
flash_card(CAMD["CAM_01"], [(26,0),(31,0.6),(33,1.0)], (0.85,0.97,1.0))
flash_card(CAMD["CAM_02"], [(34,1.0),(38,0.6),(44,0)], (0.85,0.97,1.0))
burst(CAMD["CAM_02"], 34, 44, 40, M["water"], 0.01, 0.12, True, name="crown")
# Shot 2 -> 3: bubble swarm merges over the lens and pops
burst(CAMD["CAM_02"], 108, 121, 70, bubble, 0.008, 0.1, False, name="bubbles")
flash_card(CAMD["CAM_02"], [(116,0),(121,0.7)], (0.8,0.95,1.0)); flash_card(CAMD["CAM_03"], [(122,0.7),(127,0)], (0.8,0.95,1.0))
burst(CAMD["CAM_03"], 122, 130, 40, M["water"], 0.006, 0.1, True, name="spray")
# Shot 3 -> 4: light leak on the palm match-cut
flash_card(CAMD["CAM_03"], [(200,0),(208,0.8)], gold_leak); flash_card(CAMD["CAM_04"], [(209,0.8),(215,0)], gold_leak)
# Shot 4 -> 5: lens cracks into kaleidoscope shards that reassemble as the mindscape
burst(CAMD["CAM_04"], 284, 292, 60, shard, 0.018, 0.1, False, "plane", name="kaleido_in")
burst(CAMD["CAM_05"], 293, 301, 60, mat("shard_violet",(0.6,0.25,1.0),0.05,1.0,emit=2,vital=True), 0.018, 0.1, True, "plane", name="kaleido_out")
# Shot 5 -> 6: whip with water streaks
burst(CAMD["CAM_05"], 366, 378, 40, M["water"], 0.004, 0.12, True, "plane", name="streak")
flash_card(CAMD["CAM_06"], [(379,0.5),(384,0)], (1,1,1))
# Shot 6 -> 7: the mirror shatters into the lens
burst(CAMD["CAM_06"], 430, 441, 90, shard, 0.02, 0.1, False, "plane", name="shatter")
burst(CAMD["CAM_07"], 442, 449, 60, shard, 0.02, 0.1, True, "plane", name="shatter_out")
# Shot 7 -> 8: splash crown bursts into spotlight beams, red / cyan split
burst(CAMD["CAM_07"], 518, 527, 50, M["water"], 0.01, 0.1, True, name="crown2")
flash_card(CAMD["CAM_07"], [(522,0),(527,0.8)], (1,0.1,0.15)); flash_card(CAMD["CAM_08"], [(528,0.8),(533,0)], (0,0.9,1))
# Shot 8 -> 9: light trails streak into golden hour
burst(CAMD["CAM_08"], 600, 613, 50, M["bulb"], 0.004, 0.12, True, "plane", name="trails")
flash_card(CAMD["CAM_08"], [(606,0),(613,0.8)], gold_leak); flash_card(CAMD["CAM_09"], [(614,0.8),(620,0)], gold_leak)
# Loop: gold cools back to aqua
flash_card(CAMD["CAM_09"], [(676,0),(684,0.25),(695,0)], (0.7,0.95,1.0))

# ---------- beat inserts: 10-frame macros, then back to the same shot ----------
def macro(name, f, loc, target_loc, lens=85, shot_cam=None, prop=None):
    bpy.ops.object.camera_add(location=loc); c = link(bpy.context.active_object); c.name = name
    c.data.lens = lens; c.data.dof.use_dof = True; c.data.dof.aperture_fstop = 1.4
    t = bpy.data.objects.new(name+"_tgt", None); link(t); t.location = target_loc
    c.data.dof.focus_object = t
    dt = c.constraints.new("DAMPED_TRACK"); dt.target = t; dt.track_axis = "TRACK_NEGATIVE_Z"
    if prop is not None:
        rig.bone_parent(t, *prop); rig.bone_parent(c, *prop)
    else:
        key(c, "location", f, Vector(loc)); key(c, "location", f+10, Vector(loc) + (Vector(target_loc)-Vector(loc))*0.25)
    sc.timeline_markers.new("INS_"+name, frame=f).camera = c
    sc.timeline_markers.new("RET_"+name, frame=f+10).camera = shot_cam

    return c, t

shades_t = rig._P("head", 1.0, False)[0] + Vector((0,-0.12,0.12))
macro("INS_shades", 48, (0.25,-0.45,0.0), tuple(shades_t), 85, CAMD["CAM_02"], (HERO, "head"))
drop = prim("uv_sphere", (201.5,4,30.6), (0.03,)*3, m=M["water"], segments=12, ring_count=8, name="drop_132")
key(drop, "location", 130, Vector((201.5,4,30.6))); key(drop, "location", 136, Vector((201.5,4,30.02)))
for i in range(10):
    sp = prim("uv_sphere", (201.5,4,30.02), (0.008,)*3, m=M["water"], segments=6, ring_count=4); a = i/10*math.tau
    sp.scale = (0,0,0); sp.keyframe_insert("scale", frame=135); sp.scale = (0.008,)*3; sp.keyframe_insert("scale", frame=136)
    key(sp, "location", 136, sp.location.copy()); key(sp, "location", 142, Vector((201.5+0.12*math.cos(a),4+0.12*math.sin(a),30.1)))
macro("INS_drop", 132, (201.8,3.6,30.15), (201.5,4,30.05), 100, CAMD["CAM_03"])
macro("INS_candle", 218, (404.7,0.3,0.45), (404.4,0,0.55), 100, CAMD["CAM_04"])
macro("INS_hoop", 302, (600.9,-0.4,0.2), (600.6,0,0.25), 100, CAMD["CAM_05"])
macro("INS_mirror", 391, (801.2,0.6,1.6), (802,2,1.5), 50, CAMD["CAM_06"])
macro("INS_grill", 478, (1001.1,-1.6,1.2), (1001.5,-1,1.05), 50, CAMD["CAM_07"])
macro("INS_bulbs", 562, (1194,26,24.5), (1200,29.5,26.3), 50, CAMD["CAM_08"])
ice = prim("cube", (-1.2,-13.3,0.75), (0.02,)*3, m=bubble, sub=1, name="ice_cube")
key(ice, "location", 644, Vector((-1.2,-13.3,0.85))); key(ice, "location", 650, Vector((-1.2,-13.3,0.7)))
glass = prim("cone", (-1.2,-13.3,0.66), (0.04,0.04,0.1), rot=(math.pi,0,0), m=M["flute"], vertices=16)
macro("INS_ice", 646, (-0.7,-14.0,0.85), (-1.2,-13.3,0.72), 60, CAMD["CAM_09"])

# ---------- extra set life ----------
CUR[0] = coll("SET_LIFE")
birdm = mat("bird", (0.1,0.1,0.12), 0.6)
def birds(cx, cy, cz, n, r):
    for i in range(n):
        b = prim("cone", (cx,cy,cz), (0.25,0.08,0.02), m=birdm, vertices=3); ph = random.uniform(0, math.tau); rr = r*random.uniform(0.6,1.2); zz = cz+random.uniform(-3,3)
        for f in range(0, 696, 24):
            a = ph + f/60
            key(b, "location", f, Vector((cx+rr*math.cos(a), cy+rr*math.sin(a), zz))); b.rotation_euler.z = a + math.pi/2; b.keyframe_insert("rotation_euler", frame=f)
birds(200, 15, 12, 12, 18); birds(1200, 30, 30, 10, 9); birds(0, 40, 25, 6, 25)
heli = prim("cube", (-60,120,95), (2,0.8,0.8), m=M["black"], sub=1, name="helicopter")
key(heli, "location", 34, Vector((-60,120,95))); key(heli, "location", 121, Vector((40,120,95)))
for i in range(30):  # Downtown Connector traffic under the inverted skyline
    car = prim("cube", (random.uniform(-150,150), 72+random.choice((0,3,6,9)), 139.0), (2.2,0.9,0.6), m=random.choice((M["umb"],M["glass"],M["bldg"],M["tank"])))
    x0 = car.location.x; d = random.choice((-1,1))
    key(car, "location", 34, car.location.copy()); car.location.x = x0 + d*40; car.keyframe_insert("location", frame=121)
prim("cube", (0,75,139.6), (160,8,0.2), m=M["conc"], name="connector")
for i in range(16):  # gondolas turn on the SkyView wheel
    pass
cloudm = mat("cloud2", (0.97,0.97,1.0), 1.0)
for i in range(18): prim("uv_sphere", (random.uniform(-200,1300), random.uniform(150,260), random.uniform(40,90)), (random.uniform(15,30),8,5), m=cloudm, segments=12, ring_count=8)
# palms + string lights around every deck set, umbrellas, lifeguard chair
for cx, cy in ((0,0),(1000,16),(1200,8),(800,0)):
    for i in range(8):
        x = cx + random.choice((-1,1))*random.uniform(13,20); y = cy + random.uniform(-14,14)
        prim("cylinder", (x,y,3.5), (0.22,0.22,3.5), m=M["wood"], vertices=8)
        for k in range(6):
            a = k/6*math.tau; prim("cone", (x+1.4*math.cos(a), y+1.4*math.sin(a), 7.1), (0.5,1.6,0.06), rot=(0.4,0,a+math.pi/2), m=M["leaf"], vertices=4)
for cx, cy in ((0,0),):
    prim("cube", (cx-8.5,cy+6,1.2), (0.4,0.4,1.2), m=M["wood"]); prim("cube", (cx-8.5,cy+6,2.6), (0.6,0.5,0.1), m=M["umb"])

# ---------- compositor finish: glow, lens dispersion, vignette (full); clean pass (seedance) ----------
def build_comp():
    try:
        if hasattr(sc, "compositing_node_group"):
            nt = bpy.data.node_groups.new("FLOAT_COMP", "CompositorNodeTree"); sc.compositing_node_group = nt
            nt.interface.new_socket("Image", in_out="OUTPUT", socket_type="NodeSocketColor")
            out = nt.nodes.new("NodeGroupOutput")
        else:
            sc.use_nodes = True; nt = sc.node_tree; out = nt.nodes.get("Composite") or nt.nodes.new("CompositorNodeComposite")
        rl = nt.nodes.new("CompositorNodeRLayers"); last = rl.outputs["Image"]
        if not SEED:
            gl = nt.nodes.new("CompositorNodeGlare")
            for a, v in (("glare_type","BLOOM"),("glare_type","FOG_GLOW")):
                try: setattr(gl, a, v); break
                except Exception: pass
            nt.links.new(last, gl.inputs["Image"]); last = gl.outputs["Image"]
            ld = nt.nodes.new("CompositorNodeLensdist")
            for nm, v in (("Dispersion",0.012),("Distortion",-0.01)):
                if nm in ld.inputs: ld.inputs[nm].default_value = v
            nt.links.new(last, ld.inputs["Image"]); last = ld.outputs["Image"]
            el = nt.nodes.new("CompositorNodeEllipseMask")
            for nm, v in (("Width",0.95),("Height",0.75)):
                if nm in el.inputs: el.inputs[nm].default_value = v
            for a, v in (("width",0.95),("height",0.75)):
                if hasattr(el, a): setattr(el, a, v)
            bl = nt.nodes.new("CompositorNodeBlur")
            for a in ("size_x","size_y"):
                if hasattr(bl, a): setattr(bl, a, 120)
            if "Size" in bl.inputs: bl.inputs["Size"].default_value = (120,120) if hasattr(bl.inputs["Size"].default_value,"__len__") else 120
            nt.links.new(el.outputs[0], bl.inputs[0])
            mx = nt.nodes.new("CompositorNodeMixRGB") if "CompositorNodeMixRGB" in dir(bpy.types) else nt.nodes.new("ShaderNodeMix")
            try:
                mx.blend_type = "MULTIPLY"
            except Exception: pass
            ins = [s for s in mx.inputs if s.type in ("RGBA",)]
            fac = [s for s in mx.inputs if s.type == "VALUE"][0]; fac.default_value = 0.35
            if hasattr(mx, "data_type"): mx.data_type = "RGBA"; ins = [s for s in mx.inputs if s.type == "RGBA" and s.enabled]
            nt.links.new(last, ins[0]); nt.links.new(bl.outputs[0], ins[1])
            last = [s for s in mx.outputs if s.enabled][0]
        nt.links.new(last, out.inputs[0])
        print("COMP OK")
    except Exception as e:
        print("compositor skipped:", e)
build_comp()
# ---------- audio ----------
import os
for p in (OUT+"audio.wav", OUT+"float_clip.wav"):
    if os.path.exists(p):
        sc.sequence_editor_create(); sc.sequence_editor.sequences.new_sound("vocal", p, 1, 0) if hasattr(sc.sequence_editor,"sequences") else sc.sequence_editor.strips.new_sound("vocal", p, 1, 0)
        break

# ---------- output ----------
os.makedirs(OUT+"renders", exist_ok=True)
try:
    if hasattr(sc.render.image_settings, "media_type"): sc.render.image_settings.media_type = "VIDEO"
    sc.render.image_settings.file_format = "FFMPEG"
    sc.render.ffmpeg.format = "MPEG4"; sc.render.ffmpeg.codec = "H264"; sc.render.ffmpeg.audio_codec = "AAC"
except Exception as e:
    print("video out fallback PNG:", e); sc.render.image_settings.file_format = "PNG"
sc.render.filepath = OUT + "renders/float_v2_%s_" % MODE
bpy.ops.wm.save_as_mainfile(filepath=OUT + "float_previz_v2_%s.blend" % MODE)
print("SAVED", MODE)








