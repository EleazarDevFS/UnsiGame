from PIL import Image, ImageDraw
import math, os, json

def C(h, a=255):
    h = h.lstrip('#')
    return tuple(int(h[i:i+2], 16) for i in (0, 2, 4)) + (a,)

def shade(c, f):
    return tuple(max(0, min(255, int(v * f))) for v in c[:3]) + (255,)

def mix(a, b, t):
    return tuple(int(a[i] * (1 - t) + b[i] * t) for i in range(3)) + (255,)

N, SC = 48, 5
ROOT = '/home/claude/UnsiGame_sprites'

SKIN, SKIN_D, SKIN_L = C('#f0bf96'), C('#d19572'), C('#f9d5b5')
BLUSH, LIP = C('#ee8a82'), C('#c2504f')
DARK = C('#2b1b24')
WHITE, WHITE_D = C('#fbfcfd'), C('#cdd5de')
GRAY, GRAY_D = C('#a4adb8'), C('#6b7480')
BROWN, BROWN_D = C('#9a6336'), C('#63401f')
GOLD, GOLD_D = C('#f7c948'), C('#c8932a')
RED = C('#e0443f')
GREEN = C('#55b85a')
INK = C('#3a1f2b')


class G:
    def __init__(self, w=N, h=N):
        self.w, self.h = w, h
        self.p, self.f = {}, {}

    def px(self, x, y, c):
        if 0 <= x < self.w and 0 <= y < self.h:
            self.p[(x, y)] = c

    def fx(self, x, y, c):
        if 0 <= x < self.w and 0 <= y < self.h:
            self.f[(x, y)] = c

    def rect(self, x0, y0, x1, y1, c):
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.px(x, y, c)

    def sh(self, x0, y0, x1, y1, c):  # rect con bisel
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                f = 1.0
                if y == y1: f = .78
                elif x == x1: f = .86
                elif y == y0: f = 1.12
                elif x == x0: f = 1.06
                self.px(x, y, shade(c, f))

    def pts(self, pts, c):
        for x, y in pts:
            self.px(x, y, c)

    def fxpts(self, pts, c):
        for x, y in pts:
            self.fx(x, y, c)

    def disk(self, cx, cy, r, c):
        self.ellipse(cx, cy, r, r, c)

    def ellipse(self, cx, cy, a, b, c, ymin=-99, ymax=99):
        for y in range(self.h):
            for x in range(self.w):
                if ymin <= y <= ymax and ((x - cx) / a) ** 2 + ((y - cy) / b) ** 2 <= 1.02:
                    self.px(x, y, c)

    def image(self):
        out = dict(self.p)
        for (x, y), c in self.p.items():
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                n = (x + dx, y + dy)
                if n not in self.p and n not in out and 0 <= n[0] < self.w and 0 <= n[1] < self.h:
                    out[n] = mix(shade(c, .42), INK, .45)
        for k, c in self.f.items():
            if k not in out:
                out[k] = c
        im = Image.new('RGBA', (self.w, self.h), (0, 0, 0, 0))
        for (x, y), c in out.items():
            im.putpixel((x, y), c)
        return im


# ---------------------------------------------------------------- datos
CAREERS = [
    dict(id='odontologia', nombre='Odontología', shirt='#5fd6c1', pants='#2c9a89', shoe='#f4f6f8', skirt=False,
         hf='#2bb8a6', hm='#243b4a', style='twin', eye='#2fa896', theme='#5fd6c1'),
    dict(id='nutricion', nombre='Nutrición', shirt='#7ccf5f', pants='#4f8f3a', shoe='#9a6336', skirt=True,
         hf='#f29a3d', hm='#8a5a33', style='pony', eye='#6fbf4a', theme='#7ccf5f'),
    dict(id='medicina', nombre='Medicina', shirt='#fbfcfd', pants='#3a5a8a', shoe='#2a2f3a', skirt=False,
         hf='#2b3a67', hm='#1f2937', style='long', eye='#3b82f6', theme='#4aa3df'),
    dict(id='informatica', nombre='Informática', shirt='#5b4bb5', pants='#2a2f45', shoe='#fbfcfd', skirt=False,
         hf='#a78bd4', hm='#1e3a5f', style='long', eye='#8b5cf6', theme='#8b6cf0'),
    dict(id='gobierno', nombre='Gobierno y Des. Municipal', shirt='#2b4a82', pants='#222f52', shoe='#2a2f3a', skirt=True,
         hf='#7a4a2c', hm='#4a2f1d', style='bun', eye='#2b6cb0', theme='#4f86e0'),
    dict(id='enfermeria', nombre='Enfermería', shirt='#6cc3ee', pants='#4a9bc9', shoe='#fbfcfd', skirt=True,
         hf='#f1c46a', hm='#c9923b', style='bun', eye='#38bdf8', theme='#f2668b'),
    dict(id='empresariales', nombre='Ciencias Empresariales', shirt='#4d5562', pants='#343a45', shoe='#1e1a28', skirt=True,
         hf='#a8452a', hm='#242424', style='pony', eye='#c8932a', theme='#f5c542'),
    dict(id='biomedicas', nombre='Ciencias Biomédicas', shirt='#fbfcfd', pants='#6b3fa0', shoe='#2a2f3a', skirt=True,
         hf='#8b5cf6', hm='#5b3a8a', style='long', eye='#c084fc', theme='#a855f7'),
    dict(id='administracion', nombre='Administración Pública', shirt='#9a3050', pants='#63202f', shoe='#2a2f3a', skirt=True,
         hf='#3a2a30', hm='#2e2327', style='bun', eye='#b5384f', theme='#e0485f'),
]


