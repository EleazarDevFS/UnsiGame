from PIL import Image, ImageDraw
import math, json, os

def C(h, a=255):
    h = h.lstrip('#')
    return tuple(int(h[i:i+2], 16) for i in (0, 2, 4)) + (a,)

OUT = C('#1e1a28')
WHITE, WHITE_D = C('#f4f6f8'), C('#c9d0d8')
GRAY, GRAY_D = C('#9aa3ad'), C('#6b7480')
BROWN = C('#8a5a33')
GOLD, GOLD_D = C('#f5c542'), C('#c8932a')
RED, RED_D = C('#d9443f'), C('#a3262a')
GREEN = C('#4cae4f')
PINK = C('#f5a3a0')

ROOT = '/home/claude/UnsiGame_sprites'
PS = 4  # escala: 16 -> 64


class G:
    def __init__(self, w=16, h=16):
        self.w, self.h = w, h
        self.p, self.f = {}, {}

    def px(self, x, y, c):
        if 0 <= x < self.w and 0 <= y < self.h:
            self.p[(x, y)] = c

    def fx(self, x, y, c):  # sin contorno (estelas, brillos)
        if 0 <= x < self.w and 0 <= y < self.h:
            self.f[(x, y)] = c

    def rect(self, x0, y0, x1, y1, c):
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.px(x, y, c)

    def pts(self, pts, c):
        for x, y in pts:
            self.px(x, y, c)

    def fxpts(self, pts, c):
        for x, y in pts:
            self.fx(x, y, c)

    def disk(self, cx, cy, r, c):
        for y in range(self.h):
            for x in range(self.w):
                if (x - cx) ** 2 + (y - cy) ** 2 <= r * r + 0.5:
                    self.px(x, y, c)

    def ellipse(self, cx, cy, a, b, c, store=None):
        for y in range(self.h):
            for x in range(self.w):
                if a > 0 and ((x - cx) / a) ** 2 + ((y - cy) / b) ** 2 <= 1:
                    self.px(x, y, c)

    def image(self, outline=True):
        im = Image.new('RGBA', (self.w, self.h), (0, 0, 0, 0))
        out = dict(self.p)
        if outline:
            for (x, y) in list(self.p):
                for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    n = (x + dx, y + dy)
                    if n not in self.p and 0 <= n[0] < self.w and 0 <= n[1] < self.h:
                        out[n] = OUT
        for k, c in self.f.items():
            if k not in out:
                out[k] = c
        for (x, y), c in out.items():
            im.putpixel((x, y), c)
        return im


def rot(im, ang):
    return im.rotate(ang, resample=Image.NEAREST)


# ------------------------------------------------------------ proyectiles
def sello(f):
    g = G()
    g.disk(9, 8, 5, RED_D); g.disk(9, 8, 4, RED)
    for y in range(16):
        for x in range(16):
            d = math.hypot(x - 9, y - 8)
            if 2.3 <= d <= 3.1:
                g.px(x, y, PINK)
    g.pts([(9, 7), (9, 8), (9, 9), (8, 8), (10, 8)], WHITE)
    for x in (1, 2, 3):
        g.fx(x, 6 if f == 0 else 7, PINK); g.fx(x, 10 if f == 0 else 9, PINK)
    g.fxpts([(12, 4)] if f == 0 else [(13, 12)], WHITE)
    return g.image()

def probeta(f):
    g = G()
    g.rect(3, 6, 11, 9, C('#d8eefb'))
    g.pts([(12, 7), (12, 8)], C('#d8eefb'))
    g.rect(5, 7, 11, 8, C('#7bd957'))
    g.pts([(12, 7)] if f == 0 else [(12, 8)], C('#7bd957'))
    g.rect(2, 5, 3, 10, WHITE_D)
    g.rect(0, 6, 1, 9, BROWN)
    g.pts([(8, 7)] if f == 0 else [(9, 8)], C('#c2f5a6'))
    g.fxpts([(2, 12), (5, 13), (9, 12)] if f == 0 else [(3, 13), (6, 12), (10, 13)], C('#7bd957'))
    return g.image()

