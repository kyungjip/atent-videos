"""3단계: 오버레이(자막·칩·표·점수판·가격 사다리·댓글 캡처) 상태별 PNG + concat 리스트"""
import json, os, re, sys
from PIL import Image, ImageDraw, ImageFont
B = os.path.expanduser('~/Downloads/렉스턴_싼타페_더빙'); os.chdir(B)
W, H = 2560, 1440
tl = json.load(open('timeline.json')); TOTAL = tl['total']; subs = tl['subs']; words = tl['words']
FP = '/System/Library/Fonts/AppleSDGothicNeo.ttc'
def F(sz, bold=True):
    f = ImageFont.truetype(FP, sz)
    try: f.set_variation_by_name('Bold' if bold else 'Regular')
    except Exception: pass
    return f
GOLD = (255, 212, 0); RXC = (255, 196, 0); SFC = (96, 176, 255); WHITE = (255, 255, 255); GRAY = (190, 198, 214); RED = (255, 99, 80)
PANEL = (10, 14, 26, 228)

miss = []
def at(tok, after=0.0, nth=0, default=None):
    """말 속 단어(tok)가 나오는 새 타임라인 시각"""
    n = 0
    for a, b, w in words:
        if a >= after - 1e-6 and tok in w:
            if n == nth: return a
            n += 1
    miss.append((tok, after)); return default if default is not None else after

# ------------------------------------------------ 이벤트 정의 (새 타임라인 초)
ev = []   # dict(kind, a, b, ...)
def chip(side, text, a, dur=3.4, warn=False): ev.append(dict(k='chip', side=side, text=text, a=a, b=a + dur, warn=warn))
# 라운드 배너
R = {1: (66.0, 123.0, '크기'), 2: (123.0, 266.0, '파워트레인'), 3: (266.0, 329.5, '실내 기술·안전'), 4: (329.5, 431.0, '이 돈이면 뭘 살까?')}
R[1] = (at('덩치', 60, default=67.0) - 1.0, at('2라운드', 100, default=123.0) - 0.2, '크기')
R[2] = (at('2라운드', 100, default=123.0) - 0.2, at('3라운드', 250, default=266.0) - 0.2, '파워트레인')
R[3] = (at('3라운드', 250, default=266.0) - 0.2, at('돈이면', 300, default=329.0) - 0.4, '실내 기술·안전')
R[4] = (at('돈이면', 300, default=329.0) - 0.4, at('결론', 420, default=431.0), '가격 사다리')
for n, (a, b, nm) in R.items(): ev.append(dict(k='banner', a=a, b=b, n=n, name=nm))

# 댓글 캡처
ev.append(dict(k='comment', a=at('댓글', 0, default=4.0) - 0.5, b=at('들어가', 8, default=15.0) + 1.5))

# 배경 구간 칩
t_ch = at('쉐보레를', 27, default=28.7); chip('S', '쉐보레 → 테슬라로 이동 (제 체감)', t_ch, 4.5)
t_kg = at('지지층', 33, default=36.5); chip('R', '구 쌍용·KGM → 단단한 지지층', t_kg, 4.5)
t_ev = at('EREV', 44, default=49.4); chip('R', 'EV 주행 + EREV 모드', t_ev, 4.0)

# R1 칩 + 요약표
r1 = R[1][0] + 4
for tok, nth, side, txt in [('4,885', 0, 'R', '전장 4,885mm'), ('1,930', 0, 'R', '전폭 1,930mm'), ('2,820', 0, 'R', '휠베이스 2,820mm'),
                            ('4,880', 0, 'S', '전장 4,880mm'), ('1,900', 0, 'S', '전폭 1,900mm'), ('2,815', 0, 'S', '휠베이스 2,815mm')]:
    t = at(tok.replace(',', '').replace('2820','2810'), r1, default=None)
    chip(side, txt, t - 0.1, 3.0)
