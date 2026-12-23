# video-audio-skills 설치 지시서 — yt-dlp · 워치(/watch) · 이어샷(earshot) (맥 M2 · 클로드 코드)

- 작성: 2026-12-23 · 자비스 (for 김경집 / 에이텐트)
- 대상: 맥북 M2 (Apple Silicon) · 클로드 코드
- 목적: 유튜브 레퍼런스 분석(워치) · 효과음·오디오 분석(이어샷) · 영상/음원 다운로드(yt-dlp) 3종을 **이미 설치된 건 건너뛰고, 없는 것만** 로컬·무료로 설치
- 구성:
  - `yt-dlp` (`yt-dlp/yt-dlp`) — 영상·음원·자막 다운로드 기본 도구
  - `watch` (`bradautomates/claude-video`) — `/watch` 스킬: 영상 링크·로컬 파일을 타임스탬프 프레임 + 자막 증거로 변환 (`--engine local`, API 키 없음)
  - `earshot` (`Leonxlnx/earshot`) — 효과음 생성(922종 카탈로그, CPU) + 오디오 분석. **PyPI의 동명 패키지는 다른 프로젝트이므로 반드시 GitHub에서 설치**
- 이 문서 하나만 있으면 점검 → 설치 → 검증까지 끝난다.

## 0. 클로드 코드에 붙여넣을 지시문 (2줄)

```text
cd ~/atent-videos 2>/dev/null || git clone https://github.com/kyungjip/atent-videos.git ~/atent-videos; cd ~/atent-videos && git pull
claude-skills/video-audio-skills-install.md 를 읽고 1단계 점검표부터 만들어줘. 이미 설치된 건 건너뛰고 없는 것만 설치하고, 무거운 다운로드 전에 예상 용량을 먼저 보고해줘.
```

---

## 진행 원칙 (먼저 읽기)

1. **점검 먼저, 설치 나중.** 1단계에서 3가지(및 의존성 `ffmpeg`, `python3.10+`, `npx`)의 설치 여부를 전부 확인해 **표(`항목 / 현재 상태 / 버전·경로 / 조치`)로 먼저 보고**하고 나서 설치로 넘어간다.
2. **이미 설치된 항목은 건너뛴다.** 재설치·업그레이드·덮어쓰기를 하지 않는다. 기존 설치본·설정 파일·유료 API 키를 건드리지 않는다. (예: `yt-dlp`가 이미 있는데 낡았더라도 업그레이드하지 말고 버전만 보고 → 사용자가 요청할 때만.)
3. **다운로드 전 예상 용량 보고.** 미설치 항목 각각의 예상 용량(§1 표)과 현재 디스크 여유(`df -h ~`)를 먼저 보고한다. 무거운 항목(`earshot[listen,mcp]`, watch WhisperX 폴백 등)은 **사용자 확인 전에는 설치하지 않는다.**
4. **프라이버시:** 로컬 엔진(`--engine local`)만 사용한다. `GEMINI_API_KEY`·`GROQ_API_KEY`·`OPENAI_API_KEY`를 만들거나 요청하거나 파일에 적지 않는다. 본인 영상·허락받은 영상만 다운로드·분석한다.
5. 단계마다 실행 결과를 짧게 보고하고 다음 단계로 간다. 최종 보고는 6단계의 표 형식으로.
6. 실패하면 §7 문제 해결의 대안을 차례로 시도한다. 임의로 유료 서비스·클라우드 API로 대체하지 않는다.
7. 설치 스킬은 새 클로드 코드 세션부터 자동으로 잡힌다(설치 후 새 세션 시작 안내).
8. 테스트 산출물(`/tmp/earshot-test.*` 등)은 깃허브 저장소에 커밋하지 않는다.

---

## 1단계 — 전체 점검표 (설치 전 반드시)

