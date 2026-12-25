"""Church and Bike on Clubhouse, both rooms whole, traced from the official blueprint (Blender 4.5, Cycles, no perspective).
    python art.py <outdir>                                               first: the rug, banner and clock pictures
    blender -b -P model.py -- <outdir> church [samples] [scale%]         <outdir>/church.png (3840x2160, clear) and church.json: where a spot is on the 1920x1080 picture (o + x*ex + y*ey + z*ez)
    blender -b -P model.py -- <outdir> top [samples]                     <outdir>/top.png: the same model from straight above, twice the blueprint's size, to lay on it
Every x and y below is a PIXEL OF blueprint.webp (1040x970, north up; 100 px = 1 unit; a door is 55 px, so about 50 px = 1 m).
White walls, doors, breakable walls: read off the blueprint's own pixels. Furniture: its place and size off the blueprint's photo, its look off gameplay frames.
The camera stands to the north and looks south: a true turn, never a mirror (east is left on the picture)."""
import bpy, sys, json, math, random
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
from pathlib import Path
a = sys.argv[sys.argv.index('--') + 1:]; out, name = Path(a[0]).resolve(), a[1]; smp = int(a[2]) if len(a) > 2 else 96; pct = int(a[3]) if len(a) > 3 else 100; TOP = name == 'top'
bpy.ops.wm.read_factory_settings(use_empty=True); S = bpy.context.scene; random.seed(4)
def mat(n, col, rough=.6, metal=0, emit=0, noise=0, scale=8, brick=None, img=None):
    m = bpy.data.materials.new(n); m.use_nodes = True; N = m.node_tree; b = N.nodes['Principled BSDF']; L = N.links.new
    b.inputs['Base Color'].default_value = (*col, 1); b.inputs['Roughness'].default_value = rough; b.inputs['Metallic'].default_value = metal
    if emit: b.inputs['Emission Color'].default_value = (*col, 1); b.inputs['Emission Strength'].default_value = emit
    if img:
        t = N.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(str(img)); L(t.outputs[0], b.inputs['Base Color'])
        L(t.outputs[0], b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = emit or .15
    elif brick:                                              # width, row, second colour, joint, plane ('xy' floor, 'xz' or 'yz' wall)
        w, h, c2, joint, plane = brick; g = N.nodes.new('ShaderNodeNewGeometry'); sp = N.nodes.new('ShaderNodeSeparateXYZ'); cb = N.nodes.new('ShaderNodeCombineXYZ'); t = N.nodes.new('ShaderNodeTexBrick')
        L(g.outputs['Position'], sp.inputs[0]); L(sp.outputs['XYZ'.index(plane[0].upper())], cb.inputs[0]); L(sp.outputs['XYZ'.index(plane[1].upper())], cb.inputs[1]); L(cb.outputs[0], t.inputs['Vector'])
        t.inputs['Color1'].default_value = (*col, 1); t.inputs['Color2'].default_value = (*c2, 1); t.inputs['Mortar'].default_value = (*joint, 1)
        t.inputs['Scale'].default_value = 1; t.inputs['Brick Width'].default_value = w; t.inputs['Row Height'].default_value = h; t.inputs['Mortar Size'].default_value = .007; L(t.outputs['Color'], b.inputs['Base Color'])
    elif noise:
        n1 = N.nodes.new('ShaderNodeTexNoise'); n1.inputs['Scale'].default_value = scale; n1.inputs['Detail'].default_value = 6; r = N.nodes.new('ShaderNodeValToRGB')
        r.color_ramp.elements[0].position = .3; r.color_ramp.elements[1].position = .7
        r.color_ramp.elements[0].color = (*[c * (1 - noise) for c in col], 1); r.color_ramp.elements[1].color = (*[min(1, c * (1 + noise)) for c in col], 1); L(n1.outputs[0], r.inputs[0]); L(r.outputs[0], b.inputs['Base Color'])
    return m
def shade(c, k): return tuple(min(1, v * k) for v in c)
M = dict(
    cap=mat('cap', (.93, .95, .98), .5), slab=mat('slab', (.045, .05, .06), .7), dark=mat('dark', (.03, .035, .045), .5), metal=mat('metal', (.12, .14, .16), .35, .6),
    wall=mat('wall', (.50, .46, .40), .7), brickS=mat('brickS', (.30, .085, .04), .85, brick=(.2, .065, (.20, .05, .028), (.10, .06, .05), 'xz')), brickW=mat('brickW', (.30, .085, .04), .85, brick=(.2, .065, (.20, .05, .028), (.10, .06, .05), 'yz')),
    stone=mat('stone', (.40, .27, .15), .7, brick=(.62, .42, (.31, .20, .11), (.10, .065, .04), 'xy')), planks=mat('planks', (.30, .17, .09), .5, brick=(1.6, .17, (.23, .12, .06), (.06, .035, .02), 'xy')),
    marble=mat('marble', (.62, .53, .41), .35, noise=.12, scale=5), red=mat('red', (.42, .025, .03), .9, noise=.2, scale=30), wood=mat('wood', (.26, .085, .03), .4, noise=.3, scale=6), table=mat('table', (.50, .20, .06), .3, noise=.25, scale=5),
    lwood=mat('lwood', (.44, .27, .14), .5, noise=.2, scale=6), candle=mat('candle', (.90, .55, .20), .6, emit=.2), rcandle=mat('rcandle', (.75, .05, .03), .6, emit=.3), paper=mat('paper', (.9, .87, .8), .7), leather=mat('leather', (.30, .045, .02), .45),
    fridge=mat('fridge', (.02, .02, .025), .4, .3), glow=mat('glow', (.35, .75, 1), .4, emit=3), glass=mat('glass', (.30, .62, .80), .2, emit=.6), leaf=mat('leaf', (.03, .17, .05), .8, noise=.5, scale=20), gold=mat('gold', (.8, .5, .12), .3, .7),
    yellow=mat('yellow', (.85, .55, .03), .5), roof=mat('roof', (.30, .34, .40), .8, noise=.2, scale=6), snow=mat('snow', (.85, .9, 1), .8), books=mat('books', (.30, .12, .06), .8, noise=.7, scale=40), green=mat('green', (.05, .20, .13), .8), black=mat('black', (.012, .012, .015), .9))
def box(x0, y0, x1, y1, z0, z1, m, bev=0, rot=0):
    bpy.ops.mesh.primitive_cube_add(size=1); o = bpy.context.object
    o.scale = (abs(x1 - x0) / 100, abs(y1 - y0) / 100, z1 - z0); o.location = ((x0 + x1) / 200, -(y0 + y1) / 200, (z0 + z1) / 2); bpy.ops.object.transform_apply(location=False, rotation=False, scale=True); o.rotation_euler.z = rot
    o.data.materials.append(M[m])
    if bev: b = o.modifiers.new('b', 'BEVEL'); b.width = bev; b.segments = 3
    return o
def cyl(x, y, r, z0, z1, m, rot=None):
    bpy.ops.mesh.primitive_cylinder_add(radius=r / 100, depth=z1 - z0, vertices=40, location=(x / 100, -y / 100, (z0 + z1) / 2)); o = bpy.context.object; o.data.materials.append(M[m])
    if rot: o.rotation_euler = rot
    return o
def capped(x0, y0, x1, y1, h, m='wall'): box(x0, y0, x1, y1, 0, h, m); box(x0 - .6, y0 - .6, x1 + .6, y1 + .6, h, h + .03, 'cap')
def pic(pts, img, emit=.15):
    """a picture on a wall: four corners (x, y, z) from its bottom left, round"""
    me = bpy.data.meshes.new('p'); me.from_pydata([(x / 100, -y / 100, z) for x, y, z in pts], [], [(0, 1, 2, 3)]); uv = me.uv_layers.new()
    for i, q in enumerate(((0, 0), (1, 0), (1, 1), (0, 1))): uv.data[i].uv = q
    o = bpy.data.objects.new('p', me); S.collection.objects.link(o); me.materials.append(mat('pic', (1, 1, 1), .8, img=img, emit=emit))
def chair(x, y, m='wood', s=1, back=(0, 1)):
    box(x - 13 * s, y - 13 * s, x + 13 * s, y + 13 * s, .2, .26, m, .02)
    for i in (-1, 1):
        for j in (-1, 1): box(x + i * 11 * s - 1.5, y + j * 11 * s - 1.5, x + i * 11 * s + 1.5, y + j * 11 * s + 1.5, 0, .2, m)
    bx, by = back; box(x + bx * 11 * s - (13 * s if not bx else 2), y + by * 11 * s - (13 * s if not by else 2), x + bx * 11 * s + (13 * s if not bx else 2), y + by * 11 * s + (13 * s if not by else 2), .26, .56, m, .015)
def plate(txt, x0, y, z, size=.4, rot=0):
    d = bpy.data.curves.new('t', 'FONT'); d.body = txt; d.size = size; d.font = bpy.data.fonts.load(str(Path(__file__).resolve().parents[2] / 'assets/fonts/BarlowCondensed-Bold.ttf'), check_existing=True); d.space_character = 1.1
    o = bpy.data.objects.new('t', d); S.collection.objects.link(o); o.location = (x0 / 100, -y / 100, z); o.rotation_euler = (math.radians(90), 0, rot); d.materials.append(mat('plate', (.9, .95, 1), emit=1))
def lamp(x, y, z, e, col, size=.3):
    d = bpy.data.lights.new('l', 'POINT'); d.energy = e; d.color = col; d.shadow_soft_size = size; o = bpy.data.objects.new('l', d); S.collection.objects.link(o); o.location = (x / 100, -y / 100, z)
def sun(rx, rz, e, col, ang=.12):
    d = bpy.data.lights.new('s', 'SUN'); d.energy = e; d.color = col; d.angle = ang; o = bpy.data.objects.new('s', d); S.collection.objects.link(o); o.rotation_euler = (math.radians(rx), 0, math.radians(rz))
WARM = (1, .74, .45)
M['earth'] = mat('earth', (.27, .15, .085), .75, noise=.28, scale=2.2); M['blue'] = mat('blue', (.03, .10, .22), .6); M['chrome'] = mat('chrome', (.6, .62, .65), .2, .9); M['ext'] = mat('ext', (.75, .02, .02), .35); M['gleam'] = mat('gleam', (.2, .9, .8), .4, emit=2.2); M['mosaic'] = mat('mosaic', (.25, .165, .10), .7, noise=.3, scale=26); M['tile'] = mat('tile', (.40, .27, .15), .7, brick=(.44, .30, (.31, .20, .11), (.10, .065, .04), 'xy'))
def wall(x0, y0, x1, y1, h, m): box(x0, y0, x1, y1, 0, h, m); box(x0, y0, x1, y1, h, h + .03, 'cap')
def soft(x0, y0, x1, y1, h, studs):
    """a breakable wall: boards, a yellow top with the blueprint's black posts and slanted stripes"""
    box(x0, y0, x1, y1, 0, h, 'lwood'); box(x0, y0, x1, y1, h, h + .03, 'yellow')
    for s in studs: box(x0 - .3, s - 6, x1 + .3, s + 6, 0, h + .034, 'dark')
    y = y0 + 8
    while y < y1 - 6:
        if all(abs(y - s) > 11 for s in studs): bpy.ops.mesh.primitive_cube_add(size=1); o = bpy.context.object; o.scale = (.135, .035, .004); o.location = ((x0 + x1) / 200, -y / 100, h + .031); o.rotation_euler.z = math.radians(35); o.data.materials.append(M['dark'])
        y += 11
def poly(pts, y, d, m, z=0):
    """an outline (x px, z) on a wall that faces north, d px thick"""
    n = len(pts); me = bpy.data.meshes.new('q'); v = [(x / 100, -yy / 100, zz) for yy in (y, y - d) for x, zz in pts]
    me.from_pydata(v, [], [tuple(range(n)), tuple(range(2 * n - 1, n - 1, -1))] + [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)]); o = bpy.data.objects.new('q', me); S.collection.objects.link(o); me.materials.append(M[m]); return o
