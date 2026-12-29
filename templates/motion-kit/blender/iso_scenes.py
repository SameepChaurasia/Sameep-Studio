"""Motion kit — Blender isometric company scenes (iso_company_build).

Each scene is built procedurally with PBR materials under a true-isometric orthographic camera and animated by a
frame-change handler (every transform is a pure function of the frame): the plant constructs itself floor by floor,
then its machines run (trucks, conveyors, kilns, cranes, ladles, rollers, towers). Eevee on the GPU, 4 CPU threads.

Usage (headless):  blender -b --factory-startup -P iso_scenes.py -- <scene> <out_dir> [seconds] [WxH]
Scenes: cement, smelter, fibre, telecom, finance, rolling, cars, jute, money, paint
Writes <out_dir>/<scene>/f_0001.jpg ...; encode with ffmpeg (h264_nvenc) afterwards.
"""
import math
import sys
from pathlib import Path

import bpy
from mathutils import Vector

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
SCENE = argv[0] if argv else 'cement'
OUT = Path(argv[1] if len(argv) > 1 else '.') / SCENE
SECONDS = float(argv[2]) if len(argv) > 2 else 12.0
W, H = (int(x) for x in (argv[3] if len(argv) > 3 else '1920x1080').split('x'))
FPS = 30
FRAMES = int(round(SECONDS * FPS))

GOLD, SLATE, IVORY, STEEL = (0.83, 0.69, 0.22), (0.17, 0.2, 0.26), (0.85, 0.82, 0.75), (0.36, 0.52, 0.69)
ANIM = []          # callables f(t_seconds) run every frame


# ------------------------------------------------------------------ helpers
def ease(x):
    x = min(1.0, max(0.0, x))
    return 4 * x * x * x if x < 0.5 else 1 - (-2 * x + 2) ** 3 / 2


def ease_out(x):
    x = min(1.0, max(0.0, x))
    return 1 - (1 - x) ** 3


def material(name, color, metal=0.0, rough=0.5, emit=None, emit_strength=0.0, alpha=1.0, transmission=0.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    bsdf = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
    bsdf.inputs['Base Color'].default_value = (*color, 1)
    bsdf.inputs['Metallic'].default_value = metal
    bsdf.inputs['Roughness'].default_value = rough
    if emit:
        bsdf.inputs['Emission Color'].default_value = (*emit, 1)
        bsdf.inputs['Emission Strength'].default_value = emit_strength
    if transmission:
        bsdf.inputs['Transmission Weight'].default_value = transmission
    if alpha < 1:
        bsdf.inputs['Alpha'].default_value = alpha
    return m


MATS = {}


def mats():
    if not MATS:
        MATS.update(
            concrete=material('concrete', (0.46, 0.45, 0.43), 0.0, 0.8),
            concrete_dark=material('concrete_dark', (0.22, 0.23, 0.25), 0.0, 0.75),
            steel=material('steel', (0.62, 0.64, 0.68), 1.0, 0.32),
            dark_steel=material('dark_steel', (0.12, 0.13, 0.15), 0.9, 0.4),
            gold=material('gold', GOLD, 1.0, 0.25),
            slate=material('slate', SLATE, 0.2, 0.55),
            ivory=material('ivory', IVORY, 0.0, 0.6),
            accent=material('accent', STEEL, 0.4, 0.35),
            glass=material('glass', (0.55, 0.68, 0.8), 0.1, 0.05, transmission=0.7),
            asphalt=material('asphalt', (0.07, 0.075, 0.085), 0.0, 0.9),
            grass=material('ground', (0.075, 0.08, 0.095), 0.0, 0.85),
            molten=material('molten', (1.0, 0.45, 0.08), 0.0, 0.3, emit=(1.0, 0.42, 0.06), emit_strength=18),
            glow_window=material('window', (1.0, 0.85, 0.55), 0.0, 0.4, emit=(1.0, 0.82, 0.5), emit_strength=6),
            red=material('truck_red', (0.55, 0.08, 0.06), 0.3, 0.4),
            white=material('white_paint', (0.9, 0.9, 0.88), 0.2, 0.35),
            water=material('water', (0.08, 0.16, 0.2), 0.2, 0.08),
            brick=material('brick', (0.45, 0.2, 0.13), 0.0, 0.85),
            jute=material('jute', (0.72, 0.58, 0.32), 0.0, 0.9),
            fibre=material('fibre', (0.95, 0.95, 0.93), 0.0, 0.7),
            aluminium=material('aluminium', (0.8, 0.82, 0.85), 1.0, 0.18),
        )
    return MATS


def add(obj, mat):
    obj.data.materials.append(mat)
    return obj


def box(name, size, loc, mat, bevel=0.0):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc)
    o = bpy.context.object
    o.name = name
    o.scale = size
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    if bevel:
        mod = o.modifiers.new('bevel', 'BEVEL'); mod.width = bevel; mod.segments = 3
    return add(o, mat)