def moneda(f):
    g = G()
    a = [5, 3.6, 1.4, 3.6][f]
    g.ellipse(8, 8, a, 5, GOLD_D)
    g.ellipse(8, 8, a * 0.8, 4.2, GOLD)
    if f == 0:
        g.ellipse(8, 8, 2.6, 3, GOLD_D)
        g.pts([(8, 6), (8, 7), (8, 9), (8, 10)], GOLD)
        g.pts([(7, 8), (9, 8)], GOLD)
    if f in (0, 1):
        g.pts([(6, 5), (6, 6)], C('#fff2b0'))
    g.fxpts([(13, 3), (14, 4), (12, 4)] if f in (0, 2) else [(2, 12), (3, 13), (1, 13)], WHITE)
    return g.image()

def jeringa(f):
    g = G()
    g.rect(13, 8, 15, 8, GRAY)
    g.rect(4, 6, 12, 9, C('#e3f2fd'))
    g.rect(5, 7, 11 if f == 0 else 9, 8, C('#38bdf8'))
    g.rect(3, 5, 3, 10, GRAY)
    g.rect(0, 7, 2, 8, GRAY_D)
    g.pts([(6, 6), (8, 6), (10, 6)], GRAY)
    g.fxpts([(15, 10)] if f == 1 else [(14, 6)], C('#7dd3fc') if f else WHITE)
    return g.image()

def boleta(f):
    g = G(); d = f
    g.rect(3, 4 + d, 12, 11 + d, WHITE)
    g.rect(12, 5 + d, 12, 11 + d, WHITE_D)
    g.pts([(12, 4 + d), (11, 4 + d)], GRAY)
    g.rect(4, 5 + d, 8, 5 + d, GRAY)
    g.pts([(5, 8 + d), (6, 9 + d), (7, 8 + d), (8, 7 + d), (9, 6 + d)], GREEN)
    g.rect(4, 10 + d, 7, 10 + d, GRAY)
    g.fxpts([(0, 6), (1, 6), (0, 9), (1, 9), (2, 9)] if f == 0 else [(0, 7), (1, 7), (1, 10), (2, 10)], WHITE_D)
    return g.image()

def codigo(f):
    g = G()
    g.rect(1, 4, 14, 11, C('#0f172a'))
    g.rect(1, 4, 14, 4, C('#334155'))
    g.pts([(2, 4)], RED); g.pts([(3, 4)], GOLD); g.pts([(4, 4)], GREEN)
    if f == 0:
        g.rect(3, 6, 6, 6, C('#4ade80')); g.rect(8, 6, 12, 6, C('#38bdf8'))
        g.rect(3, 8, 9, 8, C('#f472b6')); g.rect(3, 10, 5, 10, C('#4ade80'))
        g.rect(7, 10, 8, 10, WHITE)
    else:
        g.rect(3, 6, 6, 6, C('#4ade80')); g.rect(8, 6, 10, 6, C('#38bdf8'))
        g.rect(3, 8, 12, 8, C('#facc15')); g.rect(3, 10, 8, 10, C('#4ade80'))
    g.fxpts([(0, 7), (0, 9)] if f == 0 else [(0, 6), (0, 8), (0, 10)], C('#4ade80'))
    return g.image()

def estetoscopio(f):
    g = G()
    for y in range(16):
        for x in range(16):
            d = math.hypot(x - 8, y - 7)
            if 3.4 <= d <= 4.6 and y >= 4:
                g.px(x, y, GRAY_D)
    g.pts([(4, 3), (12, 3), (4, 4), (12, 4)], GRAY)
    g.pts([(3, 2), (13, 2)], WHITE)
    g.disk(8, 12, 2, GRAY)
    g.pts([(7, 11)], WHITE)
    g.px(8, 11 - 0, GRAY)
    im = g.image()
    return im if f == 0 else rot(im, 40)

def _fruit(builder, f):
    g = G(); builder(g)
    im = g.image()
    return im if f == 0 else rot(im, 30)