def seat(x, y, back, w=11):
    """a dining chair, back = the side its back is on (-1 west, 1 east)"""
    box(x - w, y - w, x + w, y + w, .2, .245, 'leather', .015); box(x + back * w - 1.5, y - w, x + back * w + 1.5, y + w, .245, .5, 'lwood', .01)
    for i in (-1, 1):
        for j in (-1, 1): box(x + i * (w - 1.5) - 1.2, y + j * (w - 1.5) - 1.2, x + i * (w - 1.5) + 1.2, y + j * (w - 1.5) + 1.2, 0, .2, 'lwood')
def armchair(x0, y0, x1, y1, side, m='leather'):
    """back on side n or s"""
    t = 9; box(x0, y0, x1, y1, .04, .2, m, .03); box(x0, y0, x0 + t, y1, .1, .33, m, .025); box(x1 - t, y0, x1, y1, .1, .33, m, .025)
    if side == 's': box(x0 + 1, y1 - t, x1 - 1, y1, .1, .56, m, .03)
    else: box(x0 + 1, y0, x1 - 1, y0 + t, .1, .5, m, .03)
def ring(x, y, z, r, t, m):
    bpy.ops.mesh.primitive_torus_add(major_radius=r / 100, minor_radius=t / 100, major_segments=40, minor_segments=12, location=(x / 100, -y / 100, z), rotation=(math.radians(90), 0, 0)); bpy.context.object.data.materials.append(M[m])