def cyl(name, r, depth, loc, mat, rot=(0, 0, 0), verts=48):
    bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=depth, location=loc, rotation=rot, vertices=verts)
    o = bpy.context.object
    o.name = name
    bpy.ops.object.shade_smooth()
    return add(o, mat)


def origin_to_bottom(o):
    """Move the mesh so the object's origin sits at its base (scales up from the ground)."""
    zmin = min(v.co.z for v in o.data.vertices)
    for v in o.data.vertices:
        v.co.z -= zmin
    o.location.z += zmin


def grow(o, t0, dur=0.7):
    """Floor-by-floor construction: the piece rises out of the ground at t0."""
    origin_to_bottom(o)
    base_z = o.location.z
    o.scale.z = 0.001

    def f(t):
        k = ease_out((t - t0) / dur)
        o.scale.z = max(0.001, k)
        o.location.z = base_z
        o.hide_render = k <= 0.001
    ANIM.append(f)


def drop(o, t0, h=6.0, dur=0.6):
    z = o.location.z

    def f(t):
        k = ease_out((t - t0) / dur)
        o.location.z = z + (1 - k) * h
        o.hide_render = t < t0
    ANIM.append(f)


def mover(o, start, end, t0, t1, loop=False):
    """Linear travel from start to end between t0 and t1 (vehicles, belts)."""
    a, b = Vector(start), Vector(end)

    def f(t):
        if loop:
            k = ((t - t0) / (t1 - t0)) % 1.0
        else:
            k = min(1.0, max(0.0, (t - t0) / (t1 - t0)))
        o.location = a.lerp(b, k)
    ANIM.append(f)


def spin(o, axis, speed, t0=0.0):
    i = 'XYZ'.index(axis)
    base = o.rotation_euler[i]

    def f(t):
        o.rotation_euler[i] = base + speed * max(0.0, t - t0)
    ANIM.append(f)


def truck(name, loc, color_mat):
    parts = [box(name + '_cab', (1.1, 1.0, 1.0), (loc[0] + 1.3, loc[1], loc[2] + 0.75), color_mat, 0.08),
             box(name + '_bed', (2.4, 1.05, 1.15), (loc[0] - 0.5, loc[1], loc[2] + 0.85), mats()['concrete_dark'], 0.05)]
    for dx in (-1.2, 0.0, 1.3):
        for dy in (-0.5, 0.5):
            parts.append(cyl(name + '_w', 0.28, 0.2, (loc[0] + dx, loc[1] + dy, loc[2] + 0.28), mats()['dark_steel'], rot=(math.pi / 2, 0, 0), verts=24))
    root = bpy.data.objects.new(name, None)
    bpy.context.collection.objects.link(root)
    root.location = loc
    for p in parts:
        p.parent = root
        p.location -= Vector(loc)
    return root


def ground(size=400, mat=None):
    bpy.ops.mesh.primitive_plane_add(size=size, location=(0, 0, 0))
    return add(bpy.context.object, mat or mats()['grass'])


def road(y, length=60, width=3.0):
    r = box('road', (length, width, 0.04), (0, y, 0.02), mats()['asphalt'])
    for i in range(int(length / 3)):
        box('lane', (1.2, 0.12, 0.01), (-length / 2 + i * 3, y, 0.045), mats()['ivory'])
    return r


def setup_world_and_camera(ortho=34.0, target=(0, 0, 2)):
    scene = bpy.context.scene
    scene.render.engine = 'BLENDER_EEVEE'
    scene.render.resolution_x, scene.render.resolution_y = W, H
    scene.render.fps = FPS
    scene.frame_start, scene.frame_end = 1, FRAMES
    scene.render.threads_mode = 'FIXED'
    scene.render.threads = 4
    for attr, value in (('view_transform', 'AgX'), ('look', 'AgX - Medium High Contrast')):
        try:
            setattr(scene.view_settings, attr, value)
        except TypeError as error:
            print('colour management:', error)
    print('VIEW', scene.view_settings.view_transform, scene.view_settings.look)
    ee = scene.eevee
    ee.taa_render_samples = 32
    for prop, value in (('use_shadows', True), ('use_raytracing', False), ('shadow_ray_count', 2), ('shadow_step_count', 6)):
        if hasattr(ee, prop):
            setattr(ee, prop, value)
    world = bpy.data.worlds.new('world'); scene.world = world
    world.use_nodes = True
    bg = next(n for n in world.node_tree.nodes if n.type == 'BACKGROUND')
    bg.inputs['Color'].default_value = (0.2, 0.23, 0.3, 1)
    bg.inputs['Strength'].default_value = 0.55
    bpy.ops.object.light_add(type='SUN', location=(10, -10, 20))
    sun = bpy.context.object
    sun.data.energy = 5.5
    sun.data.angle = math.radians(3.5)     # soft shadow edge
    sun.data.color = (1.0, 0.95, 0.86)
    sun.rotation_euler = (math.radians(52), 0, math.radians(-75))   # from the side: shadows fall across the frame
    bpy.ops.object.light_add(type='AREA', location=(-14, 10, 16))
    fill = bpy.context.object
    fill.data.energy = 1200; fill.data.size = 20; fill.data.color = (0.8, 0.86, 1.0)
    fill.rotation_euler = (math.radians(-40), math.radians(-30), 0)
    cam_data = bpy.data.cameras.new('iso'); cam_data.type = 'ORTHO'; cam_data.ortho_scale = ortho
    cam = bpy.data.objects.new('iso', cam_data); bpy.context.collection.objects.link(cam)
    scene.camera = cam
    # true isometric: 35.264 degrees of elevation, 45 degrees of azimuth
    cam.rotation_euler = (math.radians(90 - 35.264), 0, math.radians(45))
    d = 60
    direction = cam.rotation_euler.to_matrix() @ Vector((0, 0, 1))
    tgt = Vector(target)
    base = tgt + direction * d

    def drift(t):   # a slow lateral drift keeps the composition alive without zooming
        cam.location = base + cam.rotation_euler.to_matrix() @ Vector((math.sin(t * 0.12) * 0.8 - 0.4, 0, 0))
        cam_data.ortho_scale = ortho * (1.0 - 0.04 * ease(t / SECONDS))
    ANIM.append(drift)
    return cam


