# 의견개진 → 필터 → 승인 → GitHub 공개 이슈 연동 (설치 안내)

계산기 하단 **의견개진 코너**의 **[검토 후 등록하기]** 버튼을 켜는 방법입니다.
일반 사용자는 GitHub 로그인 없이 의견을 보낼 수 있고, 운영자가 승인한 글만 공개 저장소의 이슈로 올라갑니다.

## 전체 흐름

```
계산기 화면 ─(1차 필터: 10자 미만·같은 글자 10번 반복·링크 3개 이상 차단)
   │  POST (JSON)
   ▼
Cloudflare Worker "calc-feedback-relay" ─(2차 필터)
   │   · 허용 출처(yeoni-sh.github.io)만 받음
   │   · Turnstile 봇 확인 · 숨김 칸(허니팟) · IP당 분당 3건
   │   · 같은 글자 반복 · 링크 과다 · 차단어
   │   · @멘션·마크다운 무력화 (본문은 코드 블록에 담음)
   ▼
비공개 저장소 Yeoni-SH/calc-feedback-inbox (접수함)
   ├─ 통과한 글      → 이슈 생성, 라벨 `검토전` (아직 안 읽음)
   └─ 필터에 걸린 글 → 이슈 생성, 라벨 `비채택`·`자동필터`, 비채택 댓글 후 닫힘
   │
   │  운영자가 라벨을 단다 (3차 = 사람 승인)
   ├─ `검토대기` → 읽었지만 판단 보류 (`검토전` 자동 제거)
   ├─ `승인`   → GitHub Action이 공개 저장소에 이슈로 게시 → 접수함 이슈에 링크 댓글 → 닫힘
   └─ `비채택` → 비채택 댓글 → 닫힘 (공개되지 않음)
   │
   └─ 닫힌 날부터 90일 뒤 삭제 (`cleanup.yml`)
```

- 공개 이슈에는 브라우저 정보·언어·화면 크기를 싣지 않습니다(`review.yml`이 게시 직전에 지움).
- 보유 기간 90일은 개인정보처리방침 2항·8항과 같은 값입니다. 바꾸려면 `cleanup.yml`의 `KEEP_DAYS`와 `site_pages.py`(한·영)를 함께 고칩니다.
- 승인 전에 접수함 이슈의 제목·본문을 고치면 **고친 내용 그대로** 게시됩니다.
- 자동 필터가 잘못 거른 글은 다시 열고 `비채택`·`자동필터` 라벨을 지운 뒤 `승인`을 달면 게시됩니다.

## 파일

| 파일 | 위치 | 역할 |
|---|---|---|
| `worker.js` | Cloudflare Worker | 중계 서버 + 필터 |
| `wrangler.toml` | Cloudflare Worker | 설정 (접수함 이름, 허용 출처, 분당 횟수 제한) |
| `inbox-repo/.github/workflows/review.yml` | **접수함 저장소**에 복사 | 검토대기 / 승인 / 비채택 처리 |
| `inbox-repo/.github/workflows/daily-summary.yml` | **접수함 저장소**에 복사 | 매일 저녁 8시 "검토전 n건 · 검토대기 n건" 요약 |
| `inbox-repo/.github/workflows/cleanup.yml` | **접수함 저장소**에 복사 | 닫힌 지 90일 지난 의견 삭제 |

## 설치 순서 (상광 님이 하실 일, 약 20분)

### 1. 접수함 저장소 만들기
1. https://github.com/new → 이름 `calc-feedback-inbox`, **Private** 선택 → 만들기
2. 이 폴더의 `inbox-repo/.github/workflows/` 안 파일 3개(`review.yml`, `daily-summary.yml`, `cleanup.yml`)를 접수함 저장소의 같은 경로에 올리기
3. 접수함 저장소 → Issues → Labels에서 라벨 10개 만들기:
   `요약` · `검토전` · `검토대기` · `승인` · `비채택` · `자동필터` · `기능제안` · `버그` · `데이터요청` · `기타`
   (공개 저장소 `Yeoni-SH.github.io`에도 `기능제안` · `버그` · `데이터요청` · `기타` 4개를 만들어 두면 게시될 때 분류 라벨이 붙습니다)