```bash
# 시스템·여유 공간
uname -m; sw_vers -productVersion 2>/dev/null; df -h ~ | tail -1

# 의존성
command -v brew && brew --version | head -1
command -v ffmpeg && ffmpeg -version | head -1
command -v ffprobe && ffprobe -version | head -1
python3 --version; command -v python3
which python3.10 python3.11 python3.12 python3.13 2>/dev/null
command -v node && node --version; command -v npx && npx --version

# 1) yt-dlp
command -v yt-dlp && yt-dlp --version

# 2) watch (스킬 파일 + 플러그인 등록 둘 다 확인)
ls -la ~/.claude/skills/watch/SKILL.md .claude/skills/watch/SKILL.md 2>/dev/null
claude plugin list 2>/dev/null | grep -iE 'watch|claude-video'
grep -lE 'claude-video|watch@' ~/.claude/plugins/installed_plugins.json 2>/dev/null

# 3) earshot (CLI + 스킬 + MCP 등록 + venv 경로)
command -v earshot && earshot doctor
ls -la ~/.claude/skills/earshot/SKILL.md .claude/skills/earshot/SKILL.md 2>/dev/null
ls -la ~/dev/earshot/.venv/bin/earshot 2>/dev/null
claude mcp list 2>/dev/null | grep -i earshot

# (참고) 이미 있을 수 있는 whisper 계열 — 있으면 재사용
command -v mlx_whisper 2>/dev/null; ls ~/dev/VoiceCloning/.venv/bin/python 2>/dev/null \
  && ~/dev/VoiceCloning/.venv/bin/python -c "import mlx_whisper; print('mlx_whisper ok')" 2>/dev/null
```

### 점검 결과 표 (보고용 — 이 표를 먼저 채워 보고한다)

| 항목 | 현재 상태 | 버전·경로 | 조치 |
|---|---|---|---|
| `brew` (Homebrew) | 설치 / 미설치 | `brew --version` · 경로 | 미설치면 설치 전 보고 (Homebrew 없으면 pipx·git 대안) |
| `ffmpeg` · `ffprobe` | 설치 / 미설치 | `ffmpeg -version` 첫 줄 · 경로 | 미설치면 `brew install ffmpeg` (용량 보고 후) |
| `python3` (3.10+) | 설치(버전) / 미설치 / 3.10 미만 | `python3 --version` · 경로 | 3.10 미만이거나 없으면 `brew install python@3.12` 보고 후 |
| `node` · `npx` | 설치 / 미설치 | `node --version` · 경로 | 없으면 npx 대신 git clone 대안 사용 (또는 `brew install node` 보고 후) |
| **1. `yt-dlp`** | 설치 / 미설치 | `yt-dlp --version` · 경로 | **설치돼 있으면 건너뜀** · 없으면 2단계 |
| **2. `watch` 스킬** | 설치(`~/.claude/skills/watch`) / 설치(프로젝트) / 플러그인 등록 / 미설치 | `SKILL.md` 경로 또는 플러그인 이름 | **있으면 건너뜀** · 없으면 3단계 |
| **3. `earshot` 스킬** | 설치 / 미설치 | `~/.claude/skills/earshot/SKILL.md` | **있으면 건너뜀** · 없으면 4단계 |
| **3. `earshot` CLI** | 설치 / 미설치 | `earshot doctor` 결과 · 경로(venv면 `~/dev/earshot/.venv/bin/earshot`) | **있으면 건너뜀** · 없으면 4단계 |
| **3. `earshot` MCP** | 등록 / 미등록 | `claude mcp list` 결과 | 미등록이면 `[mcp]` extra 필요 → 4단계(확인 후) |
| (참고) `mlx-whisper` | 있음 / 없음 | 경로·버전 | 있으면 watch 자막 없는 영상 전사에 재사용 (WhisperX 재설치 금지) |

> **건너뛰기 판정 기준**
> - `yt-dlp`: `command -v yt-dlp` 성공 → 설치됨.
> - `watch`: `~/.claude/skills/watch/SKILL.md` 또는 `.claude/skills/watch/SKILL.md` 존재, 또는 `claude plugin list`에 watch/claude-video가 있음 → 설치됨(어느 것이든 하나면 건너뜀).
> - `earshot`: `command -v earshot` 또는 `~/dev/earshot/.venv/bin/earshot` 존재, 또는 `~/.claude/skills/earshot/SKILL.md` 존재. (스킬과 도구는 각각 따로 점검 — 한쪽만 있으면 없는 쪽만 설치.)