# ------------------------------------------------------------------ scenes
def scene_cement():
    m = mats()
    ground(); road(-9)
    # silos: ring segments stack up one by one
    for s, x in enumerate((-6, -3.4)):
        for i in range(8):
            seg = cyl(f'silo{s}_{i}', 1.2, 1.0, (x, 3, 0.5 + i * 1.02), m['concrete'])
            grow(seg, 0.3 + s * 0.4 + i * 0.22, 0.4)
        cap = cyl(f'silocap{s}', 1.25, 0.25, (x, 3, 8.3), m['steel'])
        drop(cap, 2.4 + s * 0.4)
    # preheater tower: floors stacking
    for i in range(10):
        fl = box(f'pre{i}', (2.6, 2.6, 0.95), (2.5, 4, 0.5 + i * 1.0), m['concrete_dark'] if i % 2 else m['concrete'], 0.04)
        grow(fl, 0.6 + i * 0.25, 0.35)
    stack = cyl('chimney', 0.35, 6, (4.3, 5.6, 13), m['steel']); grow(stack, 3.2, 0.6)
    # rotary kiln: tilted, turning, glowing mouth
    tilt = bpy.data.objects.new('kiln_tilt', None); bpy.context.collection.objects.link(tilt)
    tilt.location = (0, -1.5, 1.6); tilt.rotation_euler = (0, math.radians(88), 0)
    kiln = cyl('kiln', 0.9, 12, (0, 0, 0), m['steel'], verts=12)
    kiln.parent = tilt
    bpy.ops.object.shade_flat()
    for i in range(5):
        band = cyl(f'kband{i}', 0.98, 0.25, (0, 0, -5 + i * 2.5), m['gold'], verts=12)
        band.parent = kiln
    drop(tilt, 1.4, 4)
    spin(kiln, 'Z', 1.4, 2.0)
    mouth = cyl('mouth', 0.7, 0.1, (-6.05, -1.5, 1.5), m['molten'], rot=(0, math.radians(90), 0)); grow(mouth, 2.2, 0.3)
    # conveyor with clinker blocks
    box('belt', (12, 1.0, 0.25), (1, -5, 0.9), m['dark_steel'])
    for i in range(18):
        b = box(f'clinker{i}', (0.5, 0.5, 0.35), (0, -5, 1.2), m['concrete_dark'], 0.05)
        mover(b, (-7 - i * 1.4, -5, 1.2), (19 - i * 1.4, -5, 1.2), 0.0, SECONDS)
    # trucks on the road
    for i in range(4):
        tr = truck(f'truck{i}', (0, -9, 0), m['red'] if i % 2 else m['white'])
        mover(tr, (-34 + i * 9, -9, 0), (34 + i * 9, -9, 0), 0.0, SECONDS * 1.6)
    return dict(ortho=34, target=(0, 0, 3))


