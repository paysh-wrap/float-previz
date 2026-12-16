import bpy
S=bpy.context.scene
H=bpy.data.objects['HERO']
# God line: tilt head up instead of down
ad=H.animation_data.action
fcs=list(ad.fcurves) if hasattr(ad,'fcurves') else [fc for l in ad.layers for s in l.strips for cb in s.channelbags for fc in cb.fcurves]
for fc in fcs:
    if '"head"' in fc.data_path and 'rotation' in fc.data_path and fc.array_index==0:
        for k in fc.keyframe_points:
            if 212<=k.co[0]<=260 and k.co[1]<-0.5: k.co[1]=0.45; k.handle_left[1]=0.45; k.handle_right[1]=0.45
def bsdf(m): return next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
def setv(m,**kw):
    b=bsdf(m)
    for k,v in kw.items():
        if k in b.inputs: b.inputs[k].default_value=v
for w in ('COSTAR_A','COSTAR_B'):
    o=bpy.data.objects[w]
    o.pose.bones['head'].scale=(1.4,1.4,1.4)
    for n in ('hand.L','hand.R'): o.pose.bones[n].scale=(1.15,1.15,1.15)
    for c in o.children:
        if c.type!='MESH': continue
        if not any(m.type=='SUBSURF' for m in c.modifiers):
            s=c.modifiers.new('sub','SUBSURF'); s.levels=s.render_levels=2
        for sl in c.material_slots:
            m=sl.material
            if not m or not m.use_nodes: continue
            n=m.name
            if n.startswith('skin'): setv(m,**{'Subsurface Weight':0.3,'Roughness':0.38,'Coat Weight':0.25})
            elif n.startswith('lip'): setv(m,**{'Roughness':0.12,'Coat Weight':1.0})
            elif n=='hair': setv(m,**{'Roughness':0.25,'Coat Weight':0.6,'Sheen Weight':0.5})
            elif n.startswith('swim'): setv(m,**{'Roughness':0.3,'Coat Weight':0.5,'Sheen Weight':0.3})
            elif n in('gold','shell'): setv(m,**{'Roughness':0.12,'Metallic':1.0 if n=='gold' else 0.0,'Coat Weight':1.0})
            elif n=='iris': setv(m,**{'Roughness':0.05,'Coat Weight':1.0})
# lashes + earrings for both women
import bmesh
gold=bpy.data.materials.get('gold'); lashm=bpy.data.materials.new('lash'); lashm.use_nodes=True; setv(lashm,**{'Base Color':(0.02,0.02,0.02,1),'Roughness':0.4})
for w in ('COSTAR_A','COSTAR_B'):
    o=bpy.data.objects[w]
    eyes=[c for c in o.children if c.material_slots and c.material_slots[0].name=='eye_white']
    for e in eyes:
        bpy.ops.mesh.primitive_cube_add(size=1); l=bpy.context.active_object; l.data.materials.append(lashm)
        l.parent=e; l.matrix_parent_inverse.identity(); l.location=(0,-0.2,0.9); l.scale=(1.1,0.15,0.08); l.rotation_euler=(0.4,0,0)
    head=next(c for c in o.children if c.name.endswith('_head'))
    for sx in (-1,1):
        bpy.ops.mesh.primitive_torus_add(major_radius=0.025,minor_radius=0.005); r=bpy.context.active_object; r.data.materials.append(gold)
        r.parent=o; r.parent_type='BONE'; r.parent_bone='head'; r.location=(sx*0.1,-0.05,0.05); r.rotation_euler=(0,1.57,0)
bpy.ops.wm.save_mainfile(); print("INFO ok")