def rod(p, q, r, m):
    p, q = [Vector((v[0] / 100, -v[1] / 100, v[2])) for v in (p, q)]; bpy.ops.mesh.primitive_cylinder_add(radius=r / 100, depth=(q - p).length, vertices=16, location=(p + q) / 2); o = bpy.context.object; o.rotation_euler = (q - p).to_track_quat('Z', 'Y').to_euler(); o.data.materials.append(M[m])
SW, SIDE, LOW, LOWB = .98, .60, .16, .24                       # wall heights: the far (south) one whole enough for the banner, the near (north) ones cut low
# ---- the blueprint's own lines
BX0, BX1, BY0, BY1 = 113, 556.5, 594.5, 876.5                  # Bike inside
CX0, CXS, CX1, CY0, CY1 = 409.5, 570, 963.5, 285.5, 876.5      # Church inside: CX0 its north-west part, CXS beside Bike
box(93, 574, 570, 897, -.3, -.02, 'slab'); box(394, 272, 976.5, 897, -.3, -.021, 'slab')
box(BX0, BY0, CXS, BY1, -.02, 0, 'earth'); box(CX0, CY0, CX1, 582, -.02, 0, 'tile'); box(CXS, 582, CX1, CY1, -.02, .0005, 'tile')
wall(93, 876.5, 976.5, 897, SW, 'brickS')                                                   # south, one line for both rooms
wall(93, 594.5, 113, 876.5, SIDE, 'brickW'); wall(93, 574, 246, 594.5, LOWB, 'brickS')      # Bike west, north
wall(246, 582, 294, 594.5, LOWB, 'brickS'); wall(350, 582, 570, 594.5, LOWB, 'brickS')      # Bike Hallway's door 294 to 350
wall(556.5, 594.5, 570, 708, SIDE, 'brickW'); wall(556.5, 763, 570, 876.5, SIDE, 'brickW')  # between the rooms; the door 708 to 763
soft(394, 289, 409.5, 582, SIDE, (380, 480))                                                # Bike Hallway's breakable wall
wall(394, 272, 827, 285.5, LOW, 'brickS'); wall(904, 272, 976.5, 285.5, LOW, 'brickS'); box(394, 285.5, 409.5, 289, 0, SIDE, 'lwood')
wall(963.5, 285.5, 976.5, 509, SIDE, 'brickW'); soft(963.5, 509, 978, 792, SIDE, (610, 711)); wall(963.5, 792, 976.5, 876.5, SIDE, 'brickW')
for x in (294, 350): box(x - 3, 580, x + 3, 596.5, 0, LOWB + .08, 'wood', .008)
for x in (827, 904): box(x - 3, 270, x + 3, 287.5, 0, LOW + .08, 'wood', .008)
box(294, 582, 350, 594.5, -.02, .003, 'wood'); box(827, 272, 904, 285.5, -.02, .003, 'wood'); box(556.5, 708, 570, 763, -.02, .003, 'wood')
for y in (708, 763): box(554, y - 3.5, 572.5, y + 3.5, 0, .84, 'wood', .008)
box(554, 704.5, 572.5, 766.5, .80, .87, 'wood', .008)
# ---- Church
for q in ((598, 372, 610, 742), (808, 372, 820, 742), (610, 372, 808, 382), (610, 730, 808, 742)): box(*q, 0, .002, 'mosaic')      # the mosaic border round the rug
pic([(616, 717, .006), (801, 717, .006), (801, 394, .006), (616, 394, .006)], out / 'rug2.png', .05)
box(681, 443, 754, 670, .34, .39, 'table', .012)
for y in (456, 648):
    for x in (686, 741): box(x, y, x + 8, y + 8, 0, .34, 'wood')
