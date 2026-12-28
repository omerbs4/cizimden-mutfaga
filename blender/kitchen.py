# Mutfak sahnesi. Kullanım:
#   blender -b -P kitchen.py -- <çıktı klasörü> <iş> [genişlik] [örnek]
# iş: final:<renk> | clay | data | lines | plan
import bpy, sys, math, json, random
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view

A = sys.argv[sys.argv.index('--') + 1:]
OUT, JOBS = A[0], A[1].split(',')
W = int(A[2]) if len(A) > 2 else 960
SPP = int(A[3]) if len(A) > 3 else 64
random.seed(4)

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
FRONTS, LINES, DIMS = [], [], []

# ---------- malzemeler ----------
def lin(h):
    h = h.lstrip('#')
    c = [int(h[i:i+2], 16) / 255 for i in (0, 2, 4)]
    return tuple((x / 12.92 if x <= .04045 else ((x + .055) / 1.055) ** 2.4) for x in c) + (1,)

def mat(name, col='#ffffff', rough=.5, metal=0, coat=0, emit=None, strength=1):
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = lin(col)
    b.inputs['Roughness'].default_value = rough
    b.inputs['Metallic'].default_value = metal
    b.inputs['Coat Weight'].default_value = coat
    b.inputs['Coat Roughness'].default_value = .12
    if emit:
        b.inputs['Emission Color'].default_value = lin(emit)
        b.inputs['Emission Strength'].default_value = strength
    return m

def ramp(nt, stops):
    r = nt.nodes.new('ShaderNodeValToRGB'); e = r.color_ramp.elements
    while len(e) < len(stops): e.new(.5)
    for el, (p, c) in zip(e, stops): el.position = p; el.color = lin(c)
    return r

def wood(name, stops, vertical=True, rough=.42):
    m = mat(name, rough=rough); nt = m.node_tree; N, L = nt.nodes, nt.links
    b = N['Principled BSDF']
    geo = N.new('ShaderNodeNewGeometry'); inf = N.new('ShaderNodeObjectInfo')
    off = N.new('ShaderNodeVectorMath'); off.operation = 'SCALE'; off.inputs[0].default_value = (7, 5, 9)
    L.new(inf.outputs['Random'], off.inputs['Scale'])
    add = N.new('ShaderNodeVectorMath'); L.new(geo.outputs['Position'], add.inputs[0]); L.new(off.outputs[0], add.inputs[1])
    mp = N.new('ShaderNodeMapping'); L.new(add.outputs[0], mp.inputs['Vector'])
    mp.inputs['Scale'].default_value = (9, 9, .55) if vertical else (.55, 9, 9)
    n = N.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = 1.6; n.inputs['Detail'].default_value = 5; n.inputs['Distortion'].default_value = 1.1
    L.new(mp.outputs[0], n.inputs['Vector'])
    mp2 = N.new('ShaderNodeMapping'); L.new(add.outputs[0], mp2.inputs['Vector'])
    mp2.inputs['Scale'].default_value = (160, 160, 3) if vertical else (3, 160, 160)
    f = N.new('ShaderNodeTexNoise'); f.inputs['Scale'].default_value = 1; f.inputs['Detail'].default_value = 3
    L.new(mp2.outputs[0], f.inputs['Vector'])
    mx = N.new('ShaderNodeMix'); mx.inputs[0].default_value = .28
    L.new(n.outputs[0], mx.inputs[2]); L.new(f.outputs[0], mx.inputs[3])
    r = ramp(nt, stops); L.new(mx.outputs[0], r.inputs[0]); L.new(r.outputs[0], b.inputs['Base Color'])
    bp = N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = .08; bp.inputs['Distance'].default_value = .002
    L.new(f.outputs[0], bp.inputs['Height']); L.new(bp.outputs[0], b.inputs['Normal'])
    return m

def stone(name, base, vein, rough=.22):
    m = mat(name, rough=rough); nt = m.node_tree; N, L = nt.nodes, nt.links
    geo = N.new('ShaderNodeNewGeometry')
    n = N.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = 1.3; n.inputs['Detail'].default_value = 9; n.inputs['Distortion'].default_value = 2.2
    L.new(geo.outputs['Position'], n.inputs['Vector'])
    r = ramp(nt, [(.0, base), (.47, base), (.5, vein), (.51, base), (1, base)])
    L.new(n.outputs[0], r.inputs[0]); L.new(r.outputs[0], N['Principled BSDF'].inputs['Base Color'])
    return m

