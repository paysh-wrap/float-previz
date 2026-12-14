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
    sc.view_settings.look = "AgX - Medium High Contrast"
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

# ---------- characters ----------
def limb(p0, p1, r, m, sub=1):
    p0, p1 = Vector(p0), Vector(p1); d = p1 - p0
    o = prim("cylinder", loc=(p0+p1)/2, m=m, vertices=12, radius=r, depth=d.length, sub=sub)
    o.rotation_mode = "QUATERNION"; o.rotation_quaternion = d.to_track_quat("Z", "Y")
    return o

def person(name, h, skin, kind):
    """kind: hero | A | B.  Returns root empty + jaw object."""
    root = bpy.data.objects.new(name, None); link(root); root.empty_display_size = 0.3
    s = h / 1.83; parts = []
    def P(o): o.parent = root; parts.append(o); return o
    # torso / pelvis / chest
    P(prim("uv_sphere", (0,0,1.05*s), (0.17*s,0.11*s,0.14*s), m=skin, sub=1, segments=16, ring_count=8))
    P(prim("uv_sphere", (0,0,1.35*s), (0.2*s,0.12*s,0.22*s) if kind=="hero" else (0.17*s,0.11*s,0.2*s), m=skin, sub=1, segments=16, ring_count=8))
    P(limb((0,0,1.52*s),(0,0,1.62*s),0.055*s,skin))  # neck
    head = P(prim("uv_sphere", (0,0.0,1.74*s), (0.1*s,0.115*s,0.125*s), m=skin, sub=1, segments=20, ring_count=10, name=name+"_head"))
    jaw = P(prim("uv_sphere", (0,-0.03*s,1.665*s), (0.075*s,0.08*s,0.045*s), m=skin, sub=1, segments=16, ring_count=8, name=name+"_jaw"))
    # arms / legs (T-pose-ish relaxed)
    for sx in (-1, 1):
        P(limb((0.2*s*sx,0,1.48*s),(0.32*s*sx,0,1.2*s),0.045*s,skin)); P(limb((0.32*s*sx,0,1.2*s),(0.38*s*sx,-0.02*s,0.95*s),0.036*s,skin))
        P(prim("uv_sphere",(0.39*s*sx,-0.02*s,0.9*s),(0.035*s,0.02*s,0.055*s),m=skin,sub=1,segments=12,ring_count=6))
        P(limb((0.1*s*sx,0,0.98*s),(0.11*s*sx,0,0.52*s),0.075*s,skin)); P(limb((0.11*s*sx,0,0.52*s),(0.11*s*sx,0.02*s,0.08*s),0.05*s,skin))
        P(prim("cube",(0.11*s*sx,-0.06*s,0.03*s),(0.045*s,0.12*s,0.03*s),m=M["slides"] if kind=="hero" else skin))
    if kind == "hero":
        P(prim("cylinder",(0,0,1.3*s),(0.205*s,0.13*s,0.21*s),m=M["tank"],vertices=16,sub=1))       # tank
        P(prim("cylinder",(0,0,0.92*s),(0.18*s,0.12*s,0.13*s),m=M["shorts"],vertices=16,sub=1))     # shorts
        P(prim("uv_sphere",(0,0.01*s,1.79*s),(0.108*s,0.122*s,0.1*s),m=M["durag"],sub=1,segments=16,ring_count=8))
        for t in (-0.03, 0.03): P(prim("cube",(t*s,0.14*s,1.6*s),(0.025*s,0.01*s,0.15*s),m=M["durag"]))
        for sx in (-1,1):
            P(prim("cylinder",(0.045*s*sx,-0.11*s,1.75*s),(0.04*s,0.008*s,0.028*s),rot=(math.pi/2,0,0),m=M["lens"],vertices=16))
            P(prim("torus",(0.045*s*sx,-0.115*s,1.75*s),(0.042*s,0.03*s,0.042*s),rot=(math.pi/2,0,0),m=M["frame"],major_radius=1,minor_radius=0.12))
        P(prim("cylinder",(0,-0.125*s,1.42*s),(0.025*s,0.004*s,0.025*s),rot=(math.pi/2,0,0),m=M["silver"],vertices=16))
    elif kind == "A":
        P(prim("cylinder",(0,0,1.15*s),(0.175*s,0.115*s,0.3*s),m=M["red"],vertices=16,sub=1))
        for i in range(14):
            a = i/14*math.tau; P(prim("uv_sphere",(0.11*s*math.cos(a),0.1*s*math.sin(a)+0.02,1.68*s+random.uniform(-0.06,0.08)*s),(0.04*s,)*3,m=M["hair"],segments=8,ring_count=6))
        for sx in (-1,1): P(prim("torus",(0.1*s*sx,-0.01,1.68*s),(0.02*s,)*3,rot=(0,math.pi/2,0),m=M["gold"],major_radius=1,minor_radius=0.15))
    else:
        P(prim("cube",(0,-0.005,1.36*s),(0.17*s,0.115*s,0.06*s),m=M["print"],sub=1)); P(prim("cube",(0,0,0.97*s),(0.17*s,0.115*s,0.06*s),m=M["print"],sub=1))
        for i in range(18):
            a = i/18*math.tau; x,y = 0.105*s*math.cos(a), 0.1*s*math.sin(a)+0.02
            P(limb((x,y,1.78*s),(x*1.25,y*1.25+0.02,1.5*s),0.013*s,M["hair"],sub=0))
        for i in range(9):
            a = math.pi*(0.15+0.7*i/8); P(prim("uv_sphere",(0.09*s*math.cos(a),-0.09*s*math.sin(a),1.52*s-0.04*s*math.sin(a)),(0.012*s,)*3,m=M["shell"],segments=8,ring_count=4))
    if kind != "hero" or not SEED:
        pass
    if kind == "hero" and not SEED:  # face detail, full version only
        for sx in (-1,1): P(prim("uv_sphere",(0.04*s*sx,-0.1*s,1.8*s),(0.035*s,0.012*s,0.01*s),m=M["hair"],segments=8,ring_count=4))  # brows
        P(prim("uv_sphere",(0,-0.115*s,1.71*s),(0.018*s,0.02*s,0.025*s),m=skin,segments=8,ring_count=6))  # nose
        P(prim("torus",(0,-0.1*s,1.675*s),(0.03*s,0.012*s,0.016*s),rot=(math.pi/2,0,0),m=mat("lips",(0.2,0.08,0.06),0.4),major_radius=1,minor_radius=0.4))
        P(prim("uv_sphere",(0,-0.04*s,1.64*s),(0.08*s,0.07*s,0.03*s),m=M["hair"],segments=12,ring_count=6))  # beard line
    elif kind in ("A","B") and not SEED:
        for sx in (-1,1): P(prim("uv_sphere",(0.035*s*sx,-0.1*s,1.75*s),(0.015*s,0.006*s,0.008*s),m=M["hair"],segments=8,ring_count=4))
        P(prim("torus",(0,-0.095*s,1.67*s),(0.025*s,0.01*s,0.013*s),rot=(math.pi/2,0,0),m=mat("lipsF",(0.45,0.1,0.12),0.3),major_radius=1,minor_radius=0.4))
    return root, jaw, head

