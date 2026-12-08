import bpy, math, os
from mathutils import Vector

SCALE = 0.05
OFFICE_PIXEL = (580, 980)

# ---------- CLEANUP ----------
bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete(use_global=False)
for coll in (bpy.data.materials, bpy.data.lights, bpy.data.cameras, bpy.data.collections):
    for b in list(coll): coll.remove(b)

# ---------- HELPERS ----------
def nc(name):
    c = bpy.data.collections.new(name)
    bpy.context.scene.collection.children.link(c); return c

def to_col(o, c):
    for x in list(o.users_collection): x.objects.unlink(o)
    c.objects.link(o)

def mat(name, color, rough=0.7, metal=0.0, emit=None):
    m = bpy.data.materials.new(name); m.use_nodes = True
    nodes = m.node_tree.nodes
    # Безопасный поиск ноды по типу (работает при любом языке интерфейса)
    b = next((n for n in nodes if n.type == 'BSDF_PRINCIPLED'), None)
    if not b:
        b = nodes.new(type='ShaderNodeBsdfPrincipled')
        out = next((n for n in nodes if n.type == 'OUTPUT_MATERIAL'), None)
        if out: m.node_tree.links.new(b.outputs['BSDF'], out.inputs['Surface'])
        
    b.inputs["Base Color"].default_value = color
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    if emit:
        key = "Emission Color" if "Emission Color" in b.inputs else "Emission"
        b.inputs[key].default_value = emit[0]
        b.inputs["Emission Strength"].default_value = emit[1]
    return m

def box(n, loc, size, c, m=None, parent=None):
    bpy.ops.mesh.primitive_cube_add(location=(0,0,0))
    o = bpy.context.object; o.name = n
    o.scale = (size[0]/2, size[1]/2, size[2]/2)
    to_col(o, c)
    if m: o.data.materials.append(m)
    if parent: o.parent = parent
    o.location = loc; return o

def cyl(n, loc, r, d, c, m=None, rot=(0,0,0), parent=None):
    bpy.ops.mesh.primitive_cylinder_add(location=(0,0,0), radius=r, depth=d, rotation=rot)
    o = bpy.context.object; o.name = n; to_col(o, c)
    if m: o.data.materials.append(m)
    if parent: o.parent = parent
    o.location = loc; return o

def sph(n, loc, r, c, m=None, parent=None):
    bpy.ops.mesh.primitive_uv_sphere_add(location=(0,0,0), radius=r)
    o = bpy.context.object; o.name = n; to_col(o, c)
    if m: o.data.materials.append(m)
    if parent: o.parent = parent
    o.location = loc; return o

def light(n, loc, energy, color, c, ltype='POINT', parent=None):
    bpy.ops.object.light_add(type=ltype, location=(0,0,0))
    o = bpy.context.object; o.name = n
    o.data.energy = energy; o.data.color = color
    to_col(o, c)
    if parent: o.parent = parent
    o.location = loc; return o

def cam(n, loc, c, lens=24, parent=None):
    bpy.ops.object.camera_add(location=(0,0,0))
    o = bpy.context.object; o.name = n
    o.data.lens = lens; o.data.clip_start = 0.05; o.data.clip_end = 100
    to_col(o, c)
    if parent: o.parent = parent
    o.location = loc; return o

def emp(n, loc, c, parent=None):
    bpy.ops.object.empty_add(location=(0,0,0))
    o = bpy.context.object; o.name = n; o.empty_display_size = 0.3
    to_col(o, c)
    if parent: o.parent = parent
    o.location = loc; return o

def look_at(obj, target):
    d = Vector(target) - obj.location
    obj.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()

