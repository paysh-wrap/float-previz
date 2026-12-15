# Float FULL: v2 colours/FX/transitions + Wannabe-ref Eevee look + detail + textures + micro fixes
import bpy,re,math,random
from mathutils import Vector
S=bpy.context.scene; random.seed(3)
# --- look
S.render.engine='BLENDER_EEVEE'; e=S.eevee
for k,v in [('taa_render_samples',64),('use_shadows',True),('use_raytracing',True)]:
    try: setattr(e,k,v)
    except: pass
S.view_settings.view_transform='AgX'; S.view_settings.look='AgX - Medium High Contrast'
S.render.resolution_x=1080; S.render.resolution_y=1920; S.render.resolution_percentage=100
if S.sequence_editor: S.sequence_editor_clear()
sun=bpy.data.objects.get('F_Sun')
if not sun:
    sun=bpy.data.objects.new('F_Sun',bpy.data.lights.new('F_Sun','SUN')); S.collection.objects.link(sun)
sun.data.energy=3.5; sun.data.angle=math.radians(1.5); sun.data.color=(1,.96,.9); sun.rotation_euler=(math.radians(50),math.radians(10),math.radians(35))
# --- tone down glow/haze FX (keep transitions)
for o in bpy.data.objects:
    if re.search(r'haze|fog|glow',o.name,re.I): o.hide_render=True
for m in bpy.data.materials:
    if not m.use_nodes: continue
    for n in m.node_tree.nodes:
        if n.type=='VOLUME_PRINCIPLED' or n.type=='PRINCIPLED_VOLUME': n.inputs['Density'].default_value*=.25
# --- richer colour + texture on surfaces
skip=re.compile(r'flash|bubble|caption|eye|water|fire|glass|bulb|billboard',re.I)
for m in bpy.data.materials:
    if not m.use_nodes or skip.search(m.name): continue
    nt=m.node_tree; b=next((n for n in nt.nodes if n.type=='BSDF_PRINCIPLED'),None)
    if not b or b.inputs['Base Color'].is_linked: continue
    c=b.inputs['Base Color'].default_value
    import colorsys
    h,s,v=colorsys.rgb_to_hsv(c[0],c[1],c[2]); r,g,bb=colorsys.hsv_to_rgb(h,min(1,s*1.25),v)
    nz=nt.nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value=random.uniform(6,14); nz.inputs['Detail'].default_value=8
    ramp=nt.nodes.new('ShaderNodeValToRGB'); ramp.color_ramp.elements[0].color=(r*.82,g*.82,bb*.82,1); ramp.color_ramp.elements[1].color=(min(1,r*1.12),min(1,g*1.12),min(1,bb*1.12),1)
    nt.links.new(nz.outputs['Fac'],ramp.inputs['Fac']); nt.links.new(ramp.outputs['Color'],b.inputs['Base Color'])
    bm=nt.nodes.new('ShaderNodeBump'); bm.inputs['Strength'].default_value=.12
    nt.links.new(nz.outputs['Fac'],bm.inputs['Height']); nt.links.new(bm.outputs['Normal'],b.inputs['Normal'])
# --- cameras: DOF, level, opening wider for caption, candle insert pulled back
hero=bpy.data.objects.get('HERO_head') or bpy.data.objects.get('HERO')
for o in bpy.data.objects:
    if o.type!='CAMERA': continue
    d=o.data.dof; d.use_dof=True; d.aperture_fstop=2.0
    if not d.focus_object: d.focus_object=hero
    for c in o.constraints:
        if c.type=='TRACK_TO': c.up_axis='UP_Y'
c1=bpy.data.objects.get('CAM_01')
if c1: c1.data.lens=max(16,c1.data.lens*0.6); c1.data.dof.aperture_fstop=4
ic=bpy.data.objects.get('INS_candle')
if ic:
    ic.data.clip_start=0.01
    ic.data.lens=min(ic.data.lens,50)
    tgt=next((c.target for c in ic.constraints if hasattr(c,'target') and c.target),None)
    if tgt:
        if ic.animation_data: ic.animation_data_clear()
        dirv=(ic.matrix_world.translation-tgt.matrix_world.translation)
        if dirv.length<0.01: dirv=Vector((0,-1,.3))
        ic.location=tgt.matrix_world.translation+dirv.normalized()*0.9
r=S.render; r.image_settings.media_type='IMAGE'; r.image_settings.file_format='PNG'; r.filepath="//frames/f_####"
bpy.ops.wm.save_as_mainfile(filepath=r"C:\Users\plati\Documents\Float_Previz\full\float_previz_FULL.blend")
print("INFO ok", c1.data.lens if c1 else None, bool(ic))
