# Robô VSSS: chassi paramétrico para impressão 3D.
# Rodar no Blender (sem janela):
#   blender --background --factory-startup --python robo_vsss.py -- <pasta_de_saida>
# Unidades em milímetros. Eixos: x = eixo das rodas, y = frente/trás, z = altura (z = 0 é o chão).

import sys
import os
import math
import bpy
import bmesh

# ---------------- medidas das peças compradas (ajuste aqui) ----------------
LADO = 72.0            # lado externo do chassi (regra: robô cabe em 75)
ALTURA_TOPO = 58.0     # topo das paredes do chassi
FOLGA_CHAO = 3.0       # fundo do chassi até o chão
PAREDE = 2.0           # espessura das paredes
FUNDO = 2.0            # espessura do piso

RODA_D = 34.0          # diâmetro da roda impressa
RODA_L = 7.0           # largura da roda
EIXO_Z = RODA_D / 2    # altura do eixo das rodas

MOTOR_L = 24.5         # N20 sem encoder: caixa de redução + motor
MOTOR_W = 12.0         # largura do N20
MOTOR_H = 10.0         # altura do N20
EIXO_MOTOR_D = 3.0     # eixo em D de 3 mm
EIXO_MOTOR_CHATO = 2.5 # medida no lado chato do D

BATERIA_MAX = (60.0, 24.0, 20.0)  # bateria 2S que cabe sobre a placa, presa com velcro (comprimento, largura, altura)
CONVES_Z = 26.0        # altura de apoio da placa da eletrônica
CHAVE = (13.5, 8.6)    # abertura da chave KCD11 (corpo 13,3 x 8,4 mm + folga)
FOLGA = 0.2            # folga de encaixe para impressão

SAIDA = sys.argv[sys.argv.index("--") + 1] if "--" in sys.argv else os.path.dirname(__file__)
os.makedirs(SAIDA, exist_ok=True)

# ---------------- utilidades ----------------
def limpar():
    bpy.ops.object.select_all(action="SELECT")
    bpy.ops.object.delete()

def caixa(nome, x0, x1, y0, y1, z0, z1):
    bpy.ops.mesh.primitive_cube_add(size=1, location=((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2))
    ob = bpy.context.active_object
    ob.name = nome
    ob.scale = (x1 - x0, y1 - y0, z1 - z0)
    bpy.ops.object.transform_apply(scale=True)
    return ob

def cilindro(nome, r, comprimento, local, eixo="z", lados=96):
    rot = {"x": (0, math.pi / 2, 0), "y": (math.pi / 2, 0, 0), "z": (0, 0, 0)}[eixo]
    bpy.ops.mesh.primitive_cylinder_add(vertices=lados, radius=r, depth=comprimento, location=local, rotation=rot)
    ob = bpy.context.active_object
    ob.name = nome
    bpy.ops.object.transform_apply(rotation=True)
    return ob

def esfera(nome, r, local):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=48, ring_count=24, radius=r, location=local)
    ob = bpy.context.active_object
    ob.name = nome
    return ob

def booleana(alvo, ferramenta, op):
    mod = alvo.modifiers.new(name="bool", type="BOOLEAN")
    mod.operation = op
    mod.object = ferramenta
    for solver in ("EXACT", "MANIFOLD"):
        try:
            mod.solver = solver
            break
        except TypeError:
            continue
    bpy.ops.object.select_all(action="DESELECT")
    bpy.context.view_layer.objects.active = alvo
    alvo.select_set(True)
    bpy.ops.object.modifier_apply(modifier=mod.name)
    bpy.data.objects.remove(ferramenta, do_unlink=True)

def somar(alvo, *partes):
    for p in partes:
        booleana(alvo, p, "UNION")

def tirar(alvo, *partes):
    for p in partes:
        booleana(alvo, p, "DIFFERENCE")

