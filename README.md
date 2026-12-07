# 📡 경품 레이더 — 오늘 응모할 수 있는 경품 자동 수집

`https://yougyeom0-blip.github.io/giveaway-radar/`

여러 경품 정보 사이트를 **하루 다섯 번 자동으로 훑어**, 진행 중인 이벤트를 중복 없이 정리해
마감 임박순으로 보여 주는 공개 레이더입니다.
같은 브랜드의 쇼핑 사이트 [장바구니털이범](https://yougyeom0-blip.github.io/jangbaguni/)과 이어집니다.

## 무엇을 모으나

| 소스 | 가져오는 것 | 응모 링크 |
|---|---|---|
| [모아픽](https://moapick24.com/) | `llms-full.txt` 전체 이벤트 표 (주최·경품·인원·마감·대상·로그인 여부) | 모아픽 상세 페이지(응모하기) |
| [딸깍](https://ddalkak.work/) | `events.json` + 이벤트 페이지 | 이벤트 페이지가 가리키는 실제 응모 폼 |
| [한푼줍줍](https://hanpun.xyz/) | `rss.xml` | RSS 가 가리키는 실제 응모 링크 |
| [오늘역대가](https://yeokdaega.pages.dev/events/) | 이벤트 카드 (경품·조건·마감·발표) | 카드의 ‘신청하러 가기’ = 주최 공식 페이지 |
| [리워드랭크](https://rewardrank.co.kr/events) | 목록 + 상세 페이지 | 상세의 ‘공식 페이지에서 참여하기’ |
| [이벤트하우스](https://www.eventhouse.kr/site/) | 목록의 경품·기간·응모방법 (정보 보강 전용) | 없음 — 응모 링크가 로그인 필수라 정보만 병합 |

- **슈퍼투데이(suto.co.kr)는 넣지 않았습니다.** 푸터에 "게시물과 이벤트 정보·응모 링크·목록을
  크롤러·수집 프로그램 등 자동화된 수단으로 수집하거나 다른 서비스에 이용하는 것을 허용하지
  않습니다"라고 명시하고 있어, 자동 수집 소스에서 제외했습니다.
- 이벤트하우스는 목록이 공개돼 있지만 응모 주소(`fgo.php`)가 회원 로그인으로 넘어가므로
  **공개 응모 링크를 만들 수 없습니다.** 그래서 다른 소스와 제목이 겹치는 건의
  경품·당첨 인원·마감을 보강하는 데만 쓰고, 단독 건은 목록에 올리지 않습니다.

## 중복 처리

1. **응모 폼 ID / 최종 URL 정규화** — 네이버폼·구글폼·스모어·모아폼은 폼 ID 로,
   그 밖의 페이지는 추적 파라미터(`utm_*`, `fbclid` …)를 떼고 호스트+경로로 비교합니다.
2. **제목 정규화 유사도** — 주최 대괄호·괄호·기호·공통어(이벤트/응모/안내)를 지운 뒤
   한쪽 제목이 다른 쪽을 품고 있으면(≥45%) 또는 유사도 0.88 이상이면 같은 이벤트로 봅니다.
   애매한 구간(0.76~0.88)은 마감일±2일·주최가 맞을 때만 합칩니다.
3. 합쳐진 카드에는 **출처가 배지로 모두 표시**되고, 응모 링크는 원본에 가장 가까운 것을 씁니다
   (딸깍 → 리워드랭크 → 오늘역대가 → 한푼줍줍 → 모아픽 순).

## 파일

| 파일 | 역할 |
|---|---|
| `index.html` | 화면 골격 (히어로 요약 · 필터 4종 · 카드 목록) |
| `styles.css` | 디자인 (모바일 퍼스트, 종이색 바탕 + 야간 레이더 히어로) |
| `app.js` | 데이터 로드 · D-day · 필터/정렬/검색 · 개별 응모 기록(localStorage) |
| `events.json` | 공개용 이벤트 데이터 (빌드 산출물) |
| `applied.json` | 장부와 일치하는 건의 키 목록 (‘봇 응모됨’ 배지용, 선택 산출물) |
| `tools/fetch_external.py` | 외부 사이트 수집 → 중복 병합 → `events.json` |
| `tools/refresh.sh` | 수집 + 커밋/푸시 한 번에 |
| `tools/curation.json` | `hidden` 에 넣은 문자열(제목·URL)은 목록에서 빠짐 |
| `.github/workflows/refresh.yml` | 매일 08·12·16·20·00시(KST) 자동 수집·커밋·푸시 |

## 데이터 모양 (`events.json`)

```json
{
  "id": "9f3c1a2b7e",             // 응모 폼 키 기반 고정 ID (새로 수집해도 유지)
  "key": "naverform:ABC123",      // 중복 판정 키
  "title": "…", "host": "…",
  "category": "quiz", "categoryLabel": "퀴즈",
  "prize": "네이버페이 5,000원 (100명)", "prizes": [{"name": "…", "winners": 100}],
  "winners": 100,
  "deadline": "2026-12-10", "deadlineTime": "23:30",
  "condition": "direct", "conditionLabel": "바로 참여",
  "platform": "naver_form", "platformLabel": "네이버폼",
  "requires": {"login": false, "sns": false, "identity": false, "app": false, "captcha": false, "purchase": false},
  "eligibility": "누구나",
  "entryUrl": "https://form.naver.com/response/…", "entryLabel": "바로 응모",
  "sources": ["ddalkak", "moapick"], "sourceNames": ["딸깍", "모아픽"],
  "estMinutes": 3, "addedAt": "2026-12-06", "agentForbidden": false
}
```

`condition` 은 `direct`(바로 참여) · `login` · `sns` · `identity` · `app` · `purchase` 중 하나이며,
여러 소스의 조건은 **보수적으로 합칩니다**(한 곳이라도 로그인이 필요하면 로그인 필요).
응모 자동화에서 쓸 때는 `condition == "direct"` 인 건만 골라 쓰면 됩니다.

## 갱신 방법

```bash
python3 tools/fetch_external.py                  # 수집 → events.json
python3 tools/fetch_external.py --check          # 산출물 검증(빈 링크·HTML 태그·중복쌍)
python3 tools/fetch_external.py --only ddalkak   # 일부 소스만
python3 tools/fetch_external.py --no-page        # 상세 페이지 조회 생략(빠른 점검)
./tools/refresh.sh                               # 수집 + 커밋/푸시
```

GitHub Actions 가 매일 5회 같은 일을 합니다. 로컬 워크스페이스에서 장부와 대조하려면
`python3 tools/fetch_external.py`(기본값)로 실행하면 `applied.json` 이 갱신됩니다.

## 개별 응모 기록

- 카드의 **응모 완료** 버튼을 누르면 브라우저 `localStorage`(`radar.applied.v1`)에
  이벤트 ID 와 시각이 저장되고, 새로고침해도 유지됩니다.
- 상단 **내 기록** 필터에서 `미응모만` / `응모 완료` 로 걸러 볼 수 있고,
  히어로의 ‘N건 응모 완료’ 요약으로 전체 개수를 확인할 수 있습니다.
- `경품응모_장부.csv` 와 폼 ID/URL·제목이 일치하는 건은 **봇 응모됨** 배지로 따로 표시됩니다
  (내가 누른 표시와 별개).

## 개인정보 원칙

이 사이트는 **누구나 볼 수 있는 공개 페이지**입니다.
수집 스크립트는 공개된 이벤트 정보(제목·경품·마감·조건·공개 응모 URL·출처)만 내보내며,
이름·연락처·이메일·주소는 넣지 않습니다.
`applied.json` 은 장부와 일치하는 이벤트의 **키 목록**만 담습니다(응모일·당첨 여부 등은 없음).
공개를 원치 않으면 `--no-ledger` 로 실행하거나 파일을 지우면 배지가 사라집니다.

## 안내 문구

카드의 정보는 주최 기관이 공개한 내용을 정리한 것이고, 사정에 따라 조기 마감될 수 있습니다.
응모 전 주최 측의 개인정보 수집·이용 동의 내용을 확인하도록 푸터에 안내하고 있습니다.