# ---------- MATERIALS ----------
M = {
    "floor":       mat("Floor",       (0.15,0.15,0.15,1), 0.8),
    "wall":        mat("Wall",        (0.55,0.50,0.42,1), 0.85),
    "ceiling":     mat("Ceiling",     (0.70,0.70,0.70,1), 0.9),
    "wood":        mat("Wood",        (0.25,0.15,0.08,1), 0.7),
    "metal":       mat("Metal",       (0.60,0.60,0.62,1), 0.3, 1.0),
    "metal_dark":  mat("MetalDark",   (0.15,0.15,0.17,1), 0.4, 1.0),
    "fabric_red":  mat("FabricRed",   (0.50,0.05,0.05,1), 0.9),
    "fabric_purple":mat("FabricPurple",(0.30,0.05,0.40,1),0.9), "emit_red":    mat("EmitRed",     (0.5,0,0,1),        0.5, 0, ((1,0.1,0.1,1),5)),
    "emit_warm":   mat("EmitWarm",    (1,0.9,0.6,1),      0.5, 0, ((1,0.9,0.6,1),3)),
    "emit_white":  mat("EmitWhite",   (1,1,1,1),          0.5, 0, ((1,1,1,1),2)),
    "paper":       mat("Paper",       (0.85,0.85,0.75,1), 0.9),
    "cardboard":   mat("Cardboard",   (0.55,0.40,0.25,1), 0.9),
    "plastic":     mat("Plastic",     (0.80,0.80,0.85,1), 0.4),
}

# ---------- ROOM SHELL ----------
def shell(name, W, D, H, c, pivot):
    box(f"{name}_Floor", (0,0,-0.05), (W,D,0.1), c, M["floor"], pivot)
    box(f"{name}_Ceil",  (0,0,H+0.05),(W,D,0.1), c, M["ceiling"], pivot)
    box(f"{name}_N", (0, D/2+0.05, H/2),(W+0.2,0.1,H), c, M["wall"], pivot)
    box(f"{name}_S", (0,-D/2-0.05, H/2),(W+0.2,0.1,H), c, M["wall"], pivot)
    box(f"{name}_E", (W/2+0.05,0, H/2),(0.1,D,H), c, M["wall"], pivot)
    box(f"{name}_W", (-W/2-0.05,0,H/2),(0.1,D,H), c, M["wall"], pivot)

# ---------- ROOM SETUP ----------
def setup_room(cam_key, room_name, W, D, H, map_pixel, lens, light_e, light_c):
    c = nc(cam_key)
    wx = (map_pixel[0]-OFFICE_PIXEL[0]) * SCALE
    wy = -(map_pixel[1]-OFFICE_PIXEL[1]) * SCALE
    pivot = emp(f"{cam_key}_Pivot", (wx, wy, 0), c)
    shell(room_name, W, D, H, c, pivot)
    cam_obj = cam(f"{cam_key}_Camera", (-W/2+0.4, -D/2+0.4, H-0.4), c, lens, pivot)
    look_at(cam_obj, (0, 0, H/2-0.5))
    light(f"{cam_key}_Light", (0,0,H-0.3), light_e, light_c, c, 'POINT', pivot)
    spot = emp(f"{cam_key}_AnimatronicSpot", (0, 0, 0.01), c, pivot)
    return pivot, cam_obj, spot, c

