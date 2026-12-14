$b="C:\Program Files\Blender Foundation\Blender 5.3\blender.exe"; $d="C:\Users\plati\Documents\Float_Previz"
$py="import bpy;s=bpy.context.scene;s.render.engine='CYCLES';s.cycles.samples=8;s.cycles.use_denoising=True;s.render.resolution_percentage=50;s.render.image_settings.media_type='IMAGE';s.render.image_settings.file_format='PNG';s.render.use_overwrite=False;s.render.use_placeholder=True"
foreach($m in "full","seedance"){ & $b -b "$d\float_previz_$m.blend" --python-expr $py -o "$d\renders\$m\frame_####" -a *> "$d\renders\log_$m.txt" }