### 예상 용량 (설치 전 보고용)

| 항목 | 예상 용량 | 비고 |
|---|---|---|
| `yt-dlp` (Homebrew) | 수십 MB 내외 | 공식 macOS formula는 Deno/EJS/curl-cffi 의존성 포함. 실제 크기는 `brew info yt-dlp`로 확인해 보고 |
| `ffmpeg` (Homebrew, 미설치 시) | 수백 MB (의존성 포함) | 실제 크기 `brew info ffmpeg`로 확인해 보고 |
| `watch` 스킬 (`npx skills add`) | 1 MB 미만 | 지침·파이썬 스크립트만. 미디어 도구는 별도(위 ffmpeg·yt-dlp) |
| watch WhisperX 폴백 (**선택, 지금은 안 함**) | 약 1.5~3 GB (디스크 3 GB 여유·RAM 8 GB 요구) | Python 3.12 관리 환경 + 모델 자동 다운로드 |
| `earshot` 스킬 2종 | 1 MB 미만 | `earshot`, `real-sound` |
| `earshot` 기본 도구 (venv) | 약 **350 MB** 설치 | numpy·scipy·soundfile·soxr·numba. 모델 없음, 소리 만들 때 다운로드 없음 |
| `earshot` `mcp` extra | 수 MB | MCP SDK |
| `earshot` `listen` extra + 모델 (**선택, 확인 후**) | 모델 2종 약 **1.1 GB 다운로드 / 약 2.2 GB 디스크**, torch·transformers·librosa 환경 포함 **수 GB** | CLAP `laion/larger_clap_general` + AudioSet tagger. 설치는 사용자 확인 후 |

> 디스크 여유가 `[listen]` 포함 5 GB 미만이면 listen 설치는 하지 말고 보고. 기본 3종(yt-dlp·watch 스킬·earshot 기본)은 합쳐도 1 GB 미만 수준.

---

## 2단계 — yt-dlp (+ ffmpeg) 설치 (미설치일 때만)

### 2-1. 점검

```bash
command -v yt-dlp && yt-dlp --version
```

- **이미 있으면 여기서 끝.** 버전·경로만 표에 기록하고 3단계로. (업그레이드 금지. watch README는 "최신 yt-dlp"를 권장하므로, 버전이 아주 낡았으면 "최신 권장" 메모만 보고하고 사용자가 요청할 때만 업그레이드.)
- `ffmpeg`/`ffprobe`가 없으면 함께 설치(3단계 watch 로컬 엔진, earshot ogg/mp3 출력에 필요).

### 2-2. 미설치 시 설치

```bash
brew install yt-dlp
# ffmpeg이 없다면 함께
brew install ffmpeg
```

- `brew`가 없으면: Homebrew 설치를 먼저 제안하되, 대안으로 `pipx` 방식 안내:
  ```bash
  brew install pipx && pipx ensurepath        # pipx 없을 때
  pipx install "yt-dlp[default,curl-cffi]"
  ```
- 설치 후 새 터미널(또는 `eval "$(/opt/homebrew/bin/brew shellenv)"`)에서 확인.

### 2-3. 확인

```bash
yt-dlp --version
ffmpeg -version | head -1
```

---

## 3단계 — 워치(`/watch`) 스킬 설치·설정 (미설치일 때만)

스킬 저장소: `https://github.com/bradautomates/claude-video` (`skills/watch/SKILL.md`, v0.3.2 기준)

### 3-1. 점검

```bash
ls -la ~/.claude/skills/watch/SKILL.md .claude/skills/watch/SKILL.md 2>/dev/null
claude plugin list 2>/dev/null | grep -iE 'watch|claude-video'
```

- 위 셋 중 하나라도 있으면 **이미 설치됨 → 스킬 설치는 건너뛰고**, 설정(3-3)이 돼 있는지만 확인.
- 설치 방식은 하나만 쓴다(스킬 설치와 플러그인 설치를 중복으로 하지 않는다).

### 3-2. 미설치 시 설치

**방법 A (기본)**