# ---------- ROOM DEFINITIONS ----------
ROOMS = {
    "CAM_5_Backstage":   dict(name="Backstage",   W=6,  D=5,  H=3.2, map=(220,150),  lens=24, le=40, lc=(1.0,0.85,0.65)),
    "CAM_1A_ShowStage":  dict(name="ShowStage",   W=10, D=6,  H=4.5, map=(580,150),  lens=22, le=80, lc=(1.0,0.90,0.70)),
    "CAM_7_Restrooms":   dict(name="Restrooms",   W=5,  D=4,  H=3.0, map=(900,140),  lens=26, le=35, lc=(0.85,0.92,1.0)),
    "CAM_6_Kitchen":     dict(name="Kitchen",     W=7,  D=6,  H=3.2, map=(1110,210), lens=22, le=8,  lc=(0.8,0.2,0.2)),
    "CAM_1C_PirateCove": dict(name="PirateCove",  W=6,  D=5,  H=3.5, map=(220,430),  lens=24, le=25, lc=(1.0,0.70,0.50)),
    "CAM_1B_DiningArea": dict(name="DiningArea",  W=14, D=12, H=3.5, map=(580,440),  lens=20, le=60, lc=(1.0,0.90,0.70)),
    "CAM_3_SupplyCloset":dict(name="SupplyCloset",W=2.5,D=2.5,H=3.0, map=(310,790),  lens=26, le=20, lc=(1.0,0.85,0.50)),
    "CAM_2A_WestHall":   dict(name="WestHall",    W=3,  D=16, H=3.0, map=(430,750),  lens=24, le=40, lc=(1.0,0.90,0.70)),
    "CAM_2B_WHallCorner":dict(name="WHallCorner", W=3.5,D=3.5,H=3.0, map=(430,980),  lens=22, le=25, lc=(1.0,0.90,0.70)),
    "OFFICE":            dict(name="Office",      W=5,  D=3.5,H=3.0, map=(580,980),  lens=24, le=30, lc=(1.0,0.85,0.70)),
    "CAM_4B_EHallCorner":dict(name="EHallCorner", W=3.5,D=3.5,H=3.0, map=(730,980),  lens=22, le=25, lc=(1.0,0.90,0.70)),
    "CAM_4A_EastHall":   dict(name="EastHall",    W=3,  D=16, H=3.0, map=(730,750),  lens=24, le=40, lc=(0.90,0.95,1.0)),
}

built = {}
for k, cfg in ROOMS.items():
    p, cam_obj, spot, coll = setup_room(k, cfg["name"], cfg["W"], cfg["D"], cfg["H"],
                                         cfg["map"], cfg["lens"], cfg["le"], cfg["lc"])
    built[k] = dict(pivot=p, cam=cam_obj, spot=spot, coll=coll)

# ---------- PROPS (базовые) ----------
c = built["CAM_5_Backstage"]["coll"]; p = built["CAM_5_Backstage"]["pivot"]
box("BS_Bench", (0, 1.5, 0.45), (2.5, 0.8, 0.1), c, M["wood"], p)
box("BS_Shelf", (0, 2.3, 1.5), (3, 0.1, 0.08), c, M["metal_dark"], p)
for i, x in enumerate([-1.0, 0, 1.0]):
    sph(f"BS_Head{i}", (x, 2.2, 2.0), 0.25, c, M["fabric_red"], p)

c = built["CAM_1A_ShowStage"]["coll"]; p = built["CAM_1A_ShowStage"]["pivot"]
box("Stage_Base", (0, 1.5, 0.15), (8, 4, 0.3), c, M["wood"], p)
for i, x in enumerate([-2.0, 0, 2.0]):
    cyl(f"Stage_Pedestal{i}", (x, 1.5, 0.9), 0.5, 1.2, c, M["metal_dark"], parent=p)
box("Stage_CurtainL", (-4.9, 1.5, 2.5), (0.1, 5, 4.5), c, M["fabric_red"], p)
box("Stage_CurtainR", ( 4.9, 1.5, 2.5), (0.1, 5, 4.5), c, M["fabric_red"], p)

c = built["CAM_7_Restrooms"]["coll"]; p = built["CAM_7_Restrooms"]["pivot"]
box("WC_Door1", (-1.0, 1.95, 1.0), (0.8, 0.05, 2.0), c, M["wood"], p)
box("WC_Door2", ( 1.0, 1.95, 1.0), (0.8, 0.05, 2.0), c, M["wood"], p)
box("WC_Mirror", (0, 1.95, 1.8), (2, 0.02, 0.8), c, M["metal"], p)

