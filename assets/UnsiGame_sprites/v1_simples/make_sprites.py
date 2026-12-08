from PIL import Image
import os

S = 32      # tamaño base
SCALE = 8   # 32 -> 256

def C(h):
    h = h.lstrip('#')
    return tuple(int(h[i:i+2], 16) for i in (0, 2, 4)) + (255,)

OUT = C('#1e1a28')
SKIN, SKIN_D = C('#e0ac82'), C('#bd855f')
EYE = C('#231a1e')
LIP = C('#b5433f')
BLUSH = C('#e58f7d')
WHITE, WHITE_D = C('#f4f6f8'), C('#c9d0d8')
GRAY, GRAY_D = C('#9aa3ad'), C('#6b7480')
BROWN, BROWN_D = C('#8a5a33'), C('#5e3b20')
GOLD, GOLD_D = C('#f5c542'), C('#c8932a')
RED = C('#d9443f')
GREEN = C('#4cae4f')


class G:
    def __init__(self):
        self.p = {}

    def px(self, x, y, c):
        if 0 <= x < S and 0 <= y < S:
            self.p[(x, y)] = c

    def rect(self, x0, y0, x1, y1, c):
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.px(x, y, c)

    def pts(self, pts, c):
        for x, y in pts:
            self.px(x, y, c)

    def image(self):
        # contorno automático
        out = dict(self.p)
        for (x, y) in list(self.p):
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                n = (x + dx, y + dy)
                if n not in self.p and 0 <= n[0] < S and 0 <= n[1] < S:
                    out[n] = OUT
        im = Image.new('RGBA', (S, S), (0, 0, 0, 0))
        for (x, y), c in out.items():
            im.putpixel((x, y), c)
        return im


def shade(c, f):
    return tuple(max(0, min(255, int(v * f))) for v in c[:3]) + (255,)


# ---------------------------------------------------------------- props
def prop_tooth(g):
    g.rect(24, 16, 28, 18, WHITE)
    g.rect(24, 19, 25, 21, WHITE); g.rect(27, 19, 28, 21, WHITE)
    g.rect(28, 16, 28, 21, WHITE_D)
    g.pts([(29, 14), (30, 15), (29, 16)], GOLD)

def left_toothbrush(g):
    g.rect(4, 17, 5, 23, C('#3b82f6'))
    g.rect(3, 13, 6, 16, WHITE)
    g.rect(3, 12, 6, 12, C('#6ee7b7'))

def prop_apple(g):
    g.rect(24, 17, 28, 21, RED)
    g.rect(25, 16, 27, 16, RED)
    g.pts([(25, 18), (25, 19)], C('#ff8a85'))
    g.pts([(26, 15), (26, 14)], BROWN)
    g.pts([(27, 15), (28, 15), (28, 14)], GREEN)

def left_carrot(g):
    g.rect(4, 17, 6, 19, C('#f08a24'))
    g.rect(5, 20, 5, 22, C('#f08a24'))
    g.pts([(4, 14), (5, 13), (6, 14), (5, 15), (5, 16)], GREEN)

def prop_clipboard(g):
    g.rect(24, 14, 29, 22, BROWN)
    g.rect(25, 16, 28, 21, WHITE)
    g.rect(25, 13, 28, 13, GRAY)
    g.pts([(26, 18), (27, 18), (26, 20), (27, 20)], GRAY_D)

def stetho(g):
    g.rect(13, 14, 13, 18, GRAY_D); g.rect(18, 14, 18, 18, GRAY_D)
    g.rect(14, 19, 17, 19, GRAY_D)
    g.rect(16, 20, 17, 21, GRAY)

def prop_laptop(g):
    g.rect(23, 15, 29, 20, GRAY_D)
    g.rect(24, 16, 28, 19, C('#16213a'))
    g.pts([(25, 17), (26, 17), (25, 18)], C('#4ade80'))
    g.rect(22, 21, 30, 21, GRAY)

