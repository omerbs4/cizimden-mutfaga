# Çalışma masası, tepeden. 1 birim = 10 cm; kare 10 x 5.625 birim.
import bpy, sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
A = sys.argv[sys.argv.index('--') + 1:]; OUT, W, SPP = A[0], int(A[1]), int(A[2]); random.seed(3)
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = setup(W, round(W * 9 / 16), SPP, world='#9fb4c2', ws=.22)
lino = noisy(mat('lino', rough=.62), 5, '#12303a', '#1a3d48', .10, detail=12)
paper = noisy(mat('paper', rough=.92), 14, '#e6e1d3', '#efebdf', .12, detail=12)
yellow = noisy(mat('yellow', rough=.42), 3, '#e0a50c', '#f0b91a', .02); black = mat('black', '#111416', .5); steel = noisy(mat('steel', rough=.3, metal=1), 2, '#9ea4a6', '#c9cdce', .02, (1, 40, 1))
red = mat('red', '#c43a1e', .35, 0, .6); lead = mat('lead', '#24272a', .4); beech = noisy(mat('beech', rough=.6), 3, '#c9975f', '#e2b981', .05, (1, 14, 14)); rubber = noisy(mat('rubber', rough=.85), 6, '#d9d5cb', '#eae7df', .08)
wal = noisy(mat('wal', rough=.4), 1.4, '#3a2214', '#83573a', .03, (12, 1, 1)); oak = noisy(mat('oak', rough=.45), 1.4, '#b98f60', '#d9b687', .03, (12, 1, 1))
sage, petrol, white = mat('sage', '#7f8d74', .4), mat('petrol', '#2a6474', .35, 0, .3), mat('white', '#eeeae0', .25, 0, .6); mdf = mat('mdf', '#9a8f63', .8)
box('table', (0, 0, -.1), (24, 16, .2), lino, 0)
# kağıt: çizim alanı 4.6 x 2.5875 (16:9), merkez (1.55,-0.05), -5 derece
PX, PY, PR = 1.55, -.05, -5
e = empty((PX, PY, 0), PR); box('p0', (.10, -.07, .004), (5.55, 3.75, .008), paper, 0, parent=e, rot=1.3); box('paper', (0, 0, .013), (5.5, 3.7, .008), paper, 0, parent=e)
FG = []
def fg(o): FG.append(o); return o
# katlanır metre
def ruler(loc, rot, n, flip=1, start=0):
    r = empty((*loc, .14), rot); x = 0; ang = 0
    for k in range(n):
        s = empty((loc[0], loc[1], .1 + .035 * (k % 2)), 0); s.location = (*ends[-1], .1 + .035 * (k % 2)); a = rot + (0 if k % 2 == 0 else ZIG[k % len(ZIG)]); s.rotation_euler[2] = math.radians(a)
        fg(box('seg', (1.0, 0, 0), (2.2, .165, .032), yellow, .012, parent=s))
        for i in range(41):
            L = .075 if i % 10 == 0 else .055 if i % 5 == 0 else .035
            fg(box('t', (i * .05, .0825 - L / 2, .0168), (.005, L, .001), black, 0, parent=s))
            if i % 10 == 0 and 0 < i < 40:
                cu = bpy.data.curves.new('n', 'FONT'); cu.body = str(start + k * 20 + i // 2); cu.size = .09; cu.align_x = 'CENTER'; cu.materials.append(black); o = bpy.data.objects.new('n', cu); sc.collection.objects.link(o); o.location = (i * .05, -.065, .0172); o.parent = s; fg(o)
        fg(cyl('h', (0, 0, .02), .05, .03, steel, s)); ends.append((ends[-1][0] + 2 * math.cos(math.radians(a)), ends[-1][1] + 2 * math.sin(math.radians(a))))
ZIG = [0, 168]; ends = [(-4.95, -1.55)]; ruler((-4.95, -1.55), -11, 1); ZIG = [22, 22]; 
s_ = ends[-1]; ends = [s_]; ruler(s_, 13, 1, start=20)
# marangoz kalemi
k = empty((4.05, 1.55, .12), -62)
fg(box('pen', (0, 0, 0), (2.5, .15, .1), red, .03, parent=k)); 
cy = fg(cyl('tip', (1.43, 0, 0), .078, .38, beech, k, (0, 90, 0), 8, 0, .025)); fg(cyl('ld', (1.66, 0, 0), .026, .1, lead, k, (0, 90, 0), 8, 0, .012)); fg(box('band', (-1.05, 0, 0), (.1, .154, .104), black, .03, parent=k))
# gönye
g = empty((-1.9, 2.05, .05), 4)
fg(box('g1', (0, 0, 0), (4.6, .34, .03), steel, .01, parent=g)); fg(box('g2', (-2.13, -1.3, 0), (.34, 2.3, .03), steel, .01, parent=g))
for i in range(83): L = .16 if i % 10 == 0 else .11 if i % 5 == 0 else .07; fg(box('gt', (-1.86 + i * .05, -.17 + L / 2, .0156), (.006, L, .001), black, 0, parent=g))
# renk numuneleri
for i, m in enumerate((white, sage, petrol, wal)):
    a = empty((4.25 + i * .10, -2.05 + i * .10, .05 + i * .075), 28 - i * 15); fg(box('mdf', (0, 0, 0), (1.15, .78, .055), mdf, .006, parent=a)); fg(box('chip', (0, 0, .032), (1.15, .78, .012), m, .004, parent=a)); fg(cyl('hole', (-.48, .3, .0385), .035, .002, black, a, bevel=0))
# silgi + kıymık
box('er', (-1.55, -1.05, .11), (.62, .3, .2), rubber, .07, 4, rot=33)
for _ in range(26):
    t = random.random() * 6.28; box('sh', (2.55 + random.gauss(0, .5), -2.45 + random.gauss(0, .1), .03), (random.uniform(.02, .09), random.uniform(.01, .035), .008), random.choice((beech, lead, beech)), 0, rot=math.degrees(t))
area((-6, 5.5, 6), (0, 0, 0), 1.6, 1350, '#ffdfb8'); area((7, 3, 7), (1, 0, 0), 4, 420, '#cfe2f2')
cam = bpy.data.cameras.new('c'); co = bpy.data.objects.new('c', cam); sc.collection.objects.link(co); sc.camera = co; cam.type = 'ORTHO'; cam.ortho_scale = 10; co.location = (0, 0, 12)
sc.render.image_settings.file_format = 'PNG'
for o in FG: o.visible_camera = False
sc.render.filepath = f'{OUT}/table-bg.png'; bpy.ops.render.render(write_still=True)
sc.render.film_transparent = True; sc.render.image_settings.color_mode = 'RGBA'
S_ = set(FG)
for o in sc.objects:
    if o.type in ('MESH', 'FONT'): o.visible_camera = o in S_
sc.render.filepath = f'{OUT}/table-fg.png'; bpy.ops.render.render(write_still=True)