for k in range(5):
    seat(669, 466 + k * 41, -1); seat(766, 466 + k * 41, 1)
armchair(698, 668, 739, 707, 's')                                                                                             # the big leather chair at its south end
for k in range(9): x, y = random.uniform(690, 726), random.uniform(560, 632); box(x, y, x + 12, y + 16, .39, .394, 'paper', rot=random.uniform(0, 3))
box(692, 648, 712, 660, .39, .396, 'paper', rot=.2)
for x, y in ((737, 470), (745, 484), (735, 640), (700, 530), (744, 560)): cyl(x, y, 3, .39, .52, 'green')
box(571, 557, 601, 651, 0, .92, 'fridge', .008); box(601, 562, 602, 646, .06, .78, 'glow')                                     # the bottle fridge against the wall to Bike, north of the door; open side east
for z in (.10, .30, .50):
    for k in range(10): box(602, 564 + k * 8.2, 603, 569 + k * 8.2, z, z + .14, 'green')
box(532, 558, 571, 580, 0, .5, 'fridge', .008); box(411, 566, 531, 581, 0, .2, 'wood', .008)                                  # beside it, along Bike's wall
box(476, 478, 508, 562, 0, .34, 'wood', .01)                                                                                  # the rack by the breakable wall
for y in (486, 503, 520, 537): cyl(485, y + 6, 6, .34, .44, 'candle'); cyl(499, y + 6, 6, .34, .42, 'metal')
cyl(462, 474, 14, .0, .22, 'leather')
bpy.ops.object.select_all(action='DESELECT'); q = [box(455, 302, 527, 336, .05, .3, 'wood', .015), box(455, 302, 527, 311, .3, .5, 'wood', .015)]    # the bench askew in the north-west corner
for o in q: p = Vector((4.91, -3.19, 0)); v = o.location - p; o.location = p + v @ __import__('mathutils').Matrix.Rotation(math.radians(16), 3, 'Z'); o.rotation_euler.z = math.radians(-16)
box(545, 287, 785, 306, 0, .3, 'wood', .008)                                                                                  # the canisters along the north wall
for k in range(15): cyl(554 + k * 15.8, 296.5, 6.6, .3, .44, 'blue' if k % 3 else 'gold')
box(895, 296, 940, 424, 0, .32, 'wood', .01); box(903, 300, 932, 420, .32, .33, 'red')                                         # the long table with the red runner, by the east wall
for y in (314, 345, 376, 404): cyl(917, y, 6, .33, .43, 'gold' if y != 345 else 'candle')
armchair(880, 432, 928, 486, 'n', 'dark')
box(941, 786, 963.5, 812, 0, SIDE + .1, 'brickW'); box(941, 786, 963.5, 812, SIDE + .1, SIDE + .13, 'cap')                      # the brick pillar
box(884, 834, 920, 860, 0, .5, 'metal', .02); cyl(902, 847, 17, .45, .62, 'metal', None); box(889, 832.5, 915, 834.5, .1, .5, 'gleam', .01); box(886, 840, 918, 854, .62, .635, 'gleam', .01)  # the jukebox
lamp(902, 815, .5, 6, (.2, .85, .8), .1)
pic([(823, 876, .30), (622, 876, .30), (622, 876, .95), (823, 876, .95)], out / 'banner.png', .5)
cy = 876; c = cyl(598, 874, 12, .8, .84, 'dark'); c.rotation_euler = (math.radians(90), 0, 0); c.location = (5.98, -8.74, .81)
pic([(608.5, 871.8, .705), (587.5, 871.8, .705), (587.5, 871.8, .915), (608.5, 871.8, .915)], out / 'clock.png', .5)
for x0 in (618, 724):                                                                                                         # the two sideboards under the banner
    box(x0, 842, x0 + 103, 873, .08, .31, 'wood', .008); box(x0 - 2, 840, x0 + 105, 875, .31, .335, 'wood', .006)
    for x in (x0 + 3, x0 + 96): box(x, 843, x + 4, 847, 0, .08, 'wood')
    for k in range(3): box(x0 + 34, 840.8, x0 + 68, 842, .10 + k * .068, .155 + k * .068, 'leather'); box(x0 + 49, 840, x0 + 53, 841, .12 + k * .068, .13 + k * .068, 'gold')
    for k in range(9): x = x0 + 7 + k * 10.4; h = random.uniform(.05, .13); box(x, 850 + k % 3 * 6, x + 6.5, 856.5 + k % 3 * 6, .335, .335 + h, 'rcandle' if k == 4 else 'candle', .008)
    lamp(x0 + 52, 838, .62, 2.6, WARM, .1)