def scene_smelter():
    m = mats()
    ground(); road(-10)
    for i in range(9):   # potline hall assembling bay by bay
        bay = box(f'bay{i}', (2.4, 7, 4.2), (-9.6 + i * 2.45, 2, 2.1), m['concrete'] if i % 2 else m['concrete_dark'], 0.05)
        grow(bay, 0.2 + i * 0.22, 0.45)
        roof = box(f'roof{i}', (2.4, 7.4, 0.3), (-9.6 + i * 2.45, 2, 4.4), m['steel'])
        drop(roof, 1.0 + i * 0.22, 4)
        win = box(f'vent{i}', (1.4, 0.06, 0.6), (-9.6 + i * 2.45, -1.53, 3.3), m['glow_window'])
        drop(win, 1.3 + i * 0.22, 0.01, 0.2)
    rail = box('rail', (22, 0.3, 0.3), (0, -3, 6), m['dark_steel']); grow(rail, 2.4, 0.4)
    crane = box('crane', (1.6, 3.0, 0.8), (0, -3, 5.6), m['gold'], 0.05); drop(crane, 2.8)
    ANIM.append(lambda t: setattr(crane, 'location', Vector((math.sin(max(0, t - 3.2) * 0.45) * 8, -3, 5.6 if t > 3.4 else crane.location.z))))
    # ladle pouring a glowing stream into moulds
    ladle = cyl('ladle', 1.0, 1.6, (6, -6, 2.4), m['dark_steel']); drop(ladle, 1.6)
    ANIM.append(lambda t: setattr(ladle, 'rotation_euler', (0, math.radians(-38) * ease((t - 3.0) / 1.5), 0)))
    stream = cyl('stream', 0.12, 2.2, (6.9, -6, 1.2), m['molten'], verts=16)
    ANIM.append(lambda t: setattr(stream, 'hide_render', t < 4.2))
    for i in range(10):
        mould = box(f'mould{i}', (0.9, 0.9, 0.3), (0, -6, 0.25), m['dark_steel'])
        mover(mould, (7 - i * 1.3, -6, 0.25), (-12 - i * 1.3, -6, 0.25), 4.0, SECONDS + 4)
        fill = box(f'metal{i}', (0.7, 0.7, 0.12), (0, -6, 0.42), m['molten'])
        mover(fill, (7 - i * 1.3, -6, 0.42), (-12 - i * 1.3, -6, 0.42), 4.0, SECONDS + 4)
    for i in range(3):
        tr = truck(f'truck{i}', (0, -10, 0), m['white'])
        mover(tr, (34 - i * 11, -10, 0), (-34 - i * 11, -10, 0), 0.0, SECONDS * 1.5)
    return dict(ortho=32, target=(0, -1, 2.5))


def scene_fibre():
    m = mats()
    ground(); road(-10)
    for i in range(4):
        tank = cyl(f'tank{i}', 1.3, 5, (-8 + i * 3, 5, 2.5), m['white']); grow(tank, 0.2 + i * 0.3, 0.7)
        band = cyl(f'tankband{i}', 1.33, 0.2, (-8 + i * 3, 5, 4.4), m['gold']); drop(band, 1.4 + i * 0.3, 3)
    hall = box('hall', (14, 5, 3.2), (2, 0, 1.6), m['concrete'], 0.05); grow(hall, 0.8, 0.9)
    for i in range(6):   # spinning machines: spools turning
        base = box(f'spinner{i}', (1.4, 1.2, 1.0), (-5 + i * 2.2, -4.2, 0.5), m['dark_steel'], 0.05); grow(base, 1.6 + i * 0.15, 0.4)
        spool = cyl(f'spool{i}', 0.45, 0.9, (-5 + i * 2.2, -4.2, 1.5), m['fibre'], rot=(math.pi / 2, 0, 0)); drop(spool, 2.2 + i * 0.15, 2)
        spin(spool, 'Y', 6.0, 2.8)
    box('belt', (16, 1.0, 0.2), (0, -6.6, 0.6), m['dark_steel'])
    for i in range(14):
        bale = box(f'bale{i}', (0.9, 0.8, 0.6), (0, -6.6, 1.0), m['fibre'], 0.08)
        mover(bale, (-9 - i * 1.6, -6.6, 1.0), (15 - i * 1.6, -6.6, 1.0), 0.0, SECONDS)
    pipe = cyl('pipe', 0.25, 12, (-2, 2.6, 3.6), m['steel'], rot=(0, math.pi / 2, 0)); grow(pipe, 1.8, 0.6)
    for i in range(3):
        tr = truck(f'truck{i}', (0, -10, 0), m['red'])
        mover(tr, (-34 + i * 12, -10, 0), (34 + i * 12, -10, 0), 0.0, SECONDS * 1.5)
    return dict(ortho=32, target=(0, -1, 2))