def floor_mat():
    m = mat('floor', rough=.38); nt = m.node_tree; N, L = nt.nodes, nt.links
    geo = N.new('ShaderNodeNewGeometry')
    br = N.new('ShaderNodeTexBrick'); br.offset = .37
    br.inputs['Scale'].default_value = 1; br.inputs['Brick Width'].default_value = 1.7; br.inputs['Row Height'].default_value = .17
    br.inputs['Mortar Size'].default_value = .0016; br.inputs['Color1'].default_value = lin('#a08c74'); br.inputs['Color2'].default_value = lin('#b5a28a'); br.inputs['Mortar'].default_value = lin('#5b4d3f')
    L.new(geo.outputs['Position'], br.inputs['Vector'])
    mp = N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (1.5, 34, 1); L.new(geo.outputs['Position'], mp.inputs['Vector'])
    n = N.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = 1.4; n.inputs['Detail'].default_value = 6; L.new(mp.outputs[0], n.inputs['Vector'])
    r = ramp(nt, [(.25, '#8f8f8f'), (.75, '#ffffff')]); L.new(n.outputs[0], r.inputs[0])
    mx = N.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs[0].default_value = 1
    L.new(br.outputs[0], mx.inputs[6]); L.new(r.outputs[0], mx.inputs[7]); L.new(mx.outputs[2], N['Principled BSDF'].inputs['Base Color'])
    return m

WALNUT = [(.2, '#2c1a10'), (.45, '#5a3823'), (.62, '#7b5236'), (.85, '#93684a')]
OAK = [(.2, '#a07a50'), (.5, '#c39d70'), (.85, '#dcbb90')]
M = {
    'wall': mat('wall', '#d9d2c5', .9), 'carcass': mat('carcass', '#2a2420', .7), 'plinth': mat('plinth', '#16191b', .5),
    'gola': mat('gola', '#0f1112', .35, .6), 'glass': mat('ovenglass', '#050607', .06, 0, 1), 'steel': mat('steel', '#b9bcbd', .28, 1),
    'black': mat('blackmetal', '#141516', .35, .8), 'led': mat('led', '#ffffff', emit='#ffc98a', strength=16),
    'sky': mat('sky', '#000000', emit='#cfe0ee', strength=2.6), 'frame': mat('frame', '#1a1c1d', .4), 'stone': stone('stone', '#e9e4da', '#cfc6b8'),
    'floor': floor_mat(), 'oak': wood('oak', OAK, False), 'ceramic': mat('ceramic', '#d8cdbb', .55), 'clay': mat('terracotta', '#a5583a', .7),
    'lemon': mat('lemon', '#e8b515', .45), 'green': mat('leaf', '#4c5f38', .6), 'ink': mat('inkpot', '#20333f', .35, 0, .5),
}
COLORS = {
    'ceviz': lambda: wood('front', WALNUT), 'beyaz': lambda: mat('front', '#ece8df', .3, 0, .5),
    'adacayi': lambda: mat('front', '#7f8d74', .42), 'petrol': lambda: mat('front', '#1f4450', .38, 0, .15),
}
M['front'] = COLORS['ceviz']()

# ---------- geometri ----------
def box(name, x, y, z, m, order, bevel=.0015, front=False):
    x0, x1 = sorted(x); y0, y1 = sorted(y); z0, z1 = sorted(z)
    v = [(a, b, c) for a in (x0, x1) for b in (y0, y1) for c in (z0, z1)]
    f = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]
    me = bpy.data.meshes.new(name); me.from_pydata(v, [], f); me.materials.append(M[m]); me.update()
    o = bpy.data.objects.new(name, me); sc.collection.objects.link(o)
    o.color = (order, 0, 0, 1); o['front'] = front
    if bevel:
        b = o.modifiers.new('b', 'BEVEL'); b.width = bevel; b.segments = 2
    return o

