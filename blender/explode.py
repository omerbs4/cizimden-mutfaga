# Tek dolabın parçalanması: kare dizisi + etiket noktaları. 1 birim = 10 cm.
import bpy, sys, os, math, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
from bpy_extras.object_utils import world_to_camera_view
A = sys.argv[sys.argv.index('--') + 1:]; OUT, W, SPP, N, STEP = A[0], int(A[1]), int(A[2]), int(A[3]), int(A[4])
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = setup(W, W, SPP, True, '#7f97a6', .35)
wal = noisy(mat('wal', rough=.4), .55, '#4a2d1b', '#90623f', .03, (9, 9, .7)); ply = noisy(mat('ply', rough=.55), .6, '#cdb48d', '#e3cda8', .02, (.6, 9, 9)); white = mat('white', '#e2ddd2', .5)
stone = noisy(mat('stone', rough=.2), .35, '#e4ded2', '#efeae0', 0); steel = mat('steel', '#b9bfc2', .25, 1); black = mat('blk', '#15181a', .4)
W_, D, H, T = 8, 5.8, 7.2, .18; P = []
def part(name, objs, d, lab=None, at=(0, 0, 0)): P.append((name, objs, Vector(d), lab, Vector(at), [o.location.copy() for o in objs]))
part('sol', [box('l', (-W_ / 2 + T / 2, 0, 0), (T, D, H), white, .012)], (-3.4, 0, 0), 'yan', (0, -D / 2 + .5, 2.2))
part('sag', [box('r', (W_ / 2 - T / 2, 0, 0), (T, D, H), white, .012)], (3.4, 0, 0))
part('alt', [box('b', (0, 0, -H / 2 + T / 2), (W_ - 2 * T, D, T), white, .012)], (0, 0, -1.9), 'taban', (2.4, -D / 2, 0))
part('arka', [box('a', (0, D / 2 - .05, 0), (W_ - .2, .08, H - .2), white, .005)], (0, 3.6, 0))
part('tezgah', [box('t', (0, -.12, H / 2 + .32), (W_ + .2, D + .5, .2), stone, .02)], (0, 0, 3.1), 'tezgah', (2.6, -D / 2, 0))
part('kusak', [box('k', (0, -D / 2 + .45, H / 2 - T / 2), (W_ - 2 * T, .9, T), white, .01), box('k2', (0, D / 2 - .6, H / 2 - T / 2), (W_ - 2 * T, .9, T), white, .01)], (0, 0, 1.35))
part('ayak', [cyl('f', (x, y, -H / 2 - .5), .16, 1, black, bevel=.03) for x in (-3.4, 3.4) for y in (-2.3, 2.3)], (0, 0, -3.1), 'ayak', (0, 0, 0))
zs = [(-3.6, 2.9), (-.68, 2.35), (1.69, 1.88)]; fw = [3.6, 5.2, 6.8]
for i, (z0, h) in enumerate(zs):
    zc = z0 + h / 2; bh = h * .55; o = [box('fr', (0, -D / 2 - .1, zc), (W_ - .05, .19, h - .05), wal, .012)]
    bw, bd, zb = W_ - 2 * T - .5, D - .7, z0 + .25 + bh / 2
    o += [box('ds', (s * (bw / 2 - .06), .1, zb), (.12, bd, bh), ply, .01) for s in (-1, 1)] + [box('db', (0, .1 + s * (bd / 2 - .06), zb), (bw - .24, .12, bh), ply, .01) for s in (-1, 1)] + [box('dd', (0, .1, zb - bh / 2 + .08), (bw - .24, bd - .24, .08), ply, .005)]
    o += [box('ry', (s * (bw / 2 + .1), .1, zb - bh / 2 + .15), (.09, bd, .22), steel, .02) for s in (-1, 1)]
    part(f'cekmece{i}', o, (0, -fw[i], [-.55, .1, .75][i]), ('ray' if i == 0 else 'kapak' if i == 2 else 'cekmece'), ((0, 0, 0) if i != 2 else (-2.6, 0, 0)))
area((-14, -14, 16), (0, 0, 0), 6, 5200, '#ffe2bd'); area((16, 6, 9), (0, 0, 0), 5, 3600, '#bfe0ee'); area((6, -18, 3), (0, 0, 0), 8, 900, '#ffffff')
cam = bpy.data.cameras.new('c'); co = bpy.data.objects.new('c', cam); sc.collection.objects.link(co); sc.camera = co; cam.lens = 62; sc.render.image_settings.file_format = 'PNG'; sc.render.image_settings.color_mode = 'RGBA'
ease = lambda t: t * t * (3 - 2 * t); anch = []
for f in range(N):
    q = f / (N - 1); a = math.radians(-34 - 30 * ease(q)); R = 34 + 11 * ease(min(1, q * 1.15)); co.location = (R * math.cos(a) * .93, R * math.sin(a) * .93, 8.5 + 6.5 * ease(q)); tgt = Vector((0, -1.7 * ease(q), .1 + .3 * ease(q))); co.rotation_euler = (tgt - co.location).to_track_quat('-Z', 'Y').to_euler()
    row = {}
    for k, (nm, objs, d, lab, at, base) in enumerate(P):
        s = .05 + .045 * (k % 6); e = ease(max(0, min(1, (q - s) / .62)))
        for o, b in zip(objs, base): o.location = b + d * e
        if lab: bpy.context.view_layer.update(); v = world_to_camera_view(sc, co, objs[0].location + at); row[lab] = [round(v.x, 4), round(1 - v.y, 4)]
    anch.append(row)
    if f % STEP == 0: sc.render.filepath = f'{OUT}/ex-{f:03d}.png'; bpy.ops.render.render(write_still=True)
json.dump(anch, open(f'{OUT}/explode.json', 'w')); print('OK')