# ---------------------------------------------------------------- cuerpo
def eye(g, x0, w, y0, iris, fem):
    d = DARK
    ir = C(iris)
    g.rect(x0, y0, x0 + w - 1, y0, d)                       # pestaña
    if x0 < 24:
        g.px(x0 - 1, y0 + 1, d)
    else:
        g.px(x0 + w, y0 + 1, d)
    rows = 5
    for i in range(rows):
        col = shade(ir, .78) if i < 2 else (ir if i < 4 else shade(ir, 1.3))
        g.rect(x0, y0 + 1 + i, x0 + w - 1, y0 + 1 + i, col)
    g.rect(x0 + 1, y0 + 2, x0 + w - 2, y0 + 3, shade(ir, .45))  # pupila
    g.px(x0 + 1, y0 + 2, WHITE)
    g.px(x0 + w - 2, y0 + 4, WHITE)


def build(c, fem):
    g = G()
    shirt = C(c['shirt']); pants = C(c['pants']); shoe = C(c['shoe'])
    hair = C(c['hf'] if fem else c['hm'])
    hd, hl = shade(hair, .68), shade(hair, 1.35)
    st = c['style']

    # ---- pelo trasero
    if fem:
        if st == 'long':
            g.rect(10, 9, 37, 12, hair); g.rect(9, 12, 38, 31, hair); g.rect(10, 32, 37, 33, hair)
        elif st == 'twin':
            g.disk(9.5, 10, 4.2, hair); g.disk(37.5, 10, 4.2, hair)
            g.rect(10, 9, 37, 27, hair)
            g.rect(5, 15, 8, 33, hair); g.rect(39, 15, 42, 33, hair)   # coletas
            g.rect(6, 33, 7, 35, hd); g.rect(40, 33, 41, 35, hd)
        elif st == 'pony':
            g.rect(10, 9, 37, 26, hair)
            g.rect(38, 13, 41, 22, hair); g.rect(39, 23, 42, 31, hair); g.rect(40, 32, 41, 35, hair)
            g.rect(38, 13, 41, 14, C(c['theme']))
        elif st == 'bun':
            g.disk(23.5, 5.5, 4.4, hair); g.rect(10, 9, 37, 25, hair)
            g.pts([(21, 8), (22, 8), (25, 8), (26, 8)], C(c['theme']))
        for (x, y), v in list(g.p.items()):
            if y > 22:
                g.p[(x, y)] = hd if y > 26 else mix(hair, hd, .5)
    else:
        pass

    # ---- piernas / falda
    if fem and c['skirt']:
        g.sh(17, 35, 30, 38, pants)
        g.sh(15, 39, 32, 41, pants)
        g.rect(20, 42, 22, 43, SKIN); g.rect(25, 42, 27, 43, SKIN)
        g.rect(20, 43, 22, 43, WHITE); g.rect(25, 43, 27, 43, WHITE)
    else:
        g.sh(19, 36, 28, 41, pants)
        g.sh(19, 41, 22, 43, pants); g.sh(25, 41, 28, 43, pants)
    g.sh(19, 44, 22, 46, shoe); g.sh(25, 44, 28, 46, shoe)

    # ---- torso y brazos
    g.sh(18, 29, 29, 37, shirt)
    g.sh(15, 30, 17, 35, shirt); g.sh(30, 30, 32, 35, shirt)
    g.rect(15, 36, 17, 37, SKIN); g.rect(30, 36, 32, 37, SKIN)
    g.rect(15, 37, 17, 37, SKIN_D); g.rect(30, 37, 32, 37, SKIN_D)
    g.rect(22, 28, 25, 28, SKIN_D)

    # ---- cabeza
    g.rect(14, 13, 33, 14, SKIN)
    g.rect(12, 15, 35, 26, SKIN)
    g.rect(14, 27, 33, 27, SKIN)
    g.rect(16, 28, 31, 28, SKIN_D)
    g.rect(34, 15, 35, 26, SKIN_D)
    g.rect(14, 27, 33, 27, mix(SKIN, SKIN_D, .35))
    g.pts([(11, 21), (11, 22), (36, 21), (36, 22)], SKIN_D)

    # ---- ojos
    if fem:
        eye(g, 15, 5, 17, c['eye'], True); eye(g, 28, 5, 17, c['eye'], True)
    else:
        eye(g, 16, 4, 18, c['eye'], False); eye(g, 28, 4, 18, c['eye'], False)
    g.rect(14, 24, 16, 24, BLUSH); g.rect(31, 24, 33, 24, BLUSH)
    g.pts([(23, 25), (24, 25)], LIP)
    if fem:
        g.pts([(22, 24), (25, 24)], LIP)

    # ---- pelo frontal
    g.ellipse(23.5, 14, 15.6, 8.6, hair, ymax=14)
    g.rect(12, 15, 35, 15, shade(hair, .88))
    for xs in ((12, 14), (17, 19), (22, 23), (27, 29), (33, 35)):
        g.rect(xs[0], 16, xs[1], 16, hair)
    g.rect(12, 17, 13, 17, hair); g.rect(34, 17, 35, 17, hair)
    if fem:
        g.rect(10, 15, 12, 27, hair); g.rect(35, 15, 37, 27, hair)
        g.rect(10, 22, 12, 27, hd); g.rect(35, 22, 37, 27, hd)
    else:
        g.rect(11, 15, 12, 21, hair); g.rect(35, 15, 36, 21, hair)
        g.pts([(17, 4), (18, 3), (19, 4)], hair); g.rect(22, 2, 25, 4, hair)
        g.pts([(28, 4), (29, 3), (30, 4)], hair)
    g.rect(15, 8, 21, 8, hl); g.rect(27, 9, 31, 9, hl); g.rect(15, 9, 16, 9, hl)
    g.rect(12, 13, 35, 14, shade(hair, .9))

    decorate(g, c, fem, shirt, pants)
    return g.image()


