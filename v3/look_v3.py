# v3 look: match Wannabe ref (Eevee, shallow DOF, sun shadows, grey clay, colour only on props)
import bpy,re,math
S=bpy.context.scene
S.render.engine='BLENDER_EEVEE'
e=S.eevee
for k,v in [('taa_render_samples',64),('use_shadows',True),('use_raytracing',False),('shadow_ray_count',2)]:
    try: setattr(e,k,v)
    except: pass
S.view_settings.view_transform='AgX'; S.view_settings.look='AgX - Base Contrast'
S.render.resolution_x=1080; S.render.resolution_y=1920; S.render.resolution_percentage=100
# world: soft grey
w=S.world or bpy.data.worlds.new('W'); S.world=w; w.use_nodes=True
bg=w.node_tree.nodes.get('Background'); bg.inputs[0].default_value=(.62,.63,.65,1); bg.inputs[1].default_value=.6
# sun
sun=bpy.data.objects.get('V3_Sun')
if not sun:
    ld=bpy.data.lights.new('V3_Sun','SUN'); sun=bpy.data.objects.new('V3_Sun',ld); S.collection.objects.link(sun)
sun.data.energy=4.5; sun.data.angle=math.radians(1.5); sun.rotation_euler=(math.radians(50),math.radians(10),math.radians(35))
# materials: grey clay unless prop accent
prop=re.compile(r'glass|shade|bulb|candle|fire|gold|chrome|chicken|bun|cinnamon|flute|ice|grill|hat|durag|mic|bird|eye|caption|water',re.I)
for m in bpy.data.materials:
    if not m.use_nodes: m.use_nodes=True
    b=next((n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED'),None)
    if not b: continue
    if prop.search(m.name): continue
    c=b.inputs['Base Color'].default_value; l=min(.92,max(.35,0.3*c[0]+0.59*c[1]+0.11*c[2]+.25))
    b.inputs['Base Color'].default_value=(l,l,l,1); b.inputs['Roughness'].default_value=.65
    try: b.inputs['Metallic'].default_value=0; b.inputs['Emission Strength'].default_value=0
    except: pass
# cameras: shallow DOF focused on hero, level horizon
hero=bpy.data.objects.get('HERO_head') or bpy.data.objects.get('HERO')
for o in bpy.data.objects:
    if o.type!='CAMERA': continue
    d=o.data.dof; d.use_dof=True; d.focus_object=hero; d.aperture_fstop=1.4
    if o.data.lens<35: o.data.lens=50
    for c in o.constraints:
        if c.type=='TRACK_TO': c.up_axis='UP_Y'
    if not any(c.type=='TRACK_TO' for c in o.constraints) and hero:
        t=o.constraints.new('TRACK_TO'); t.target=hero; t.track_axis='TRACK_NEGATIVE_Z'; t.up_axis='UP_Y'
    for c in o.constraints:
        if c.type=='DAMPED_TRACK': c.mute=True
# grain + light grade via compositor
S.use_nodes=False
try:
    nt=S.node_tree
    for n in list(nt.nodes):
        if n.type not in('R_LAYERS','COMPOSITE'): nt.nodes.remove(n)
    rl=next(n for n in nt.nodes if n.type=='R_LAYERS'); co=next(n for n in nt.nodes if n.type=='COMPOSITE')
    nt.links.new(rl.outputs[0],co.inputs[0])
except Exception as ex: print("INFO comp",ex)
r=S.render; r.image_settings.media_type='IMAGE'; r.image_settings.file_format='PNG'; r.filepath="//frames/frame_####"
print("INFO done")
bpy.ops.wm.save_mainfile()