def scene_telecom():
    m = mats()
    ground()
    for bx in range(-3, 4):      # a city grid of low blocks with lit windows
        for by in range(-3, 4):
            if (bx, by) in ((0, 0), (-2, 2), (2, -2)):
                continue
            h = 1.5 + ((bx * 7 + by * 13) % 5) * 0.8
            b = box(f'blk{bx}{by}', (2.2, 2.2, h), (bx * 3.4, by * 3.4, h / 2), m['concrete_dark'] if (bx + by) % 2 else m['slate'], 0.04)
            grow(b, 0.1 + abs(bx + by) * 0.08, 0.5)
    rings = []
    for k, (tx, ty) in enumerate(((0, 0), (-6.8, 6.8), (6.8, -6.8))):
        for i in range(8):   # lattice tower sections stacking
            sec = cyl(f'tw{k}_{i}', 0.55 - i * 0.04, 1.2, (tx, ty, 0.6 + i * 1.2), m['steel'], verts=4)
            sec.modifiers.new('wire', 'WIREFRAME').thickness = 0.06
            grow(sec, 0.8 + k * 0.5 + i * 0.18, 0.3)
        for a in range(3):
            panel = box(f'ant{k}{a}', (0.25, 0.7, 1.1), (tx + math.cos(a * 2.1) * 0.5, ty + math.sin(a * 2.1) * 0.5, 9.4), m['white'], 0.03)
            drop(panel, 2.6 + k * 0.5 + a * 0.1, 3)
        for r in range(3):
            bpy.ops.mesh.primitive_torus_add(major_radius=1.0, minor_radius=0.04, location=(tx, ty, 9.6))
            ring = bpy.context.object; add(ring, m['gold'])
            rings.append((ring, 3.2 + k * 0.5 + r * 0.9))
    def signals(t):
        for ring, t0 in rings:
            if t < t0:
                ring.hide_render = True; continue
            k = ((t - t0) / 2.7) % 1.0      # rings travel outward and are replaced, like broadcast waves
            ring.hide_render = False
            ring.scale = (0.5 + k * 5, 0.5 + k * 5, 1)
    ANIM.append(signals)
    return dict(ortho=34, target=(0, 0, 3))


def scene_finance():
    m = mats()
    ground(); road(-10)
    floors = 18
    for i in range(floors):    # glass tower assembling, each floor lights up as it lands
        slab = box(f'floor{i}', (5, 5, 0.12), (0, 2, 0.5 + i * 0.75), m['gold'])
        drop(slab, 0.3 + i * 0.22, 3, 0.4)
        glass = box(f'glass{i}', (4.7, 4.7, 0.62), (0, 2, 0.88 + i * 0.75), m['glass'])
        drop(glass, 0.45 + i * 0.22, 3, 0.4)
        lit = box(f'lit{i}', (4.4, 4.4, 0.4), (0, 2, 0.86 + i * 0.75), m['glow_window'])
        ANIM.append(lambda t, o=lit, t0=0.9 + i * 0.22: setattr(o, 'hide_render', t < t0))
    crown = cyl('crown', 1.2, 1.2, (0, 2, 14.6), m['gold'], verts=6); drop(crown, 0.3 + floors * 0.22, 4)
    for i, x in enumerate((-8, 8)):
        b = box(f'side{i}', (4, 4, 4 + i * 2), (x, 3, 2 + i), m['concrete'], 0.05); grow(b, 0.2 + i * 0.3, 0.8)
    for i in range(6):
        car = box(f'car{i}', (1.4, 0.7, 0.5), (0, -10 + (0.6 if i % 2 else -0.6), 0.3), m['white'] if i % 3 else m['red'], 0.1)
        s = 1 if i % 2 else -1
        mover(car, (-30 * s - i * 6 * s, car.location.y, 0.3), (30 * s - i * 6 * s, car.location.y, 0.3), 0.0, SECONDS)
    return dict(ortho=30, target=(0, 0, 5))


def scene_rolling():
    m = mats()
    ground(mat=m['concrete_dark'])
    hall = box('millbase', (20, 6, 0.6), (0, 0, 0.3), m['slate'], 0.05); grow(hall, 0.1, 0.5)
    rollers = []
    for i in range(5):   # roll stands
        stand = box(f'stand{i}', (0.8, 3.4, 3.0), (-6 + i * 3, 0, 2.1), m['accent'], 0.05); grow(stand, 0.4 + i * 0.2, 0.5)
        for z in (1.6, 2.5):
            r = cyl(f'roll{i}{z}', 0.42, 2.6, (-6 + i * 3, 0, z), m['steel'], rot=(math.pi / 2, 0, 0)); drop(r, 1.2 + i * 0.2, 2)
            spin(r, 'Y', 5.0 if z < 2 else -5.0, 2.2)
    sheet = box('sheet', (26, 2.2, 0.06), (0, 0, 2.05), m['aluminium'])
    ANIM.append(lambda t: (setattr(sheet, 'location', Vector((-30 + 22 * ease_out((t - 2.0) / 3.0) + max(0, t - 5) * 1.2, 0, 2.05)))))
    coil = cyl('coil', 0.6, 2.2, (11, 0, 1.4), m['aluminium'], rot=(math.pi / 2, 0, 0), verts=64); drop(coil, 2.4, 2)
    spin(coil, 'Y', -4.0, 3.0)
    ANIM.append(lambda t: setattr(coil, 'scale', (1 + 0.6 * ease((t - 4) / (SECONDS - 4)), 1, 1 + 0.6 * ease((t - 4) / (SECONDS - 4)))))
    box('canbelt', (20, 1.0, 0.2), (0, -5, 0.7), m['dark_steel'])
    for i in range(40):
        can = cyl(f'can{i}', 0.18, 0.5, (0, -5, 1.05), m['aluminium'], verts=24)
        mover(can, (-11 - i * 0.7, -5 + (0.2 if i % 2 else -0.2), 1.05), (17 - i * 0.7, -5 + (0.2 if i % 2 else -0.2), 1.05), 0.0, SECONDS)
    return dict(ortho=28, target=(0, -1.5, 1.6))