# ---------- lip / jaw sync from lyric timing ----------
LINES = [(34,105,"When we float, when we float"),(124,171,"Wait a waterfall when you rock mm"),(189,201,"Hold on"),
 (210,262,"Wait I talk to God with inside mm"),(272,286,"Hold on"),(295,343,"Wait tantric sex with your mind mm"),
 (359,372,"Hold on"),(381,429,"Wait the physicals just one side yeah"),(444,514,"Hmm no chicken no need no breasts or thighs yeah"),
 (529,600,"Hmm go figure your image is past your eyes yeah"),(616,688,"Hmm tender cinnamon bun that booty priceless")]
def syll(w):
    w = w.lower(); n = 0; prev = False
    for c in w:
        v = c in "aeiouy"; n += v and not prev; prev = v
    return max(1, n - (w.endswith("e") and n > 1))
def lipsync(jaw, head, amount):
    base_z = jaw.location.z; key(jaw, "location", 0, jaw.location.copy())
    for f0, f1, t in LINES:
        ss = sum(syll(w) for w in t.replace(",", "").split()); step = (f1 - f0) / ss
        for i in range(ss):
            f = f0 + i * step
            jaw.location.z = base_z - amount; jaw.keyframe_insert("location", index=2, frame=round(f + step * 0.4))
            jaw.location.z = base_z; jaw.keyframe_insert("location", index=2, frame=round(f + step * 0.9))
            head.rotation_euler.x = -0.06 * (i % 2); head.keyframe_insert("rotation_euler", index=0, frame=round(f + step * 0.5))
    # kick nods in shot 1
    for f in (6, 18): key(head, "rotation_euler", f, (0.12,0,0)); key(head, "rotation_euler", f+5, (0,0,0))