# ---- Bike (Memorial Room)
box(290, 800, 386, 876.5, 0, .30, 'brickS'); box(288, 798, 388, 876.5, .30, .325, 'wood', .006)                                  # the brick ledge with the motorcycle on it
bz, by = .325, 826
for x in (307, 369): ring(x, by, bz + .125, 10, 3.2, 'black'); ring(x, by, bz + .125, 6.5, .9, 'chrome'); rod((x, by - 3, bz + .125), (x, by + 3, bz + .125), 2.2, 'chrome')
box(326, by - 6, 350, by + 6, bz + .06, bz + .20, 'chrome', .03); box(320, by - 5, 346, by + 5, bz + .23, bz + .33, 'dark', .04); box(344, by - 6, 374, by + 6, bz + .235, bz + .275, 'leather', .015); box(360, by - 4, 382, by + 4, bz + .25, bz + .27, 'dark', .008)
rod((307, by - 4, bz + .125), (322, by - 4, bz + .40), 1.1, 'chrome'); rod((307, by + 4, bz + .125), (322, by + 4, bz + .40), 1.1, 'chrome'); rod((324, by - 15, bz + .43), (324, by + 15, bz + .43), 1.1, 'chrome'); rod((330, by - 8, bz + .08), (384, by - 8, bz + .10), 1.8, 'chrome'); rod((313, by - 1, bz + .33), (316, by - 8, bz + .33), 3.2, 'candle')
for cx in (176, 452):                                                                                                         # the two shields under the lamps
    sh = [(-19, .82), (-9, .85), (0, .89), (9, .85), (19, .82), (18, .60), (12, .48), (0, .38), (-12, .48), (-18, .60)]
    poly([(cx + x, z) for x, z in sh][::-1], 876.4, 2.5, 'gold'); poly([(cx + x * .86, .635 + (z - .635) * .87) for x, z in sh][::-1], 873.9, 1.5, 'dark')
    ring(cx, 872.2, .66, 7.5, 1, 'gold'); ring(cx, 872.2, .66, 3, 1, 'gold'); lamp(cx, 852, 1.15, 5, WARM, .06)
