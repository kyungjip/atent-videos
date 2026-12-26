"""2단계: 베이스 영상(공식 영상 컷 이어붙임, 2560x1440 30fps, 무음) 렌더"""
import json, os, subprocess, itertools
from concurrent.futures import ThreadPoolExecutor
B = os.path.expanduser('~/Downloads/렉스턴_싼타페_더빙'); os.chdir(B)
tl = json.load(open('timeline.json')); TOTAL = tl['total']
RX = os.path.expanduser('/Volumes/SAMSUNG SSD/자동차영상_백업/오피셜영상/rexton_phev_longform/KGM_REXTON_PHEV_3V5iOISf7BY.mp4')
SF = B + '/src/santafe_khL4n3Vl_1g.mp4'
# 얼굴이 크게 나오는 구간은 뺀 사용 가능 구간(초)
WIN = {'RX': [(0, 5), (6, 10), (12, 16), (20, 24)],
       'SF': [(0, 12), (18, 36), (42, 48), (54, 60), (66, 102)]}
SRC = {'RX': RX, 'SF': SF}

def topic(t, k=[0]):
    if 70.5 <= t < 81.5: return 'RX'
    if 81.5 <= t < 91.5: return 'SF'
    if 147 <= t < 162.5: return 'SF'
    if 162.5 <= t < 250: return 'RX'
    if 266 <= t < 330: return 'SF'
    if 333 <= t < 339: return 'SF'
    if 339 <= t < 345: return 'RX'
    if 355 <= t < 362: return 'RX'
    if 362 <= t < 366: return 'SF'
    if 395 <= t < 405: return 'RX'
    if 405 <= t < 414: return 'SF'
    return 'MIX'

DURS = [3.6, 4.2, 3.3, 3.9, 3.0, 4.4, 3.5]
ZOOMS = [(1.0, .5, .5), (1.2, .3, .5), (1.1, .7, .4), (1.32, .5, .6), (1.15, .2, .5), (1.25, .8, .5)]
cur = {'RX': 0.0, 'SF': 0.0}   # 소스별 재생 위치(윈도 누적)
mix_flip = itertools.cycle(['SF', 'RX'])
clips = []; t = 0.0; i = 0; rx_n = 0
PHOTOS = sorted(__import__('glob').glob(B + '/tmp/photos/ph*.png'))
PANS = ['in', 'l2r', 'out', 'r2l', 'in_hi', 'in_lo']
def advance(src, dur):
    """윈도를 돌아가며 dur초 구간 선택(윈도 길이가 모자라면 다음 윈도)"""
    wins = [w for w in WIN[src] if w[1] - w[0] >= dur]
    total = sum(b - a for a, b in wins)
    pos = cur[src] % total
    for a, b in wins:
        L = b - a
        if pos < L:
            s = min(a + pos, b - dur); break
        pos -= L
    cur[src] += dur + 0.35
    return s
while t < TOTAL - 0.01:
    dur = min(DURS[i % len(DURS)], TOTAL - t)
    if TOTAL - t - dur < 1.5: dur = TOTAL - t
    tp = topic(t)
    src = next(mix_flip) if tp == 'MIX' else tp
    # 소스 윈도 중 dur보다 긴 곳만
    ss = advance(src, dur)
    photo = None
    if src == 'RX':
        if rx_n % 3 != 1 and PHOTOS:
            photo = PHOTOS[(rx_n // 3 * 2 + rx_n % 3) % len(PHOTOS)]
        rx_n += 1
    z, ax, ay = ZOOMS[i % len(ZOOMS)]
    clips.append(dict(i=i, t0=t, dur=dur, src=src, ss=ss, z=z, ax=ax, ay=ay, photo=photo, pan=PANS[i % len(PANS)]))
    t += dur; i += 1
json.dump(clips, open('tmp/clips.json', 'w'))
os.makedirs('tmp/base', exist_ok=True)
def render(c):
    out = f"tmp/base/b{c['i']:04d}.mp4"
    if os.path.exists(out): return
    W, H = 2560, 1440
    if c.get('photo'):
        N = int(round(c['dur'] * 30)); p = c['pan']
        zexp = {'in': f"1+0.18*on/{N}", 'out': f"1.18-0.18*on/{N}", 'l2r': '1.12', 'r2l': '1.12', 'in_hi': f"1+0.15*on/{N}", 'in_lo': f"1+0.15*on/{N}"}[p]
        xexp = {'l2r': f"(iw-iw/zoom)*on/{N}", 'r2l': f"(iw-iw/zoom)*(1-on/{N})"}.get(p, "(iw-iw/zoom)/2")
        yexp = {'in_hi': "(ih-ih/zoom)*0.2", 'in_lo': "(ih-ih/zoom)*0.8"}.get(p, "(ih-ih/zoom)/2")
        vf = f"zoompan=z='{zexp}':x='{xexp}':y='{yexp}':d={N}:s={W}x{H}:fps=30,format=yuv420p"
        subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', c['photo'], '-vf', vf, '-frames:v', str(N), '-an', '-c:v', 'h264_videotoolbox', '-b:v', '16M', out], check=True)
        return
    z = c['z']
    sw, sh = int(W * z) // 2 * 2, int(H * z) // 2 * 2
    x = int((sw - W) * c['ax']); y = int((sh - H) * c['ay'])
    vf = f"scale={sw}:{sh}:flags=lanczos,crop={W}:{H}:{x}:{y},fps=30,format=yuv420p"
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-ss', f"{c['ss']:.3f}", '-t', f"{c['dur']:.3f}", '-i', SRC[c['src']],
                    '-an', '-vf', vf, '-c:v', 'h264_videotoolbox', '-b:v', '16M', out], check=True)
with ThreadPoolExecutor(3) as ex: list(ex.map(render, clips))
open('tmp/base_list.txt', 'w').write(''.join(f"file 'base/b{c['i']:04d}.mp4'\n" for c in clips))
subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'concat', '-safe', '0', '-i', 'tmp/base_list.txt', '-c', 'copy', 'tmp/base.mp4'], check=True)
print('clips', len(clips), 'total', TOTAL)
