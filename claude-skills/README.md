# 클로드 코드 영상 스킬 (에이텐트)

에이텐트(김경집) 유튜브·인스타 영상 제작 규칙을 **4개 스킬 + 학습 노트**로 정리한 폴더.
클로드 코드는 `~/.claude/skills/`에 이 폴더들을 그대로 복사해 쓴다.

## 1. 4개 스킬과 역할

| 스킬 | 언제 쓰나 | 정하는 것 |
|---|---|---|
| **`video-shorts`** | 숏츠·릴스 만들 때 | 9:16 1080×1920, 35~55초(최대 60초), 0~3초 스크롤 스톱 → 3~15초 오픈루프 → 15~45초 증거·비교 → 마지막 3~5초 보상·루프, 음성 ElevenLabs 김경집2(1.1배속), BGM 없음, 자막 17자, 제품 태그·릴스 캡션 |
| **`video-longform`** | 롱폼(16:9) 대본·구성 | TNT(제목·썸네일) 먼저 → 대본 → 녹음·편집 → 프리뷰 → 업로드, 첫 5초 = 제목의 핵심, 앞 30초 훅 4구간, 평균 컷 3.5초, 제목 5규칙, 해설형 8기법, 30초 유지율 70% 목표 |
| **`video-thumbnail`** | 썸네일·표지 만들 때 | 이미지를 직접 만들지 않고 **구도 기획 + 제미나이 프롬프트(영문/한글) + 한글 카피 3안** 세트 출력. `no text` 필수, 오피셜 사진 위 타이포 우선 |
| **`video-edit-v2`** | 항상 (편집·검수·업로드) | 인서트(`inserts.md`), 차트 6초 제한·배경 정지 금지, 자막 수치, 색·레이아웃, 사운드, CapCut, 소스·권리, 모자이크, SSD 폴더 구조, 검수 체크리스트, 13절 고정 규칙 |

보조: **`hook_study/학습노트.md`** — 영상별 첫 60초(컷 수·첫 문장·판돈 공개 시점) 분석표와 30초 유지율 기록. 새 영상 분석은 여기에 한 줄씩 쌓는다.

## 2. 사용 순서 (영상 1개 만들 때)

```
⓪ 감정 포인트 1개 + 감정 곡선 정하기   (video-shorts §0, video-longform §0)
① 오늘 만들 주제·근거 확인            (video-longform §1, video-edit-v2 §9)
② 제목·썸네일(TNT) 후보 → 사용자 확정   (video-longform §9, video-thumbnail)
③ 대본 (첫 문장 = 제목의 핵심)         → 사용자 확정   (video-longform §2~§7)
④ 음성 → 화면 → CapCut 초안            (숏츠: video-shorts / 롱폼: 직접 녹음)
⑤ 편집 실행                            (video-edit-v2)
⑥ 검수 (854×480 프리뷰, 지시 시에만)    (video-edit-v2 §11)
⑦ 업로드 패키지 (제목·설명·태그·SRT·릴스) (video-shorts §8, video-edit-v2 §8)
⑧ 24~48시간 뒤 CTR·30초 유지율 기록     (hook_study/학습노트.md)
```

- 숏츠는 롱폼 소재에서 파생하면 근거 자료를 재사용할 수 있다.
- 매일 롱폼 1 + 숏츠 3~4. 숏츠를 먼저 공개하고 롱폼은 20분 뒤.

## 3. 옛 파일 → 새 스킬 매핑

| 옛 파일 (삭제됨) | 어디로 갔나 |
|---|---|
| `video-retention/SKILL.md` | `video-longform` §2·§4·§6·§8·§12 (첫 5초·20초 3요소·에너지 사이클·완성 후·소스) |
| `video-hook30/SKILL.md` | `video-longform` §3 (앞 30초 훅 4구간·기준표·훅 대본 3안) |
| `video-intro-4steps/SKILL.md` | `video-longform` §1(제작 순서)·§5(인트로 4단계)·§9(제목 5규칙)·§11(일일 목표) |
| `video-explainer-structure/SKILL.md` | `video-longform` §7 (해설형 8기법) |
| `hook_study/학습노트.md` | **유지** (video-longform에서 참조) |
| `video-edit-v2/SKILL.md` | **유지** + §0 스킬 연결, §5 테두리, §8 숏츠·썸네일 연결 문구만 정리 |
| (신규) | `video-shorts`, `video-thumbnail` |

## 4. 폐기된 옛 규칙 (충돌 정리 — 이제 쓰지 않는다)

| 옛 규칙 | 지금 규칙 |
|---|---|
| 자막 한 줄 20자 이내 | **세로 17자 / 롱폼 26자** (video-edit-v2 §5) |
| 마블 플립북식 로고 인트로 재해석 | **인사·로고 없이** 가장 센 장면으로 시작 (video-longform §2) |
| BGM 음성보다 -14dB | **-20dB** (video-edit-v2 §7) |
| BGM은 Bensound 등 외부 무료 음원 사이트 | **BGM은 무조건 유튜브 오디오 라이브러리(YouTube Audio Library) 무클레임 음원만** — Bensound 등 외부 무료 음원 사이트 음악 절대 금지(Content ID 클레임·수익 제한) (video-edit-v2 §7) |
| 효과음 "목소리·음악으로 대체" | **ElevenLabs 라이브러리 효과음**, numpy 합성음 금지 (-12~-18dB) |
| 매일 숏츠 4개 | **숏츠 3~4개** (video-edit-v2 §2) |
| 숏츠는 `video-edit-v2` 두 줄 | **`video-shorts` 전용 규격·구간 구조·검수** |
| 스펙·숫자 나열 중심 대본(카탈로그·뉴스 앵커식) | **감정 먼저, 숫자는 양념** — 숏츠 감정 1개·숫자 1~2개, 롱폼 스펙 30% 이하 (video-shorts §0, video-longform §0) |
| 썸네일 "제미나이 웹 사용" 한 줄 | **`video-thumbnail`** 구도·프롬프트·카피 3안 |

## 5. 폴더 구조

```
claude-skills/
├── README.md
├── video-shorts/SKILL.md
├── video-longform/SKILL.md
├── video-thumbnail/SKILL.md
├── video-edit-v2/SKILL.md
├── voice-clone-install.md      (음성 복제 스킬 설치 지시서 — 스킬 아님, 2026-12-23)
├── video-audio-skills-install.md (yt-dlp · 워치 · 이어샷 설치 지시서 — 스킬 아님, 2026-12-23)
└── hook_study/학습노트.md      (분석·유지율 기록, 스킬 아님)
```

## 6. 고칠 때

- 수치(자수·초·dB·해상도)는 **`video-edit-v2` 한 곳만** 고친다. 다른 스킬은 그 문서를 가리킨다.
- 새 규칙이 생기면 해당 스킬에 넣고, 위 §4 폐기 표에 옛 규칙을 한 줄 추가한다.
- 스킬을 새로 늘리지 말고 먼저 4개 중 어디에 속하는지 정한다. (기획=shorts/longform/thumbnail, 실행=edit-v2)