def scene_cars():
    m = mats()
    ground(mat=m['concrete_dark'])
    shed = box('shed', (24, 0.4, 5), (0, 6, 2.5), m['brick'], 0.03); grow(shed, 0.1, 0.8)
    box('line', (26, 2.0, 0.25), (0, 0, 0.5), m['dark_steel'])
    for i in range(9):    # rounded white sedans moving down the line
        body = box(f'car{i}', (3.2, 1.5, 0.75), (0, 0, 1.0), m['white'], 0.35)
        roof = box(f'roof{i}', (1.8, 1.35, 0.6), (0, 0, 1.6), m['white'], 0.3)
        roof.parent = body; roof.location = (-0.15, 0, 0.6)
        mover(body, (-16 - i * 4.4, 0, 1.0), (24 - i * 4.4, 0, 1.0), 0.0, SECONDS * 1.4)
    arms = []
    for i in range(4):
        post = cyl(f'post{i}', 0.25, 2.6, (-6 + i * 4, 2.4, 1.3), m['gold']); grow(post, 0.6 + i * 0.2, 0.5)
        arm = box(f'arm{i}', (0.3, 2.4, 0.3), (-6 + i * 4, 1.4, 2.6), m['gold'], 0.05)
        ANIM.append(lambda t, o=arm, ph=i: setattr(o, 'rotation_euler', (0.35 * math.sin(t * 1.6 + ph), 0, 0)))
        drop(arm, 1.2 + i * 0.2, 2)
    return dict(ortho=26, target=(0, 1, 1.5))


