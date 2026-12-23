# voice-clone-skill 설치 지시서 — 맥 M2 무료 한국어 음성 복제 (Qwen3-TTS 1.7B Base · MLX)

- 작성: 2026-12-23 · 자비스 (for 김경집 / 에이텐트)
- 대상: 맥북 M2 (Apple Silicon) · 클로드 코드
- 목적: 유료 구독(ElevenLabs 등) 없이 **내 맥에서 로컬·무료**로 한국어/영어 음성 복제 환경 구축
- 스킬: `voice-clone-skill` (`jykim/claude-obsidian-skills`) · 런타임: `~/dev/VoiceCloning` · 모델: Qwen3-TTS 12Hz 1.7B Base 8-bit (MLX)
- 이 문서 하나만 있으면 설치부터 테스트 생성·검증까지 끝난다.

## 0. 클로드 코드에 붙여넣을 지시문 (2줄)

```text
cd ~/atent-videos 2>/dev/null || git clone https://github.com/kyungjip/atent-videos.git ~/atent-videos; cd ~/atent-videos && git pull
claude-skills/voice-clone-install.md 를 읽고 1단계부터 6단계까지 순서대로 실행해줘. 무거운 다운로드 전에 예상 용량과 내 맥 사양을 먼저 보고하고, 내 녹음 파일은 외부로 절대 보내지 마.
```

---

## 진행 원칙 (먼저 읽기)

1. 단계마다 실행 결과를 짧게 보고하고 다음 단계로 간다. 최종 보고는 5단계 끝의 표 형식으로.
2. **무거운 다운로드 전** 1단계에서 맥 사양과 예상 용량(§1 표)을 먼저 알려 준다. 디스크 여유가 10GB 미만이면 다운로드하지 말고 보고한다.
3. **프라이버시**: 사용자의 녹음 파일(`ref.wav`, 원본 영상·음성)과 전사문(`ref.txt`)은 **외부 서버·클라우드 API·깃허브 등 어디에도 절대 보내지 않는다.** 로컬 `~/dev/VoiceCloning/` 안에서만 다룬다. (Hugging Face·PyPI에서 받아오는 다운로드는 올려 보내는 것이 아니므로 허용)
4. 원본 녹음 파일은 읽기만 한다(수정·삭제 금지). 기존 보이스 프로필은 덮어쓰지 않는다.
5. 실패하면 §8 문제 해결의 대안을 차례로 시도한다. 유료 클라우드 TTS나 다른 모델로 임의 대체하지 말고, 막히면 지금까지의 결과와 원인을 보고한다.
6. 테스트로 만든 WAV·로그·프로필은 깃허브 저장소에 커밋하지 않는다.

---

## 1단계 — 맥 사양 점검 (다운로드 전)

```bash
sysctl -n machdep.cpu.brand_string                 # 칩 (Apple M2 …)
sysctl -n hw.memsize | awk '{printf "RAM: %.1f GB\n", $1/1073741824}'
df -h ~                                            # 남은 디스크 (Avail)
python3 --version; which python3.11 python3.12 python3.13 2>/dev/null
brew --version 2>/dev/null | head -1
ffmpeg -version 2>/dev/null | head -1; ffprobe -version 2>/dev/null | head -1
```

### 예상 용량 (다운로드 + 설치)

| 항목 | 8-bit (권장 · 스킬 기본 경로) | bf16 (참고) |
|---|---|---|
| Qwen3-TTS 1.7B Base 모델 | `mlx-community/Qwen3-TTS-12Hz-1.7B-Base-8bit` **약 3.1 GB** | `…-Base-bf16` 약 4.5 GB |
| Whisper 검증 모델 | `mlx-community/whisper-large-v3-turbo` 약 1.6 GB | 동일 |
| Python venv (mlx-audio·mlx-whisper 등) | 약 1~1.5 GB | 동일 |
| **합계** | **약 6~7 GB** | 약 7~8 GB |

### 판단 기준

- **디스크**: 최소 **10 GB 여유** 권장(다운로드 임시 파일 포함). 그 미만이면 진행하지 말고 보고.
- **RAM 16GB M2 → 8-bit 모델 고정.** 이 스킬의 생성 스크립트 `generate_chunked.py`는 모델 경로를 `~/dev/VoiceCloning/models/Qwen3-TTS-12Hz-1.7B-Base-8bit`로 **하드코딩**하고 있다. bf16를 받으면 이 경로와 맞지 않으므로 기본은 8-bit로 간다. (bf16를 꼭 쓰려면 폴더명을 맞추거나 스크립트의 `MODEL` 상수를 고쳐야 한다 — 임의로 하지 말고 보고)
- **Python**: `mlx-audio` 0.6.x는 Python **3.11 이상** 필요. SKILL.md도 Python 3.11 환경을 권장. `python3.11`이 없으면 `brew install python@3.11`.
- **ffmpeg/ffprobe**가 없으면 `brew install ffmpeg`.