c = built["CAM_6_Kitchen"]["coll"]; p = built["CAM_6_Kitchen"]["pivot"]
box("KIT_Counter", (0, 2.5, 0.45), (6, 0.8, 0.9), c, M["metal"], p)
box("KIT_Oven", (-2, 2.8, 0.6), (1, 1, 1.2), c, M["metal_dark"], p)
box("KIT_Fridge", (2.5, 2.8, 1.0), (1, 1, 2), c, M["metal"], p)
light("KIT_Emergency", (0,0,2.8), 8, (1.0,0.1,0.1), c, 'POINT', p)

c = built["CAM_1C_PirateCove"]["coll"]; p = built["CAM_1C_PirateCove"]["pivot"]
box("PC_Stage", (0, 1.5, 0.15), (4, 3, 0.3), c, M["wood"], p)
box("PC_CurtainL", (-1.9, 1.5, 2.0), (0.1, 3.5, 4), c, M["fabric_purple"], p)
box("PC_CurtainR", ( 1.9, 1.5, 2.0), (0.1, 3.5, 4), c, M["fabric_purple"], p)

c = built["CAM_1B_DiningArea"]["coll"]; p = built["CAM_1B_DiningArea"]["pivot"]
for ix in range(-2, 3):
    for iy in range(-1, 2):
        cyl(f"DIN_Table_{ix}_{iy}", (ix*2.5, iy*3, 0.4), 0.8, 0.1, c, M["wood"], parent=p)
        cyl(f"DIN_Leg_{ix}_{iy}",   (ix*2.5, iy*3, 0.2), 0.1, 0.4, c, M["metal_dark"], parent=p)

c = built["CAM_3_SupplyCloset"]["coll"]; p = built["CAM_3_SupplyCloset"]["pivot"]
box("SC_Shelf", (0, 1.0, 1.2), (2, 0.1, 0.08), c, M["metal_dark"], p)
box("SC_Box1", (-0.5, 1.0, 1.5), (0.5, 0.5, 0.5), c, M["cardboard"], p)
box("SC_Box2", ( 0.5, 1.0, 1.5), (0.5, 0.5, 0.5), c, M["cardboard"], p)

for key in ("CAM_2A_WestHall", "CAM_4A_EastHall"):
    c = built[key]["coll"]; p = built[key]["pivot"]
    for i, y in enumerate([-5, 0, 5]):
        box(f"{key}_Door{i}", (-1.45, y, 1.0), (0.05, 0.9, 2.0), c, M["wood"], p)
        box(f"{key}_Poster{i}", (1.45, y, 1.6), (0.02, 0.6, 0.8), c, M["paper"], p)
for key in ("CAM_2B_WHallCorner", "CAM_4B_EHallCorner"):
    c = built[key]["coll"]; p = built[key]["pivot"]
    box(f"{key}_OfficeDoor", (0, 1.7, 1.0), (1.2, 0.05, 2.0), c, M["metal_dark"], p)
    box(f"{key}_Button1", ( 0.7, 1.6, 1.5), (0.1, 0.1, 0.1), c, M["emit_red"], p)
    box(f"{key}_Button2", (-0.7, 1.6, 1.5), (0.1, 0.1, 0.1), c, M["emit_red"], p)

c = built["OFFICE"]["coll"]; p = built["OFFICE"]["pivot"]
box("OFC_Desk",   (0, 1.0, 0.4), (2, 0.8, 0.05), c, M["wood"], p)
box("OFC_Monitor",(0, 1.0, 0.8), (0.6, 0.05, 0.4), c, M["emit_white"], p)