def exportar(ob, arquivo):
    bpy.ops.object.select_all(action="DESELECT")
    ob.select_set(True)
    bpy.context.view_layer.objects.active = ob
    caminho = os.path.join(SAIDA, arquivo)
    bpy.ops.wm.stl_export(filepath=caminho, export_selected_objects=True, ascii_format=False)
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    nao_fechadas = sum(1 for e in bm.edges if not e.is_manifold)
    bm.free()
    xs = [v.co.x for v in ob.data.vertices]; ys = [v.co.y for v in ob.data.vertices]; zs = [v.co.z for v in ob.data.vertices]
    print(f"OK {arquivo}: {max(xs)-min(xs):.1f} x {max(ys)-min(ys):.1f} x {max(zs)-min(zs):.1f} mm | arestas abertas: {nao_fechadas}")

H = LADO / 2
X_POCO_EXT = H                 # borda externa do poço da roda
X_POCO_INT = H - (RODA_L + 2)  # face interna do poço (onde fica a parede do poço)
X_MOTOR = X_POCO_INT - PAREDE  # face da parede do poço do lado do motor
POCO_Y = RODA_D / 2 + 3        # meio comprimento do poço

# ======================= CHASSI =======================
limpar()
chassi = caixa("chassi", -H, H, -H, H, FOLGA_CHAO, ALTURA_TOPO)
interior = caixa("int", -H + PAREDE, H - PAREDE, -H + PAREDE, H - PAREDE, FOLGA_CHAO + FUNDO, ALTURA_TOPO + 1)
tirar(chassi, interior)

# poços das rodas (abertos para fora e para baixo)
for s in (1, -1):
    x0, x1 = sorted((s * X_POCO_INT, s * (X_POCO_EXT + 1)))
    tirar(chassi, caixa("poco", x0, x1, -POCO_Y, POCO_Y, -1, RODA_D + 3))
    # parede interna do poço, com furo para a ponta da caixa de redução e o eixo
    px0, px1 = sorted((s * X_MOTOR, s * X_POCO_INT))
    parede = caixa("parede_poco", px0, px1, -POCO_Y, POCO_Y, FOLGA_CHAO, RODA_D + 3)
    somar(chassi, parede)
    tirar(chassi, cilindro("furo_eixo", 2.4, PAREDE * 4, (s * (X_MOTOR + X_POCO_INT) / 2, 0, EIXO_Z), "x"))

# berço dos motores: bloco com canal do tamanho do N20
z_motor_baixo = EIXO_Z - MOTOR_H / 2
berco = caixa("berco", -X_MOTOR, X_MOTOR, -11, 11, FOLGA_CHAO + FUNDO, EIXO_Z + MOTOR_H / 2)
somar(chassi, berco)
canal = caixa("canal", -X_MOTOR - 1, X_MOTOR + 1, -(MOTOR_W / 2 + FOLGA), MOTOR_W / 2 + FOLGA, z_motor_baixo - FOLGA, EIXO_Z + MOTOR_H)
tirar(chassi, canal)
# furos M2 das presilhas (2 por motor)
for xm in (X_MOTOR / 2, -X_MOTOR / 2):
    for ym in (9.0, -9.0):
        tirar(chassi, cilindro("furo_m2", 0.85, 12, (xm, ym, EIXO_Z + MOTOR_H / 2 - 5), "z", 32))

# apoios no fundo para a placa da eletrônica (frente e trás)
for s in (1, -1):
    y0, y1 = sorted((s * (H - PAREDE), s * (H - PAREDE - 2.5)))
    somar(chassi, caixa("apoio", -X_MOTOR, X_MOTOR, y0, y1, CONVES_Z - 3, CONVES_Z))

# patins deslizantes (frente e trás), tocando o chão
for s in (1, -1):
    somar(chassi, esfera("patim", FOLGA_CHAO + 0.5, (0, s * (H - 7), FOLGA_CHAO + 0.5)))
tirar(chassi, caixa("chao", -50, 50, -50, 50, -10, 0))  # garante que nada passa do chão

# aberturas: USB do ESP32 na frente (lado da eletrônica, x > 0), chave liga/desliga atrás
X_ELETRONICA = 13.0    # centro da faixa da eletrônica sobre a placa
tirar(chassi, caixa("usb", X_ELETRONICA - 6, X_ELETRONICA + 6, H - PAREDE - 1, H + 1, CONVES_Z + 2, CONVES_Z + 8))
tirar(chassi, caixa("chave", X_ELETRONICA - CHAVE[0] / 2, X_ELETRONICA + CHAVE[0] / 2, -H - 1, -H + PAREDE + 1,
                    44 - CHAVE[1] / 2, 44 + CHAVE[1] / 2))