```bash
npx skills add bradautomates/claude-video --skill watch -g -a claude-code -y
ls -la ~/.claude/skills/watch/SKILL.md
```

- `npx skills add`가 기본으로 현재 프로젝트 `.claude/skills/watch`에만 들어갔으면 전역으로 복사:
  ```bash
  mkdir -p ~/.claude/skills && cp -r .claude/skills/watch ~/.claude/skills/watch
  ```
- `SKILL.md`가 `~/.claude/skills/watch/SKILL.md`에 있어야 끝.

**방법 B — npx 실패 시 (git clone)**

```bash
rm -rf /tmp/claude-video
git clone --depth 1 https://github.com/bradautomates/claude-video.git /tmp/claude-video
mkdir -p ~/.claude/skills
cp -r /tmp/claude-video/skills/watch ~/.claude/skills/watch
ls ~/.claude/skills/watch/SKILL.md
```

> 저장소 루트가 아니라 **`skills/watch/`** 안에 `SKILL.md`가 있다. 폴더째 복사할 것.

**방법 C — 위 둘 다 실패 시 (클로드 코드 플러그인, 터미널에서)**

```bash
claude plugin marketplace add bradautomates/claude-video
claude plugin install watch@claude-video
```

- 설치 후 새 클로드 코드 세션에서 `/watch:watch`로 호출. (방법 A/B를 이미 깔았다면 C는 하지 않는다.)

### 3-3. 첫 실행 설정 — **로컬 엔진 고정 (API 키 없음)**

스킬은 설치돼도 프로그램(Python 3.10+, FFmpeg/ffprobe, 최신 yt-dlp)은 따로다. 1·2단계에서 이미 확인됨.

```bash
python3 ~/.claude/skills/watch/scripts/setup.py --json          # can_proceed·first_run·missing_binaries 확인
```

- **엔진은 `local`만 쓴다** — 무료, 영상이 외부로 나가지 않음. Gemini 키를 만들거나 묻지 않는다.
- 비대화형 설정:
  ```bash
  python3 ~/.claude/skills/watch/scripts/setup.py --engine local --detail balanced --backend none
  ```
  - `--detail balanced`: 장면 기반 프레임, 최대 100장 (권장 기본값). 더 가볍게는 `efficient`(최대 50장), 자막만 보려면 `transcript`.
  - `--backend none`: **자막(캡션) 우선, 없으면 화면 증거만.** WhisperX 등 전사 모델은 설치하지 않는다.

- **캡션 없는 영상의 음성 전사가 필요할 때**
  - 먼저 **이미 있는 `mlx-whisper` 재사용**을 확인한다:
    ```bash
    ~/dev/VoiceCloning/.venv/bin/python -c "import mlx_whisper; print('ok')" 2>/dev/null \
      || command -v mlx_whisper
    ```
    있으면 그 도구로 음성만 뽑아 전사(`.srt`/텍스트)해서 watch 결과에 붙여 쓴다.
  - `mlx-whisper`가 없고 로컬 WhisperX가 정말 필요할 때만 — **용량(약 1.5~3 GB, 디스크 3 GB 여유, RAM 8 GB)을 먼저 보고하고 사용자 확인 후**:
    ```bash
    python3 ~/.claude/skills/watch/scripts/setup.py --backend whisperx --detail balanced --install-whisperx
    ```
  - 설정 파일은 `~/.config/watch/.env`. **이미 있으면 다른 줄(키 등)은 건드리지 않는다.**

### 3-4. 확인

```bash
python3 ~/.claude/skills/watch/scripts/setup.py --json    # can_proceed: true, engine: local
python3 ~/.claude/skills/watch/scripts/watch.py --help | head -20
```

- 사용 예(새 세션에서): `/watch video.mp4 --start 2:15 --end 2:45 --engine local`, `/watch <URL> --detail efficient`.

---

## 4단계 — 이어샷(`earshot`) 스킬·도구 설치 (미설치일 때만)

스킬·도구 저장소: `https://github.com/Leonxlnx/earshot`

> ⚠️ **PyPI의 `earshot`은 다른 프로젝트다.** `pip install earshot` 금지. 반드시 GitHub URL을 직접 지정:
> `pip install "earshot @ git+https://github.com/Leonxlnx/earshot"`

