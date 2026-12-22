# 물류·관세 실무 계산기 (Logistics & Customs Calculator) 인수인계 가이드

- **버전**: v7.3 (2026-12-20 기준)
- **목표**: 실무용 물류·관세 계산기 + 가이드 웹 배포 (`https://Yeoni-SH.github.io` · AdSense 수익화 목표)
- **역할 분담**:
  - **Claude**: 계산기 코드 작성, 실무 로직 점검·분석, 기능 개선, 리팩터링
  - **Dodo (피클 비서)**: 웹(`poc-site/`) 신속 반영 및 GitHub Pages 관리, 주간 관세청 고시환율 자동 갱신(일요일 09:20), 일일 메인터넌스 점검, 피클 미니앱 동기화

---

## 1. 디렉토리 및 파일 구조

- `mini-apps/logistics-calc/index.html` (~1.85MB, 단일 HTML 앱)
  - 계산기 본체 (HTML + CSS + JS + 데이터 + KO/EN `I18N` 사전 내장)
  - **절대 웹 배포본(`poc-site/index.html`)을 직접 수정하지 말고, 반드시 이 원본 파일을 수정한 뒤 `build_poc.py`로 빌드할 것**
- `calc-guides/` (`01`~`13*.md` + `INDEX.md`)
  - 실무 가이드 13편 마크다운 원본 (HS 300품목 · 고시환율 1,337.88원 기준 최신화 완료)
- `poc-site/_build/build_poc.py`
  - `mini-apps/logistics-calc/index.html` + `calc-guides/*.md` → `poc-site/` 정적 웹 패키지 생성
  - 실행: `python3 poc-site/_build/build_poc.py`
  - 생성물: `poc-site/index.html`, `about.html`, `guides/*.html`, `robots.txt`, `sitemap.xml`, `og-cover.svg`

---

## 2. 현재 탭 구성 (9개 탭 · 1~7 요소 계산 → 8·9 종합 정산)

1. `1. 팔렛트` (Pallet) — 박스·팔렛트 적재, 3D/패턴 시뮬레이션, 2번 자동 반영
2. `2. 컨테이너` (Container) — 20FT/40FT/HQ/Reefer 보수적 Tare + ISO Max Gross 기준 적재, 8·9번 자동 연동. 까대기는 `수량 기준`/`최대 적재`(1대 만재 최대 박스 수 · 눕히기 가능/불가 · 6개 규격 비교) 전환, 중량 한도 우선 도달·도로 40톤 초과 시 하이라이트 안내
3. `3. 항공/LCL` (Air/LCL) — C/W vs LCL 운임 비교, 8·9번 선택 연동
4. `4. VGM` (VGM) — 40FT HQ Reefer 포함 중량 검증 (원가 비연동)
5. `5. 안전운임` (Trucking) — ① 기본 내륙 운임(2026.11 고시)과 ② 운송 부대비용(할증·투도어·대기료·기타) 분리, 라운드 운송 `↔` 화살표, 8·9번 자동 연동
6. `6. D&D` (D&D) — `수입 D&D` (반입지 터미널 선택 포함) / `수출 D&D` (반입규칙·선반입권 vs ODCY). **일레귤러 비용이므로 8·9번 원가 연동 제외**
7. `7. 원산지결정` (7. Origin) — 22개 협정 C/O 발급방식(기관/자율) · 적용 HS 버전(2007/2012/2017/2022) · CTC/SP/RVC/간편비율(%) · 공급사용 최소 자료 요청서 · 보완적 기준(직접운송/누적/미소) · 2026 vs 2027 실행세율(5,964건) · 8·9번 관세율 자동 연동 *(관세환급 UI는 별도 분야로 분리 예정이라 `display:none` 숨김 상태)*
8. `수입원가` (Import Cost) — 넘버링 제거 볼드 강조, `FOB`/`EXW`일 때만 컨테이너 운임 도우미 노출
9. `수출원가` (Export Price) — 넘버링 제거 볼드 강조, `CFR`~`DDP`일 때만 컨테이너 운임 도우미 노출

---

## 3. 수정 시 필수 지켜야 할 규칙

1. **KO / EN `I18N` 100% 대칭 유지**: 새 문구·버튼·옵션 추가 시 `I18N.ko`와 `I18N.en` 모두 같은 키로 추가.
2. **숫자 입력칸 규칙**: 천단위 콤마 입력칸은 반드시 `type="text" data-num="1"` 사용하고, 코드에서 값 주입 시 `setNumInput(id, val)` 호출 (`document` 이벤트 위임으로 동작).
3. **폰트 & 글자체 통일**: 전체 서체 `Pretendard` 단일 통일 (`tabular-nums` 유지), 폰트 크기는 5단계(`12 / 13 / 14.5 / 16 / 18px`, 배지 최소 `11px`) 준수. `10~11px` 극소 폰트 사용 금지.
4. **유의사항 행간**: `.notice` · `.mat-notice` · `.faq` 항목 사이 `<br><br>` 1칸 행간 유지.
5. **표기 통일 & 트리밍**: 불필요·혼선 구문 지속 정리, 간결한 개조식 유지, `390px` 모바일 뷰포트 가로 넘침/잘림 금지.
6. **원본 기준 주의**: `build_poc.py`는 `ROOT = '/workspace'` 경로를 기본으로 사용하므로 로컬/다른 환경에서 돌릴 때는 `ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))`로 일반화하면 어디서나 바로 빌드됩니다.
7. **기준일 · 갱신일 구분**: 가이드 기준일은 `2026-12-20` 고정(`calc-guides/*.md` 앞머리 `base_date`). 이후 내용을 고치면 `base_date`는 두고 `updated`만 수정일로 바꾼다. 빌드 시 `기준일 2026-12-20 · 갱신일 YYYY-MM-DD`로 따로 표시된다(`updated`가 기준일보다 늦을 때만).
8. **탭 이름 표기**: 1~7번 탭은 번호로, 마지막 두 탭은 번호 없이 `수입원가` / `수출원가`(EN `Import Cost` / `Export Price`)로 부른다. `8번`·`9번`·`Tab 8` 표기 금지.
9. **탭 간 연동 원칙**: ① 연동 체크가 켜져 있으면 값이 따라가고, 사용자가 그 칸을 직접 고치면 체크가 풀린다. ② 초기화는 `restoreAutoLinks()`로 연동까지 처음 상태로 되돌린다. ③ 본 운임 칸(`m_frt`/`e_frt`)은 항상 USD이며, 3번 LCL 운임과 컨테이너당 운임은 한쪽만 적용한다. ④ 내륙운송비는 `5번 1대 운임 × 2번 필요 대수`(`linkedInlandFreight()`)로 넘긴다. ⑤ `data-i18n-html` 요소의 정적 HTML은 `I18N.ko` 값과 똑같이 둔다(KO 첫 화면은 정적 HTML이 그대로 보인다).
