"""개구리 짤 5곳 삽입 → 854x480 프리뷰 (preview_480p_meme.mp4). 풀해상도 렌더 아님."""
import json, subprocess, os, wave, numpy as np
from PIL import Image
B = os.path.expanduser('~/Downloads/렉스턴_싼타페_더빙'); os.chdir(B)
T = json.load(open('timeline.json')); TOTAL = T['total']
# (문장 끝 시각, 길이, 프로그, 효과음 파일, 시작 오프셋(자름), 효과음 길이, 볼륨 dB)
INS = [
    (39.10, 1.0, 1, 'Crash Impact Sweetener.mp3', 0.0, 1.3, -10),
    (62.48, 1.0, 2, 'Ship Bell.mp3', 0.0, 1.0, -12),
    (122.70, 0.9, 3, 'Cartoon Cowbell.mp3', 0.15, 0.9, -9),
    (227.74, 1.0, 4, 'Cartoon Metal Thunk.mp3', 1.85, 1.0, -9),
    (448.08, 1.2, 5, 'Ship Bell.mp3', 0.0, 0.8, -12),   # + claps
]
# 1) 문장 끝 직후 가장 조용한 지점으로 보정(말끝 잘림 방지)
w = wave.open('voice_clean.wav'); sr = w.getframerate(); ch = w.getnchannels()
x = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int32 if w.getsampwidth() == 4 else np.int16).astype(np.float32)
if ch > 1: x = x[::ch]
x /= np.abs(x).max()
win = int(sr * 0.02)
pts = []
for (t, d, *_r) in INS:
    a, b = int((t + 0.02) * sr), int((t + 0.40) * sr)
    seg = x[a:b]; n = (len(seg) - win) // (win // 2)
    rms = [np.sqrt(np.mean(seg[i * win // 2:i * win // 2 + win] ** 2)) for i in range(n)]
    k = int(np.argmin(rms)); print(round(t,2), 'min rms', round(float(min(rms)),4), 'at', round(a/sr+k*win/2/sr,2), 'first', round(float(rms[0]),4)); pts.append(round((a + k * win // 2 + win // 2) / sr, 3))
print('insert points (orig time):', pts)
durs = [i[1] for i in INS]
new_total = TOTAL + sum(durs)
# 신 타임라인 상 시작 시각
starts = []; acc = 0.0
for p, d in zip(pts, durs): starts.append(p + acc); acc += d

# 2) 오디오: 음성 + 무음 삽입, BGM(덕킹), 효과음
fc = []; segs = []; prev = 0.0
for i, (p, d) in enumerate(zip(pts, durs)):
    fc.append(f'[0:a]atrim={prev}:{p},asetpts=PTS-STARTPTS[v{i}a]'); segs.append(f'[v{i}a]')
    fc.append(f'anullsrc=r=48000:cl=mono,atrim=0:{d}[s{i}]'); segs.append(f'[s{i}]'); prev = p
fc.append(f'[0:a]atrim={prev},asetpts=PTS-STARTPTS[vl]'); segs.append('[vl]')
fc.append(f"{''.join(segs)}concat=n={len(segs)}:v=0:a=1[voice]")
duck = '*'.join(f"(1-0.6*between(t,{s-0.1:.2f},{s+d+0.35:.2f}))" for s, d in zip(starts, durs))
fc.append(f"[1:a]volume=-27dB:eval=frame,volume='{duck}':eval=frame,afade=t=in:d=3,afade=t=out:st={new_total-5:.2f}:d=5,atrim=0:{new_total:.2f}[bgm]")
sfx_labels = []
files = ['src/sfx_yt/' + f for f in sorted({i[3] for i in INS})] + ['src/sfx_yt/Hand Claps Medium.mp3']
idx = {f: 2 + k for k, f in enumerate(files)}
for i, ((t, d, fr, f, off, ln, vol), s) in enumerate(zip(INS, starts)):
    ms = int((s + 0.02) * 1000)
    fc.append(f"[{idx['src/sfx_yt/' + f]}:a]atrim={off}:{off + ln},asetpts=PTS-STARTPTS,afade=t=out:st={max(ln - 0.15, 0):.2f}:d=0.15,volume={vol}dB,adelay={ms}|{ms}[x{i}]"); sfx_labels.append(f'[x{i}]')
ms = int((starts[4] + 0.15) * 1000)
fc.append(f"[{idx['src/sfx_yt/Hand Claps Medium.mp3']}:a]atrim=0.15:1.3,asetpts=PTS-STARTPTS,afade=t=out:st=0.85:d=0.3,volume=-6dB,adelay={ms}|{ms}[xc]"); sfx_labels.append('[xc]')
fc.append(f"[voice][bgm]{''.join(sfx_labels)}amix=inputs={2 + len(sfx_labels)}:duration=longest:normalize=0,alimiter=limit=0.95,atrim=0:{new_total:.2f}[aout]")

# 3) 비디오: 베이스 정지화면 삽입 + 오버레이(짤 장면)
vf = ['[0:v]fps=30,format=yuv420p,split=%d' % (len(INS) * 2 + 1) + ''.join(f'[b{k}]' for k in range(len(INS) * 2 + 1))]
vs = []; prev = 0.0; k = 0
for i, (p, d) in enumerate(zip(pts, durs)):
    vf.append(f'[b{k}]trim={prev}:{p},setpts=PTS-STARTPTS[c{i}]'); vs.append(f'[c{i}]'); k += 1
    vf.append(f'[b{k}]trim={p}:{p + 0.04},setpts=PTS-STARTPTS,tpad=stop_mode=clone:stop_duration={d}[f{i}]'); vs.append(f'[f{i}]'); k += 1; prev = p
vf.append(f'[b{k}]trim={prev},setpts=PTS-STARTPTS[cl]'); vs.append('[cl]')
vf.append(f"{''.join(vs)}concat=n={len(vs)}:v=1:a=0[basev]")
vf.append('[1:v]fps=30,format=rgba[ov]');
vf.append('[basev][ov]overlay=0:0:format=auto:eof_action=pass[vout]')

# 짤 오버레이 PNG (854x480 해상도에 맞춘 2560x1440 RGBA)
os.makedirs('tmp/memeov', exist_ok=True)
for fr in range(1, 6):
    im = Image.new('RGBA', (2560, 1440), (0, 0, 0, 150))
    f = Image.open(f'tmp/frogs/frog{fr}.png').convert('RGBA'); h = 1180; f = f.resize((int(f.width * h / f.height), h), Image.LANCZOS)
    im.paste(f, ((2560 - f.width) // 2, 130), f); im.save(f'tmp/memeov/m{fr}.png')
# 오버레이 리스트 분할
ents = []; L = open('tmp/ov_list.txt').read().split('\n')
for a, b in zip(L[0::2], L[1::2]):
    if a.startswith('file') and b.startswith('duration'): ents.append([a.split("'")[1], float(b.split()[1])])
out = []; t = 0.0; ins_i = 0; pending = list(zip(pts, durs, [i[2] for i in INS]))
for f, du in ents:
    while pending and t < pending[0][0] < t + du - 1e-6:
        p, d, fr = pending.pop(0); a = p - t
        out.append((f, a)); out.append((f'memeov/m{fr}.png', d)); f, du, t = f, du - a, p
    out.append((f, du)); t += du
for p, d, fr in pending: out.append((f'memeov/m{fr}.png', d))
with open('tmp/ov_list_meme.txt', 'w') as fh:
    for f, du in out: fh.write(f"file '{f}'\nduration {du:.3f}\n")
    fh.write(f"file '{out[-1][0]}'\n")
fcs = ';'.join(fc + vf)
open('tmp/meme_filter.txt', 'w').write(fcs)
cmd = ['ffmpeg', '-y', '-loglevel', 'error', '-i', 'voice_clean.wav', '-stream_loop', '1', '-i', 'tmp/bgm_long.wav']
for f in files: cmd += ['-i', f]
# 입력 순서: 0 voice, 1 bgm, 2.. sfx; 비디오 입력은 뒤에 추가 → 비디오 라벨을 새 인덱스로
nv = 2 + len(files)
fcs = fcs.replace('[0:v]', f'[{nv}:v]').replace('[1:v]', f'[{nv + 1}:v]')
cmd += ['-i', 'tmp/base.mp4', '-f', 'concat', '-safe', '0', '-i', 'tmp/ov_list_meme.txt',
        '-filter_complex', fcs, '-map', '[vout]', '-map', '[aout]', '-t', f'{new_total:.2f}',
        '-c:v', 'h264_videotoolbox', '-b:v', '18M', '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', os.path.expanduser('~/Downloads/캡컷영상/렉스턴PHEV_vs_싼타페HEV_final_meme.mp4')]
# 오디오 필터의 [0:a]/[1:a]는 그대로(voice, bgm)
subprocess.run(cmd, check=True)
json.dump({'orig_pts': pts, 'durs': durs, 'new_starts': starts, 'old_total': TOTAL, 'new_total': new_total}, open('final_timecodes.json', 'w'), ensure_ascii=False)
print('done', new_total)
