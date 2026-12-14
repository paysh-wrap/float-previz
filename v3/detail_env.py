# v3 environment detail pass: bevels + procedural set dressing per shot set
import bpy,random,math
from mathutils import Vector
random.seed(7)
S=bpy.context.scene
G={k:bpy.data.materials.get(k) or bpy.data.materials.new(k) for k in ['Grey_022','Grey_050','Grey_078','Grey_095']}
for k,v in zip(G,[.22,.5,.78,.95]): G[k].diffuse_color=(v,v,v,1)
def bevel(o):
    if o.type=='MESH' and not any(m.type=='BEVEL' for m in o.modifiers) and max(o.dimensions)>0.3:
        b=o.modifiers.new('bev','BEVEL'); b.width=0.015; b.segments=2; b.limit_method='ANGLE'
mesh_cache={}
def add(kind,coll,ref,loc,scale,mat,rot=(0,0,0)):
    if kind not in mesh_cache:
        f={'cube':bpy.ops.mesh.primitive_cube_add,'cyl':bpy.ops.mesh.primitive_cylinder_add,'ico':bpy.ops.mesh.primitive_ico_sphere_add,'cone':bpy.ops.mesh.primitive_cone_add}[kind]
        f(); t=bpy.context.object; mesh_cache[kind]=t.data; bpy.data.objects.remove(t)
    o=bpy.data.objects.new('dt_'+kind,mesh_cache[kind]); coll.objects.link(o)
    o.location=loc; o.scale=scale; o.rotation_euler=rot; o.data.materials.clear() if False else None
    o.material_slots and None
    o.active_material=None
    if not o.data.materials: o.data.materials.append(G['Grey_078'])
    o.material_slots[0].link='OBJECT'; o.material_slots[0].material=mat
    if ref and ref.animation_data and ref.animation_data.action:
        o.animation_data_create(); o.animation_data.action=ref.animation_data.action
        try: o.animation_data.action_slot=ref.animation_data.action_slot
        except: pass
    o.hide_render=ref.hide_render if ref else False
    return o
n=0
for c in bpy.data.collections:
    if not c.name.startswith('SET_') and c.name!='ATLANTA': continue
    obs=[o for o in c.objects if o.type=='MESH']
    if not obs: continue
    for o in obs: bevel(o)
    ref=max(obs,key=lambda o:o.dimensions.length)
    pts=[o.matrix_world@Vector(v) for o in obs for v in o.bound_box]
    lo=Vector([min(p[i] for p in pts) for i in range(3)]); hi=Vector([max(p[i] for p in pts) for i in range(3)])
    cx,cy=(lo.x+hi.x)/2,(lo.y+hi.y)/2; w=min(hi.x-lo.x,60); d=min(hi.y-lo.y,60); z=lo.z
    if 'INVERTED' in c.name: continue
    # floor tiles
    t=1.2
    for i in range(int(w/t)):
        for j in range(int(d/t)):
            if random.random()<.55: continue
            add('cube',c,ref,(lo.x+(i+.5)*t,lo.y+(j+.5)*t,z+0.01),(t*.46,t*.46,.01),G[random.choice(['Grey_078','Grey_095'])]); n+=1
    # perimeter columns, planters with bushes, lamps
    per=2*(w+d); k=int(per/3.5)
    for i in range(k):
        s=i/k*per
        if s<w: x,y=lo.x+s,hi.y
        elif s<w+d: x,y=hi.x,hi.y-(s-w)
        elif s<2*w+d: x,y=hi.x-(s-w-d),lo.y
        else: x,y=lo.x,lo.y+(s-2*w-d)
        r=random.random()
        if r<.35:
            h=random.uniform(2.5,4.5); add('cyl',c,ref,(x,y,z+h/2),(.18,.18,h/2),G['Grey_095'])
            add('cube',c,ref,(x,y,z+h),(.3,.3,.08),G['Grey_095']); add('cube',c,ref,(x,y,z+.08),(.3,.3,.08),G['Grey_095']); n+=3
        elif r<.7:
            add('cube',c,ref,(x,y,z+.3),(.45,.45,.3),G['Grey_050'])
            for q in range(4): add('ico',c,ref,(x+random.uniform(-.3,.3),y+random.uniform(-.3,.3),z+.7+random.uniform(0,.5)),(.32,)*3,G['Grey_022']); n+=1
        else:
            add('cyl',c,ref,(x,y,z+1.6),(.04,.04,1.6),G['Grey_022']); add('ico',c,ref,(x,y,z+3.25),(.14,)*3,G['Grey_095']); n+=2
    # background skyline ring
    R=max(w,d)/2+18
    for i in range(36):
        a=i/36*2*math.pi+random.uniform(-.05,.05); h=random.uniform(6,28); bw=random.uniform(2,5)
        x,y=cx+R*math.cos(a)*random.uniform(1,1.4),cy+R*math.sin(a)*random.uniform(1,1.4)
        add('cube',c,ref,(x,y,z+h/2),(bw/2,bw/2,h/2),G[random.choice(['Grey_050','Grey_078'])],(0,0,a))
        for f in range(int(h/2.2)): add('cube',c,ref,(x,y,z+1.2+f*2.2),(bw/2+.03,bw/2+.03,.06),G['Grey_095'],(0,0,a))
        n+=1
print("INFO added",n)
bpy.ops.wm.save_mainfile()