# ---------------------------------------------------------------- decoracion
def decorate(g, c, fem, shirt, pants):
    cid = c['id']
    th = C(c['theme'])
    if cid == 'odontologia':
        g.rect(11, 10, 36, 11, C('#cfd8dc'))                     # banda
        g.disk(23.5, 9, 3, C('#e8eef2')); g.rect(22, 8, 23, 8, WHITE)   # espejo frontal
        g.rect(19, 29, 28, 31, C('#d7f5ee')); g.rect(19, 29, 28, 29, WHITE)  # cubrebocas bajado
        g.pts([(18, 28), (29, 28)], C('#d7f5ee'))
        g.sh(33, 29, 39, 31, WHITE)                                 # muela
        g.rect(33, 32, 35, 35, WHITE); g.rect(37, 32, 39, 35, WHITE_D)
        g.fxpts([(41, 28), (42, 29), (41, 30)], GOLD)
        g.rect(9, 32, 10, 38, C('#3b82f6')); g.rect(8, 27, 11, 31, WHITE); g.rect(8, 26, 11, 26, C('#6ee7b7'))
    elif cid == 'nutricion':
        g.sh(11, 9, 36, 11, C('#6cc04f'))                           # pañuelo
        g.pts([(37, 10), (38, 11), (38, 9), (39, 10)], C('#6cc04f'))
        g.disk(23.5, 10, 1.4, RED)
        g.sh(19, 31, 28, 37, WHITE); g.rect(20, 29, 20, 30, WHITE); g.rect(27, 29, 27, 30, WHITE)
        g.rect(23, 33, 24, 34, RED)
        g.disk(36, 33, 3.6, RED); g.rect(36, 28, 36, 29, BROWN)
        g.pts([(37, 28), (38, 27), (38, 28)], GREEN); g.pts([(34, 32), (34, 33)], C('#ff8a85'))
        g.rect(8, 31, 10, 33, C('#f08a24')); g.rect(9, 34, 9, 37, C('#f08a24'))
        g.pts([(8, 30), (9, 29), (10, 30), (9, 28)], GREEN)
    elif cid == 'medicina':
        cap = C('#4aa3df')
        g.ellipse(23.5, 12, 15.6, 8, cap, ymax=12)
        g.rect(11, 12, 36, 13, shade(cap, .8))
        g.rect(15, 8, 20, 8, shade(cap, 1.3))
        g.sh(22, 29, 25, 36, C('#3fa9c9'))
        g.rect(18, 29, 20, 38, WHITE_D); g.rect(27, 29, 29, 38, WHITE_D)
        g.rect(20, 29, 20, 33, GRAY_D); g.rect(27, 29, 27, 33, GRAY_D)
        g.rect(21, 34, 26, 34, GRAY_D); g.disk(23.5, 36, 1.3, GRAY)
        g.sh(33, 28, 39, 37, BROWN); g.rect(34, 30, 38, 36, WHITE); g.rect(35, 27, 37, 28, GRAY)
        g.rect(35, 32, 37, 32, GRAY); g.rect(35, 34, 37, 34, GRAY)
        g.rect(10, 29, 11, 34, RED); g.rect(8, 31, 13, 32, RED); g.pts([(10, 29), (8, 31)], C('#ff9a95'))
    elif cid == 'informatica':
        g.rect(10, 7, 37, 7, C('#2a2548')); g.rect(10, 8, 10, 18, C('#2a2548')); g.rect(37, 8, 37, 18, C('#2a2548'))
        g.disk(9.5, 20, 3.2, C('#3b3070')); g.disk(37.5, 20, 3.2, C('#3b3070'))
        g.disk(9.5, 20, 1.5, C('#22d3ee')); g.disk(37.5, 20, 1.5, C('#22d3ee'))
        if fem:
            g.pts([(13, 6), (14, 5), (15, 4), (16, 5), (16, 6)], C('#2a2548'))
            g.pts([(31, 6), (32, 5), (33, 4), (34, 5), (34, 6)], C('#2a2548'))
        g.rect(19, 28, 28, 30, shade(shirt, 1.3))
        g.rect(22, 31, 22, 33, WHITE); g.rect(25, 31, 25, 33, WHITE)
        g.rect(21, 35, 26, 37, shade(shirt, .8))
        g.sh(32, 29, 40, 35, C('#4b5563')); g.rect(33, 30, 39, 34, C('#16213a'))
        g.rect(34, 31, 36, 31, C('#4ade80')); g.rect(34, 32, 38, 32, C('#38bdf8')); g.rect(34, 33, 35, 33, C('#f472b6'))
        g.rect(31, 36, 41, 36, GRAY)
        g.sh(8, 32, 12, 37, BROWN); g.rect(13, 33, 13, 35, BROWN_D)
        g.fxpts([(9, 29), (10, 28), (9, 27)], WHITE_D)
    elif cid == 'gobierno':
        g.rect(22, 29, 25, 33, WHITE)
        for i in range(10):                                         # banda tricolor
            g.px(18 + i, 29 + i, C('#2f9e4f')); g.px(19 + i, 29 + i, WHITE); g.px(20 + i, 29 + i, RED)
        if not fem:
            g.rect(23, 30, 24, 35, RED)
        else:
            g.pts([(21, 8), (22, 8)], RED)
        g.sh(33, 29, 39, 37, WHITE); g.pts([(34, 33), (35, 34), (36, 33), (37, 32), (38, 31)], GREEN)
        g.rect(34, 30, 37, 30, GRAY); g.rect(34, 36, 36, 36, GRAY)
        g.rect(9, 26, 9, 38, GRAY_D)
        g.rect(10, 26, 11, 30, C('#2f9e4f')); g.rect(12, 26, 13, 30, WHITE); g.rect(14, 26, 15, 30, RED)
    elif cid == 'enfermeria':
        g.rect(16, 4, 31, 9, WHITE); g.rect(15, 6, 32, 8, WHITE); g.rect(16, 9, 31, 9, WHITE_D)
        g.rect(22, 5, 25, 8, RED); g.rect(21, 6, 26, 7, RED); g.pts([(22, 5), (21, 6)], C('#ff9a95'))
        g.rect(20, 28, 27, 30, WHITE); g.pts([(23, 29), (24, 29)], RED)
        g.sh(20, 32, 27, 37, WHITE); g.pts([(23, 34), (24, 34)], RED)
        g.rect(15, 41, 32, 41, WHITE)
        g.rect(36, 26, 36, 27, GRAY); g.sh(35, 28, 37, 34, C('#e3f2fd')); g.rect(36, 29, 36, 33, C('#38bdf8'))
        g.rect(34, 35, 38, 35, GRAY); g.rect(36, 36, 36, 37, GRAY_D)
        for (a, b) in ((9, 10), (12, 13)): g.rect(a, 28, b, 28, RED)
        g.rect(8, 29, 14, 30, RED); g.rect(9, 31, 13, 31, RED); g.rect(10, 32, 12, 32, RED); g.px(11, 33, RED)
        g.pts([(9, 29), (9, 30)], C('#ff9a95'))
    elif cid == 'empresariales':
        g.rect(22, 29, 25, 32, WHITE); g.rect(23, 30, 24, 36, GOLD); g.pts([(23, 36), (24, 36)], GOLD_D)
        g.rect(19, 29, 21, 33, shade(shirt, 1.3)); g.rect(26, 29, 28, 33, shade(shirt, 1.3))
        g.pts([(19, 33)], GOLD)
        if fem:
            g.pts([(11, 24), (36, 24)], GOLD)
        g.rect(35, 36, 37, 37, BROWN_D)
        g.sh(33, 38, 41, 45, BROWN); g.rect(33, 41, 41, 41, BROWN_D); g.rect(36, 41, 38, 42, GOLD)
        g.disk(10, 31, 3.6, GOLD); g.disk(10, 31, 2.2, GOLD_D); g.px(9, 30, C('#fff2b0'))
        g.fxpts([(14, 27), (15, 28), (13, 28)], WHITE)
    elif cid == 'biomedicas':
        g.rect(11, 11, 36, 12, C('#4c3a6e'))
        g.sh(15, 8, 20, 11, C('#7dd3fc')); g.sh(27, 8, 32, 11, C('#7dd3fc'))
        g.px(16, 9, WHITE); g.px(28, 9, WHITE)
        g.rect(18, 29, 20, 38, WHITE_D); g.rect(27, 29, 29, 38, WHITE_D)
        g.sh(22, 29, 25, 36, C('#8b5cf6'))
        g.pts([(19, 32), (19, 33)], RED); g.pts([(20, 32), (20, 33)], C('#3b82f6'))
        g.rect(35, 28, 37, 29, BROWN); g.rect(35, 30, 37, 37, C('#d8eefb')); g.rect(35, 33, 37, 37, C('#7bd957'))
        g.rect(9, 28, 11, 31, C('#d8eefb'))
        for (y, a, b) in ((32, 8, 12), (33, 7, 13), (34, 6, 14), (35, 6, 14), (36, 6, 14)):
            g.rect(a, y, b, y, C('#d8eefb'))
        for (y, a, b) in ((34, 7, 13), (35, 7, 13), (36, 7, 13)):
            g.rect(a, y, b, y, C('#c084fc'))
        g.fxpts([(10, 25), (12, 26), (9, 26)], C('#c084fc'))
    elif cid == 'administracion':
        g.rect(22, 29, 25, 33, WHITE)
        g.rect(19, 29, 21, 33, shade(shirt, 1.3)); g.rect(26, 29, 28, 33, shade(shirt, .75))
        g.disk(20, 34, 1.2, GOLD)
        if fem:
            g.pts([(22, 31), (23, 31), (24, 31), (25, 31), (23, 32), (24, 32)], GOLD)
            g.pts([(33, 9), (34, 9), (34, 10)], GOLD)
        else:
            g.rect(23, 30, 24, 35, GOLD)
        g.rect(35, 27, 37, 31, BROWN); g.rect(34, 27, 38, 27, BROWN_D)
        g.rect(33, 32, 39, 33, GRAY_D); g.sh(33, 34, 39, 36, RED)
        g.sh(6, 31, 14, 38, C('#e6c36a')); g.rect(6, 30, 9, 30, C('#e6c36a'))
        g.rect(8, 33, 12, 33, WHITE); g.rect(8, 35, 11, 35, WHITE)