def manzana(f):
    def b(g):
        g.disk(8, 9, 5, RED)
        g.pts([(5, 7), (5, 8)], C('#ff8a85'))
        g.pts([(8, 3), (8, 4)], BROWN)
        g.pts([(9, 2), (10, 2), (10, 3)], GREEN)
    return _fruit(b, f)

def naranja(f):
    def b(g):
        g.disk(8, 9, 5, C('#f08a24'))
        g.pts([(10, 7), (6, 10), (9, 12), (11, 10)], C('#d96e12'))
        g.pts([(5, 7), (5, 8)], C('#ffc980'))
        g.pts([(8, 3), (9, 3), (9, 2)], GREEN)
    return _fruit(b, f)

def pera(f):
    def b(g):
        g.disk(8, 11, 4, C('#a8d65a'))
        g.disk(8, 6, 2.4, C('#a8d65a'))
        g.pts([(6, 10), (6, 11)], C('#d7f08a'))
        g.pts([(8, 3), (8, 2)], BROWN)
        g.pts([(9, 3), (10, 2)], GREEN)
    return _fruit(b, f)

def pasta(f):
    g = G()
    a, b, cx = (6, 4, 9) if f == 0 else (7, 3, 9)
    g.ellipse(cx, 8, a, b, WHITE)
    for y in range(16):
        for x in range(16):
            if (x, y) in g.p and y >= 8:
                g.px(x, y, C('#bfeee6'))
    g.pts([(6, 7), (8, 7), (10, 7)] if f == 0 else [(6, 7), (9, 7), (12, 7)], C('#3b82f6'))
    g.pts([(7, 6), (8, 6)] if f == 0 else [(7, 6)], WHITE)
    g.fxpts([(1, 7), (2, 9), (0, 8)] if f == 0 else [(0, 7), (1, 9), (2, 6)], C('#bfeee6'))
    return g.image()


# ------------------------------------------------------------ efectos
def impacto(color, f):
    g = G()
    c = C(color)
    if f == 0:
        g.disk(8, 8, 2, WHITE)
        g.fxpts([(8, 5), (8, 11), (5, 8), (11, 8)], c)
    elif f == 1:
        for y in range(16):
            for x in range(16):
                d = math.hypot(x - 8, y - 8)
                if 3.2 <= d <= 4.5:
                    g.fx(x, y, c)
        g.fxpts([(4, 4), (12, 4), (4, 12), (12, 12)], WHITE)
    else:
        for dx, dy in ((6, 0), (-6, 0), (0, 6), (0, -6), (4, 4), (-4, 4), (4, -4), (-4, -4)):
            g.fx(8 + dx, 8 + dy, c)
    return g.image(outline=False)

def tajo(f):
    g = G(32, 32)
    span = [35, 70, 90][f]
    th = [3, 4, 2][f]
    for y in range(32):
        for x in range(32):
            dx, dy = x - 16, y - 16
            d = math.hypot(dx, dy)
            ang = math.degrees(math.atan2(dy, dx))
            if abs(ang) <= span and 11 - th <= d <= 11 + 1:
                g.fx(x, y, C('#bfeaff') if d < 11 else C('#ffffff'))
    return g.image(outline=False)

def charco(f):
    g = G(32, 16)
    g.ellipse(16, 9, 14, 5, C('#3f9e3a', 230))
    g.ellipse(16, 9, 11.5, 3.8, C('#7bd957', 230))
    bub = [(10, 8), (18, 10), (23, 8)] if f == 0 else [(12, 10), (16, 7), (22, 10)]
    for x, y in bub:
        g.px(x, y, C('#d6ffc2'))
    g.px(8, 9, C('#c2f5a6'))
    return g.image(outline=False)