tt = at('길이는', R[1][0] + 15, default=91.0)
ev.append(dict(k='table', a=tt, b=tt + 6.0, title='ROUND 1 · 크기', head=('항목', '렉스턴 PHEV', '더 뉴 싼타페'),
               rows=[('전장', '4,885mm', '4,880mm', 2), ('전폭', '1,930mm', '1,900mm', 0), ('휠베이스', '2,820mm', '2,815mm', 2)],
               note='전폭 +30mm 렉스턴 소폭 우세 · 실차 확인 전'))
t_v1 = at('무승부', R[1][0], default=112.0)
ev.append(dict(k='score', a=t_v1, b=TOTAL, rows=[('R1 크기', '무승부 (폭만 렉스턴)', GRAY)]))

# R2
r2 = R[2][0]
def f2(tok, after, nth=0): return at(tok, after, nth)
chip('S', '1.6T 하이브리드', f2('.6', r2 + 20), 3.0)
chip('S', '시스템 242마력', f2('242', r2), 3.0)
chip('S', '복합 15.6km/L (18인치 2WD)', f2('.6km', r2), 4.0)
chip('R', '1.5T + 1단 DHT', f2('DHT', r2), 3.2)
chip('R', '시스템 464마력 (사륜)', f2('464', r2), 3.4)
chip('R', '0→100km/h 5.49초', f2('.49초', r2), 3.4)
chip('R', '32.4kWh → 전기 141km', f2('141', r2), 3.8)
chip('R', 'EV · HEV · EREV · 충전 4모드', f2('EV모드', r2), 4.2)
chip('R', 'V2L 3.5kW', f2('V2A', r2 + 40), 3.2)
chip('R', '기본 18.4kWh → 전기 81km', f2('.4kWh', r2 + 70), 3.8, warn=True)
chip('R', '사륜+대용량 공차 2.2톤↑', f2('.2톤', r2), 3.8, warn=True)
t_s2 = at('점수로', R[2][0] + 100, default=249.9)
ev.append(dict(k='table', a=t_s2, b=t_s2 + 6.0, title='ROUND 2 · 파워트레인', head=('항목', '렉스턴 PHEV', '더 뉴 싼타페'),
               rows=[('시스템 출력', '464마력 (사륜)', '242마력', 0), ('전기 주행', '141km (32.4kWh)', '해당 없음(HEV)', 0), ('충전 스트레스', '충전 환경 필요', '충전 없이 15.6km/L', 1)],
               note='출력·전기 주행은 렉스턴 / 충전 편의는 싼타페'))
ev.append(dict(k='score', a=t_s2 + 2.5, b=TOTAL, rows=[('R1 크기', '무승부 (폭만 렉스턴)', GRAY), ('R2 파워', '렉스턴 · 출력/전기 주행', RXC), ('', '싼타페 · 충전 없는 효율', SFC)]))

# R3
r3 = R[3][0]
chip('S', '플레오스 커넥트 17인치', f2('10C', r3), 3.2)
chip('S', '글레오 AI', f2('글레오', r3), 2.8)
chip('S', '테일게이트 장애물 감지', f2('테일', r3), 3.0)
chip('S', '워크 어웨이 락', f2('워크', r3), 3.0)
chip('S', '스테이 모드 (외부 충전 불가)', f2('스테이', r3), 4.0)
chip('S', 'H-Pick 이상에서 누릴 수 있어요', f2('H-Pick', r3 + 20) if False else at('이상을', r3 + 15, default=294.0), 3.6, warn=True)
chip('S', '캘리그래피 5,000만 원대 초중반', f2('5천만', r3), 3.8, warn=True)
t_s3 = at('점수를', R[3][0] + 30, default=305.6)
ev.append(dict(k='table', a=t_s3, b=t_s3 + 6.0, title='ROUND 3 · 실내 기술·안전', head=('항목', '렉스턴 PHEV', '더 뉴 싼타페'),
               rows=[('디스플레이·AI', '실차 확인 전', '17인치 · 글레오 AI', 1), ('안전·편의', '실차 확인 전', '테일게이트 감지 · 워크 어웨이 락', 1), ('조건', '—', 'H-Pick 이상', 1)],
               note='렉스턴 실차는 1월 중순 이후 확인'))