### 4-1. 점검

```bash
command -v earshot && earshot doctor
ls -la ~/.claude/skills/earshot/SKILL.md .claude/skills/earshot/SKILL.md 2>/dev/null
ls -la ~/dev/earshot/.venv/bin/earshot 2>/dev/null
claude mcp list 2>/dev/null | grep -i earshot
```

- 스킬·CLI·MCP는 각각 따로 판단한다. 있는 건 건너뛰고 없는 것만.

### 4-2. 스킬 설치 (미설치 시)

```bash
npx skills add Leonxlnx/earshot -g -a claude-code -y
ls -la ~/.claude/skills/earshot/SKILL.md
```

- 저장소에는 스킬이 2개(`skills/earshot`, `skills/real-sound`) 들어 있다 — 둘 다 설치돼도 정상.
- **npx 실패 시 (git clone 대안)**:
  ```bash
  rm -rf /tmp/earshot
  git clone --depth 1 https://github.com/Leonxlnx/earshot.git /tmp/earshot
  mkdir -p ~/.claude/skills
  cp -r /tmp/earshot/skills/earshot ~/.claude/skills/earshot
  cp -r /tmp/earshot/skills/real-sound ~/.claude/skills/real-sound   # 함께 쓰면 좋음(선택)
  ls ~/.claude/skills/earshot/SKILL.md
  ```
- `npx`가 프로젝트 `.claude/skills`에만 넣었으면 `~/.claude/skills/`로 복사.

### 4-3. 도구(CLI) 설치 — **기본만(가벼움)**

Python 3.10 이상이 필요(1단계에서 확인). 별도 venv에 설치한다.

```bash
mkdir -p ~/dev/earshot
python3 -m venv ~/dev/earshot/.venv            # 3.10+ 여야 함 (python3 --version 확인)
~/dev/earshot/.venv/bin/python -m pip install -U pip
~/dev/earshot/.venv/bin/pip install "earshot @ git+https://github.com/Leonxlnx/earshot"
~/dev/earshot/.venv/bin/earshot --help
~/dev/earshot/.venv/bin/earshot doctor
```

- 기본 설치가 가져오는 것: numpy, scipy, soundfile, soxr, numba(**설치 약 350 MB**). **모델 없음, 소리 생성 시 다운로드 없음.**
- `earshot`를 이름으로 부르기 쉽게 (PATH에 `~/.local/bin`이 있으면):
  ```bash
  echo "$PATH" | grep -q "$HOME/.local/bin" && mkdir -p ~/.local/bin \
    && ln -sf ~/dev/earshot/.venv/bin/earshot ~/.local/bin/earshot
  ```
  `~/.local/bin`이 PATH에 없으면 셸 설정을 임의로 고치지 말고 전체 경로(`~/dev/earshot/.venv/bin/earshot`)를 보고에 적는다.
- `python3`가 3.9 이하면 시스템 python 대신 `brew install python@3.12` 후 그 python으로 venv 생성(용량 보고 후).

### 4-4. 선택 항목 — **무겁거나 모델이 필요 → 먼저 보고·사용자 확인 후**

- **`mcp` extra (수 MB, MCP SDK)** — earshot을 MCP 서버(툴 20종)로 등록. 미등록일 때만, 사용자에게 확인 후:
  ```bash
  ~/dev/earshot/.venv/bin/pip install "earshot[mcp] @ git+https://github.com/Leonxlnx/earshot"
  claude mcp add earshot --scope user -e EARSHOT_THREADS=3 -- /Users/<계정>/dev/earshot/.venv/bin/earshot mcp
  claude mcp list | grep -i earshot
  ```