### 2. GitHub 토큰 2개 만들기 (권한을 최소로)
https://github.com/settings/personal-access-tokens/new 에서 **Fine-grained token**으로 만듭니다.

| 토큰 | Repository access | 권한 | 넣을 곳 |
|---|---|---|---|
| ① 접수용 | `calc-feedback-inbox` 만 | Issues: Read and write | Cloudflare Worker 비밀 변수 `GITHUB_TOKEN` |
| ② 게시용 | `Yeoni-SH.github.io` 만 | Issues: Read and write | 접수함 저장소 → Settings → Secrets and variables → Actions → `PUBLIC_REPO_TOKEN` |

(선택) 90일 자동 삭제까지 맡기려면 접수함 저장소를 관리할 수 있는 토큰을 접수함 저장소의 비밀 변수 `INBOX_DELETE_TOKEN`으로 넣습니다. 없으면 `cleanup.yml`이 실패로 끝나면서 지울 이슈 번호를 알려 주므로, 그 이슈를 열어 오른쪽 아래 **Delete issue**로 지웁니다.

유효기간은 1년 정도로 두고, 만료 전에 새로 발급해 같은 이름으로 바꿔 넣으면 됩니다.

### 3. Cloudflare Turnstile(봇 확인) 키 발급
1. https://dash.cloudflare.com → 무료 계정 가입
2. **Turnstile** → Add widget → 도메인 `yeonilogi.com`, `www.yeonilogi.com`, `yeoni-sh.github.io` → 모드 **Managed**
3. **사이트 키**(공개용)와 **비밀 키**를 메모

### 4. Worker 배포
PC에 Node.js가 있으면 이 폴더에서:

```bash
npx wrangler login
npx wrangler deploy
npx wrangler secret put GITHUB_TOKEN       # ① 접수용 토큰 붙여넣기
npx wrangler secret put TURNSTILE_SECRET   # 3번의 비밀 키 붙여넣기
```

배포가 끝나면 `https://calc-feedback-relay.<계정>.workers.dev` 주소가 나옵니다.
(Node.js가 없으면 Cloudflare 대시보드 → Workers → Create → `worker.js` 내용을 붙여넣고, Settings에서 같은 변수·비밀 변수를 넣어도 됩니다.)

### 5. 계산기에 연결
`poc-site/_build/build_poc.py` 맨 위 두 값을 채우고 다시 빌드합니다.

```python
FB_RELAY_URL = 'https://calc-feedback-relay.<계정>.workers.dev'
FB_TURNSTILE_SITEKEY = '<3번의 사이트 키>'
```

이 두 값은 Claude에게 알려 주시면 넣어서 PR로 올립니다. **토큰·비밀 키는 알려 주지 마세요.** 화면 코드에 들어가는 것은 주소와 공개용 사이트 키뿐입니다.

## 운영 팁
- 알림: 개별 의견마다 메일이 오지 않도록, 매일 저녁 8시(KST)에 **"📋 검토 현황" 이슈에 요약 댓글 1개**만 달립니다. 0건인 날은 알림이 없습니다. 요약 댓글은 상광 님 계정을 멘션하므로 메일이 옵니다. 접수함 저장소 오른쪽 위 **Watch → Participating and @mentions**로 두면 개별 접수 메일은 오지 않고 **요약 메일만** 받습니다.
- 요약을 바로 보고 싶으면 접수함 → Actions → "일일 검토 요약" → Run workflow
- 차단어 추가: `wrangler.toml`의 `BLOCK_WORDS`에 쉼표로 추가 후 `npx wrangler deploy`
- 횟수 제한 변경: `wrangler.toml`의 `simple = { limit = 3, period = 60 }` (period는 10 또는 60초만 가능)
- 피클 미니앱 화면은 출처가 달라 중계 서버를 쓰지 않습니다. 그 화면에서는 GitHub·복사 버튼만 보입니다.
