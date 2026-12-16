import bpy
S=bpy.context.scene; h=bpy.data.objects['HERO']; pb=h.pose.bones['head']
keyed=any('"head"' in fc.data_path and 'scale' in fc.data_path for fc in (h.animation_data.action.fcurves if h.animation_data and h.animation_data.action and hasattr(h.animation_data.action,'fcurves') else []))
print("INFO headkeyed",keyed)
c=pb.constraints.new('LIMIT_SCALE')  # placeholder no-op removed below
pb.constraints.remove(c)
pb.scale=(1.55,1.55,1.55)
for n in ('hand.L','hand.R','foot.L','foot.R'): h.pose.bones[n].scale=(1.3,1.3,1.3)
def bsdf(m):
    m.use_nodes=True; return next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
def setm(name,col=None,rough=None,metal=None,coat=None):
    m=bpy.data.materials.get(name)
    if not m: return
    b=bsdf(m)
    if col: b.inputs['Base Color'].default_value=(*col,1)
    if rough is not None: b.inputs['Roughness'].default_value=rough
    if metal is not None: b.inputs['Metallic'].default_value=metal
    if coat is not None and 'Coat Weight' in b.inputs: b.inputs['Coat Weight'].default_value=coat
setm('shade_lens',(0.9,0.35,0.55),0.05,0.6,1)
setm('shade_frame',(0.95,0.95,0.97),0.15,0.9,1)
setm('durag',(0.92,0.92,0.9),0.35,0,0.5)
setm('skin_hero',None,0.45,0,0.3)
setm('lip_hero',None,0.25,0,0.6)
setm('slides',(0.95,0.5,0.6),0.3,0,0.5)
setm('silver',None,0.1,1,1)
# plaid pattern on tank, polka dots on durag
def plaid(name,c1,c2,c3):
    m=bpy.data.materials.get(name); b=bsdf(m); nt=m.node_tree
    tc=nt.nodes.new('ShaderNodeTexCoord'); w1=nt.nodes.new('ShaderNodeTexWave'); w2=nt.nodes.new('ShaderNodeTexWave')
    for w,ax in ((w1,'X'),(w2,'Y')):
        w.wave_type='BANDS'; w.bands_direction=ax; w.inputs['Scale'].default_value=6; w.inputs['Distortion'].default_value=0
        nt.links.new(tc.outputs['Object'],w.inputs['Vector'])
    mx=nt.nodes.new('ShaderNodeMix'); mx.data_type='RGBA'; mx.blend_type='MULTIPLY'; mx.inputs['Factor'].default_value=1
    r1=nt.nodes.new('ShaderNodeValToRGB'); r2=nt.nodes.new('ShaderNodeValToRGB')
    for r,(a,bb) in ((r1,(c1,c2)),(r2,(c3,(1,1,1)))):
        r.color_ramp.interpolation='CONSTANT'; r.color_ramp.elements[0].color=(*a,1); r.color_ramp.elements[1].position=0.5; r.color_ramp.elements[1].color=(*bb,1)
    nt.links.new(w1.outputs['Fac'],r1.inputs['Fac']); nt.links.new(w2.outputs['Fac'],r2.inputs['Fac'])
    nt.links.new(r1.outputs['Color'],mx.inputs[6]); nt.links.new(r2.outputs['Color'],mx.inputs[7]); nt.links.new(mx.outputs[2],b.inputs['Base Color'])
    b.inputs['Roughness'].default_value=0.6
plaid('tank_sage',(0.62,0.82,0.66),(0.98,0.78,0.72),(0.75,0.82,1.0))
plaid('shorts',(0.55,0.7,0.95),(0.98,0.9,0.7),(0.95,0.75,0.8))
d=bpy.data.materials['durag']; b=bsdf(d); nt=d.node_tree
v=nt.nodes.new('ShaderNodeTexVoronoi'); v.inputs['Scale'].default_value=18
r=nt.nodes.new('ShaderNodeValToRGB'); r.color_ramp.interpolation='CONSTANT'
r.color_ramp.elements[0].color=(0.95,0.55,0.6,1); r.color_ramp.elements[1].position=0.12; r.color_ramp.elements[1].color=(0.93,0.93,0.9,1)
nt.links.new(v.outputs['Distance'],r.inputs['Fac']); nt.links.new(r.outputs['Color'],b.inputs['Base Color'])
# neutral studio look
w=S.world; w.use_nodes=True
bg=next(n for n in w.node_tree.nodes if n.type=='BACKGROUND'); bg.inputs[0].default_value=(0.55,0.56,0.58,1); bg.inputs[1].default_value=1.0
for l in w.node_tree.links[:]:
    if l.to_node==bg and l.to_socket==bg.inputs[0]: w.node_tree.links.remove(l)
for o in bpy.data.objects:
    if o.type=='CAMERA': o.data.dof.use_dof=False
S.render.use_compositing=False
ee=S.eevee
for a in ('use_bloom','use_gtao','use_raytracing'):
    if hasattr(ee,a): setattr(ee,a, a!='use_bloom')
S.view_settings.look='AgX - Base Contrast' if 'AgX' in S.view_settings.view_transform else 'None'
# grey set: desaturate large environment materials
import colorsys
for m in bpy.data.materials:
    if m.name in ('tank_sage','shorts','durag','shade_lens','shade_frame','skin_hero','lip_hero','slides','silver') or not m.use_nodes: continue
    for n in m.node_tree.nodes:
        if n.type=='BSDF_PRINCIPLED' and not n.inputs['Base Color'].is_linked:
            c=n.inputs['Base Color'].default_value; hh,s,vv=colorsys.rgb_to_hsv(*c[:3])
            n.inputs['Base Color'].default_value=(*colorsys.hsv_to_rgb(hh,s*0.25,min(1,vv*0.6+0.35)),1)
        if n.type=='EMISSION': n.inputs['Strength'].default_value*=0.3
bpy.ops.wm.save_mainfile()
S.render.resolution_x,S.render.resolution_y,S.render.resolution_percentage=1080,1920,50
S.render.image_settings.file_format='PNG'
import os
for f in (40,53,300):
    S.frame_set(f); S.render.filepath=os.path.join(bpy.path.abspath('//'),'test_%04d.png'%f); bpy.ops.render.render(write_still=True)
print("INFO done",S.camera.name)