- **`listen` extra (무거움)** — 듣기·분석 모델. `torch`·`transformers`·`librosa` + 모델 2종(CLAP `laion/larger_clap_general`, AudioSet tagger `MIT/ast-finetuned-audioset-10-10-0.4593`): **모델 약 1.1 GB 다운로드 / 약 2.2 GB 디스크**, 환경 포함 수 GB.
  - **설치 전 예상 용량과 디스크 여유를 보고하고 사용자 확인을 받은 뒤에만** 진행:
    ```bash
    ~/dev/earshot/.venv/bin/pip install "earshot[listen,mcp] @ git+https://github.com/Leonxlnx/earshot"
    ~/dev/earshot/.venv/bin/earshot doctor --fetch     # 모델을 지금 받으려면 (안 하면 첫 사용 시 자동 다운로드)
    ```
  - 이 extra가 없어도 `earshot make`·`sounds`·`measure`·`sfx`·`kit` 등 소리 만들기는 다 된다. 필요할 때 나중에.
- **클로드 코드 플러그인(선택)**: 위 `earshot`가 PATH에 있고 `[mcp]` extra가 있을 때만 `/plugin marketplace add Leonxlnx/earshot` → `/plugin install earshot@earshot` (스킬 2종 + MCP + `/earshot:make` 명령 제공). 필수 아님.

### 4-5. 확인

```bash
~/dev/earshot/.venv/bin/earshot doctor
~/dev/earshot/.venv/bin/earshot sounds --search click | head -10    # 카탈로그 조회(모델 없음)
```

---

## 5단계 — 보안 · 원칙 (반드시 지킬 것)

- **기존 설치본·사용자 설정·유료 API 키 건드리지 않음**: 재설치·업그레이드·덮어쓰기 금지. `~/.config/watch/.env`의 기존 값은 유지하고 키를 추가하지 않는다. 유료 키(Gemini·OpenAI·Groq 등)를 요청하거나 저장하지 않는다 — watch는 `--engine local`만.
- **다운로드 전 예상 용량 보고**: 미설치 항목 각각의 예상 용량(§1 표)과 `df -h ~` 여유를 먼저 보여 준다. `earshot[listen,mcp]`·WhisperX 등 무거운 건 사용자 확인 후에만.
- **본인 영상·허락받은 영상만** 다운로드·분석한다(타인 저작물 무단 다운로드·재배포 금지).
- 사용자 영상·음성은 외부로 보내지 않는다(로컬 엔진·로컬 도구만).
- 테스트 출력물·로그를 깃허브 저장소(`atent-videos`)에 커밋하지 않는다. `/tmp` 테스트 파일은 확인 후 지워도 된다.

---

## 6단계 — 설치 후 검증 테스트 & 최종 보고

**새로 설치한 항목만** 간단히 동작 확인한다(이미 있던 항목은 다시 테스트하지 않는다).

```bash
# 1) yt-dlp (새로 설치했거나 확인 필요 시)
yt-dlp --version

# 2) watch
python3 ~/.claude/skills/watch/scripts/setup.py --json     # can_proceed: true, engine: local 기대
python3 ~/.claude/skills/watch/scripts/watch.py --help | head -5

# 3) earshot (기본 설치 확인)
~/dev/earshot/.venv/bin/earshot doctor
~/dev/earshot/.venv/bin/earshot make "short ui click" -o /tmp/earshot-test.ogg
#   ffmpeg이 없어 ogg를 못 쓰면: -o /tmp/earshot-test.wav
ls -lh /tmp/earshot-test.*
```

- earshot 첫 소리는 numba 컴파일 때문에 조금 느릴 수 있다(정상, 1회성).
- `earshot make` 결과 줄(선택된 디자인·길이·LUFS·clean 여부)을 그대로 보고에 적는다.

### 최종 보고 표