# ---------- world / light ----------
w = bpy.data.worlds.new("W"); sc.world = w; w.use_nodes = True
w.node_tree.nodes["Background"].inputs[0].default_value = (0.45,0.7,0.95,1) if not SEED else (0.6,0.6,0.6,1)
w.node_tree.nodes["Background"].inputs[1].default_value = 0.8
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

# ---------- hero + co-stars (one set, re-blocked per shot) ----------
CUR[0] = coll("CAST")
HERO, HJAW, HHEAD = person("HERO", 1.83, M["skin"], "hero")
A, AJ, AH = person("COSTAR_A", 1.70, M["skinA"], "A")
B, BJ, BH = person("COSTAR_B", 1.72, M["skinB"], "B")
if SEED:  # hero body flat grey silhouette; face stays smooth; no jaw sync
    flat = mat("hero_flat_grey", (0.45,0.45,0.45), 1.0)
    for o in HERO.children:
        if o.data and o.data.materials and o.data.materials[0].name.startswith("skin"): o.data.materials[0] = flat
    for o in (HJAW,): o.hide_render = False
else:
    lipsync(HJAW, HHEAD, 0.022)
for c in (A, B):
    c.rotation_mode = HERO.rotation_mode = "XYZ"

def place(o, f, loc, rot=(0,0,0)):
    key(o, "location", f, Vector(loc)); key(o, "rotation_euler", f, Vector(rot))

# shot blocking (frames from doc)
# S1 top-down float
place(HERO, 0, (0,0,0.05), (math.pi/2,0,0)); place(HERO, 33, (0,0,0.05), (math.pi/2,0,0.1))
place(A, 0, (0,40,-50)); place(B, 0, (0,40,-50)); place(A, 33, (0,40,-50)); place(B, 33, (0,40,-50))
# S2 inverted sky, hero upright in air (we stage the set "upside down" around z=60)
place(HERO, 34, (0,0,60)); place(HERO, 90, (0,0,60.3)); place(HERO, 105, (0,0,61)); place(HERO, 121, (0,0,61))
place(A, 34, (-0.5,0.4,59.6),(0,0,2.5)); place(A, 121, (-0.5,0.4,61.4),(0,0,4.5))
place(B, 34, (0.5,0.4,59.4),(0,0,-2.5)); place(B, 121, (0.5,0.4,61.2),(0,0,-0.6))
# S3 waterfall slab at x=200
place(HERO,122,(200,0,30.1)); place(HERO,208,(200,0,30.1))
place(A,122,(199.2,-0.3,29.6)); place(B,122,(200.8,-0.3,29.6)); place(A,208,(199.2,-0.3,29.6)); place(B,208,(200.8,-0.3,29.6))
# S4 chapel at x=400
place(HERO,209,(400,0,-0.4),(0.15,0,0)); place(HERO,292,(400,0,-0.4),(0.1,0,0))
place(A,209,(396,4,0)); place(B,209,(404,4,0)); place(A,292,(396,4,0)); place(B,292,(404,4,0))
# S5 mindscape x=600
place(HERO,293,(599.4,0,-0.7),(0,0,-math.pi/2)); place(HERO,378,(599.4,0,-0.7),(0,0,-math.pi/2))
place(A,293,(600.6,0,-0.7),(0,0,math.pi/2)); place(A,378,(600.6,0,-0.7),(0,0,math.pi/2))
place(B,293,(600,1.2,-1.8),(math.pi,0,0)); place(B,378,(600,1.2,-1.8),(math.pi,0,0))
# S6 mirror walk x=800
place(HERO,379,(800,4,0)); place(HERO,441,(800,-1,0))
place(A,379,(797,6,0)); place(A,441,(797,1,0)); place(B,379,(803,6,0)); place(B,441,(803,1,0))
# S7 cookout x=1000
place(HERO,442,(1000,0,0)); place(HERO,527,(1000,0,0))
place(A,442,(1002,6,0.1),(math.pi/2-0.3,0,0)); place(B,442,(998,7,0.1),(math.pi/2-0.3,0,0.4))
place(A,527,(1002,6,0.1),(math.pi/2-0.3,0,0)); place(B,527,(998,7,0.1),(math.pi/2-0.3,0,0.4))
# S8 billboard x=1200
place(HERO,528,(1200,-6,0)); place(HERO,613,(1200,-6,0))
place(A,528,(1199.6,-5.8,0),(0,0,-0.3)); place(B,528,(1200.4,-5.8,0),(0,0,0.3)); place(A,613,(1199.6,-5.8,0),(0,0,-0.3)); place(B,613,(1200.4,-5.8,0),(0,0,0.3))
# S9 back to pool: lean on coping then float
place(HERO,614,(0,-12.8,-0.6)); place(HERO,660,(0,-12.8,-0.6)); place(HERO,680,(0,0,0.05),(math.pi/2,0,0)); place(HERO,695,(0,0,0.05),(math.pi/2,0,0))
place(A,614,(-0.7,-12.7,-0.7)); place(B,614,(0.7,-12.7,-0.7)); place(A,670,(-3,-11,-0.7)); place(B,670,(3,-11,-0.7))
place(A,690,(-3,-30,-60)); place(B,690,(3,-30,-60))

