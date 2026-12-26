"""오리지널 코믹 개구리 5종 (굵은 외곽선, 레트로 윈도우 팝업 프레임). PIL 직접 드로잉."""
from PIL import Image, ImageDraw, ImageFont
import math, os, sys
OUT = sys.argv[1] if len(sys.argv) > 1 else 'tmp/frogs'
os.makedirs(OUT, exist_ok=True)
S = 2                       # supersample
N = 1000 * S
G, GD, BELLY = (112, 182, 64), (78, 140, 46), (214, 232, 150)
K = (14, 14, 14); WH = (255, 255, 255); RED = (222, 40, 40)
FP = '/System/Library/Fonts/AppleSDGothicNeo.ttc'
def F(s):
    f = ImageFont.truetype(FP, s * S)
    try: f.set_variation_by_name('Heavy')
    except Exception:
        try: f.set_variation_by_name('Bold')
        except Exception: pass
    return f
def P(*v): return [x * S for x in v]
def ell(d, b, fill, w=12): d.ellipse(P(*b), fill=fill, outline=K, width=w * S)
def line(d, pts, w=14, fill=K):
    d.line([(x * S, y * S) for x, y in pts], fill=fill, width=w * S, joint='curve')
    for x, y in (pts[0], pts[-1]): d.ellipse(P(x - w / 2, y - w / 2, x + w / 2, y + w / 2), fill=fill)

def body(d, dy=0):
    ell(d, (270, 600 + dy, 730, 960 + dy), G)            # 몸통
    ell(d, (330, 660 + dy, 670, 950 + dy), BELLY, 8)
    ell(d, (300, 930 + dy, 470, 995 + dy), GD); ell(d, (530, 930 + dy, 700, 995 + dy), GD)  # 발
def head(d, dy=0):
    ell(d, (190, 300 + dy, 810, 720 + dy), G)
    for cx in (300, 700):
        ell(d, (cx - 115, 190 + dy, cx + 115, 400 + dy), G)  # 눈두덩
def eyes(d, look=(0, 0), r=66, dy=0, lid=0, pupil=26, brow=None):
    for cx in (300, 700):
        d.ellipse(P(cx - r, 245 + dy - r + 20, cx + r, 245 + dy + r + 20), fill=WH, outline=K, width=9 * S)
        px, py = cx + look[0], 265 + dy + look[1]
        d.ellipse(P(px - pupil, py - pupil, px + pupil, py + pupil), fill=K)
        d.ellipse(P(px - 8, py - 12, px + 4, py), fill=WH)
        if lid:  # 반쯤 감긴 눈
            d.rectangle(P(cx - r, 245 + dy + 20 - r, cx + r, 245 + dy + 20 - r + lid), fill=G)
            line(d, [(cx - r, 245 + dy + 20 - r + lid), (cx + r, 245 + dy + 20 - r + lid)], 9)
    if brow:
        (a, b) = brow
        line(d, [(215, 215 + dy + a), (385, 215 + dy + b)], 16); line(d, [(615, 215 + dy + b), (785, 215 + dy + a)], 16)
def mouth(d, kind, dy=0):
    if kind == 'flat': line(d, [(330, 600 + dy), (670, 600 + dy)], 14)
    elif kind == 'frown': d.arc(P(330, 590 + dy, 670, 760 + dy), 200, 340, fill=K, width=14 * S)
    elif kind == 'smirk':
        line(d, [(340, 610 + dy), (560, 625 + dy), (690, 560 + dy)], 14)
    elif kind == 'open':
        d.pieslice(P(330, 480 + dy, 670, 760 + dy), 0, 180, fill=(120, 20, 30), outline=K, width=12 * S)
        d.pieslice(P(400, 640 + dy, 600, 750 + dy), 0, 180, fill=(235, 100, 110))
    elif kind == 'wobble':
        line(d, [(330, 640 + dy), (400, 600 + dy), (470, 650 + dy), (540, 600 + dy), (610, 650 + dy), (670, 610 + dy)], 13)
def arm(d, a, b, w=70):
    line(d, [a, b], w, G);
    d.line([(a[0] * S, a[1] * S), (b[0] * S, b[1] * S)], fill=K, width=3 * S)
def hand(d, c, r=48): ell(d, (c[0] - r, c[1] - r, c[0] + r, c[1] + r), G, 10)

