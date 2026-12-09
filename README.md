# 📡 경품 레이더 — 오늘 응모할 수 있는 경품 자동 수집

`https://yougyeom0-blip.github.io/giveaway-radar/`

여러 경품 정보 사이트를 **하루 다섯 번 자동으로 훑어**, 진행 중인 이벤트를 중복 없이 정리해
마감 임박순으로 보여 주는 공개 레이더입니다.
같은 브랜드의 쇼핑 사이트 [장바구니털이범](https://yougyeom0-blip.github.io/jangbaguni/)과 이어집니다.

## 무엇을 모으나

| 소스 | 가져오는 것 | 응모 링크 |
|---|---|---|
| [짤짤보드](https://zzalzzalboard.xyz/) | `/api/events` (robots 가 이 경로만 허용) — 주최·경품·기간·응모 방법 | 이벤트의 `applyUrl` (인스타·유튜브 게시물 등 실제 응모처) |
| [이벤트로](https://eventro.kr/) | 첫 화면에 심긴 `EVENTS` 배열 (인스타·유튜브 경품) | `out[]` 의 실제 응모 폼, 없으면 게시물 주소 |
| [프리티켓](https://freeticket.co.kr/) | 목록 카드의 경품·참여 자격·난이도·당첨 인원·마감 | 프리티켓 상세 페이지(응모는 그 안의 ‘공식 페이지에서 참여’) |
| [쌀먹냥](https://ssalmeok.net/) | 메인·`/today/` 목록 (공공기관 설문·퀴즈·투표) | 목록 줄의 ‘응모’ = 실제 폼 주소 |
| [줍줍노트](https://event.lalatap.kr/) | `ai.json` (사이트가 AI 용으로 공개) | `url` = 주최 기관 공식 응모 페이지 |
| [모아픽](https://moapick24.com/) | `llms-full.txt` 전체 이벤트 표 (주최·경품·인원·마감·대상·로그인 여부) | 모아픽 상세 페이지(응모하기) |
| [딸깍](https://ddalkak.work/) | `events.json` + 이벤트 페이지 | 이벤트 페이지가 가리키는 실제 응모 폼 |
| [한푼줍줍](https://hanpun.xyz/) | `rss.xml` | RSS 가 가리키는 실제 응모 링크 |
| [오늘역대가](https://yeokdaega.pages.dev/events/) | 이벤트 카드 (경품·조건·마감·발표) | 카드의 ‘신청하러 가기’ = 주최 공식 페이지 |
| [리워드랭크](https://rewardrank.co.kr/events) | 목록 + 상세 페이지 | 상세의 ‘공식 페이지에서 참여하기’ |
| [이벤트하우스](https://www.eventhouse.kr/site/) | 목록의 경품·기간·응모방법 (정보 보강 전용) | 없음 — 응모 링크가 로그인 필수라 정보만 병합 |
| [세이뷰](https://sayview.co.kr/campaigns) | 체험단 목록(`/campaigns`) + 상세의 접수 기간·모집 인원·방문 주소 | 세이뷰 캠페인 상세(신청은 로그인 후 그 화면에서) |
| [디너의여왕](https://dinnerqueen.net/taste) | 맛집·릴스·배송 체험단 목록(`/taste`) + 상세의 접수 기간·모집 인원·방문 위치 | 디너의여왕 캠페인 상세 |
| [위비티](https://www.wevity.com/) | 공모전·대외활동 목록 3쪽 + 상세의 접수 기간·총상금·응모 대상 | 위비티 공모전 상세 |
| [씽굿](https://www.thinkcontest.com/) | 공모전 목록 JSON(최근 4쪽) — 접수 기간·주최·상금·응모 대상 | 씽굿 공모전 상세 |
| [콘테스트코리아](https://www.contestkorea.com/) | 마감 임박순 공모전 목록 2쪽 + 상세의 시상내역·참가 대상 | 공모전 상세(응모는 주최사 공고로) |
| [올콘](https://www.all-con.co.kr/) | 진행 중 공모전 목록 6쪽 — 기간·주최·분류 | 올콘 공모전 상세 |

### 넣지 않은 곳과 이유

| 사이트 | 이유 |
|---|---|
| **슈퍼투데이(suto.co.kr)** | 푸터에 "게시물과 이벤트 정보·응모 링크·목록을 크롤러·수집 프로그램 등 자동화된 수단으로 수집하는 것을 허용하지 않습니다"라고 명시 |
| **트라이레픽(tryrepick.com)** | 이용약관 제4조: "회사의 사전 동의 없이 무단 복제, 배포, 크롤링, 자동화 수집, 재가공 … 금지" |
| **리뷰에브리띵(revieweverything.kr)** | 이용약관 제8조·운영정책 제2조: 사전 동의 없는 자동화 수단 접속·대량 수집 금지. robots 도 AI 크롤러를 막아 둠 |
| **체험모아(cheheum.com)** | 캠페인 목록이 검색 시 클라이언트 JS 가 비공개 API 를 호출해 그리는 구조라 공개 피드가 없고, 약관 제10조가 서비스의 크롤링·비정상 호출을 금지. Cloudflare 관리 규칙도 적용 |
| **모아득(moadeuk.com/giveaways)** | 이벤트하우스·이벤트스투데이 등 **이미 수집 중인 원본을 다시 모은 2차 집계**라 같은 이벤트만 늘고, 목록이 Next.js 스트림 페이로드로만 내려와 상세를 다시 받아야 함 |
| **리뷰노트(reviewnote.co.kr)** | robots.txt 가 `/campaigns/`·`/api/` 를 Disallow — 체험단 목록을 수집하지 않음 |
| **레뷰(revu.net)** | robots 는 허용하지만 목록이 Angular SPA + 로그인 토큰이 필요한 비공개 API 로만 그려져 공개 목록 경로가 없음 |
| **강남맛집(chehumgroup.com/gangnam)** | 캠페인 카드에 개별 상세 주소가 없어 응모 링크를 만들 수 없음 |

이벤트하우스는 목록이 공개돼 있지만 응모 주소(`fgo.php`)가 회원 로그인으로 넘어가므로
**공개 응모 링크를 만들 수 없습니다.** 그래서 다른 소스와 제목이 겹치는 건의
경품·당첨 인원·마감을 보강하는 데만 쓰고, 단독 건은 목록에 올리지 않습니다.

## 중복 처리

1. **응모 폼 ID / 최종 URL 정규화** — 네이버폼·구글폼·스모어·모아폼은 폼 ID 로,
   그 밖의 페이지는 추적 파라미터(`utm_*`, `fbclid` …)를 떼고 호스트+경로로 비교합니다.
2. **제목 정규화 유사도** — 주최 대괄호·괄호·기호·공통어(이벤트/응모/안내)를 지운 뒤
   한쪽 제목이 다른 쪽을 품고 있으면(≥45%) 또는 유사도 0.88 이상이면 같은 이벤트로 봅니다.
   애매한 구간(0.76~0.88)은 마감일±2일·주최가 맞을 때만 합칩니다.
3. 합쳐진 카드에는 **출처가 배지로 모두 표시**되고, 응모 링크는 원본에 가장 가까운 것을 씁니다
   (딸깍 → 리워드랭크 → 오늘역대가 → 한푼줍줍 → 짤짤보드 → 쌀먹냥 → 줍줍노트 → 이벤트로 →
   프리티켓 → 모아픽 → 세이뷰 → 디너의여왕 → 위비티 → 씽굿 → 콘테스트코리아 → 올콘 순). 같은 폼·같은 게시물(인스타 shortcode, 유튜브 영상 ID, X 상태 ID,
   네이버 블로그 글 번호)은 소스가 달라도 한 건으로 합칩니다.
   공모전은 제목이 같아도 주최가 다르고 마감이 3일 넘게 어긋나면 합치지 않습니다.

## 공모전과 체험단

* 체험단(`category: "trial"`)은 지역(시·도 / 시·군·구)과 체험 유형(방문형·배송형·기자단),
  모집 인원을 함께 싣고, 상단 **지역** 필터(경남·진주 등)와 맞물립니다.
* 공모전(`category: "contest"`)은 상단 **공모전** 필터로 모아 봅니다. 네이밍·슬로건·표어·아이디어·4행시처럼
  글을 써서 응모하는 건은 `tags`(`문구`·`아이디어`·`글쓰기`)를 달아 카드에 보라색 배지로 표시합니다.
* 체험단·공모전 상세 페이지에서 뽑은 값은 `tools/cache/*_detail.json` 에 남겨,
  다음 수집 때는 새로 올라온 건만 상세를 받습니다(같은 페이지를 반복 요청하지 않음).

## 파일

| 파일 | 역할 |
|---|---|
| `index.html` | 화면 골격 (히어로 요약 · 필터 4종 · 카드 목록) |
| `styles.css` | 디자인 (모바일 퍼스트, 종이색 바탕 + 야간 레이더 히어로) |
| `app.js` | 데이터 로드 · D-day · 필터/정렬/검색 · 전체/내 응모 내역/서브폰 1~5 탭 · 개별 응모 기록(localStorage) |
| `lock.js` | 입장 잠금(비밀번호 SHA-256 확인) · '선택받은 용사님 어서오세요' 환영 연출 |
| `events.json` | 공개용 이벤트 데이터 (빌드 산출물) |
| `applied.json` | 장부와 일치하는 건의 키 목록 (‘봇 응모됨’ 배지용, 선택 산출물) |
| `my_entries.json` | 장부에서 만든 공개용 ‘내 응모 내역’ (결과·발표일, 개인정보 없음) |
| `sub1_entries.json` ~ `sub5_entries.json` | 서브폰(다른 피클)이 각자 커밋하는 응모 내역 (같은 스키마, 파일이 없으면 탭 숨김) |
| `tools/fetch_external.py` | 외부 사이트 수집 → 중복 병합 → `events.json` |
| `tools/export_entries.py` | `경품응모_장부.csv` → `my_entries.json` (개인정보 제거) |
| `tools/refresh.sh` | 수집 + 커밋/푸시 한 번에 |
| `tools/curation.json` | `hidden` 에 넣은 문자열(제목·URL)은 목록에서 빠짐 |
| `.github/workflows/refresh.yml` | 매일 08·12·16·20·00시(KST) 자동 수집·커밋·푸시 |

## 입장 잠금

첫 방문에는 비밀번호를 입력해야 목록이 열립니다.

- 비교는 `crypto.subtle.digest('SHA-256', …)` 결과와 상수 해시로만 한다(공개 저장소이므로 평문은 두지 않음).
- 한 번 통과하면 `localStorage['radar.unlocked.v1']` 에 해시를 남겨, 같은 기기·브라우저에서는 다시 묻지 않는다.
- 통과 직후 '선택받은 용사님 어서오세요' 카드를 잠깐 띄우고, 재방문에는 상단 토스트로만 짧게 보여 준다.
- 잠금은 **화면을 가리는 장치**다. `events.json` 등 정적 파일 자체는 공개 주소로 남아 있으므로,
  이 잠금을 인증·접근제어로 쓰지 않는다(필요하면 파일을 비공개로 두거나 별도 서버가 필요).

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
  "region": "경남", "subregion": "진주", "trialType": "방문형",   // 체험단·지역 제한 건만
  "tags": ["문구", "아이디어"],                 // 글(문구·표어·4행시 등)로 응모하는 공모전
  "entryUrl": "https://form.naver.com/response/…", "entryLabel": "바로 응모",
  "sources": ["ddalkak", "moapick"], "sourceNames": ["딸깍", "모아픽"],
  "estMinutes": 3, "addedAt": "2026-12-06", "announcedAt": "2026-12-18", "agentForbidden": false
}
```

`condition` 은 `direct`(바로 참여) · `login` · `sns` · `identity` · `app` · `purchase` 중 하나이며,
여러 소스의 조건은 **보수적으로 합칩니다**(한 곳이라도 로그인이 필요하면 로그인 필요).
응모 자동화에서 쓸 때는 `condition == "direct"` 인 건만 골라 쓰면 됩니다.

`region`·`subregion`·`trialType` 은 **체험단·지역 제한·지자체 주최** 건에만 붙습니다
(전국 대상 일반 경품에는 붙지 않아 오탐이 없습니다).
시·도는 17개 시·도 이름으로, `subregion` 은 시·군·구 이름(진주·창원·강남 등)으로 들어가고,
배송형 체험단은 `region: "전국"`, `trialType: "배송형"` 이 됩니다.
화면에서는 **지역** 칩(전체 / 배송형·전국 / 시·도 17개)과 **시·군·구 입력칸**(예: `진주`)으로
걸러 볼 수 있고, 카드에는 `배송형` / `방문 · 경남 진주` 같은 배지가 붙습니다.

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
- 상단 **내 기록** 필터에서 `미응모만` / `응모 완료` 로 걸러 볼 수 있습니다.
- `경품응모_장부.csv` 와 폼 ID/URL·제목이 일치하는 건은 **봇 응모됨** 배지로 따로 표시되고,
  장부에 당첨 결과가 적혀 있으면 **당첨/미당첨** 배지가 함께 붙습니다.

## 내 응모 내역 (`my_entries.json`)

상단 탭의 **내 응모 내역**은 구글 시트 장부를 열지 않아도 되도록, `경품응모_장부.csv` 에서
공개해도 되는 값만 골라 만든 파일입니다. 마감이 지난 응모도 지워지지 않고 모두 남습니다.

```json
{
  "generatedAt": "2026-12-08T15:40:00+09:00", "today": "2026-12-08",
  "count": 218,
  "summary": {"total": 218, "won": 1, "lost": 1, "wait": 216, "withAnnounce": 44, "announcePassed": 5},
  "byKey": {"naverform:ABC123": {"result": "당첨", "announcedAt": "2026-12-18"}},
  "entries": [{
    "no": 218, "appliedAt": "2026-12-08", "platform": "네이버폼",
    "title": "…", "prize": "…", "deadline": "2026-12-13", "deadlineTime": "",
    "url": "https://form.naver.com/response/…",
    "result": "대기", "announcedAt": "2026-12-18",
    "note": "비고(개인정보 가림)",
    "keys": ["naverform:ABC123", "title:…"]
  }]
}
```

- `result` 는 `당첨` / `미당첨` / `대기` 세 가지입니다(장부 `당첨여부` 가 비어 있으면 `대기`).
- `announcedAt` 은 비고에 적힌 **발표일 표기만** 읽어 채웁니다(`12/18 발표`, `발표예정 12/9` 등).
  없으면 빈 문자열이고, 화면에는 ‘미정’ 으로 나옵니다.
- `byKey` 는 `events.json` 의 `key` 와 이어 주는 지도로, 전체 이벤트 카드에 당첨 결과와
  발표일을 붙이는 데 씁니다.

```bash
python3 tools/export_entries.py            # 장부 → my_entries.json
python3 tools/export_entries.py --dry-run  # 파일 없이 요약만
```

## 서브폰(다른 피클) 연동 규칙

서브폰(다른 피클 계정)의 응모 내역도 같은 레이더에서 보고 싶을 때, **계정마다 자기 파일 하나만** 커밋합니다.
메인 폰 장부(`my_entries.json`)와는 파일부터 분리되어 있어 서로 섞이지 않습니다.

| 파일 | 탭 이름 | 바로 여는 주소 | 쓰는 사람 |
|---|---|---|---|
| `sub1_entries.json` | 서브폰 1 | `…/#sub1` | 서브폰 1 피클 |
| `sub2_entries.json` | 서브폰 2 | `…/#sub2` | 서브폰 2 피클 |
| `sub3_entries.json` | 서브폰 3 | `…/#sub3` | 서브폰 3 피클 |
| `sub4_entries.json` | 서브폰 4 | `…/#sub4` | 서브폰 4 피클 |
| `sub5_entries.json` | 서브폰 5 | `…/#sub5` | 서브폰 5 피클 |

### 1) 절대 건드리지 말 것

다른 피클이 이 저장소에 커밋할 때 아래 파일은 **수정·삭제·덮어쓰기 금지**입니다.
화면·수집·입장 잠금이 모두 여기에 걸려 있습니다.

`index.html` · `app.js` · `styles.css` · `lock.js` · `sw.js` · `events.json` · `applied.json` · `my_entries.json` · `tools/`(그 안의 모든 파일·폴더)

### 2) 자기 파일만 수정

```bash
git pull --rebase origin main
# 자기 파일 하나만 고친다: sub1_entries.json (또는 sub2 ~ sub5)
git add sub1_entries.json
git commit -m "data: 서브폰 1 응모 내역 갱신"
git push origin main
```

- 남의 `subN_entries.json` 은 읽기만 합니다. 동시에 고치면 충돌이 납니다.
- 수집·화면 코드를 고쳐야 할 일이 있으면 직접 고치지 말고 메인 피클에게 요청합니다.

### 3) 파일 모양 (`my_entries.json` 과 완전히 동일)

```json
{
  "generatedAt": "2026-12-09T13:00:00+09:00",
  "today": "2026-12-09",
  "source": "서브폰 1 장부",
  "count": 2,
  "summary": {"total": 2, "won": 0, "lost": 0, "wait": 2, "withAnnounce": 1, "announcePassed": 0},
  "byKey": {"naverform:ABC123": {"result": "대기", "announcedAt": "2026-12-18"}},
  "entries": [{
    "no": 2, "appliedAt": "2026-12-09", "platform": "네이버폼",
    "title": "이벤트 이름", "prize": "경품", "deadline": "2026-12-13", "deadlineTime": "",
    "url": "https://form.naver.com/response/…",
    "result": "대기", "announcedAt": "2026-12-18",
    "note": "비고(개인정보 가린 내용)",
    "keys": ["naverform:ABC123", "title:…"]
  }]
}
```

- `entries` 는 배열이어야 하고, `result` 는 `당첨` / `미당첨` / `대기` 셋 중 하나입니다.
- `summary` 가 없어도 화면이 `entries` 를 직접 세어 요약을 채웁니다.
- **개인정보 절대 금지**: 이름·전화번호·이메일·주소·계정 아이디·주민번호는 넣지 않습니다. 이 저장소는 공개입니다.

### 4) 탭이 뜨는 조건

- 파일이 **없으면(404)** 그 서브폰 탭은 나오지 않습니다 — 빈 샘플 `{"entries":[]}` 을 만들어 두지 마세요.
- 파일이 있어도 `entries` 가 0건이면 탭을 숨깁니다(빈 탭 방지).
- 파일을 올리면 다음 방문부터 `서브폰 N` 탭과 건수 배지가 나타나고, `#sub1` ~ `#sub5` 주소로 바로 열 수 있습니다.
- 탭 안의 카드·요약·결과 필터·정렬은 ‘내 응모 내역’과 같은 화면을 그대로 씁니다.
- `sw.js` 가 `sub1~5_entries.json` 을 네트워크 우선으로 받아, 커밋 후 새로고침하면 최신 내용이 보입니다.

## 개인정보 원칙

이 사이트는 **누구나 볼 수 있는 공개 페이지**입니다.
수집 스크립트는 공개된 이벤트 정보(제목·경품·마감·조건·공개 응모 URL·출처)만 내보내며,
이름·연락처·이메일·주소는 넣지 않습니다.
`applied.json` 은 장부와 일치하는 이벤트의 **키 목록**만 담습니다(응모일·당첨 여부 등은 없음).
`my_entries.json` 은 응모일·경품·마감·결과·발표일만 담고, 이름·전화번호·이메일·주소·계정 아이디는
내보내기 단계에서 지웁니다(`tools/export_entries.py` 의 `scrub`). 그래도 개인정보가 남아 있으면
파일을 쓰지 않고 실패합니다.
공개를 원치 않으면 `--no-ledger` 로 실행하거나 파일을 지우면 배지가 사라집니다.

## 안내 문구

카드의 정보는 주최 기관이 공개한 내용을 정리한 것이고, 사정에 따라 조기 마감될 수 있습니다.
응모 전 주최 측의 개인정보 수집·이용 동의 내용을 확인하도록 푸터에 안내하고 있습니다.