ev.append(dict(k='score', a=t_s3 + 3.0, b=TOTAL, rows=[('R1 크기', '무승부 (폭만 렉스턴)', GRAY), ('R2 파워', '렉스턴 · 출력/전기 주행', RXC), ('', '싼타페 · 충전 없는 효율', SFC), ('R3 실내', '싼타페 · 소프트웨어/완성도', SFC)]))

# R4 사다리
ev.append(dict(k='ladder', a=R[4][0] + 1.0, b=R[4][1],
               items=[('S', '익스클루시브', 4314, at('4314', 328, default=334.0)), ('R', 'R5(18.4kWh)', 4390, at('4390', 328, default=339.0)),
                      ('S', 'H-Pick', 4693, at('4693', 328, default=362.0)), ('R', 'R5+32.4kWh', 4710, at('4710', 328, default=355.0)),
                      ('S', '캘리그래피', 5239, at('5239', 328, default=406.0)), ('R', 'R7+32.4kWh+사륜', 5405, at('5405', 328, default=401.0)),
                      ('S', '캘리그래피+HTRAC', 5489, at('250만', 340, default=411.0))],
               brackets=[(4693, 4710, at('4700만원대', 340, default=346.3), '4,700만 원대 비교'), (5239, 5405, at('5400만원대', 380, default=390.4), '5,400만 원대 비교')]))
chip('R', '기준차: R5 + 32.4kWh vs H-Pick', at('4700만원대', 340, default=346.3), 6.0)
chip('R', '기준차: R7 풀옵션급 vs 캘리그래피', at('5400만원대', 380, default=390.4), 6.0)
t_tax = at('개별', 405, default=414.7)
ev.append(dict(k='callout', a=t_tax, b=t_tax + 9.0, text='싼타페 개소세 100만 원 감면 · 2026.12.31 출고분까지'))
ev.append(dict(k='score', a=at('애매', 425, default=429.0), b=TOTAL, rows=[('R1 크기', '무승부 (폭만 렉스턴)', GRAY), ('R2 파워', '렉스턴 · 출력/전기 주행', RXC), ('', '싼타페 · 충전 없는 효율', SFC), ('R3 실내', '싼타페 · 소프트웨어/완성도', SFC), ('R4 가격', '목적에 따라 갈림', GOLD)]))
# 결론
c1 = at('집에서나', 480, default=488.3)
chip('R', '충전 환경 + 새 기술 → 렉스턴 PHEV', c1, 6.0)
chip('S', 'A/S·완성도·중고 방어 → 싼타페', at('오래', c1, default=499.5), 6.0)
q = at('여러분이', 500, default=508.1)
ev.append(dict(k='question', a=q + 1.0, b=at('두', 540, default=547.3) + 3.0))
ev.append(dict(k='source', a=R[1][0], b=TOTAL))

# ------------------------------------------------ 그리기
def rrect(d, box, r, fill, outline=None, w=0):
    d.rounded_rectangle(box, r, fill=fill, outline=outline, width=w)
def tx(d, xy, s, font, fill=WHITE, anchor='la', stroke=0):
    d.text(xy, s, font=font, fill=fill, anchor=anchor, stroke_width=stroke, stroke_fill=(0, 0, 0, 255))
cap = Image.open('comment_capture.png').convert('RGB')

def draw_subtitle(im, text):
    d = ImageDraw.Draw(im); f = F(78)
    toks = text.split(' ')
    # 전체 폭
    spw = d.textlength(' ', font=f)
    tw = sum(d.textlength(t, font=f) for t in toks) + spw * (len(toks) - 1)
    x = (W - tw) / 2; y = 1250
    for t in toks:
        col = GOLD if re.search(r'\d', t) else WHITE
        d.text((x, y), t, font=f, fill=col, stroke_width=6, stroke_fill=(0, 0, 0, 255))
        x += d.textlength(t, font=f) + spw