# ---------------------------------------------------------------- barras de vida
EMB = {
    'odontologia': (["..WWWW..", ".WWWWWW.", "WWWWWWWW", "WWWWWWWW", ".WWWWWW.", ".WW..WW.", ".WW..WW."], {'W': '#f4f6f8'}),
    'nutricion': (["....gg..", "...b.g..", ".rrrrrr.", "rrRrrrrr", "rrrrrrrr", ".rrrrrr.", "..rr.rr."], {'g': '#55b85a', 'b': '#9a6336', 'r': '#e0443f', 'R': '#ff8a85'}),
    'medicina': (["..XXXX..", "..XXXX..", "XXXXXXXX", "XXXXXXXX", "..XXXX..", "..XXXX.."], {'X': '#f4f6f8'}),
    'informatica': (["XXXXXXXX", "XccccccX", "XcggcccX", "XccccgcX", "XXXXXXXX", "...XX...", "..XXXX.."], {'X': '#cdd5de', 'c': '#16213a', 'g': '#4ade80'}),
    'gobierno': ([".XXXXXX.", ".XccccX.", ".XcccgX.", ".XgcgcX.", ".XcgccX.", ".XccccX.", ".XXXXXX."], {'X': '#f4f6f8', 'c': '#cdd5de', 'g': '#2f9e4f'}),
    'enfermeria': (["rr..rr..", "rrrrrrr.", "rrrrrrrr", ".rrrrrr.", "..rrrr..", "...rr..."], {'r': '#f2668b'}),
    'empresariales': (["..XXXX..", ".XXXXXX.", "XXXddXXX", "XXXddXXX", ".XXXXXX.", "..XXXX.."], {'X': '#f7c948', 'd': '#c8932a'}),
    'biomedicas': (["..WWWW..", "...WW...", "...WW...", "..WWWW..", ".WppppW.", "WppppppW", "WppppppW", ".WWWWWW."], {'W': '#d8eefb', 'p': '#c084fc'}),
    'administracion': (["...BB...", "...BB...", "..BBBB..", ".GGGGGG.", ".RRRRRR.", ".RRRRRR."], {'B': '#9a6336', 'G': '#6b7480', 'R': '#e0443f'}),
}