def left_mug(g):
    g.rect(3, 19, 6, 22, BROWN)
    g.rect(7, 20, 7, 21, BROWN_D)
    g.pts([(4, 17), (5, 16), (4, 15)], WHITE_D)

def glasses(g):
    f = C('#2b3a67')
    for x0 in (12, 17):
        g.rect(x0, 8, x0 + 2, 8, f); g.rect(x0, 10, x0 + 2, 10, f)
        g.px(x0, 9, f); g.px(x0 + 2, 9, f)
    g.pts([(15, 9), (16, 9)], f)

def prop_ballot(g):
    g.rect(24, 15, 29, 22, WHITE)
    g.rect(29, 15, 29, 22, WHITE_D)
    g.pts([(25, 19), (26, 20), (27, 19), (28, 18), (28, 17)], GREEN)
    g.rect(25, 16, 27, 16, GRAY)

def left_flag(g):
    g.rect(4, 12, 4, 23, GRAY_D)
    g.rect(5, 12, 8, 15, C('#e8573e'))
    g.rect(5, 16, 8, 16, GOLD)

def nurse_cap(g):
    g.rect(11, 2, 20, 4, WHITE)
    g.rect(14, 3, 17, 3, RED); g.rect(15, 2, 16, 4, RED)

def prop_syringe(g):
    g.rect(26, 11, 26, 13, GRAY)
    g.rect(25, 14, 27, 19, C('#e3f2fd'))
    g.rect(26, 15, 26, 18, C('#38bdf8'))
    g.rect(24, 20, 28, 20, GRAY)
    g.rect(26, 21, 26, 22, GRAY)

def left_heart(g):
    g.pts([(3, 16), (4, 16), (6, 16), (7, 16)], RED)
    g.rect(3, 17, 7, 17, RED); g.rect(4, 18, 6, 18, RED)
    g.px(5, 19, RED); g.px(4, 17, C('#ff8a85'))

def prop_briefcase(g):
    g.rect(24, 21, 24, 21, BROWN_D); g.rect(27, 21, 27, 21, BROWN_D)
    g.rect(24, 20, 27, 20, BROWN_D)
    g.rect(22, 22, 29, 27, BROWN)
    g.rect(22, 24, 29, 24, BROWN_D)
    g.rect(25, 24, 26, 25, GOLD)

def left_coin(g):
    g.rect(4, 15, 7, 18, GOLD)
    g.rect(5, 16, 6, 17, GOLD_D)
    g.pts([(3, 13), (8, 13), (5, 12)], WHITE)

def goggles(g):
    g.rect(11, 7, 20, 7, C('#4c3a6e'))
    g.rect(12, 6, 14, 8, C('#7dd3fc')); g.rect(17, 6, 19, 8, C('#7dd3fc'))
    g.pts([(12, 6), (17, 6)], WHITE)

def prop_tube(g):
    g.rect(25, 14, 27, 14, BROWN)
    g.rect(25, 15, 27, 22, C('#d8eefb'))
    g.rect(25, 18, 27, 22, C('#7bd957'))
    g.px(26, 19, C('#c2f5a6'))

def left_beaker(g):
    g.rect(3, 18, 7, 22, C('#d8eefb'))
    g.rect(3, 20, 7, 22, C('#c084fc'))
    g.pts([(3, 17), (7, 17)], WHITE_D)
    g.pts([(5, 15), (4, 14), (5, 13)], C('#c084fc'))

def prop_stamp(g):
    g.rect(25, 13, 26, 16, BROWN)
    g.rect(24, 17, 27, 17, GRAY_D)
    g.rect(24, 18, 27, 20, RED)

def left_folder(g):
    g.rect(2, 17, 8, 23, C('#e6c36a'))
    g.rect(2, 16, 5, 16, C('#e6c36a'))
    g.rect(3, 19, 7, 19, WHITE)
    g.rect(3, 21, 6, 21, WHITE)