PROYECTILES = [
    # id carrera, archivo, funcion, frames
    ('odontologia', 'odontologia_pasta', pasta, 2),
    ('nutricion', 'nutricion_manzana', manzana, 2),
    ('nutricion', 'nutricion_naranja', naranja, 2),
    ('nutricion', 'nutricion_pera', pera, 2),
    ('medicina', 'medicina_estetoscopio', estetoscopio, 2),
    ('informatica', 'informatica_codigo', codigo, 2),
    ('gobierno', 'gobierno_boleta', boleta, 2),
    ('enfermeria', 'enfermeria_jeringa', jeringa, 2),
    ('empresariales', 'empresariales_moneda', moneda, 4),
    ('biomedicas', 'biomedicas_probeta', probeta, 2),
    ('administracion', 'administracion_sello', sello, 2),
]

IMPACTOS = {
    'odontologia': '#6ee7b7', 'nutricion': '#86efac', 'medicina': '#7dd3fc',
    'informatica': '#4ade80', 'gobierno': '#60a5fa', 'enfermeria': '#38bdf8',
    'empresariales': '#f5c542', 'biomedicas': '#c084fc', 'administracion': '#f87171',
}


def strip(frames, scale):
    w, h = frames[0].size
    st = Image.new('RGBA', (w * len(frames), h), (0, 0, 0, 0))
    for i, fr in enumerate(frames):
        st.paste(fr, (i * w, 0))
    return st.resize((st.width * scale, st.height * scale), Image.NEAREST)


def main():
    for d in ('proyectiles', 'impactos', 'efectos'):
        os.makedirs(f'{ROOT}/{d}', exist_ok=True)
    meta = {'nota': 'Los proyectiles miran hacia la DERECHA; rota con pygame.transform.rotate. Frames en tira horizontal.',
            'proyectiles': [], 'impactos': [], 'efectos': []}
    rows = []
    for car, name, fn, n in PROYECTILES:
        frames = [fn(i) for i in range(n)]
        s = strip(frames, PS)
        s.save(f'{ROOT}/proyectiles/{name}.png')
        meta['proyectiles'].append(dict(carrera=car, archivo=f'proyectiles/{name}.png', frames=n, frame_w=16 * PS, frame_h=16 * PS))
        rows.append((name, s))
    for car, col in IMPACTOS.items():
        frames = [impacto(col, i) for i in range(3)]
        s = strip(frames, PS)
        s.save(f'{ROOT}/impactos/{car}_impacto.png')
        meta['impactos'].append(dict(carrera=car, archivo=f'impactos/{car}_impacto.png', frames=3, frame_w=16 * PS, frame_h=16 * PS))
        rows.append((car + '_impacto', s))
    s = strip([tajo(i) for i in range(3)], PS)
    s.save(f'{ROOT}/efectos/medicina_tajo.png')
    meta['efectos'].append(dict(id='medicina_tajo', archivo='efectos/medicina_tajo.png', frames=3, frame_w=32 * PS, frame_h=32 * PS, uso='ataque en area de Medicina'))
    rows.append(('medicina_tajo', s))
    s = strip([charco(i) for i in range(2)], PS)
    s.save(f'{ROOT}/efectos/biomedicas_charco.png')
    meta['efectos'].append(dict(id='biomedicas_charco', archivo='efectos/biomedicas_charco.png', frames=2, frame_w=32 * PS, frame_h=16 * PS, uso='charco danino de Biomedicas'))
    rows.append(('biomedicas_charco', s))
    json.dump(meta, open(f'{ROOT}/proyectiles.json', 'w'), ensure_ascii=False, indent=2)

    # hoja de vista previa
    cols = 3
    cell_w, cell_h = 360, 150
    nrows = math.ceil(len(rows) / cols)
    sheet = Image.new('RGBA', (cols * cell_w, nrows * cell_h), (40, 36, 56, 255))
    dr = ImageDraw.Draw(sheet)
    for i, (name, im) in enumerate(rows):
        x, y = (i % cols) * cell_w, (i // cols) * cell_h
        if im.height > 64 * 2:
            im = im.resize((im.width // 2, im.height // 2), Image.NEAREST)
        sheet.alpha_composite(im, (x + 10, y + 28))
        dr.text((x + 10, y + 8), name, fill=(230, 230, 240, 255))
    sheet.save(f'{ROOT}/vista_previa_proyectiles.png')


main()