exportar(chassi, "chassi.stl")

# ======================= TAMPA =======================
limpar()
interno = LADO - 2 * PAREDE - 2 * FOLGA
tampa = caixa("tampa", -H, H, -H, H, 0, 2)
somar(tampa, caixa("aba", -interno / 2, interno / 2, -interno / 2, interno / 2, -3, 0.5))
tirar(tampa, caixa("aba_oca", -interno / 2 + 1.6, interno / 2 - 1.6, -interno / 2 + 1.6, interno / 2 - 1.6, -4, 0))
for x in (-22, 22):
    tirar(tampa, caixa("respiro", x - 6, x + 6, -2, 2, -5, 5))  # saída de calor e passagem da antena
exportar(tampa, "tampa.stl")

# ======================= PLACA DA ELETRÔNICA =======================
limpar()
lx = 2 * X_MOTOR - 2 * FOLGA
ly = LADO - 2 * PAREDE - 2 * FOLGA
placa = caixa("placa", -lx / 2, lx / 2, -ly / 2, ly / 2, 0, 2)
# metade x < 0: berço da bateria; metade x > 0: ESP32, driver e regulador em fila
somar(placa, caixa("divisoria", -0.5, 1.0, -ly / 2 + 6, ly / 2 - 6, 2, 5))   # guia lateral da bateria
for y in (-ly / 2 + 1, ly / 2 - 2.5):                                        # batentes nas pontas
    somar(placa, caixa("batente", -lx / 2 + 6, -3, y, y + 1.5, 2, 5))
# rasgos para a fita de velcro que abraça a bateria e passa por baixo da placa
for y in (-15, 15):
    for x0 in (-lx / 2 + 1.5, 1.8):
        tirar(placa, caixa("rasgo_velcro", x0, x0 + 2.2, y - 7, y + 7, -1, 6))
for y in (-12, 12):
    tirar(placa, caixa("passa_fio", 5, 21, y - 2.5, y + 2.5, -1, 3))
for x in (-lx / 2 + 4, lx / 2 - 4):
    for y in (-ly / 2 + 4, ly / 2 - 4):
        tirar(placa, cilindro("furo", 1.1, 6, (x, y, 1), "z", 32))
exportar(placa, "placa_eletronica.stl")

# ======================= PRESILHA DO MOTOR =======================
limpar()
presilha = caixa("presilha", -9, 9, -11, 11, 0, 2.5)
for y in (9.0, -9.0):
    tirar(presilha, cilindro("furo", 1.15, 6, (0, y, 1), "z", 32))
exportar(presilha, "presilha_motor.stl")

# ======================= RODA =======================
limpar()
roda = cilindro("roda", RODA_D / 2, RODA_L, (0, 0, RODA_L / 2), "z")
# canal para o anel de borracha (o-ring) que faz o pneu
anel = cilindro("anel", RODA_D / 2 + 1, 2.0, (0, 0, RODA_L / 2), "z")
tirar(anel, cilindro("anel_int", RODA_D / 2 - 1.5, 3.0, (0, 0, RODA_L / 2), "z"))
tirar(roda, anel)
# alívio de peso
for i in range(5):
    a = 2 * math.pi * i / 5
    tirar(roda, cilindro("alivio", 4.0, RODA_L * 3, (10 * math.cos(a), 10 * math.sin(a), RODA_L / 2), "z", 48))
# furo em D para o eixo do N20 (aperto: medida exata, sem folga)
furo = cilindro("furo_d", EIXO_MOTOR_D / 2, RODA_L * 3, (0, 0, RODA_L / 2), "z", 48)
tirar(furo, caixa("chato", EIXO_MOTOR_CHATO - EIXO_MOTOR_D / 2, 5, -5, 5, -10, 20))
tirar(roda, furo)
exportar(roda, "roda.stl")

print("PRONTO")