armchair(468, 597, 514, 634, 'n'); box(520, 599, 542, 622, 0, .2, 'lwood', .008)                                               # the leather armchair and the box beside it, under the jackets
box(362, 597, 460, 622, 0, .3, 'wood', .008); box(366, 600, 456, 619, .3, .31, 'glass')                                        # the glass case
for k in range(4): box(374 + k * 21, 604, 388 + k * 21, 615, .31, .325, 'paper' if k % 2 else 'leather', .004)
cyl(547, 677, 5, .06, .32, 'ext'); cyl(547, 677, 2, .32, .38, 'dark')                                                          # the fire extinguisher
box(116, 598, 206, 622, 0, .32, 'wood', .01); box(116, 622, 150, 678, 0, .32, 'wood', .01)                                      # the north-west corner's counter
for x, y in ((128, 609), (150, 609), (172, 609), (194, 609), (130, 640), (130, 660)): box(x - 6, y - 5, x + 6, y + 5, .32, .38 + (x % 7) * .01, 'candle' if x % 4 else 'rcandle', .008)
cyl(129, 733, 15, 0, .24, 'leather'); box(114, 790, 131, 828, .2, .5, 'lwood', .006); box(131, 794, 132, 824, .24, .46, 'paper')
for q in ((315, 638, 410, 643), (315, 724, 410, 729), (315, 643, 320, 724), (405, 643, 410, 724)): box(*q, 0, .004, 'yellow')       # the hatch overhead, as its outline on the floor
lamp(717, 560, 1.7, 42, WARM); lamp(612, 800, 1.3, 20, WARM, .15); lamp(500, 420, 1.5, 20, WARM); lamp(860, 380, 1.5, 16, WARM); lamp(320, 720, 1.5, 34, (1, .6, .34)); lamp(180, 700, 1.4, 12, (1, .6, .34)); lamp(900, 740, 1.2, 9, (.35, .8, .8))
sun(38, 150, 1.5, (1, .95, .88)); sun(50, 215, .6, (.7, .84, 1))
w = bpy.data.worlds.new('w'); S.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.35, .42, .55, 1); w.node_tree.nodes['Background'].inputs[1].default_value = .4
# ---- the camera: from the north, 52 degrees down; as large as fits while leaving room for a webcam (left of 610, under 612) and captions (under 886). GR is the spot a slow zoom may push toward
yaw, pitch = (0, 90) if TOP else (175, 52); y, p = math.radians(yaw), math.radians(pitch); GR = (595, 856)
def flat(X, Y, Z=0): E, N_ = X / 100, -Y / 100; return E * math.cos(y) + N_ * math.sin(y), -(-E * math.sin(y) + N_ * math.cos(y)) * math.sin(p) - Z * math.cos(p)
L = [(93, 897), (976, 897), (976, 272), (394, 272), (394, 574), (93, 574)]; B = [flat(a[0] + (b[0] - a[0]) * k / 40, a[1] + (b[1] - a[1]) * k / 40, z) for a, b in zip(L, L[1:] + L[:1]) for k in range(41) for z in (-.3, .1)] + [flat(x, 897, SW + .03) for x in (93, 976)]
g = flat(*GR); best = None
if not TOP:
    lo, hi_, rt = min(v[1] for v in B) - g[1], max(v[1] for v in B) - g[1], max(v[0] for v in B) - g[0]
    for s in range(170, 90, -1):
        ox = 1908 - rt * s * 1.035; Q = [((v[0] - g[0]) * s * 1.035, (v[1] - g[1]) * s * 1.035) for v in B]
        for oy in range(0, 700, 3):
            if oy + lo * s * 1.035 >= 14 and oy + hi_ * s * 1.035 <= 886 and all(ox + u >= 24 and (ox + u >= 610 or oy + v <= 612) for u, v in Q): best = (s, ox, oy); break
        if best: break
    print('CAMERA px per unit, the zoom spot at', best)