---

## 2단계 — 스킬 설치 (`~/.claude/skills/voice-clone-skill`)

```bash
npx skills add jykim/claude-obsidian-skills --skill voice-clone-skill
```

- 전역 설치(`~/.claude/skills/`)를 원하면 `-g -a claude-code -y`를 붙여도 된다: `npx skills add jykim/claude-obsidian-skills --skill voice-clone-skill -g -a claude-code -y`
- 설치 위치 확인: `ls -la ~/.claude/skills/voice-clone-skill/SKILL.md`
  - 기본(프로젝트 설치)으로 현재 폴더의 `.claude/skills/voice-clone-skill`에만 들어갔으면 `~/.claude/skills/`로 복사한다: `mkdir -p ~/.claude/skills && cp -r .claude/skills/voice-clone-skill ~/.claude/skills/voice-clone-skill`

**npx 실패 시 대안 (git clone)**

```bash
rm -rf /tmp/claude-obsidian-skills
git clone --depth 1 https://github.com/jykim/claude-obsidian-skills.git /tmp/claude-obsidian-skills
mkdir -p ~/.claude/skills
cp -r /tmp/claude-obsidian-skills/voice-clone-skill ~/.claude/skills/voice-clone-skill
ls ~/.claude/skills/voice-clone-skill/SKILL.md
```

설치 후 `~/.claude/skills/voice-clone-skill/SKILL.md`를 끝까지 읽고 다음 단계로 간다.

---

## 3단계 — MLX 런타임 · 모델 설치 (`~/dev/VoiceCloning`)

스킬 스크립트가 기대하는 폴더 레이아웃 (이름 그대로 유지):

```text
~/dev/VoiceCloning/
├── .venv/                                  Python 3.11 가상환경
├── models/Qwen3-TTS-12Hz-1.7B-Base-8bit/   ← 폴더 이름 정확히 이대로 (스크립트 하드코딩)
├── voices/<voice-id>/reference.wav, reference.txt
└── output/                                 생성 WAV 기본 저장 위치
```

### 3-1. venv + 패키지

```bash
mkdir -p ~/dev/VoiceCloning/{models,voices,output}
python3.11 -m venv ~/dev/VoiceCloning/.venv
~/dev/VoiceCloning/.venv/bin/python -m pip install -U pip
~/dev/VoiceCloning/.venv/bin/pip install -U mlx-audio mlx-whisper huggingface_hub
```

- `mlx-audio`가 `mlx`, `transformers`, `huggingface_hub` 등을 함께 설치한다.
- 설치 확인: `~/dev/VoiceCloning/.venv/bin/python -c "import mlx.core, mlx_audio, mlx_whisper; print('ok')"`

### 3-2. Qwen3-TTS 1.7B Base 8-bit 모델 다운로드 (약 3.1 GB)

```bash
~/dev/VoiceCloning/.venv/bin/hf download mlx-community/Qwen3-TTS-12Hz-1.7B-Base-8bit \
  --local-dir ~/dev/VoiceCloning/models/Qwen3-TTS-12Hz-1.7B-Base-8bit
```

- `hf` 명령이 없으면 같은 venv의 python으로:
  ```bash
  ~/dev/VoiceCloning/.venv/bin/python -c "from huggingface_hub import snapshot_download; snapshot_download('mlx-community/Qwen3-TTS-12Hz-1.7B-Base-8bit', local_dir='$HOME/dev/VoiceCloning/models/Qwen3-TTS-12Hz-1.7B-Base-8bit')"
  ```
- 완료 확인:
  ```bash
  ls -lh ~/dev/VoiceCloning/models/Qwen3-TTS-12Hz-1.7B-Base-8bit/model.safetensors \
         ~/dev/VoiceCloning/models/Qwen3-TTS-12Hz-1.7B-Base-8bit/speech_tokenizer/model.safetensors
  ```
- `VOICE_CLONE_PROJECT` 환경변수는 기본값이 `~/dev/VoiceCloning`이라 따로 설정하지 않아도 된다. 다른 경로에 설치했다면 `export VOICE_CLONE_PROJECT=<경로>` 후 진행하고 보고에 적는다.

### 3-3. Whisper 검증 모델 (약 1.6 GB)

`verify_output.py`가 처음 실행할 때 `mlx-community/whisper-large-v3-turbo`를 자동으로 받는다(`~/.cache/huggingface` 캐시). 미리 받으려면:

```bash
~/dev/VoiceCloning/.venv/bin/python -c "from huggingface_hub import snapshot_download; snapshot_download('mlx-community/whisper-large-v3-turbo')"
```

### 3-4. 설치 확인용 번들 프로필 복사 (`jin`)

스킬 저장소에 포함된 공개 동의 테스트 프로필(약 7초, 24 kHz mono)을 설치 확인용으로 복사한다.

```bash
cp -r ~/.claude/skills/voice-clone-skill/assets/voices/jin ~/dev/VoiceCloning/voices/jin
ls ~/dev/VoiceCloning/voices/jin/reference.wav ~/dev/VoiceCloning/voices/jin/reference.txt
```

- `jin`은 스킬 저장소 작성자가 테스트용으로 공개한 기준 음성이다. **설치 확인 전용**이고, 김경집(에이텐트) 본인 목소리 프로필은 6단계에서 따로 만든다.

---

## 4단계 — 보안 · 프라이버시 원칙 (반드시 지킬 것)

- 사용자 녹음 파일(`ref.wav`, 원본 영상·음성)과 전사문(`ref.txt`)은 **외부 서버·클라우드 API·깃허브·메신저 어디에도 보내지 않는다.** `~/dev/VoiceCloning/` 안에서만 다룬다.
- ElevenLabs 같은 유료 클라우드 TTS로 대체하거나, 음성을 외부로 업로드해 분석하지 않는다.
- 원본 녹음/영상 파일은 읽기만 하고 수정·삭제하지 않는다. 자르기·정규화 결과는 `voices/<voice-id>/` 에만 저장한다.
- 기존 프로필은 덮어쓰지 않는다(`prepare_voice.py`가 거부함). 새 프로필은 새 voice id로 만든다.
- 생성된 음성은 사용자가 요청하지 않으면 어디에도 공개·업로드하지 않는다. 본인 목소리 복제 외 타인 음성 복제에 쓰지 않는다.
- 테스트 WAV·로그·프로필을 깃허브 저장소에 커밋하지 않는다.

---

## 5단계 — 테스트 생성 · 검증

기본 테스트 문장: **"안녕하세요. 에이텐트 음성 복제 테스트입니다."**

```bash
cd ~/dev/VoiceCloning
time python3 ~/.claude/skills/voice-clone-skill/scripts/generate_voice.py \
  --voice jin \
  --text "안녕하세요. 에이텐트 음성 복제 테스트입니다." \
  --output ~/dev/VoiceCloning/output/install-test.wav
```

- `--output`을 생략하면 `~/dev/VoiceCloning/output/jin-YYYYMMDD-HHMMSS.wav`로 저장된다.
- 첫 실행은 모델 로딩으로 1~2분 걸릴 수 있다.
- **RTF = 생성 전체 소요 시간(초) ÷ 생성된 WAV 길이(초)**. (예: 8초 걸려 2.5초 음성이 나오면 RTF 3.2, 1.0 미만이면 실시간보다 빠름)
- 길이는 `ffprobe -v error -show_entries format=duration -of csv=p=0 output/install-test.wav`로 확인.

### 검증 (끝맺음·내용)

```bash
python3 ~/.claude/skills/voice-clone-skill/scripts/verify_output.py \
  --audio ~/dev/VoiceCloning/output/install-test.wav \
  --expected-text "안녕하세요. 에이텐트 음성 복제 테스트입니다." \
  --language ko
```

통과 기준: `FORMAT: pcm_s16le, 24000 Hz, mono` / `END_CHECK: PASS` / `RELEASE_CHECK: PASS` / `TRAIL_CHECK: PASS` / `CONTENT_CHECK: PASS`

- FAIL이면 SKILL.md의 "Generate with a saved profile" 절차대로 **최대 1회** 재생성하고, 그래도 남는 문제는 그대로 보고한다. (숫자·띄어쓰기·동음이의 차이는 Whisper 전사 오류일 수 있으니 전사문을 직접 읽고 판단)

### 최종 보고 표

| 항목 | 결과 |
|---|---|
| 칩 / RAM / 여유 디스크 / Python 버전 | 예: Apple M2 / 16 GB / 45 GB / 3.11.x |
| 스킬 설치 경로 | `~/.claude/skills/voice-clone-skill/SKILL.md` |
| 모델 경로 | `~/dev/VoiceCloning/models/Qwen3-TTS-12Hz-1.7B-Base-8bit` |
| 테스트 WAV | 절대경로 · 길이(초) · 24 kHz mono |
| 생성 소요 시간 / RTF | 예: 42초 / 2.3초 음성 → RTF 18.3 |
| 검증 | FORMAT·END·RELEASE·TRAIL·CONTENT PASS 여부 |
| 다운로드 총 용량 | 예: 약 6.2 GB |
| 막힌 점 | 없음 / (있으면 원인·해결) |