def draw_banner(im, e):
    d = ImageDraw.Draw(im)
    s = f"ROUND {e['n']}"; f1 = F(60); f2 = F(70)
    wd = d.textlength(s, font=f1) + d.textlength('  ' + e['name'], font=f2) + 90
    rrect(d, (80, 56, 80 + wd, 160), 24, (10, 14, 26, 205))
    d.rectangle((80, 56, 96, 160), fill=GOLD)
    tx(d, (126, 108), s, f1, GOLD, 'lm'); tx(d, (126 + d.textlength(s, font=f1), 108), '  ' + e['name'], f2, WHITE, 'lm')

CH_SLOTS = {}
def draw_chip(im, e, slot):
    d = ImageDraw.Draw(im); f = F(58)
    col = RXC if e['side'] == 'R' else SFC
    name = '렉스턴' if e['side'] == 'R' else '싼타페'
    fn = F(40)
    tw = d.textlength(e['text'], font=f); nw = d.textlength(name, font=fn) + 40
    x0 = 80; y0 = 330 + slot * 150; h = 112
    rrect(d, (x0, y0, x0 + nw + tw + 76, y0 + h), 26, (10, 14, 26, 205))
    rrect(d, (x0, y0, x0 + nw, y0 + h), 26, col)
    d.rectangle((x0 + nw - 26, y0, x0 + nw, y0 + h), fill=col)
    tx(d, (x0 + nw / 2, y0 + h / 2), name, fn, (20, 24, 36), 'mm')
    tx(d, (x0 + nw + 38, y0 + h / 2), e['text'], f, (255, 140, 120) if e.get('warn') else WHITE, 'lm')

def draw_table(im, e, prog):
    d = ImageDraw.Draw(im)
    x0, y0, x1, y1 = 330, 230, 2230, 1030
    rrect(d, (x0, y0, x1, y1), 36, PANEL)
    tx(d, (x0 + 60, y0 + 70), e['title'], F(64), GOLD, 'lm')
    cx = [x0 + 60, x0 + 620, x0 + 1260]; cw = [560, 620, 640]
    hy = y0 + 190
    for i, h in enumerate(e['head']):
        col = [GRAY, RXC, SFC][i]
        tx(d, (cx[i], hy), h, F(52), col, 'lm')
    d.line((x0 + 50, hy + 50, x1 - 50, hy + 50), fill=(255, 255, 255, 90), width=3)
    ry = hy + 70
    for k, (lab, a, b, win) in enumerate(e['rows']):
        if prog < k * 0.7: break
        yy = ry + k * 150
        tx(d, (cx[0], yy + 55), lab, F(54), WHITE, 'lm')
        for j, (txt, col) in enumerate([(a, RXC), (b, SFC)]):
            on = (win == 0 and j == 0) or (win == 1 and j == 1) if win in (0, 1) else False
            if on: rrect(d, (cx[j + 1] - 24, yy + 2, cx[j + 1] + cw[j + 1] - 40, yy + 112), 20, (col[0], col[1], col[2], 60), col, 4)
            tx(d, (cx[j + 1], yy + 55), txt, F(48 if len(txt) < 12 else 40), col if on else WHITE, 'lm')
    tx(d, (x0 + 60, y1 - 60), e['note'], F(44, False), GRAY, 'lm')

def draw_score(im, e):
    d = ImageDraw.Draw(im); rows = e['rows']
    w = 860; x0 = W - 80 - w; y0 = 56; h = 70 + len(rows) * 62 + 20
    rrect(d, (x0, y0, W - 80, y0 + h), 28, (10, 14, 26, 205))
    tx(d, (x0 + 36, y0 + 46), '라운드 점수판', F(42), GRAY, 'lm')
    for i, (a, b, col) in enumerate(rows):
        yy = y0 + 70 + i * 62 + 30
        tx(d, (x0 + 36, yy), a, F(40), WHITE, 'lm'); tx(d, (x0 + 230, yy), b, F(40), col, 'lm')