ppu, look, at = (100, (520, 485, 0), (960, 540)) if TOP else (best[0], (*GR, 0), best[1:])
c = bpy.data.cameras.new('c'); C = bpy.data.objects.new('c', c); S.collection.objects.link(C); S.camera = C; c.type = 'ORTHO'; c.ortho_scale = (1040 if TOP else 1920) / ppu; c.clip_end = 200
T = Vector((look[0] / 100, -look[1] / 100, look[2])); C.location = T + 40 * Vector((math.sin(y) * math.cos(p), -math.cos(y) * math.cos(p), math.sin(p))); C.rotation_euler = (T - C.location).to_track_quat('-Z', 'Y').to_euler() if not TOP else (0, 0, 0)
c.shift_x = -(at[0] - 960) / 1920; c.shift_y = (at[1] - 540) / 1920
R = S.render; R.engine = 'CYCLES'; R.resolution_x, R.resolution_y, R.resolution_percentage = (2080, 1940, 100) if TOP else (3840, 2160, pct); R.film_transparent = True; R.image_settings.file_format = 'PNG'; R.image_settings.color_mode = 'RGBA'
S.cycles.samples = smp; S.cycles.use_denoising = True; S.view_settings.view_transform = 'AgX'; S.view_settings.look = 'AgX - Medium High Contrast'; S.view_settings.exposure = .75
def use_gpu(scene):
    """the first graphics card type this PC has, else the processor (slow, but it works)"""
    pr=bpy.context.preferences.addons['cycles'].preferences
    for kind in('OPTIX','CUDA','HIP','METAL','ONEAPI'):
        try:pr.compute_device_type=kind;pr.get_devices()
        except Exception:continue
        found=[d for d in pr.devices if d.type==kind]
        if found:
            for d in pr.devices:d.use=d.type==kind
            scene.cycles.device='GPU';print('rendering on',kind);return
    print('rendering on CPU')
use_gpu(S); bpy.context.view_layer.update()
def px(v): q = world_to_camera_view(S, C, Vector(v)); return (q.x * 1920, (1 - q.y) * 1080)
if not TOP:
    o = px((0, 0, 0)); d = lambda v: [px(v)[i] - o[i] for i in (0, 1)]
    json.dump(dict(o=o, ex=[v / 100 for v in d((1, 0, 0))], ey=[-v / 100 for v in d((0, 1, 0))], ez=d((0, 0, 1)), ppu=ppu), open(out / f'{name}.json', 'w'))
R.filepath = str(out / f'{name}.png'); bpy.ops.render.render(write_still=True)