# performance: shoulder rock / bounce on beats (hero + co-stars offset)
BEATS = [48,132,218,302,391,478,562,646]
for o, off in ((HERO,0),(A,2),(B,4)):
    for f in range(34, 690, 12):
        if any(abs(f - fr) < 4 for fr in (122,209,293,379,442,528,614)): continue
        o.delta_rotation_euler = (0, 0.05 * (1 if (f//12) % 2 else -1), 0); o.keyframe_insert("delta_rotation_euler", frame=f+off)
    for b in BEATS:
        o.delta_location = (0,0,0.05); o.keyframe_insert("delta_location", frame=b+off)
        o.delta_location = (0,0,0); o.keyframe_insert("delta_location", frame=b+off+5)
# set all cast transforms to constant between shots (hard cuts) for the place() keys
for o in (HERO, A, B):
    for fc in o.animation_data.action.fcurves if hasattr(o.animation_data.action,"fcurves") else []:
        pass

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
pv = nt.nodes.new("ShaderNodeVolumePrincipled"); pv.inputs["Density"].default_value = 0.02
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
for sx in (-1,1): prim("cube",(800+7*sx,4,1.5),(1.5,1.5,1.5),m=M["umb"])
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
    f = prim("cone",(0.36,-0.15,1.45),(0.035,0.035,0.12),rot=(math.pi,0,0),m=M["flute"],vertices=12); f.parent = o; FLUTES.append(f)
    f.hide_render = True; f.keyframe_insert("hide_render",frame=613); f.hide_render = False; f.keyframe_insert("hide_render",frame=614); f.hide_render = True; f.keyframe_insert("hide_render",frame=672)

# ---------- cameras (one per shot) + marker binding ----------
CAMS = []
def cam(name, f0, f1, keys, lens=24):
    bpy.ops.object.camera_add(); c = link(bpy.context.active_object); c.name = name
    c.data.lens = lens; c.data.dof.use_dof = True; c.data.dof.aperture_fstop = 2.8
    for f, loc, rot, *ln in keys:
        key(c,"location",f,Vector(loc)); key(c,"rotation_euler",f,Vector(rot))
        if ln: key(c.data,"lens",f,ln[0])
    m = sc.timeline_markers.new(name, frame=f0); m.camera = c; CAMS.append(c); return c

R = math.radians
c1 = cam("CAM_01",0,33,[(0,(0,0,6),(0,0,0)),(33,(0,0,5.2),(0,0,R(8)))])
c1.data.dof.focus_object = HERO
o2 = [(34+i*(88/8),(3.5*math.cos(R(-90+i*34)),3.5*math.sin(R(-90+i*34)),59.5+i*0.25),(R(88),0,R(i*34)),35 if i else 24) for i in range(9)]
c2 = cam("CAM_02",34,121,o2); c2.data.dof.focus_object = HERO
c3 = cam("CAM_03",122,208,[(122,(200,5,31.5),(R(80),0,R(180))),(132,(200,2.5,31.2),(R(80),0,R(180))),(165,(200,-1,25),(R(20),R(15),R(180))),
                           (189,(198,-4,18),(R(70),0,R(-140))),(201,(202,-4,18),(R(70),0,R(140))),(208,(200,-3,10),(R(80),0,R(180)))])
c3.data.dof.focus_object = HERO
c4 = cam("CAM_04",209,292,[(209,(400,-3,0.5),(R(95),0,0),18),(260,(400,-6,0.6),(R(95),0,0),40),(271,(400,-6,0.6),(R(95),0,0),40),(282,(400,-6,1),(R(150),0,0),40)])
c4.data.dof.focus_object = HERO
c5 = cam("CAM_05",293,378,[(293,(600,0,6),(0,0,0),50),(302,(600,0,5),(0,0,R(30)),50),(358,(600,0,5),(0,0,R(90)),50),(372,(605,-5,1),(R(85),0,R(150)),50)])
c5.data.dof.focus_object = HERO
o6 = [(379+i*(62/6),(800+2.5*math.sin(R(i*30)),-1-2.5*math.cos(R(i*30))+(-i*0.8),1.6),(R(88),0,R(i*30))) for i in range(7)]
c6 = cam("CAM_06",379,441,o6,35); c6.data.dof.focus_object = HERO
c7 = cam("CAM_07",442,527,[(442,(1000,-5,0.5),(R(90),0,0),12),(478,(1000,-3.2,0.5),(R(90),0,0),12),(527,(1000,-2.4,0.6),(R(90),0,0),12)])
c7.data.dof.focus_object = HERO
c8 = cam("CAM_08",528,613,[(528,(1200,-7,1.75),(R(90),0,0),50),(562,(1200,-14,4),(R(82),0,0),35),(613,(1200,-40,25),(R(65),0,0),24)])
c8.data.dof.focus_object = HERO
c9 = cam("CAM_09",614,695,[(614,(-6,-14,0.6),(R(88),0,R(-70)),35),(646,(-4,-10,3),(R(60),0,R(-60)),30),(680,(0,0,6),(0,0,0),24),(695,(0,0,6),(0,0,0),24)])
c9.data.dof.focus_object = HERO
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

# ---------- compositor: bloom/glare, grain-ish lens distortion (full only) ----------
sc.use_nodes = True
try:
    nt = sc.node_tree; rl = nt.nodes.get("Render Layers") or nt.nodes.new("CompositorNodeRLayers")
    comp = nt.nodes.get("Composite") or nt.nodes.new("CompositorNodeComposite")
    if not SEED:
        gl = nt.nodes.new("CompositorNodeGlare"); gl.glare_type = "FOG_GLOW"
        ld = nt.nodes.new("CompositorNodeLensdist"); ld.inputs["Dispersion"].default_value = 0.01
        nt.links.new(rl.outputs["Image"], gl.inputs["Image"]); nt.links.new(gl.outputs["Image"], ld.inputs["Image"]); nt.links.new(ld.outputs["Image"], comp.inputs["Image"])
    else:
        nt.links.new(rl.outputs["Image"], comp.inputs["Image"])
except Exception as e:
    print("compositor skipped:", e)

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
sc.render.filepath = OUT + "renders/float_%s_" % MODE
bpy.ops.wm.save_as_mainfile(filepath=OUT + "float_previz_%s.blend" % MODE)
print("SAVED", MODE)