def y_of(p, top, bot): return top + (5550 - p) / (5550 - 4250) * (bot - top)
def draw_ladder(im, e, t):
    d = ImageDraw.Draw(im)
    x0, y0, x1, y1 = 1000, 400, 2480, 1210
    rrect(d, (x0, y0, x1, y1), 30, PANEL)
    tx(d, (x0 + 40, y0 + 46), '가격 사다리 (만 원)', F(44), GOLD, 'lm')
    ax = x0 + 740; top, bot = y0 + 130, y1 - 50
    d.line((ax, top - 30, ax, bot + 20), fill=(255, 255, 255, 120), width=4)
    for p in (4300, 4700, 5100, 5500):
        yy = y_of(p, top, bot); d.line((ax - 14, yy, ax + 14, yy), fill=(255, 255, 255, 150), width=3)
        tx(d, (ax + 20, yy), f'{p:,}', F(24, False), (120, 128, 146), 'lm')
    for (a, bb, ta, lab) in e['brackets']:
        if t >= ta:
            y1_, y2_ = y_of(a, top, bot), y_of(bb, top, bot)
            d.rounded_rectangle((ax - 26, min(y1_, y2_) - 22, ax + 26, max(y1_, y2_) + 22), 10, outline=GOLD, width=4)
            pass
    for side, lab, price, ta in e['items']:
        if t < ta - 0.1: continue
        yy = y_of(price, top, bot); col = RXC if side == 'R' else SFC
        d.ellipse((ax - 14, yy - 14, ax + 14, yy + 14), fill=col)
        txt = f"{lab}  {price:,}"
        if side == 'S': tx(d, (ax - 34, yy), txt, F(40), col, 'rm')
        else: tx(d, (ax + 34, yy - (0 if lab != 'R5+32.4kWh' else 0)), txt, F(40), col, 'lm')
    tx(d, (x0 + 40, y1 - 24), '싼타페 파랑 · 렉스턴 노랑 · 싼타페 HEV는 세제혜택 전', F(26, False), (150, 158, 176), 'lm')

def draw_callout(im, e):
    d = ImageDraw.Draw(im); f = F(56)
    tw = d.textlength(e['text'], font=f)
    rrect(d, (80, 1060, 80 + tw + 90, 1180), 24, (200, 40, 30, 235))
    tx(d, (125, 1120), e['text'], f, WHITE, 'lm')

def draw_comment(im, e):
    d = ImageDraw.Draw(im)
    d.rectangle((0, 0, W, H), fill=(0, 0, 0, 130))
    cw_ = 1900; ch_ = int(cap.height * cw_ / cap.width)
    c = cap.resize((cw_, ch_), Image.LANCZOS)
    x = (W - cw_) // 2; y = 430
    rrect(d, (x - 50, y - 50, x + cw_ + 50, y + ch_ + 50), 40, (255, 255, 255, 255))
    im.paste(c, (x, y))

def draw_question(im, e):
    d = ImageDraw.Draw(im)
    rrect(d, (440, 520, 2120, 980), 44, PANEL)
    tx(d, (W / 2, 610), '여러분의 선택은?', F(84), GOLD, 'mm')
    rrect(d, (520, 710, 1240, 900), 30, (RXC[0], RXC[1], RXC[2], 235)); tx(d, (880, 805), '렉스턴 PHEV', F(70), (20, 24, 36), 'mm')
    rrect(d, (1320, 710, 2040, 900), 30, (SFC[0], SFC[1], SFC[2], 235)); tx(d, (1680, 805), '더 뉴 싼타페', F(70), (20, 24, 36), 'mm')
    tx(d, (W / 2, 940), '댓글로 한 가지만 남겨 주세요', F(44, False), WHITE, 'mm')