---

## 6단계 — 다음 사용: 김경집 본인 목소리 프로필 만들기

1. 유튜브 촬영 원본(또는 음성만 뽑은 m4a/wav)에서 **배경음·다른 사람 말·효과음이 섞이지 않은 6~10초** 구간을 고른다. 말이 끊기지 않은 완전한 문장 하나가 좋다.
2. 구간 확인·전사:
   ```bash
   ffprobe -v error -show_entries format=duration -of csv=p=0 ref-source.m4a
   ffmpeg -v info -i ref-source.m4a -af silencedetect=n=-35dB:d=0.25 -f null -   # 무음 경계 확인
   ~/dev/VoiceCloning/.venv/bin/python -m mlx_whisper.cli ref-source.m4a \
     --model mlx-community/whisper-large-v3-turbo --language ko --output-format json --word-timestamps True
   ```
   단어 타임스탬프로 그 구간에서 **실제로 말한 문장**을 정확히 확인한다.
3. 프로필 생성 (예시 voice id `atent`, 시각은 실제 구간에 맞춰 변경):
   ```bash
   python3 ~/.claude/skills/voice-clone-skill/scripts/prepare_voice.py \
     --source "/절대경로/유튜브-발췌.m4a" \
     --voice atent --start 12.25 --end 19.25 \
     --transcript "그 구간에서 실제로 말한 문장 그대로"
   ```
   → `~/dev/VoiceCloning/voices/atent/reference.wav` (24 kHz mono, -20 LUFS 정규화) + `reference.txt` 생성. 기존 프로필은 거부(덮어쓰기 불가).
4. 목록 확인·음성 생성:
   ```bash
   python3 ~/.claude/skills/voice-clone-skill/scripts/generate_voice.py --list
   python3 ~/.claude/skills/voice-clone-skill/scripts/generate_voice.py \
     --voice atent --text "읽을 문장"
   ```
   - 여러 문장은 220자 이하 청크로 나눠 생성(문장 사이 220ms 무음), 마지막 문장은 따로 생성한다. 대본 텍스트는 원문 그대로(추가·삭제·변형 금지).
   - 매번 `verify_output.py`로 끝맺음 검사를 거친다. 결과는 `~/dev/VoiceCloning/output/`에 timestamp 파일명으로 남는다.

---

## 7. 문제 해결

| 증상 | 대처 |
|---|---|
| `npx: command not found` | Node.js 없음 → 2단계 git clone 대안 사용 |
| `npx skills add`가 프로젝트 `.claude/skills/`에만 설치 | `cp -r .claude/skills/voice-clone-skill ~/.claude/skills/` |
| `python3.11: No such file or directory` | `brew install python@3.11` 후 venv 다시 생성 |
| `mlx-audio` 설치 실패 (Python 버전) | Python 3.11 venv에서 다시 설치 |
| `Model not found: .../Qwen3-TTS-12Hz-1.7B-Base-8bit` | 폴더 이름 확인 → `hf download … --local-dir` 재실행 (이어받기 됨) |
| 다운로드가 느리거나 끊김 | 명령 재실행(캐시 이어받기), `HF_HUB_ENABLE_HF_TRANSFER=1` |
| `VoiceCloning runtime is incomplete` | `~/dev/VoiceCloning/.venv/bin/python` 과 모델 경로 존재 확인 |
| `mlx_whisper` 첫 실행이 오래 걸림 | Whisper 모델(1.6 GB) 자동 다운로드 중 — 기다림 |
| verify `CONTENT_CHECK: FAIL` | 숫자·띄어쓰기·동음이의 ASR 오류일 수 있음 → 전사문 읽고 판단, 진짜면 SKILL.md대로 1회 재생성 |
| `RELEASE_CHECK`/`TRAIL_CHECK` FAIL | SKILL.md: 대상 문장 끝에 `" ."` → `"\n."` → `"."` 순으로 붙여 재생성 |
| 메모리 부족·스왑 | 다른 앱 종료 후 재시도. 8-bit 모델 유지 |

---

## 8. 참고 링크

- 스킬 저장소: https://github.com/jykim/claude-obsidian-skills (하위 `voice-clone-skill/`)
- 모델(8-bit): https://huggingface.co/mlx-community/Qwen3-TTS-12Hz-1.7B-Base-8bit
- 모델(bf16 참고): https://huggingface.co/mlx-community/Qwen3-TTS-12Hz-1.7B-Base-bf16
- 검증 모델: https://huggingface.co/mlx-community/whisper-large-v3-turbo
- 이 저장소의 영상 스킬 안내: `claude-skills/README.md`
