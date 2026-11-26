# Gera uma imagem de prévia das peças do robô a partir dos STL.
#   blender --background --factory-startup --python render_previa.py -- <pasta_stl> <arquivo_png>
import sys
import math
import os
import bpy

args = sys.argv[sys.argv.index("--") + 1:]
pasta, saida = args[0], args[1]

bpy.ops.object.select_all(action="SELECT")
bpy.ops.object.delete()

pecas = [
    ("chassi.stl", (0, 0, 0), (0, 0, 0)),
    ("tampa.stl", (95, 0, 0), (0, 0, 0)),
    ("placa_eletronica.stl", (180, 0, 0), (0, 0, 0)),
    ("presilha_motor.stl", (0, -80, 0), (0, 0, 0)),
    ("roda.stl", (50, -80, 0), (0, 0, 0)),
    ("roda.stl", (95, -80, 0), (math.pi / 2, 0, 0)),
]
for arquivo, loc, rot in pecas:
    bpy.ops.wm.stl_import(filepath=os.path.join(pasta, arquivo))
    ob = bpy.context.selected_objects[0]
    ob.location = loc
    ob.rotation_euler = rot

cena = bpy.context.scene
cena.render.engine = "BLENDER_WORKBENCH"
cena.display.shading.light = "STUDIO"
cena.display.shading.color_type = "SINGLE"
cena.display.shading.single_color = (0.85, 0.42, 0.12)
cena.display.shading.show_cavity = True
cena.render.resolution_x = 1600
cena.render.resolution_y = 1000
cena.render.film_transparent = False

bpy.ops.object.camera_add(location=(260, -260, 230))
cam = bpy.context.active_object
cena.camera = cam
alvo = bpy.data.objects.new("alvo", None)
alvo.location = (90, -30, 10)
cena.collection.objects.link(alvo)
c = cam.constraints.new(type="TRACK_TO")
c.target = alvo
cam.data.type = "ORTHO"
cam.data.ortho_scale = 300
cam.data.clip_end = 5000

cena.render.filepath = saida
bpy.ops.render.render(write_still=True)
print("RENDER OK")