def pop(img_draw_fn, title, caption, name):
    im = Image.new('RGB', (N, N), (248, 244, 232)); d = ImageDraw.Draw(im)
    # 단순 배경(만화 점 패턴)
    for y in range(0, 1000, 40):
        for x in range(0, 1000, 40):
            d.ellipse(P(x + (20 if (y // 40) % 2 else 0), y, x + 8 + (20 if (y // 40) % 2 else 0), y + 8), fill=(232, 226, 208))
    img_draw_fn(d)
    # 캡션 띠
    d.rounded_rectangle(P(60, 835, 940, 985), radius=26 * S, fill=(250, 220, 0), outline=K, width=12 * S)
    d.text((500 * S, 910 * S), caption, font=F(96), fill=K, anchor='mm')
    out = im.resize((1000, 1000), Image.LANCZOS)
    # 레트로 윈도우 프레임
    fr = Image.new('RGB', (1060, 1130), (192, 192, 192)); fd = ImageDraw.Draw(fr)
    fd.rectangle((0, 0, 1059, 1129), outline=K, width=6)
    fd.rectangle((14, 14, 1045, 96), fill=(10, 36, 150))
    ft = ImageFont.truetype(FP, 46)
    fd.text((34, 55), title, font=ft, fill=WH, anchor='lm')
    for i, x in enumerate((1000, 940, 880)):
        fd.rectangle((x - 22, 30, x + 22, 80), fill=(192, 192, 192), outline=K, width=4)
    fd.text((1000, 55), '×', font=ft, fill=K, anchor='mm')
    fr.paste(out, (30, 100))
    fr.save(f'{OUT}/{name}.png')

# ① 비바람 속에서도 팔짱 끼고 버티는 개구리
def f1(d):
    for i in range(34):  # 비
        x = (i * 83) % 1000; y = (i * 151) % 800
        line(d, [(x, y), (x - 28, y + 70)], 6, (90, 130, 200))
    body(d); head(d); eyes(d, look=(0, 6), lid=48, brow=(-14, 14)); mouth(d, 'flat')
    line(d, [(330, 270), (330, 270)], 1)
    arm(d, (290, 700), (620, 790), 66); arm(d, (710, 700), (380, 800), 66); hand(d, (640, 790)); hand(d, (360, 800))
    for x, y in ((250, 500), (780, 450)): ell(d, (x, y, x + 34, y + 64), (150, 190, 240), 6)  # 빗방울 땀
# ② 권투 글러브, 눈빛 번쩍
def f2(d):
    for a in range(0, 360, 20):  # 집중선
        r = math.radians(a); line(d, [(500 + 420 * math.cos(r), 520 + 420 * math.sin(r)), (500 + 560 * math.cos(r), 520 + 560 * math.sin(r))], 8, (230, 120, 40))
    body(d); head(d); eyes(d, look=(0, 0), pupil=20, brow=(10, -16)); mouth(d, 'smirk')
    for cx in (300, 700): d.polygon(P(cx - 30, 255, cx, 225, cx + 30, 255, cx, 285), fill=(255, 255, 255))
    for sx in (-1, 1):
        cx = 500 + sx * 320
        arm(d, (500 + sx * 200, 720), (cx, 560), 60)
        ell(d, (cx - 95, 450, cx + 95, 640), RED, 14); ell(d, (cx - 60, 600, cx + 60, 690), (240, 240, 240), 10)
# ③ 선글라스, 으쓱
def f3(d):
    body(d); head(d); eyes(d, brow=None); mouth(d, 'smirk')
    # 선글라스
    for cx in (300, 700): d.rounded_rectangle(P(cx - 105, 215, cx + 105, 335), radius=34 * S, fill=K)
    line(d, [(405, 255), (595, 255)], 18)
    for cx in (300, 700): line(d, [(cx - 70, 240), (cx - 30, 240)], 8, (150, 150, 150))
    arm(d, (290, 720), (170, 640), 66); arm(d, (710, 720), (830, 640), 66); hand(d, (160, 630)); hand(d, (840, 630))
# ④ 충전 케이블 들고 식은땀
def f4(d):
    body(d); head(d); eyes(d, look=(0, -10), r=76, pupil=14, brow=(-18, -30)); mouth(d, 'wobble')
    for x, y in ((170, 330), (820, 360), (840, 260)): ell(d, (x, y, x + 46, y + 86), (130, 190, 245), 8)
    arm(d, (290, 720), (240, 620), 66); hand(d, (240, 610))
    arm(d, (710, 720), (780, 640), 66); hand(d, (790, 630))
    # 충전 케이블 + 플러그
    d.arc(P(150, 640, 450, 960), 90, 280, fill=K, width=16 * S)
    d.rounded_rectangle(P(205, 540, 285, 640), radius=14 * S, fill=(60, 60, 60), outline=K, width=8 * S)
    line(d, [(225, 540), (225, 505)], 14); line(d, [(265, 540), (265, 505)], 14)
# ⑤ KO! 링 위에서 환호
def f5(d):
    for y in (330, 430, 530):  # 링 로프
        line(d, [(0, y), (1000, y)], 16, RED if y != 430 else (240, 240, 240))
    body(d); head(d); eyes(d, look=(0, -8), pupil=22); mouth(d, 'open')
    arm(d, (290, 700), (170, 380), 66); arm(d, (710, 700), (830, 380), 66); hand(d, (165, 365)); hand(d, (835, 365))
    for cx in (165, 835): ell(d, (cx - 80, 280, cx + 80, 430), RED, 12)
    d.text((500 * S, 85 * S), 'KO!', font=F(130), fill=RED, anchor='mm', stroke_width=8 * S, stroke_fill=K)

pop(f1, 'frog_01.exe', '끝까지 간다', 'frog1')
pop(f2, 'frog_02.exe', '한판 붙자', 'frog2')
pop(f3, 'frog_03.exe', '거봐~', 'frog3')
pop(f4, 'frog_04.exe', '아 맞다 충전...', 'frog4')
pop(f5, 'frog_05.exe', 'KO!', 'frog5')
sheet = Image.new('RGB', (1060 * 3 // 2, 1130 * 2 // 2 + 0), (40, 40, 40))
tiles = [Image.open(f'{OUT}/frog{i}.png').resize((530, 565)) for i in range(1, 6)]
sheet = Image.new('RGB', (530 * 3, 565 * 2), (40, 40, 40))
for i, t in enumerate(tiles): sheet.paste(t, ((i % 3) * 530, (i // 3) * 565))
sheet.save(f'{OUT}/sheet.jpg', quality=88)
