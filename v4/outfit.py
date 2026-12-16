import bpy
def fresh(name):
    m=bpy.data.materials[name]; nt=m.node_tree
    for n in list(nt.nodes):
        if n.type not in ('BSDF_PRINCIPLED','OUTPUT_MATERIAL'): nt.nodes.remove(n)
    b=next(n for n in nt.nodes if n.type=='BSDF_PRINCIPLED'); return nt,b
def bump(nt,b,tex,strength,dist=0.01):
    bp=nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=strength; bp.inputs['Distance'].default_value=dist
    nt.links.new(tex,bp.inputs['Height']); nt.links.new(bp.outputs['Normal'],b.inputs['Normal'])
def ramp(nt,fac,c1,c2,p=0.5):
    r=nt.nodes.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].color=(*c1,1); r.color_ramp.elements[1].color=(*c2,1); r.color_ramp.elements[1].position=p
    nt.links.new(fac,r.inputs['Fac']); return r.outputs['Color']
tc=lambda nt: nt.nodes.new('ShaderNodeTexCoord').outputs['Object']
# tank: sage ribbed knit with fabric fuzz
nt,b=fresh('tank_sage'); w=nt.nodes.new('ShaderNodeTexWave'); w.bands_direction='X'; w.inputs['Scale'].default_value=90; nt.links.new(tc(nt),w.inputs['Vector'])
n=nt.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=400
nt.links.new(ramp(nt,w.outputs['Fac'],(0.42,0.56,0.44),(0.56,0.70,0.56)),b.inputs['Base Color'])
bump(nt,b,w.outputs['Fac'],0.35); b.inputs['Roughness'].default_value=0.85
if 'Sheen Weight' in b.inputs: b.inputs['Sheen Weight'].default_value=0.6
# shorts: washed denim
nt,b=fresh('shorts'); n=nt.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=60; n.inputs['Detail'].default_value=12
wv=nt.nodes.new('ShaderNodeTexWave'); wv.bands_direction='DIAGONAL'; wv.inputs['Scale'].default_value=220; nt.links.new(tc(nt),wv.inputs['Vector']); nt.links.new(tc(nt),n.inputs['Vector'])
nt.links.new(ramp(nt,n.outputs['Fac'],(0.10,0.18,0.34),(0.38,0.52,0.72),0.7),b.inputs['Base Color'])
bump(nt,b,wv.outputs['Fac'],0.25); b.inputs['Roughness'].default_value=0.9
# durag: cream satin with sheen
nt,b=fresh('durag'); b.inputs['Base Color'].default_value=(0.93,0.86,0.72,1); b.inputs['Roughness'].default_value=0.22
if 'Anisotropic' in b.inputs: b.inputs['Anisotropic'].default_value=0.8
if 'Coat Weight' in b.inputs: b.inputs['Coat Weight'].default_value=0.4
n=nt.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=8; bump(nt,b,n.outputs['Fac'],0.15)
# lens: amber gradient
nt,b=fresh('shade_lens'); g=nt.nodes.new('ShaderNodeTexGradient'); s=nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(tc(nt),g.inputs['Vector'])
nt.links.new(ramp(nt,g.outputs['Fac'],(0.15,0.05,0.02),(0.95,0.55,0.15)),b.inputs['Base Color'])
b.inputs['Roughness'].default_value=0.03; b.inputs['Metallic'].default_value=0.3
if 'Coat Weight' in b.inputs: b.inputs['Coat Weight'].default_value=1
# frame: tortoiseshell
nt,b=fresh('shade_frame'); v=nt.nodes.new('ShaderNodeTexVoronoi'); v.inputs['Scale'].default_value=25
nt.links.new(ramp(nt,v.outputs['Distance'],(0.08,0.03,0.01),(0.6,0.3,0.08),0.35),b.inputs['Base Color'])
b.inputs['Roughness'].default_value=0.1; b.inputs['Metallic'].default_value=0
if 'Coat Weight' in b.inputs: b.inputs['Coat Weight'].default_value=1
# skin: subsurface + pores
nt,b=fresh('skin_hero')
if 'Subsurface Weight' in b.inputs: b.inputs['Subsurface Weight'].default_value=0.25
n=nt.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=600; bump(nt,b,n.outputs['Fac'],0.08)
b.inputs['Roughness'].default_value=0.42
# slides: black rubber with white strap logo stripe
nt,b=fresh('slides'); wv=nt.nodes.new('ShaderNodeTexWave'); wv.inputs['Scale'].default_value=3; nt.links.new(tc(nt),wv.inputs['Vector'])
nt.links.new(ramp(nt,wv.outputs['Fac'],(0.02,0.02,0.02),(0.95,0.95,0.95),0.85),b.inputs['Base Color']); b.inputs['Roughness'].default_value=0.5
# smoother clothing geometry
for o in bpy.data.objects['HERO'].children:
    if o.type=='MESH' and not any(m.type=='SUBSURF' for m in o.modifiers):
        o.modifiers.new('sub','SUBSURF').levels=2; o.modifiers['sub'].render_levels=2
bpy.ops.wm.save_mainfile(); print("INFO ok")