BS = 4                      # escala barras
PW, PH = 104, 32            # placa nativa
FX, FY, FW, FH = 35, 16, 64, 6


def emblem(img, cid, ox, oy):
    rows, pal = EMB[cid]
    for y, row in enumerate(rows):
        for x, ch in enumerate(row):
            if ch in pal:
                img.putpixel((ox + x, oy + y), C(pal[ch]))


def fill_img(color, frames=1, flash=False):
    base = C(color)
    im = Image.new('RGBA', (FW * frames, FH), (0, 0, 0, 0))
    for f in range(frames):
        b = shade(base, 1.18) if (flash and f == 1) else base
        tones = [shade(b, 1.45), shade(b, 1.12), b, b, shade(b, .82), shade(b, .66)]
        for y in range(FH):
            for x in range(FW):
                col = tones[y]
                if x % 8 == 7 and y > 0:
                    col = shade(col, .8)
                im.putpixel((f * FW + x, y), col)
    return im


def plate(c, portrait):
    th = C(c['theme'])
    im = Image.new('RGBA', (PW, PH), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    panel, panel2 = C('#1f1a2e'), C('#2c2542')
    d.rectangle([1, 0, PW - 2, PH - 1], fill=panel)
    d.rectangle([0, 1, PW - 1, PH - 2], fill=panel)
    d.rectangle([1, 1, PW - 2, 1], fill=shade(th, .9))                       # filo superior
    d.rectangle([1, PH - 2, PW - 2, PH - 2], fill=shade(th, .55))
    # retrato
    d.rectangle([2, 2, 31, 29], fill=th)
    d.rectangle([3, 3, 30, 28], fill=C('#2f2850'))
    im.paste(portrait, (3, 3), portrait)
    d.rectangle([3, 3, 30, 3], fill=(0, 0, 0, 0)) if False else None
    # canal de vida
    d.rectangle([FX - 1, FY - 1, FX + FW, FY + FH], fill=C('#0f0b18'))
    d.rectangle([FX, FY, FX + FW - 1, FY + FH - 1], fill=C('#332b4f'))
    # emblema + detalles
    emblem(im, c['id'], FX, 5)
    for i in range(3):
        d.rectangle([FX + 12 + i * 4, 7, FX + 14 + i * 4, 9], fill=shade(th, .6 + .15 * i))
    d.rectangle([FX, 25, FX + FW - 1, 26], fill=shade(th, .5))
    # esquinas
    for (x, y) in ((0, 0), (PW - 1, 0), (0, PH - 1), (PW - 1, PH - 1)):
        im.putpixel((x, y), (0, 0, 0, 0))
    return im


def up(im, s):
    return im.resize((im.width * s, im.height * s), Image.NEAREST)


def main():
    for d in ('sprites', 'sprites_48px', 'barras_vida'):
        os.makedirs(f'{ROOT}/{d}', exist_ok=True)
    sheet = Image.new('RGBA', (9 * 130, 2 * 130), (232, 214, 220, 255))
    sprites = {}
    for i, c in enumerate(CAREERS):
        for j, fem in enumerate((False, True)):
            suf = 'm' if fem else 'h'
            im = build(c, fem)
            sprites[(c['id'], suf)] = im
            im.save(f"{ROOT}/sprites_48px/{c['id']}_{suf}.png")
            up(im, SC).save(f"{ROOT}/sprites/{c['id']}_{suf}.png")
            small = up(im, 2)
            sheet.alpha_composite(small.resize((124, 124), Image.NEAREST), (i * 130 + 3, j * 130 + 3))
    sheet.save(f'{ROOT}/vista_previa.png')

    # ---- barras de vida
    meta = {'nota': 'Dibuja marco; encima el relleno recortado a ancho = vida%. Coordenadas ya escaladas (x4).',
            'escala': BS, 'placa': [PW * BS, PH * BS],
            'relleno': {'x': FX * BS, 'y': FY * BS, 'ancho_max': FW * BS, 'alto': FH * BS},
            'relleno_critico': 'usar cuando vida <= 30% (tira de 2 frames, parpadea)',
            'carreras': []}
    for c in CAREERS:
        fill_img(c['theme']).resize((FW * BS, FH * BS), Image.NEAREST).save(f"{ROOT}/barras_vida/{c['id']}_relleno.png")
        for suf in ('h', 'm'):
            sp = sprites[(c['id'], suf)]
            portrait = sp.crop((10, 2, 38, 30))
            pl = plate(c, portrait)
            up(pl, BS).save(f"{ROOT}/barras_vida/{c['id']}_{suf}_marco.png")
        meta['carreras'].append(dict(id=c['id'], color=c['theme'], relleno=f"{c['id']}_relleno.png",
                                     marco_h=f"{c['id']}_h_marco.png", marco_m=f"{c['id']}_m_marco.png"))
    up(fill_img('#e5383b', 2, True), BS).save(f'{ROOT}/barras_vida/relleno_critico.png')
    up(fill_img('#f4efe2'), BS).save(f'{ROOT}/barras_vida/relleno_dano.png')
    up(fill_img('#7dd3fc'), BS).save(f'{ROOT}/barras_vida/relleno_escudo.png')
    json.dump(meta, open(f'{ROOT}/barras_vida/barras_vida.json', 'w'), ensure_ascii=False, indent=2)

    # vista previa de barras
    cols, rows = 2, 5
    sc2 = 2
    cw, ch = PW * sc2 + 20, PH * sc2 + 16
    prev = Image.new('RGBA', (cols * cw, rows * ch), (46, 40, 66, 255))
    fr = [1.0, .75, .55, .35, .2, .9, .6, .28, 1.0]
    for i, c in enumerate(CAREERS):
        suf = 'm' if i % 2 else 'h'
        pl = Image.open(f"{ROOT}/barras_vida/{c['id']}_{suf}_marco.png")
        pl = pl.resize((pl.width // BS * sc2, pl.height // BS * sc2), Image.NEAREST)
        v = fr[i]
        fimg = fill_img('#e5383b' if v <= .3 else c['theme'])
        w = max(1, int(FW * v))
        fimg = fimg.crop((0, 0, w, FH))
        pl.alpha_composite(up(fimg, sc2), (FX * sc2, FY * sc2))
        prev.alpha_composite(pl, ((i % cols) * cw + 10, (i // cols) * ch + 8))
    prev.save(f'{ROOT}/vista_previa_barras.png')


main()