def draw_source(im, e):
    d = ImageDraw.Draw(im)
    tx(d, (W - 80, 1400), '기준 2026.12.26 · KGM·현대자동차 공식 발표 · 싼타페 HEV 세제혜택 전 · 렉스턴 2027년 1월 출시 예정', F(28, False), (170, 178, 196), 'rm')

# ------------------------------------------------ 구간 분할·렌더
bounds = {0.0, TOTAL}
for e in ev:
    bounds.add(max(e['a'], 0)); bounds.add(min(e['b'], TOTAL))
    if e['k'] == 'table':
        for k in range(1, 4): bounds.add(e['a'] + k * 0.7)
    if e['k'] == 'ladder':
        for it in e['items']: bounds.add(it[3] - 0.1)
        for br in e['brackets']: bounds.add(br[2])
for a, b, _ in subs: bounds.add(max(a, 0)); bounds.add(min(b, TOTAL))
bs = sorted(x for x in bounds if 0 <= x <= TOTAL)
bs = [x for i, x in enumerate(bs) if i == 0 or x - bs[i - 1] > 0.034]
os.makedirs('tmp/ov', exist_ok=True)
EMPTY = Image.new('RGBA', (W, H), (0, 0, 0, 0))
lines = []; cache = {}
chips = [e for e in ev if e['k'] == 'chip']
for i in range(len(bs) - 1):
    a, b = bs[i], bs[i + 1]; m = (a + b) / 2
    act = [e for e in ev if e['a'] <= m < e['b']]
    sub = next((s[2] for s in subs if s[0] <= m < s[1]), None)
    # 칩 슬롯: 같은 시각 활성 칩의 시작 순서대로 0,1,2 배정
    act_chips = sorted([e for e in act if e['k'] == 'chip'], key=lambda e: e['a'])[-3:]
    key = (sub, tuple(id(e) for e in act), round(m - 0, 1) if any(e['k'] in ('table', 'ladder') for e in act) else 0)
    if not act and sub is None:
        name = None
    else:
        sig = (sub, tuple((id(e), ) for e in act), tuple(round(m, 2) if e['k'] in ('table', 'ladder') else 0 for e in act))
        # 점수판은 같은 구간 여러 개 중 가장 늦게 시작한 것만
        scores = [e for e in act if e['k'] == 'score']
        if len(scores) > 1:
            keep = max(scores, key=lambda e: e['a']); act = [e for e in act if e['k'] != 'score' or e is keep]
        if sig in cache: name = cache[sig]
        else:
            im = Image.new('RGBA', (W, H), (0, 0, 0, 0))
            for e in act:
                if e['k'] == 'comment': draw_comment(im, e)
            for e in act:
                k = e['k']
                if k == 'banner': draw_banner(im, e)
                elif k == 'chip': draw_chip(im, e, act_chips.index(e) if e in act_chips else 0)
                elif k == 'table': draw_table(im, e, m - e['a'])
                elif k == 'score': draw_score(im, e)
                elif k == 'ladder': draw_ladder(im, e, m)
                elif k == 'callout': draw_callout(im, e)
                elif k == 'question': draw_question(im, e)
                elif k == 'source': draw_source(im, e)
            if sub: draw_subtitle(im, sub)
            name = f'tmp/ov/o{len(cache):04d}.png'; im.save(name); cache[sig] = name
    lines.append((name, b - a))
EMPTYP = 'tmp/ov/empty.png'; EMPTY.save(EMPTYP)
with open('tmp/ov_list.txt', 'w') as f:
    for name, d_ in lines:
        f.write(f"file 'ov/{os.path.basename(name or EMPTYP)}'\nduration {d_:.3f}\n")
    f.write(f"file 'ov/{os.path.basename(lines[-1][0] or EMPTYP)}'\n")
print('states', len(cache), 'intervals', len(lines)); print('missing anchors:', miss)
json.dump([dict(k=e['k'], a=e['a'], b=e['b'], t=e.get('text', e.get('title', ''))) for e in ev], open('tmp/events.json', 'w'), ensure_ascii=False)