# ---------------------------------------------------------------- personajes
# shirt, shirt_d, pants, shoes
CAREERS = [
    # (id, nombre, shirt, pants, shoes, falda_mujer, extra_fn)
    dict(id='odontologia', shirt='#2fb8a6', pants='#238a7d', shoes='#f4f6f8', skirt=False),
    dict(id='nutricion', shirt='#6bbf59', pants='#3f6f3a', shoes='#8a5a33', skirt=True),
    dict(id='medicina', shirt='#f4f6f8', pants='#3a5a8a', shoes='#2a2f3a', skirt=False),
    dict(id='informatica', shirt='#4b3f8f', pants='#2a2f45', shoes='#f4f6f8', skirt=False),
    dict(id='gobierno', shirt='#2b4a82', pants='#222f52', shoes='#2a2f3a', skirt=True),
    dict(id='enfermeria', shirt='#58b4e8', pants='#3c82b3', shoes='#f4f6f8', skirt=True),
    dict(id='empresariales', shirt='#454c57', pants='#2f343d', shoes='#1e1a28', skirt=True),
    dict(id='biomedicas', shirt='#f4f6f8', pants='#6b3fa0', shoes='#2a2f3a', skirt=True),
    dict(id='administracion', shirt='#8c2f45', pants='#5e1f30', shoes='#2a2f3a', skirt=True),
]


def build(c, female):
    g = G()
    shirt = C(c['shirt']); shirt_d = shade(shirt, .8)
    pants = C(c['pants']); shoes = C(c['shoes'])
    hair = C('#3a2a24') if female else C('#241a1a')
    hair_l = shade(hair, 1.5)

    # pelo trasero (mujer)
    if female:
        g.rect(9, 7, 22, 18, hair)

    # piernas / falda
    if female and c['skirt']:
        g.rect(10, 24, 21, 26, pants)
        g.rect(9, 27, 22, 27, pants)
        g.rect(12, 28, 14, 29, SKIN); g.rect(17, 28, 19, 29, SKIN)
        g.rect(12, 30, 14, 31, shoes); g.rect(17, 30, 19, 31, shoes)
        g.rect(9, 27, 22, 27, shade(pants, .85))
    else:
        g.rect(12, 24, 15, 29, pants); g.rect(16, 24, 19, 29, pants)
        g.rect(15, 26, 16, 29, shade(pants, .7))
        g.rect(11, 30, 15, 31, shoes); g.rect(16, 30, 20, 31, shoes)

    # torso y brazos
    g.rect(10, 14, 21, 23, shirt)
    g.rect(20, 14, 21, 23, shirt_d)
    g.rect(8, 15, 9, 21, shirt); g.rect(22, 15, 23, 21, shirt_d)
    g.rect(8, 22, 9, 23, SKIN); g.rect(22, 22, 23, 23, SKIN)
    g.rect(14, 14, 17, 14, SKIN_D)

    # cabeza
    g.rect(11, 5, 20, 13, SKIN)
    g.rect(20, 6, 20, 13, SKIN_D)
    # pelo frontal
    g.rect(10, 4, 21, 6, hair)
    g.rect(10, 7, 10, 9 if not female else 12, hair)
    g.rect(21, 7, 21, 9 if not female else 12, hair)
    g.rect(12, 4, 15, 4, hair_l)
    if female:
        g.rect(13, 6, 18, 6, hair)
        g.pts([(22, 4), (23, 4), (23, 5)], RED)  # moñito
        g.rect(22, 5, 22, 5, RED)
    # cara
    g.pts([(13, 9), (13, 10), (18, 9), (18, 10)], EYE)
    g.pts([(12, 11), (19, 11)], BLUSH)
    g.rect(15, 12, 16, 12, LIP if female else SKIN_D)
    if female:
        g.pts([(12, 8), (19, 8)], EYE)  # pestañas

    return g, shirt


