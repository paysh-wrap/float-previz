# Float v3: Wannabe-style grey clay Workbench look, FX stripped
import bpy,re
s=bpy.context.scene
fx=re.compile(r'flash|bubble|shard|trail|glow|spark|particle|fx_|confetti|streak|flare',re.I)
gone=[o.name for o in list(bpy.data.objects) if fx.search(o.name) or any(fx.search(ms.material.name) for ms in getattr(o,'material_slots',[]) if ms.material)]
for n in gone: bpy.data.objects.remove(bpy.data.objects[n])
s.render.engine='BLENDER_WORKBENCH'; s.use_nodes=False
try: s.compositing_node_group=None
except: pass
s.view_settings.view_transform='Standard'; s.view_settings.look='None'
d=s.display.shading
d.light='STUDIO'; d.color_type='MATERIAL'; d.show_shadows=True; d.show_cavity=True; d.cavity_type='BOTH'
d.show_object_outline=True; d.background_type='WORLD'; d.shadow_intensity=0.5; d.use_dof=False; d.show_specular_highlight=True
s.display.light_direction=(0.3,-0.2,0.25)
if s.world: s.world.color=(0.72,0.74,0.77)
acc=re.compile(r'hero.*(shirt|top)|shirt',re.I); kept=[]
for m in bpy.data.materials:
    if acc.search(m.name) and not kept: kept.append(m.name); continue
    r,g,b,a=m.diffuse_color; l=0.3*r+0.59*g+0.11*b; l=min(.95,max(.22,l))
    m.diffuse_color=(l,l,l,1)
r=s.render; r.resolution_x=540; r.resolution_y=960; r.resolution_percentage=100
r.image_settings.media_type='IMAGE'; r.image_settings.file_format='JPEG'; r.image_settings.quality=92
r.filepath=r"C:\Users\plati\Documents\Float_Previz\v3\frames\f_####"
print("INFO removed",len(gone),"accent",kept)
bpy.ops.wm.save_as_mainfile(filepath=r"C:\Users\plati\Documents\Float_Previz\v3\float_previz_v3.blend",copy=False)
