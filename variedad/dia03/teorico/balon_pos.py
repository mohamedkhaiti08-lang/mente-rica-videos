import sys,json
sys.argv=['x','prueba','--sueltos','240']
src=open('/home/claude/mente-rica-videos/variedad/dia03/teorico/escena.py').read().split("for f in fs:\n    p = f'{OUT}")[0]
exec(src)
from bpy_extras.object_utils import world_to_camera_view
out={}
for f in range(200,300):
  pose(f/60); bpy.context.view_layer.update()
  v=world_to_camera_view(sc,cam,bal.matrix_world.translation); out[f]=(v.x,1-v.y,v.z)
json.dump(out,open('/home/claude/w3t/balon.json','w'))
print(out[231],out[264])