def decorate(g, cid, shirt, female):
    if cid == 'odontologia':
        g.rect(12, 11, 19, 13, C('#bfeee6'))      # cubrebocas
        g.pts([(11, 11), (20, 11)], WHITE)
        g.rect(15, 15, 16, 17, C('#bfeee6'))
        prop_tooth(g); left_toothbrush(g)
    elif cid == 'nutricion':
        g.rect(12, 17, 19, 23, WHITE)             # mandil
        g.rect(12, 17, 19, 17, WHITE_D)
        g.rect(15, 19, 16, 20, C('#6bbf59'))
        g.rect(11, 3, 20, 3, C('#f08a24'))        # diadema naranja
        prop_apple(g); left_carrot(g)
    elif cid == 'medicina':
        g.rect(14, 14, 17, 17, C('#3fa9c9'))      # scrubs debajo
        g.rect(10, 14, 11, 23, WHITE_D); g.rect(20, 14, 21, 23, WHITE_D)
        g.rect(8, 15, 9, 21, WHITE); g.rect(22, 15, 23, 21, WHITE_D)
        g.rect(15, 18, 16, 23, WHITE_D)
        stetho(g); prop_clipboard(g)
        g.pts([(11, 19), (12, 19)], BLUE := C('#2b6cb0'))
    elif cid == 'informatica':
        g.rect(13, 14, 18, 16, shade(shirt, 1.25))  # capucha
        g.pts([(14, 18), (14, 19), (17, 18), (17, 19)], WHITE)  # cordones
        glasses(g); prop_laptop(g); left_mug(g)
    elif cid == 'gobierno':
        g.rect(14, 14, 17, 20, WHITE)             # camisa
        g.rect(15, 15, 16, 21, C('#d33a3a'))      # corbata
        g.rect(13, 14, 13, 23, shade(shirt, 1.3)); g.rect(18, 14, 18, 23, shade(shirt, 1.3))
        prop_ballot(g); left_flag(g)
    elif cid == 'enfermeria':
        nurse_cap(g)
        g.rect(15, 14, 16, 16, WHITE)
        g.rect(12, 18, 14, 20, WHITE)             # bolsillo
        g.pts([(13, 19)], RED)
        prop_syringe(g); left_heart(g)
    elif cid == 'empresariales':
        g.rect(14, 14, 17, 20, WHITE)
        g.rect(15, 15, 16, 21, GOLD)              # corbata dorada
        prop_briefcase(g); left_coin(g)
    elif cid == 'biomedicas':
        g.rect(10, 14, 11, 23, WHITE_D); g.rect(20, 14, 21, 23, WHITE_D)
        g.rect(14, 14, 17, 23, C('#8b5cf6'))      # camisa morada
        g.rect(8, 15, 9, 21, WHITE); g.rect(22, 15, 23, 21, WHITE_D)
        goggles(g); prop_tube(g); left_beaker(g)
    elif cid == 'administracion':
        g.rect(14, 14, 17, 20, WHITE)
        g.rect(15, 15, 16, 17, GOLD)              # pin dorado
        g.rect(11, 14, 11, 23, shade(shirt, 1.3)); g.rect(20, 14, 20, 23, shade(shirt, .7))
        prop_stamp(g); left_folder(g)


def main():
    os.makedirs('/home/claude/UnsiGame_sprites/sprites', exist_ok=True)
    os.makedirs('/home/claude/UnsiGame_sprites/sprites_32px', exist_ok=True)
    sheet = Image.new('RGBA', (SCALE * S * 9 // 2, SCALE * S * 2 // 2), (40, 36, 56, 255))
    for i, c in enumerate(CAREERS):
        for j, fem in enumerate((False, True)):
            g, shirt = build(c, fem)
            decorate(g, c['id'], shirt, fem)
            im = g.image()
            suf = 'm' if fem else 'h'
            im.save(f"/home/claude/UnsiGame_sprites/sprites_32px/{c['id']}_{suf}.png")
            big = im.resize((S * SCALE, S * SCALE), Image.NEAREST)
            big.save(f"/home/claude/UnsiGame_sprites/sprites/{c['id']}_{suf}.png")
            half = big.resize((S * SCALE // 2, S * SCALE // 2), Image.NEAREST)
            sheet.alpha_composite(half, (i * S * SCALE // 2, j * S * SCALE // 2))
    sheet.save('/home/claude/UnsiGame_sprites/vista_previa.png')


main()
