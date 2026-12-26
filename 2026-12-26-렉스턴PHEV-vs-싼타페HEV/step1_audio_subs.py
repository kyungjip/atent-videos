"""1단계: 녹음본 무음 정리 + 새 타임라인 매핑 + 자막(SRT) 생성"""
import json, re, subprocess, os, numpy as np
B = os.path.expanduser('~/Downloads/렉스턴_싼타페_더빙'); os.chdir(B)
SR = 48000
d = json.load(open('whisper_out/voice_raw.json'))
END_OLD = 556.5  # 끝의 반복 환각 제거

# ---------- 세그먼트 (단어 기준 시작/끝)
segs = []
for s in d['segments']:
    ws = [w for w in s.get('words', []) if w['word'].strip() and w['start'] < END_OLD]
    if not ws: continue
    segs.append(dict(text=s['text'].strip(), s=ws[0]['start'], e=min(ws[-1]['end'], END_OLD), words=ws))

# ---------- 유지 구간: 말 앞 0.12 / 뒤 0.25 여유, 간격 0.9s 이하는 자연 그대로
PADB, PADA = 0.12, 0.25
iv = []
for i, g in enumerate(segs):
    a = g['s'] - PADB; b = g['e'] + PADA
    if iv and a <= iv[-1][1] + 0.9:   # 짧은 간격은 이어 붙임
        iv[-1][1] = max(iv[-1][1], b)
    else:
        iv.append([max(a, 0), b])
# 큰 쉼(섹션 전환)은 0.5초만 남김 -> 위 PAD 합이 0.37이므로 이미 짧음. 겹침 방지
for i in range(1, len(iv)):
    if iv[i][0] < iv[i-1][1]: iv[i][0] = iv[i-1][1]
# 새 타임라인 매핑
JOIN = 0.0
newstart = []; t = 0.0
for a, b in iv:
    newstart.append(t); t += (b - a)
TOTAL = t
def o2n(x):
    for (a, b), n0 in zip(iv, newstart):
        if a - 1e-6 <= x <= b + 1e-6: return n0 + (x - a)
    # 제거된 구간: 다음 구간 시작으로
    for (a, b), n0 in zip(iv, newstart):
        if x < a: return n0
    return TOTAL

# ---------- 오디오 조립 (조각 경계 12ms 페이드)
raw = subprocess.run(['ffmpeg', '-loglevel', 'error', '-i', 'voice_raw.wav', '-f', 'f32le', '-ac', '1', '-ar', str(SR), '-'],
                     capture_output=True, check=True).stdout
x = np.frombuffer(raw, dtype=np.float32)
pieces = []
F = int(0.012 * SR)
for a, b in iv:
    p = x[int(a * SR):int(b * SR)].copy()
    if len(p) > 2 * F:
        p[:F] *= np.linspace(0, 1, F); p[-F:] *= np.linspace(1, 0, F)
    pieces.append(p)
y = np.concatenate(pieces)
open('tmp/voice_clean.f32', 'wb').write(y.tobytes())
subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', 'tmp/voice_clean.f32',
                '-af', 'highpass=f=70,loudnorm=I=-16:TP=-1.5:LRA=7', '-ar', '48000', 'voice_clean.wav'], check=True)
print('clean length %.1fs (raw %.1fs)' % (TOTAL, len(x) / SR))

# ---------- 자막 텍스트 교정
FIX = [
    (r'phv|PHV', 'PHEV'), (r'쌍룡', '쌍용'), (r'쉐브를', '쉐보레를'), (r'산테파|산타팬|산타페|산타패', '싼타페'),
    (r'더 뉴스 ', '더 뉴 '), (r'kgm|KGM에', 'KGM'), (r'타논', '타는'), (r'주르르', '주류를'),
    (r'체리자랑차', '체리자동차'), (r'정기주행', '전기 주행'), (r'eiv', 'EREV'), (r'휠 베이스', '휠베이스'),
    (r'2810mm', '2,820mm'), (r'더 넘네요', '더 넓네요'), (r'제로팩', '제로백'), (r'V2A', 'V2L'), (r'지연이', '지원이'),
    (r'플레이스 커넥트 10C인치', '플레오스 커넥트 17인치'), (r'글레오스', '글레오'), (r'캘리그래픽', '캘리그래피'),
    (r'HP 이상', 'H-Pick 이상'), (r'HP 같은', 'H-Pick 같은'), (r'술바선', '출발선'), (r'H트랙', 'HTRAC'),
    (r'32\.4kW씩', '32.4kWh'), (r'18\.4kWh', '18.4kWh'), (r'에이템트', '에이텐트'), (r'V2의 가격', 'V2L, 가격'),
    (r'어퍼치고 매치고', '어퍼컷 치고 메치고'), (r'5천만원', '5,000만 원'), (r'per litre', '/L'), (r'km per', 'km/'),
    (r'싼타페은', '싼타페는'), (r'km /L', 'km/L'), (r'국산처처럼', '국산차처럼'), (r'마치면은', '맞추면은'),
    (r'거의 비싸네요', '거의 비슷하네요'), (r'아닐까 다 생각이', '아닐까 하고 생각이'), (r'안해주냐', '안 해 주냐'),
    (r'익스플레노 센터', '익스피리언스 센터'), (r'얼마나 붙임이 많았습니까', '얼마나 힘들었습니까'),
    (r'현대 계약을', '현대·기아를'), (r'현대 기아', '현대·기아'), (r'2\.2톤', '2.2톤'),
]
def fix_nums(t):
    # 4자리 숫자 -> 천 단위 쉼표 (연도 제외), 만원 -> 만 원
    def c(m):
        n = int(m.group(1))
        if 2026 <= n <= 2027 and m.group(0).endswith(('년',)): return m.group(0)
        return f'{n:,}'
    t = re.sub(r'(?<![\d,.])(\d{4})(?=만원|mm|\s|$)', c, t)
    t = re.sub(r'(\d)만원', r'\1만 원', t)
    t = re.sub(r'(\d)km/([hL])', r'\1km/\2', t)
    return t