| 항목 | 점검 시 상태 | 버전·경로 | 조치 | 검증 결과 |
|---|---|---|---|---|
| `ffmpeg` / `ffprobe` | 설치 / 미설치 | 예: 7.x · `/opt/homebrew/bin/ffmpeg` | 설치함 / 이미 있음 | `ffmpeg -version` OK |
| `python3` (3.10+) | | 예: 3.12.x | 설치함 / 이미 있음 | OK |
| `npx` | | 예: 10.x | 설치함 / 이미 있음 / 대안 사용 | OK |
| 1. `yt-dlp` | | 예: `2026.xx.xx` · 경로 | 새로 설치 / 이미 있음(건너뜀) | `yt-dlp --version` OK |
| 2. `watch` (`/watch`) | | 예: `~/.claude/skills/watch/SKILL.md` (v0.3.2) | 새로 설치 / 이미 있음(건너뜀) | `setup.py --json` can_proceed true · engine local |
| 3. `earshot` 스킬 | | 예: `~/.claude/skills/earshot/SKILL.md` | 새로 설치 / 이미 있음(건너뜀) | 파일 확인 OK |
| 3. `earshot` CLI | | 예: `~/dev/earshot/.venv/bin/earshot` | 새로 설치 / 이미 있음(건너뜀) | `earshot doctor` OK · `make` 테스트 파일 생성 |
| 3. `earshot` MCP | | | 미등록(확인 후 진행) / 해당 없음 | — |
| (참고) `mlx-whisper` | 있음 / 없음 | 경로 | 재사용 가능 | — |
| 다운로드 총 용량 | | 예: 약 0.5 GB | | |
| 막힌 점 | 없음 / (원인·해결) | | | |

- 표 아래에 "설치한 것 / 건너뛴 것 / 사용자 확인이 필요한 것(예: `[listen,mcp]` 예상 용량)"을 한 줄씩 요약한다.
- 새 스킬(워치·이어샷)은 **새 클로드 코드 세션**에서 인식된다고 안내한다.

---

## 7. 문제 해결

| 증상 | 대처 |
|---|---|
| `npx: command not found` | Node.js 없음 → git clone 대안(3-2 방법 B, 4-2 대안) 사용. 또는 `brew install node`(용량 보고 후) |
| `yt-dlp: command not found` (brew 설치 직후) | 터미널을 새로 열거나 `eval "$(/opt/homebrew/bin/brew shellenv)"` |
| `brew: command not found` | Homebrew 미설치 → pipx 대안(`pipx install "yt-dlp[default,curl-cffi]"`, `pipx ensurepath`) 또는 Homebrew 설치 제안 |
| `claude: command not found` | `claude plugin list`/`claude mcp list` 대신 파일 존재(`~/.claude/skills/...`, `~/.claude/plugins/...`)로 확인 |
| watch `can_proceed: false` | `ffmpeg`/`yt-dlp` 등 누락 바이너리를 먼저 설치한 뒤 `setup.py --json` 재확인 |
| watch에서 자막이 안 나옴 | 캡션 없는 영상 → `--backend none`이면 전사 없음. 이미 있는 `mlx-whisper`로 로컬 전사하거나, 사용자 확인 후 WhisperX 설치 |
| `npx skills add`가 프로젝트 `.claude/skills`에만 설치 | `cp -r .claude/skills/watch ~/.claude/skills/watch` (earshot도 동일) |
| `pip install earshot` → 엉뚱한 패키지 | PyPI 동명 다른 프로젝트 → `pip install "earshot @ git+https://github.com/Leonxlnx/earshot"` |
| pip `externally-managed-environment` | 시스템 pip 말고 전용 venv(`~/dev/earshot/.venv`) 사용 |
| earshot ogg 저장 실패 | `ffmpeg`가 PATH에 없음 → `brew install ffmpeg` 또는 `.wav`/`.flac`로 출력(wav·flac은 ffmpeg 없이 가능) |
| earshot 첫 소리가 느림 | numba 컴파일 1회 — 정상 |
| earshot `listen` 설치 후 메모리·디스크 부족 | `listen` extra는 건너뛰어도 `make`·`measure`·`sfx` 등 기본은 동작. `earshot doctor`로 상태 확인 후 보고 |
| `python3 --version`이 3.9 이하 | `brew install python@3.12` 후 그 python으로 venv 생성 (보고 후) |

---

## 8. 참고 링크

- yt-dlp: https://github.com/yt-dlp/yt-dlp
- 워치 (`/watch`): https://github.com/bradautomates/claude-video (스킬: `skills/watch/`)
- 이어샷 (earshot): https://github.com/Leonxlnx/earshot · 소리 미리듣기: https://leonxlnx.github.io/earshot-site/
- 이 저장소의 영상 스킬 안내: `claude-skills/README.md`
- 음성 복제 설치 지시서(맥 M2): `claude-skills/voice-clone-install.md`