def scene_jute():
    m = mats()
    ground()
    river = box('river', (60, 9, 0.05), (0, -8, 0.02), m['water'])
    for i in range(6):   # brick mill sheds building in sequence
        shed = box(f'mill{i}', (3.4, 6, 3), (-8 + i * 3.5, 4, 1.5), m['brick'], 0.03); grow(shed, 0.2 + i * 0.3, 0.6)
        roof = box(f'mroof{i}', (3.4, 6.2, 0.25), (-8 + i * 3.5, 4, 3.15), m['dark_steel'])
        drop(roof, 0.8 + i * 0.3, 3)
    chim = cyl('chimney', 0.5, 9, (9, 6, 4.5), m['brick']); grow(chim, 2.2, 0.9)
    for i in range(5):   # boats carrying jute bales down the Hooghly
        hull = box(f'boat{i}', (3.2, 1.2, 0.5), (0, -8, 0.3), m['dark_steel'], 0.25)
        load = box(f'load{i}', (2.0, 0.9, 0.7), (0, 0, 0.6), m['jute'], 0.1); load.parent = hull; load.location = (0, 0, 0.55)
        y = -8 + (i % 3 - 1) * 2.4
        mover(hull, (-34 - i * 9, y, 0.3), (34 - i * 9, y, 0.3), 0.0, SECONDS * 1.7)
    for i in range(12):
        bale = box(f'bale{i}', (0.8, 0.7, 0.6), (-10 + (i % 6) * 1.0, -2.6 + (i // 6) * 0.9, 0.3), m['jute'], 0.08)
        drop(bale, 3.0 + i * 0.25, 3)
    return dict(ortho=32, target=(0, -1, 1.5))


def scene_money():
    """The paradox: a group-value tower of gold coins that keeps rising for the whole shot, and beside it the
    family's direct stake, a tiny steel-blue stack that lands late. Coins spin as they fall; a gold ring rides the top."""
    m = mats()
    bright_gold = material('bright_gold', (1.0, 0.76, 0.3), 1.0, 0.18)
    ground(mat=m['slate'])
    n = 44
    for i in range(n):
        c = cyl(f'coin{i}', 1.5, 0.2, (-1.8, 0, 0.42 + i * 0.22), bright_gold, verts=64)
        c.rotation_euler.z = i * 0.37
        t0 = 0.3 + i * (SECONDS - 1.6) / n
        drop(c, t0, 4, 0.45)
        ANIM.append(lambda t, o=c, t0=t0, base=i * 0.37: setattr(o, 'rotation_euler', (0, 0, base + 6.0 * max(0.0, 1 - (t - t0) / 0.45))))
    for i in range(2):
        c = cyl(f'mini{i}', 0.45, 0.16, (2.4, 2.6, 0.42 + i * 0.18), m['accent'], verts=48)
        drop(c, 5.5 + i * 0.5, 4, 0.45)
    cyl('plinth', 2.3, 0.32, (-1.8, 0, 0.16), m['dark_steel'], verts=64)
    cyl('plinth2', 1.0, 0.32, (2.4, 2.6, 0.16), m['dark_steel'], verts=48)
    bpy.ops.mesh.primitive_torus_add(major_radius=2.05, minor_radius=0.05, location=(-1.8, 0, 1.0))
    ring = bpy.context.object; add(ring, bright_gold)
    def ride(t):
        landed = max(0.0, min(n, (t - 0.75) / ((SECONDS - 1.6) / n)))
        ring.location = Vector((-1.8, 0, 0.6 + landed * 0.22))
        ring.rotation_euler = (0.15 * math.sin(t * 1.3), 0.15 * math.cos(t * 1.1), t * 0.8)
    ANIM.append(ride)
    bpy.ops.object.light_add(type='AREA', location=(-6, -8, 9))
    warm = bpy.context.object; warm.data.energy = 1500; warm.data.size = 6; warm.data.color = (1.0, 0.85, 0.6)
    warm.rotation_euler = (math.radians(55), 0, math.radians(-35))
    return dict(ortho=18, target=(0.4, 0.8, 4.4))


def scene_paint():
    m = mats()
    ground(); road(-10)
    colors = [(0.75, 0.15, 0.12), (0.12, 0.35, 0.65), (0.85, 0.7, 0.2), (0.15, 0.55, 0.35), (0.9, 0.9, 0.88), (0.45, 0.2, 0.55)]
    for i, c in enumerate(colors):   # six plants rising in sequence
        plant = box(f'plant{i}', (3, 3, 2.6 + (i % 3) * 0.8), (-8 + (i % 3) * 4.2, 3 + (i // 3) * 4.2, 1.5), m['concrete'], 0.05)
        grow(plant, 0.2 + i * 0.35, 0.6)
        tank = cyl(f'ptank{i}', 0.7, 2.2, (-8 + (i % 3) * 4.2 + 1.9, 3 + (i // 3) * 4.2, 1.1), material(f'paint{i}', c, 0.3, 0.3)); grow(tank, 0.5 + i * 0.35, 0.5)
    box('belt', (18, 1.0, 0.2), (0, -5, 0.6), m['dark_steel'])
    for i in range(26):
        can = cyl(f'pcan{i}', 0.32, 0.55, (0, -5, 0.98), m['steel'], verts=32)
        lid = cyl(f'lid{i}', 0.33, 0.06, (0, 0, 0.3), material(f'lid{i}', colors[i % 6], 0.2, 0.35), verts=32); lid.parent = can; lid.location = (0, 0, 0.3)
        mover(can, (-10 - i * 1.0, -5, 0.98), (16 - i * 1.0, -5, 0.98), 0.0, SECONDS)
    for i in range(3):
        tr = truck(f'truck{i}', (0, -10, 0), m['white'])
        mover(tr, (34 - i * 11, -10, 0), (-34 - i * 11, -10, 0), 0.0, SECONDS * 1.5)
    return dict(ortho=32, target=(0, 0, 1.5))


def scene_port():
    """A harbour: a cargo ship glides in, two cranes swing containers onto its deck, trucks queue on the quay."""
    m = mats()
    ground(); box('sea', (60, 22, 0.05), (0, -14, 0.03), m['water'])
    quay = box('quay', (40, 6, 0.8), (0, 0, 0.4), m['concrete'], 0.04); grow(quay, 0.1, 0.5)
    hull = box('hull', (14, 3.6, 1.6), (0, -5.5, 0.8), m['red'], 0.3)
    deck = box('deck', (13, 3.2, 0.2), (0, 0, 0.9), m['dark_steel']); deck.parent = hull; deck.location = (0, 0, 0.9)
    bridge = box('bridge', (2, 3, 2), (0, 0, 2), m['white'], 0.08); bridge.parent = hull; bridge.location = (-5.5, 0, 2.0)
    mover(hull, (-34, -5.5, 0.8), (-1, -5.5, 0.8), 0.0, 4.5)
    colors = [m['accent'], m['red'], m['white'], m['gold']]
    cranes = []
    for k, x in enumerate((-3.5, 3.5)):
        tower = box(f'crane{k}', (0.8, 0.8, 7), (x, 1.5, 4.3), m['gold'], 0.03); grow(tower, 0.4 + k * 0.3, 0.6)
        jib = box(f'jib{k}', (0.5, 9, 0.5), (0, -3.5, 3.4), m['gold'], 0.03); jib.parent = tower; jib.location = (0, -3.5, 3.4)
        cranes.append((tower, jib))
    boxes = []
    for i in range(10):
        c = box(f'cont{i}', (2.2, 1.0, 0.9), (0, 0, 0), colors[i % 4], 0.03)
        boxes.append(c)
    def load(t):
        for k, (tower, jib) in enumerate(cranes):
            tower.rotation_euler.z = 0.5 * math.sin(t * 0.9 + k * 1.4)
        for i, c in enumerate(boxes):   # container i is lifted from the quay and set on the deck
            t0 = 4.5 + i * 0.7
            k = min(1.0, max(0.0, (t - t0) / 1.2))
            qx, qy = -6 + (i % 5) * 2.4, 2.2 + (i // 5) * 1.1
            dx, dy, dz = -4.5 + (i % 5) * 2.3, -5.5 + (i // 5 - 0.5) * 1.1, 2.25
            lift = math.sin(k * math.pi) * 3.0
            c.location = Vector((qx + (dx - qx) * ease(k), qy + (dy - qy) * ease(k), 1.25 + (dz - 1.25) * ease(k) + lift))
    ANIM.append(load)
    road(9)
    for i in range(3):
        tr = truck(f'truck{i}', (0, 9, 0), m['white'])
        mover(tr, (-34 + i * 11, 9, 0), (34 + i * 11, 9, 0), 0.0, SECONDS * 1.5)
    return dict(ortho=30, target=(0, -2, 2))


def scene_vault():
    """The trust vault: a round steel door swings open, gold bars slide in on rails and stack on shelves."""
    m = mats()
    bright_gold = material('bright_gold2', (1.0, 0.76, 0.3), 1.0, 0.2)
    ground(mat=m['slate'])
    wall = box('wall', (16, 1.2, 9), (0, 3, 4.5), m['concrete_dark'], 0.05); grow(wall, 0.1, 0.6)
    frame = cyl('frame', 3.0, 0.6, (0, 2.3, 4.2), m['steel'], rot=(math.pi / 2, 0, 0), verts=64)
    hinge = bpy.data.objects.new('hinge', None); bpy.context.collection.objects.link(hinge); hinge.location = (2.9, 1.9, 4.2)
    door = cyl('door', 2.8, 0.7, (-2.9, 0, 0), m['steel'], rot=(math.pi / 2, 0, 0), verts=64); door.parent = hinge
    for i in range(6):
        bolt = cyl(f'bolt{i}', 0.18, 0.9, (-2.9 + 2.0 * math.cos(i * 1.047), -0.4, 2.0 * math.sin(i * 1.047)), m['gold'], rot=(math.pi / 2, 0, 0), verts=16); bolt.parent = hinge
    ANIM.append(lambda t: setattr(hinge, 'rotation_euler', (0, 0, -1.9 * ease((t - 1.0) / 2.5))))
    for row in range(3):
        box(f'shelf{row}', (10, 2.2, 0.15), (0, -2.5, 0.6 + row * 1.6), m['dark_steel'])
    for px in (-5, 5):
        for py in (-3.5, -1.5):
            box(f'post{px}{py}', (0.15, 0.15, 4.4), (px, py, 2.2), m['dark_steel'])
    for i in range(24):
        bar = box(f'bar{i}', (1.1, 0.5, 0.35), (0, 0, 0), bright_gold, 0.06)
        row, col = i // 8, i % 8
        t0 = 3.0 + i * 0.32
        def slide(t, o=bar, t0=t0, row=row, col=col):
            k = ease((t - t0) / 0.6)
            o.hide_render = t < t0
            o.location = Vector((-4.2 + col * 1.2, -8 + 5.5 * k, 0.86 + row * 1.6))
        ANIM.append(slide)
    return dict(ortho=22, target=(0, -1.5, 3))


SCENES = dict(cement=scene_cement, smelter=scene_smelter, fibre=scene_fibre, telecom=scene_telecom, finance=scene_finance,
              rolling=scene_rolling, cars=scene_cars, jute=scene_jute, money=scene_money, paint=scene_paint,
              port=scene_port, vault=scene_vault)


def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    cfg = SCENES[SCENE]()
    for o in bpy.data.objects:
        if o.type == 'MESH':
            o.visible_shadow = True
    # portrait: Blender fits ortho_scale to the long (vertical) side, so widen it to keep the plant in frame
    setup_world_and_camera(cfg['ortho'] * (1.2 if H > W else 1.0), cfg['target'])

    def on_frame(scene, *_):
        t = (scene.frame_current - 1) / FPS
        for f in ANIM:
            f(t)
    bpy.app.handlers.frame_change_pre.append(on_frame)
    scene = bpy.context.scene
    OUT.mkdir(parents=True, exist_ok=True)
    scene.render.image_settings.file_format = 'JPEG'
    scene.render.image_settings.quality = 93
    scene.render.filepath = str(OUT / 'f_')
    if len(argv) > 4 and argv[4] == 'still':     # quick look: one frame at 70 %
        scene.frame_set(int(FRAMES * 0.7))
        scene.render.filepath = str(OUT / 'still.jpg')
        bpy.ops.render.render(write_still=True)
        return
    bpy.ops.render.render(animation=True)


main()