def lathe(name, prof, loc, m, order, seg=48):
    v, f = [], []
    for r, z in prof:
        for i in range(seg):
            a = 2 * math.pi * i / seg; v.append((loc[0] + r * math.cos(a), loc[1] + r * math.sin(a), loc[2] + z))
    for j in range(len(prof) - 1):
        for i in range(seg):
            k = (i + 1) % seg; f.append((j * seg + i, j * seg + k, (j + 1) * seg + k, (j + 1) * seg + i))
    me = bpy.data.meshes.new(name); me.from_pydata(v, [], f); me.materials.append(M[m]); me.update()
    for p in me.polygons: p.use_smooth = True
    o = bpy.data.objects.new(name, me); sc.collection.objects.link(o); o.color = (order, 0, 0, 1)
    return o

def line(a, b, g): LINES.append((Vector(a), Vector(b), g))
def rect(p, g):
    for i in range(4): line(p[i], p[(i + 1) % 4], g)

G = .0022  # kapak arası boşluk
RX, YF, XF = 3.6, -.6, 3.0   # sağ duvar, arka sıra ön yüzü, sağ sıra ön yüzü
def fb(x0, x1, z0, z1, g, m='front', name='k'):          # arka sıra kapağı
    box(name, (x0 + G, x1 - G), (YF - .019, YF), (z0 + G, z1 - G), m, g, front=m == 'front')
    y = YF - .019; rect([(x0, y, z0), (x1, y, z0), (x1, y, z1), (x0, y, z1)], g)
def fr(y0, y1, z0, z1, g, m='front', x=XF, name='k'):    # sağ sıra kapağı
    box(name, (x - .019, x), (y0 + G, y1 - G), (z0 + G, z1 - G), m, g, front=m == 'front')
    X = x - .019; rect([(X, y0, z0), (X, y1, z0), (X, y1, z1), (X, y0, z1)], g)

u = lambda i: .06 + i * .055      # açılma sırası
TOPZ, BZ = .88, .835
# boy dolapları
box('c', (0, 1.2), (YF, 0), (.1, 2.3), 'carcass', u(0)); box('pl', (0, 1.2), (YF + .05, 0), (0, .1), 'plinth', u(0))
fb(0, .6, .1, .86, u(0)); fb(0, .6, .86, 2.3, u(0))
fb(.6, 1.2, .1, .70, u(1)); fb(.6, 1.2, .70, 1.30, u(1), 'glass', 'oven'); fb(.6, 1.2, 1.30, 2.3, u(1))
box('ovh', (.66, 1.14), (YF - .055, YF - .043), (1.195, 1.21), 'steel', u(1)); line((.66, YF - .05, 1.2), (1.14, YF - .05, 1.2), u(1))
for x in (.68, 1.12): box('ovh2', (x - .006, x + .006), (YF - .045, YF - .018), (1.197, 1.208), 'steel', u(1), 0)
box('side', (1.2, 1.219), (YF - .019, 0), (0, 2.3), 'front', u(1), front=True)
rect([(1.219, YF, .9), (1.219, 0, .9), (1.219, 0, 2.3), (1.219, YF, 2.3)], u(1))
rect([(0, YF, 2.3), (1.219, YF, 2.3), (1.219, 0, 2.3), (0, 0, 2.3)], u(1))
# arka alt
box('c', (1.219, RX), (YF, 0), (.1, .8), 'carcass', u(2)); box('g', (1.219, XF), (YF + .012, YF + .03), (.8, .86), 'gola', u(2))
box('pl', (1.219, XF + .05), (YF + .05, 0), (0, .1), 'plinth', u(2))
fb(1.219, 1.61, .1, BZ, u(2)); fb(1.61, 2.0, .1, BZ, u(2)); fb(2.0, 2.6, .1, BZ, u(3)); fb(2.6, 2.98, .1, BZ, u(4))
# sağ alt
END = -2.85
box('c', (XF, RX), (END, YF), (.1, .8), 'carcass', u(5)); box('g', (XF + .012, XF + .03), (END, YF), (.8, .86), 'gola', u(5))
box('pl', (XF + .05, RX), (END, YF), (0, .1), 'plinth', u(5))
fr(-.66, -.62, .1, BZ, u(4))
for z0, z1 in ((.1, .39), (.39, .64), (.64, BZ)): fr(-1.46, -.66, z0, z1, u(5))
for z0, z1 in ((.1, .47), (.47, BZ)): fr(-2.06, -1.46, z0, z1, u(6))
fr(-2.45, -2.06, .1, BZ, u(7)); fr(END, -2.45, .1, BZ, u(7))
box('endp', (XF - .019, RX), (END - .019, END), (0, BZ + .025), 'front', u(7), front=True)
rect([(XF - .019, END - .019, 0), (RX, END - .019, 0), (RX, END - .019, .86), (XF - .019, END - .019, .86)], u(7))
# üst dolaplar
UZ0, UZ1, UX = 1.46, 2.3, 3.25
UP = [(-.66, 0, u(8)), (-1.46, -.66, u(9)), (-2.06, -1.46, u(10)), (END, -2.06, u(11))]
for i, (a, b, g) in enumerate(UP):
    if i == 2:
        for n, (y, z) in enumerate((((a, b), (UZ0, UZ0 + .02)), ((a, b), (UZ1 - .02, UZ1)), ((a, b), (1.86, 1.88)))): box('sh', (UX, RX), y, z, 'front', g, front=True)
        for e in (a, b - .019): box('sd', (UX, RX), (e, e + .019), (UZ0, UZ1), 'front', g, front=True)
        box('bk', (RX - .02, RX), (a, b), (UZ0, UZ1), 'front', g, front=True)
        box('ld', (RX - .05, RX - .03), (a + .03, b - .03), (UZ1 - .028, UZ1 - .021), 'led', g, 0)
        rect([(UX, a, UZ0), (UX, b, UZ0), (UX, b, UZ1), (UX, a, UZ1)], g); line((UX, a, 1.87), (UX, b, 1.87), g)
    else:
        box('c', (UX, RX), (a, b), (UZ0, UZ1), 'carcass', g)
        fr(a, b, UZ0 - .02, UZ1, g, x=UX)