def fix(t):
    for a, b in FIX: t = re.sub(a, b, t)
    t = fix_nums(t)
    t = re.sub(r'\s+', ' ', t).strip().rstrip('.,')
    return t

# ---------- 줄 나누기 (최대 18자, 말의 마디 우선)
MAXC = 18
GOOD = re.compile(r'(요|죠|고요|는데|인데|서|면|니다|네요|까|데|고|며|지만|서도|으로|에서)$')
def split_lines(text):
    words = text.split(' ')
    n = len(words); INF = 1e9
    best = [INF] * (n + 1); prev = [0] * (n + 1); best[0] = 0
    for j in range(1, n + 1):
        for i in range(j):
            ln = len(' '.join(words[i:j]))
            if ln > MAXC and j - i > 1: continue
            cost = (MAXC - ln) ** 2 * 0.15
            if ln < 6: cost += 25
            if j < n and words[j] in ('원', 'mm', 'km', '마력'): cost += 60
            if j < n and not GOOD.search(words[j - 1]): cost += 6
            if j < n and j - 1 > i and re.search(r'^\d|^[A-Za-z]', words[j]) and re.search(r'\d$', words[j - 1]): cost += 8
            if best[i] + cost < best[j]: best[j] = best[i] + cost; prev[j] = i
    out = []; j = n
    while j > 0:
        i = prev[j]; out.append(' '.join(words[i:j])); j = i
    return out[::-1]

subs = []  # (new_start, new_end, text)
for g in segs:
    raw_text = fix(g['text'])
    lines = split_lines(raw_text)
    # 단어 타임스탬프를 따라 글자 비율 -> 시각 (piecewise linear)
    ws = g['words']; lens = [max(len(w['word'].replace(' ', '')), 1) for w in ws]
    cum = np.cumsum([0] + lens) / sum(lens)
    xs = []; ys = []
    for k, w in enumerate(ws):
        xs += [cum[k], cum[k + 1]]; ys += [o2n(w['start']), o2n(min(w['end'], END_OLD))]
    # 단조 보정
    for k in range(1, len(ys)):
        if ys[k] < ys[k - 1]: ys[k] = ys[k - 1]
    tot = sum(len(l.replace(' ', '')) for l in lines) or 1
    acc = 0
    for l in lines:
        n = len(l.replace(' ', ''))
        r0 = acc / tot; acc += n; r1 = acc / tot
        a = float(np.interp(r0, xs, ys)); b = float(np.interp(r1, xs, ys))
        subs.append([a - 0.10, b + 0.12, l])
# 겹침 정리·최소 길이
for i in range(len(subs) - 1):
    if subs[i][1] > subs[i + 1][0]: subs[i][1] = subs[i + 1][0] - 0.02
    if subs[i][1] - subs[i][0] < 0.9: subs[i][1] = min(subs[i][0] + 0.9, subs[i + 1][0] - 0.02)
def ts(t):
    h = int(t // 3600); m = int(t % 3600 // 60); s = t % 60
    return f'{h:02d}:{m:02d}:{s:06.3f}'.replace('.', ',')
with open('subtitles.srt', 'w', encoding='utf-8') as f:
    for i, (a, b, l) in enumerate(subs, 1):
        f.write(f'{i}\n{ts(max(a,0))} --> {ts(b)}\n{l}\n\n')
json.dump(dict(iv=iv, newstart=newstart, total=TOTAL, subs=subs, words=[(o2n(w['start']), o2n(w['end']), w['word']) for g in segs for w in g['words']]),
          open('timeline.json', 'w'), ensure_ascii=False)
print('subtitles', len(subs), 'max len', max(len(s[2]) for s in subs))