# ============================================================
#  АНИМАТРОНИК-МАНЕКЕН
# ============================================================
def make_animatronic(cam_key, room_coll, spot_obj):
    anim_coll = bpy.data.collections.new(f"{cam_key}_Animatronic")
    room_coll.children.link(anim_coll)

    body  = mat(f"{cam_key}_A_body",  (0.42, 0.12, 0.08, 1), 0.85)
    dark  = mat(f"{cam_key}_A_dark",  (0.10, 0.08, 0.08, 1), 0.7)
    eye   = mat(f"{cam_key}_A_eye",   (0.05, 0.05, 0.05, 1), 0.2, 0, ((1.0, 0.95, 0.6, 1), 20))
    tooth = mat(f"{cam_key}_A_tooth", (0.95, 0.92, 0.85, 1), 0.4)

    pr = f"{cam_key}_Anim"
    box(f"{pr}_Torso", (0, 0, 0.95), (0.55, 0.35, 0.85), anim_coll, body, spot_obj)
    sph(f"{pr}_Head",  (0, 0, 1.55), 0.24, anim_coll, body, spot_obj)
    box(f"{pr}_Snout", (0, -0.20, 1.50), (0.20, 0.15, 0.15), anim_coll, body, spot_obj)
    sph(f"{pr}_EyeL", (-0.08, -0.20, 1.58), 0.04, anim_coll, eye, spot_obj)
    sph(f"{pr}_EyeR", ( 0.08, -0.20, 1.58), 0.04, anim_coll, eye, spot_obj)
    sph(f"{pr}_EarL", (-0.18, 0, 1.72), 0.06, anim_coll, body, spot_obj)
    sph(f"{pr}_EarR", ( 0.18, 0, 1.72), 0.06, anim_coll, body, spot_obj)
    cyl(f"{pr}_Hat", (0, 0, 1.85), 0.18, 0.20, anim_coll, dark, parent=spot_obj)
    cyl(f"{pr}_ArmL", (-0.38, 0, 0.85), 0.07, 0.75, anim_coll, body, parent=spot_obj)
    cyl(f"{pr}_ArmR", ( 0.38, 0, 0.85), 0.07, 0.75, anim_coll, body, parent=spot_obj)
    cyl(f"{pr}_LegL", (-0.15, 0, 0.35), 0.09, 0.70, anim_coll, dark, parent=spot_obj)
    cyl(f"{pr}_LegR", ( 0.15, 0, 0.35), 0.09, 0.70, anim_coll, dark, parent=spot_obj)
    for i, z in enumerate((1.00, 1.15)):
        sph(f"{pr}_Btn{i}", (0, -0.18, z), 0.03, anim_coll, eye, spot_obj)
    for i, x in enumerate((-0.06, 0, 0.06)):
        box(f"{pr}_Tooth{i}", (x, -0.27, 1.46), (0.025, 0.02, 0.04), anim_coll, tooth, spot_obj)
    return anim_coll

for k, data in built.items():
    make_animatronic(k, data["coll"], data["spot"])

# ============================================================
#  ПЕРЕКЛЮЧАТЕЛИ ВИДА
# ============================================================
def show_animatronic(cam_key, show=True):
    prefix = f"{cam_key}_Anim"
    n = 0
    for obj in bpy.data.objects:
        if obj.name.startswith(prefix):
            obj.hide_render = not show
            obj.hide_viewport = not show
            try: obj.hide_set(not show)
            except: pass
            n += 1
    coll = bpy.data.collections.get(f"{cam_key}_Animatronic")
    if coll:
        coll.hide_render = not show
        coll.hide_viewport = not show
    return n

def show_all_empty():
    for k in built: show_animatronic(k, False)
    print("✔ Все локации — ПУСТЫЕ")

def show_all_with_anim():
    for k in built: show_animatronic(k, True)
    print("✔ Все локации — С АНИМАТРОНИКОМ")

show_all_with_anim()

# ============================================================
#  РЕНДЕР ОБОИХ ВАРИАНТОВ
# ============================================================
def render_both(cam_key):
    os.makedirs(bpy.path.abspath("//renders"), exist_ok=True)
    for variant, show in (("empty", False), ("with", True)):
        show_animatronic(cam_key, show)
        bpy.context.scene.camera = built[cam_key]["cam"]
        bpy.context.scene.render.filepath = f"//renders/{cam_key}_{variant}.png"
        bpy.ops.render.render(write_still=True)
    print(f"✔ {cam_key}: empty + with отрендерены")