box('uend', (UX - .019, RX), (END - .019, END), (UZ0 - .02, UZ1), 'front', u(11), front=True)
rect([(UX, END - .019, UZ0), (RX, END - .019, UZ0), (RX, END - .019, UZ1), (UX, END - .019, UZ1)], u(11))
box('ledu', (UX + .06, UX + .075), (END + .04, -.05), (UZ0 - .008, UZ0 - .002), 'led', u(11), 0)
# tezgah
T = u(12)
box('t1', (1.219, RX), (YF - .03, 0), (.86, TOPZ), 'stone', T, .002); box('t2', (XF - .03, RX), (END - .03, YF - .03), (.86, TOPZ), 'stone', T, .002)
box('bs', (RX - .012, RX), (END - .02, 0), (TOPZ, UZ0), 'stone', T, 0); box('bs2', (1.219, RX - .012), (-.012, 0), (TOPZ, 1.08), 'stone', T, 0)
for a, b in (((1.219, YF - .03, TOPZ), (XF - .03, YF - .03, TOPZ)), ((XF - .03, YF - .03, TOPZ), (XF - .03, END - .03, TOPZ)), ((XF - .03, END - .03, TOPZ), (RX, END - .03, TOPZ)),
             ((1.219, YF - .03, .86), (XF - .03, YF - .03, .86)), ((XF - .03, YF - .03, .86), (XF - .03, END - .03, .86)), ((1.219, 0, TOPZ), (RX, 0, TOPZ)), ((RX, 0, TOPZ), (RX, END, TOPZ))): line(a, b, T)
# evye, batarya, ocak
box('sink', (1.55, 2.2), (-.5, -.13), (TOPZ - .002, TOPZ + .0015), 'black', T, 0)
rect([(1.55, -.5, TOPZ + .002), (2.2, -.5, TOPZ + .002), (2.2, -.13, TOPZ + .002), (1.55, -.13, TOPZ + .002)], T)
lathe('tap', [(.0, 0), (.02, 0), (.02, .02), (.011, .03), (.011, .3), (0, .3)], (1.87, -.085, TOPZ), 'black', T)
box('tap2', (1.861, 1.879), (-.29, -.076), (TOPZ + .29, TOPZ + .308), 'black', T, .004); line((1.87, -.085, TOPZ), (1.87, -.085, TOPZ + .3), T); line((1.87, -.085, TOPZ + .3), (1.87, -.29, TOPZ + .3), T)
box('hob', (3.07, 3.55), (-1.36, -.76), (TOPZ, TOPZ + .005), 'glass', T, .001)
rect([(3.07, -1.36, TOPZ + .006), (3.55, -1.36, TOPZ + .006), (3.55, -.76, TOPZ + .006), (3.07, -.76, TOPZ + .006)], T)
# oda
R = u(14)
WX0, WX1, WZ0, WZ1 = 1.5, 2.95, 1.08, 2.16
box('fl', (-1.6, RX + .1), (-7, .1), (-.05, 0), 'floor', R, 0); box('ce', (-1.6, RX + .1), (-7, .1), (2.62, 2.7), 'wall', R, 0)
for x, z in (((-1.6, WX0), (0, 2.65)), ((WX1, RX + .1), (0, 2.65)), ((WX0, WX1), (0, WZ0)), ((WX0, WX1), (WZ1, 2.65))): box('wb', x, (0, .16), z, 'wall', R, 0)
box('wr', (RX, RX + .1), (-7, 0), (0, 2.65), 'wall', R, 0)
box('wl', (-.2, -.004), (-7, .1), (0, 2.65), 'wall', R, 0)
for a, b in (((RX, 0, UZ1), (RX, 0, 2.62)), ((RX, 0, 2.62), (0, 0, 2.62)), ((RX, 0, 2.62), (RX, -3.6, 2.62)), ((0, YF, 0), (0, -2.6, 0)), ((0, 0, 2.62), (0, -2.2, 2.62))): line(a, b, R)
F = .045
for x, z in (((WX0, WX0 + F), (WZ0, WZ1)), ((WX1 - F, WX1), (WZ0, WZ1)), ((WX0, WX1), (WZ0, WZ0 + F)), ((WX0, WX1), (WZ1 - F, WZ1)), ((2.2, 2.2 + F), (WZ0, WZ1))): box('wf', x, (.06, .11), z, 'frame', R, .002)
rect([(WX0, 0, WZ0), (WX1, 0, WZ0), (WX1, 0, WZ1), (WX0, 0, WZ1)], R); line((2.22, .06, WZ0), (2.22, .06, WZ1), R)
sky = box('sky', (-3, 8), (3.0, 3.02), (-2, 6), 'sky', R, 0); sky.visible_shadow = False
# eşyalar
P = u(13)
lathe('vase', [(0, 0), (.05, 0), (.075, .05), (.08, .12), (.05, .2), (.028, .235), (.034, .26), (.028, .26), (.02, .23)], (2.72, -.2, TOPZ), 'ceramic', P)
random.seed(8)
for i in range(7):
    a, l, t = random.uniform(0, 6.28), random.uniform(.28, .46), random.uniform(.12, .38)
    base = Vector((2.72, -.2, TOPZ + .24)); d = Vector((math.cos(a) * t, math.sin(a) * t, 1)).normalized()
    cu = bpy.data.curves.new('br', 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = .0018; s = cu.splines.new('POLY'); s.points.add(1)
    s.points[0].co = (*base, 1); s.points[1].co = (*(base + d * l), 1); cu.materials.append(M['green']); o = bpy.data.objects.new('br', cu); sc.collection.objects.link(o); o.color = (P, 0, 0, 1)
    vs, fs = [], []
    for k in range(9):
        c = base + d * l * (.3 + .7 * k / 8); s1 = Vector((random.uniform(-1, 1), random.uniform(-1, 1), random.uniform(.1, .9))).normalized(); n = s1.cross(Vector((random.random(), random.random(), random.random()))).normalized() * .009
        q = len(vs); vs += [c, c + s1 * .028 + n, c + s1 * .062, c + s1 * .028 - n]; fs.append((q, q + 1, q + 2, q + 3))
    me = bpy.data.meshes.new('lf'); me.from_pydata([tuple(v) for v in vs], [], fs); me.materials.append(M['green']); o = bpy.data.objects.new('lf', me); sc.collection.objects.link(o); o.color = (P, 0, 0, 1)
lathe('bowl', [(0, .0), (.06, 0), (.13, .05), (.155, .085), (.148, .085), (.12, .05), (.0, .015)], (3.3, -2.3, TOPZ), 'clay', P)
for dx, dy, dz in ((-.04, .03, .07), (.05, .02, .072), (.0, -.05, .07), (.01, .01, .115)):
    lathe('lem', [(0, -.036), (.016, -.032), (.03, -.015), (.033, 0), (.03, .015), (.016, .032), (0, .036)], (3.3 + dx, -2.3 + dy, TOPZ + dz), 'lemon', P, 24)
bd = box('board', (3.50, 3.52), (-1.95, -1.68), (TOPZ, TOPZ + .4), 'oak', P, .006)
lathe('jar', [(0, 0), (.045, 0), (.05, .01), (.05, .12), (.04, .135), (0, .135)], (3.46, -1.86, 1.88), 'ink', P)
lathe('jar2', [(0, 0), (.035, 0), (.04, .01), (.04, .17), (.018, .2), (.018, .24), (0, .24)], (3.46, -1.7, 1.88), 'ceramic', P)
lathe('cup', [(0, 0), (.035, 0), (.045, .08), (.041, .08), (.03, .008), (0, .008)], (3.44, -1.9, 1.48), 'ceramic', P)
lathe('cup2', [(0, 0), (.035, 0), (.045, .08), (.041, .08), (.03, .008), (0, .008)], (3.44, -1.76, 1.48), 'clay', P)

# ---------- ışık + kamera ----------
def area(loc, rot, size, e, col='#ffffff', sy=None):
    l = bpy.data.lights.new('a', 'AREA'); l.energy = e; l.color = lin(col)[:3]; l.size = size
    if sy: l.shape = 'RECTANGLE'; l.size_y = sy
    o = bpy.data.objects.new('a', l); sc.collection.objects.link(o); o.location = loc; o.rotation_euler = [math.radians(a) for a in rot]; o.visible_camera = False; return o
area((2.2, .5, 1.65), (-90, 0, 0), 1.5, 95, '#e4eefc', 1.1)
sun = bpy.data.lights.new('sun', 'SUN'); sun.energy = 6.5; sun.angle = .012; sun.color = lin('#ffd9a8')[:3]
so = bpy.data.objects.new('sun', sun); sc.collection.objects.link(so); so.rotation_euler = Vector((.55, -1, -.62)).to_track_quat('-Z', 'Y').to_euler()
area((.4, -5.6, 2.3), (62, 0, -14), 2.6, 62, '#fff1df')
area((1.4, -2.6, 2.6), (0, 0, 0), 1.6, 16, '#ffe6c8')
wd = bpy.data.worlds.new('w'); sc.world = wd; wd.use_nodes = True; wd.node_tree.nodes['Background'].inputs[0].default_value = lin('#cfdbe6'); wd.node_tree.nodes['Background'].inputs[1].default_value = .35

cam = bpy.data.cameras.new('c'); co = bpy.data.objects.new('c', cam); sc.collection.objects.link(co); sc.camera = co
cam.lens = 23; cam.shift_y = -.035
co.location = (.62, -4.55, 1.42)
d = Vector((2.12, -.6, 1.42)) - co.location; co.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()

sc.render.engine = 'CYCLES'; cy = sc.cycles
pr = bpy.context.preferences.addons['cycles'].preferences
for t in ('OPTIX', 'CUDA'):
    try:
        pr.compute_device_type = t; pr.get_devices()
        for dv in pr.devices: dv.use = dv.type == t
        cy.device = 'GPU'; break
    except Exception as e: print('gpu', t, e)
cy.use_denoising = True; cy.samples = SPP; cy.max_bounces = 8
sc.render.resolution_x, sc.render.resolution_y = W, round(W * 9 / 16)
sc.view_settings.view_transform = 'AgX'
try: sc.view_settings.look = 'AgX - Medium High Contrast'
except Exception as e: print(e)
sc.view_settings.exposure = .25
sc.render.image_settings.file_format = 'PNG'

def render(name): sc.render.filepath = f'{OUT}/{name}.png'; bpy.ops.render.render(write_still=True); print('OK', name, flush=True)

for job in JOBS:
    if job.startswith('final'):
        c = job.split(':')[1]; nm = COLORS[c]()
        for o in sc.objects:
            if o.type == 'MESH' and o.get('front'): o.data.materials[0] = nm
        render(f'final-{c}')
    elif job == 'lines':
        bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); eye = co.matrix_world.translation; out = []
        proj = lambda p: world_to_camera_view(sc, co, p)
        for a, b, g in LINES:
            n = max(2, int((b - a).length / .012)); run = []; segs = []
            for i in range(n + 1):
                p = a.lerp(b, i / n); q = proj(p); dr = p - eye; L = dr.length
                hit, loc, *_ = sc.ray_cast(dg, eye, dr.normalized(), distance=L - .03)
                ok = (not hit) and q.z > 0 and -.05 < q.x < 1.05 and -.05 < q.y < 1.05
                if ok: run.append((round(q.x, 5), round(1 - q.y, 5)))
                elif run: segs.append(run); run = []
            if run: segs.append(run)
            for s in segs:
                if len(s) > 2: out.append([round(g, 3), *s[0], *s[-1]])
        dims = []
        for a, b, off, t in (((0, YF, 2.3), (.6, YF, 2.3), (0, 0, .09), '60'), ((.6, YF, 2.3), (1.219, YF, 2.3), (0, 0, .09), '60'), ((1.219, YF - .02, .0), (2.0, YF - .02, .0), (0, -.14, 0), '80'), ((2.0, YF - .02, 0), (2.6, YF - .02, 0), (0, -.14, 0), '60'),
                             ((XF - .02, -.66, 0), (XF - .02, -1.46, 0), (-.14, 0, 0), '80'), ((XF - .02, -1.46, 0), (XF - .02, -2.06, 0), (-.14, 0, 0), '60'), ((XF - .02, -2.06, 0), (XF - .02, END, 0), (-.14, 0, 0), '80'), ((0, YF, 0), (0, YF, 2.3), (-.12, 0, 0), '230'), ((WX0, 0, WZ1), (WX1, 0, WZ1), (0, 0, .09), '145')):
            o = Vector(off); q1, q2 = proj(Vector(a) + o), proj(Vector(b) + o); dims.append([round(v, 5) for v in (q1.x, 1 - q1.y, q2.x, 1 - q2.y)] + [t])
        json.dump({'lines': out, 'dims': dims}, open(f'{OUT}/lines.json', 'w')); print('OK lines', len(out), flush=True)
    elif job == 'data':
        dm = bpy.data.materials.new('data'); dm.use_nodes = True; nt = dm.node_tree; N, L = nt.nodes, nt.links; N.clear()
        o_ = N.new('ShaderNodeOutputMaterial'); em = N.new('ShaderNodeEmission'); L.new(em.outputs[0], o_.inputs[0])
        inf = N.new('ShaderNodeObjectInfo'); sp = N.new('ShaderNodeSeparateColor'); L.new(inf.outputs['Color'], sp.inputs[0])
        geo = N.new('ShaderNodeNewGeometry'); sx = N.new('ShaderNodeSeparateXYZ'); L.new(geo.outputs['Position'], sx.inputs[0])
        zz = N.new('ShaderNodeMath'); zz.operation = 'DIVIDE'; zz.inputs[1].default_value = 2.7; L.new(sx.outputs[2], zz.inputs[0])
        cd = N.new('ShaderNodeCameraData'); dd = N.new('ShaderNodeMath'); dd.operation = 'DIVIDE'; dd.inputs[1].default_value = 8; L.new(cd.outputs['View Z Depth'], dd.inputs[0])
        cc = N.new('ShaderNodeCombineColor'); L.new(sp.outputs[0], cc.inputs[0]); L.new(zz.outputs[0], cc.inputs[1]); L.new(dd.outputs[0], cc.inputs[2]); L.new(cc.outputs[0], em.inputs[0])
        old = (sc.view_settings.view_transform, sc.view_settings.look, sc.view_settings.exposure, cy.samples)
        bpy.context.view_layer.material_override = dm; sc.view_settings.look = 'None'; sc.view_settings.view_transform = 'Raw'; sc.view_settings.exposure = 0
        cy.samples = 1; cy.use_denoising = False; cy.pixel_filter_type = 'BOX'; cy.filter_width = .01; render('data')
        bpy.context.view_layer.material_override = None; sc.view_settings.view_transform = old[0]; sc.view_settings.look = old[1]; sc.view_settings.exposure = old[2]; cy.samples = old[3]; cy.use_denoising = True
    elif job == 'plan':
        for o in sc.objects:
            if o.name.startswith(('ce.', 'wl')) or o.name == 'ce': o.hide_render = True
        pc = bpy.data.cameras.new('p'); po = bpy.data.objects.new('p', pc); sc.collection.objects.link(po); pc.lens = 42
        po.location = (-1.6, -6.4, 6.3); po.rotation_euler = (Vector((1.9, -1.35, .55)) - po.location).to_track_quat('-Z', 'Y').to_euler(); sc.camera = po
        render('plan'); sc.camera = co