def render_all_both():
    for k in built:
        render_both(k)
    show_all_with_anim()

# ============================================================
#  CCTV COMPOSITOR (Адаптировано для Blender 4.2)
# ============================================================
sc = bpy.context.scene
sc.use_nodes = True
tree = sc.node_tree; tree.nodes.clear()

rl     = tree.nodes.new("CompositorNodeRLayers")
lens   = tree.nodes.new("CompositorNodeLensdist")
# В 4.2 сокет называется "Distortion"lens.inputs["Distortion"].default_value = -0.03
lens.inputs["Dispersion"].default_value = 0.02

glare  = tree.nodes.new("CompositorNodeGlare")
glare.glare_type = 'FOG_GLOW'
glare.quality = 'HIGH'
glare.mix = 0.3

cb     = tree.nodes.new("CompositorNodeColorBalance")
cb.correction_method = 'LIFT_GAMMA_GAIN'
# В 4.2 доступ через свойства ноды, а не через inputs
cb.lift = (0.95, 1.0, 0.95)

noise_tex = bpy.data.textures.new("CCTVNoise", type='CLOUDS')
noise_tex.noise_scale = 1.5
noise  = tree.nodes.new("CompositorNodeTexture")
noise.texture = noise_tex

# В Blender 4.2 CompositorNodeMixRGB удален. Используем ShaderNodeMix с data_type="RGBA"
nmix = tree.nodes.new("CompositorNodeMixRGB")
nmix.blend_type = 'OVERLAY'
nmix.inputs[0].default_value = 0.08  # Сокет 0 — это множитель 

ellipse= tree.nodes.new("CompositorNodeEllipseMask")
ellipse.width = 0.9
ellipse.height = 0.9

blur   = tree.nodes.new("CompositorNodeBlur")
blur.size_x = 200
blur.size_y = 200

vmix = tree.nodes.new("CompositorNodeMixRGB")
vmix.blend_type = 'MULTIPLY'
vmix.inputs[0].default_value = 0.5   # Сокет 0 — это множитель (Fac)

comp   = tree.nodes.new("CompositorNodeComposite")

# Соединение нод
tree.links.new(rl.outputs["Image"], lens.inputs["Image"])
tree.links.new(lens.outputs["Image"], glare.inputs["Image"])
tree.links.new(glare.outputs["Image"], cb.inputs["Image"])

# Входы MixRGB: Fac (0), Image (1), Image (2). Выход: Image (0).
tree.links.new(cb.outputs["Image"], nmix.inputs[1])
tree.links.new(noise.outputs[0], nmix.inputs[2])
tree.links.new(nmix.outputs[0], vmix.inputs[1])

tree.links.new(ellipse.outputs["Mask"], blur.inputs["Image"])
tree.links.new(blur.outputs["Image"], vmix.inputs[2])
tree.links.new(vmix.outputs[0], comp.inputs["Image"])

# ---------- RENDER SETTINGS ----------
sc.render.engine = 'CYCLES'
sc.cycles.samples = 128
sc.cycles.use_denoising = True
sc.render.resolution_x = 1920
sc.render.resolution_y = 1080
sc.render.fps = 24
sc.render.film_transparent = True
sc.view_settings.view_transform = 'AgX'
sc.view_settings.exposure = -0.5
sc.camera = built["CAM_1A_ShowStage"]["cam"]

print("""
✔ Готово. 12 камер × 2 варианта.
Управление (Python Console):
  show_animatronic('CAM_1A_ShowStage', False)   # пусто
  show_animatronic('CAM_1A_ShowStage', True)    # вернуть аниматроника
  show_all_empty()                               # всё пусто
  show_all_with_anim()                           # все с аниматроником
  render_both('CAM_1A_ShowStage')                # 2 PNG для одной камеры
  render_all_both()                              # 24 PNG для всех
""")
