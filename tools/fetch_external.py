#!/usr/bin/env python3
"""경품 레이더 — 외부 경품 사이트 자동 수집기 → events.json

장부(경품응모_장부.csv)에 기대지 않고, 공개된 경품 정보 사이트들의 목록·피드·페이지를
직접 읽어 '진행 중' 이벤트를 모은다. 여러 사이트에 같은 이벤트가 올라오면
정규화한 응모 폼 ID / 최종 URL 과 제목 유사도로 하나로 병합하고,
출처는 배지로 함께 표시한다.

수집 소스
---------
  ddalkak     https://ddalkak.work/events.json      (이벤트 페이지에서 실제 응모 폼 URL 추출)
  rewardrank  https://rewardrank.co.kr/events       (상세 페이지의 '공식 페이지에서 참여하기')
  yeokdaega   https://yeokdaega.pages.dev/events/    (카드의 신청하러 가기 = 주최 공식 페이지)
  hanpun      https://hanpun.xyz/rss.xml            (RSS link = 실제 응모 링크)
  zzalzzal    https://zzalzzalboard.xyz/api/events   (robots 가 /api/events 만 허용, applyUrl 이 실제 응모 링크)
  ssalmeok    https://ssalmeok.net/ · /today/        (목록 줄의 응모 링크가 실제 폼 URL)
  lalatap     https://event.lalatap.kr/ai.json      (AI 용으로 공개한 JSON, url 이 실제 응모 링크)
  eventro     https://eventro.kr/                   (페이지에 심긴 EVENTS 배열, out[] 이 실제 응모 폼)
  freeticket  https://freeticket.co.kr/              (목록 카드의 경품·자격·마감, 응모는 프리티켓 상세 경유)
  moapick     https://moapick24.com/llms-full.txt   (전체 목록 표, 응모는 모아픽 상세 페이지 경유 — 2026-12부터 Cloudflare 차단)
  moadeuk     https://moadeuk.com/giveaways          (Next.js, sitemap 상세 페이지의 '응모하러 가기' = 실제 응모 링크)
  eventskr    https://events.kr/?page=N              (목록 16쪽 + 상세의 본문 링크가 실제 응모 링크)
  eventhouse  https://www.eventhouse.kr/site/       (정보 보강 전용 — 응모 링크는 로그인 필요)
  eungcheon   https://eungcheon.com/events.json     (첫 화면이 읽는 공개 목록, url 이 주최 공식 응모 링크)
  joopjoop    https://today-joopjoop-bsi.pages.dev/data/events.json (공개 목록 data, url 이 원문 응모 링크)
  bapdodi     https://event.bapdodi.cloud/          (목록 카드 data-* + /event/{id} 의 '공식 페이지에서 응모')
  myevent     https://www.myevent.kr/events         (진행 이벤트 목록 + 상세의 '참여하기' = 원문 응모 링크)
  oneulcheheomdan https://oneulcheheomdan.netlify.app/data.js (공개 데이터 파일 campaigns 배열)

체험단(공개 목록)
  sayview      https://sayview.co.kr/campaigns       (robots: /campaigns 공개, /api/ 금지 — 목록+상세만)
  dinnerqueen  https://dinnerqueen.net/taste         (맛집·릴스·배송 체험단 목록+상세)

공모전(공개 목록)
  wevity       https://www.wevity.com/?c=find&s=1&gub=1  (목록 + 상세의 접수기간·상금)
  thinkcontest https://www.thinkcontest.com/thinkgood/user/contest/  (공개 목록 JSON)
  contestkorea https://www.contestkorea.com/sub/list.php?int_gbn=1   (목록 + 상세의 시상내역)
  allcon       https://www.all-con.co.kr/list/contest/1  (공개 목록 JSON)

사용
----
  python3 tools/fetch_external.py                       # 오늘 기준, 사이트 폴더에 events.json
  python3 tools/fetch_external.py --all                 # 마감 지난 것도 포함(검수용)
  python3 tools/fetch_external.py --only ddalkak,hanpun # 일부 소스만
  python3 tools/fetch_external.py --no-page             # 상세 페이지 조회 생략(빠른 점검)
  python3 tools/fetch_external.py --check               # 산출물 검증 리포트만

원칙
----
* 공개 사이트용이므로 개인정보(이름·연락처·주소)는 절대 넣지 않는다.
* 응모 URL 은 '사이트가 공개한 실제 응모 링크'만 넣는다. 만들어내지 않는다.
* 슈퍼투데이(suto.co.kr)는 푸터에서 크롤러·수집 프로그램에 의한 수집을 명시적으로
  금지하고 있어 소스에서 제외한다(코드에 이유를 남겨 둔다).
* 트라이레픽(tryrepick.com)은 이용약관 제4조가 '회사의 사전 동의 없이 … 크롤링,
  자동화 수집'을 금지하고, 리뷰에브리띵(revieweverything.kr)은 약관 제8조·운영정책
  제2조가 사전 동의 없는 자동화 수집을 금지하므로 둘 다 소스에서 제외한다.
* 모아픽(moapick24.com)은 2026-12-12부터 Cloudflare 가 이 실행 환경을 403 으로 막아
  수집에 실패한다(브라우저로는 열림 — 국내 출발지). 되돌아오면 그대로 다시 돈다.
* 뽐뿌(ppomppu.co.kr) 이벤트게시판은 robots.txt 가 /zboard/ 를 허용하지만 서버가
  이 환경의 요청에 200 + 빈 본문(Content-Length: 0)만 돌려줘 수집할 수 없다
  (첫 요청 302 → pp_ck 쿠키 → 이후 빈 응답). 실제 브라우저로는 정상 열람된다.
* 슈퍼투데이(suto.co.kr)는 robots·푸터에서 수집을 금지하고 서버도 '접속 제한'으로
  403 을 주므로 소스로 넣지 않는다.
* 경품모아(mygiftmoa.com)는 Firebase(Firestore) 앱이라 공개 읽기는 되지만,
  담긴 것은 자체 미니게임(rvent)·브랜드 이벤트 2건뿐이라 외부 응모 목록 소스가 아니다.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import html
import http.cookiejar
import json
import os
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass, field
from datetime import date, datetime, timedelta, timezone
from difflib import SequenceMatcher
from pathlib import Path

TOOLS = Path(__file__).resolve().parent
SITE = TOOLS.parent
KST = timezone(timedelta(hours=9))
UA = "GiveawayRadar/2.0 (+https://yougyeom0-blip.github.io/giveaway-radar/)"

# 소스 정의 — 이름, 홈, 우선순위(작을수록 원본에 가깝다)
SOURCES = {
    "ddalkak":    {"name": "딸깍",        "home": "https://ddalkak.work/"},
    "rewardrank": {"name": "리워드랭크",  "home": "https://rewardrank.co.kr/events"},
    "yeokdaega":  {"name": "오늘역대가",  "home": "https://yeokdaega.pages.dev/events/"},
    "hanpun":     {"name": "한푼줍줍",    "home": "https://hanpun.xyz/"},
    "zzalzzal":   {"name": "짤짤보드",    "home": "https://zzalzzalboard.xyz/"},
    "ssalmeok":   {"name": "쌀먹냥",      "home": "https://ssalmeok.net/"},
    "lalatap":    {"name": "줍줍노트",    "home": "https://event.lalatap.kr/"},
    "eventro":    {"name": "이벤트로",    "home": "https://eventro.kr/"},
    "freeticket": {"name": "프리티켓",    "home": "https://freeticket.co.kr/"},
    "moapick":    {"name": "모아픽",      "home": "https://moapick24.com/"},
    "moadeuk":    {"name": "모아득",      "home": "https://moadeuk.com/giveaways"},
    "eventskr":   {"name": "이벤트코리아", "home": "https://events.kr/"},
    "eventhouse": {"name": "이벤트하우스", "home": "https://www.eventhouse.kr/site/"},
    "sayview":    {"name": "세이뷰",      "home": "https://sayview.co.kr/campaigns"},
    "dinnerqueen": {"name": "디너의여왕", "home": "https://dinnerqueen.net/taste"},
    "wevity":     {"name": "위비티",      "home": "https://www.wevity.com/"},
    "thinkcontest": {"name": "씽굿",     "home": "https://www.thinkcontest.com/"},
    "contestkorea": {"name": "콘테스트코리아", "home": "https://www.contestkorea.com/"},
    "allcon":     {"name": "올콘",       "home": "https://www.all-con.co.kr/"},
    "eungcheon":  {"name": "응모천국",    "home": "https://eungcheon.com/"},
    "joopjoop":   {"name": "줍줍판",      "home": "https://today-joopjoop-bsi.pages.dev/"},
    "bapdodi":    {"name": "이벤트모아",  "home": "https://event.bapdodi.cloud/"},
    "myevent":    {"name": "마이이벤트",  "home": "https://www.myevent.kr/"},
    "oneulcheheomdan": {"name": "오늘체험단", "home": "https://oneulcheheomdan.netlify.app/"},
}
# 응모 URL 을 그대로 쓸 수 있는 순서(원본 → 집계 사이트)
ENTRY_RANK = ["ddalkak", "rewardrank", "yeokdaega", "hanpun", "zzalzzal", "ssalmeok",
              "lalatap", "eventro", "freeticket", "moadeuk", "eventskr", "moapick", "eventhouse",
              "sayview", "dinnerqueen", "wevity", "thinkcontest", "contestkorea", "allcon",
              "eungcheon", "joopjoop", "bapdodi", "myevent", "oneulcheheomdan"]
# 집계 사이트 도메인 — 이 URL 은 '응모 폼'이 아니므로 중복 판정 키로 쓰지 않는다
AGGREGATOR_HOSTS = {
    "ddalkak.work", "rewardrank.co.kr", "yeokdaega.pages.dev", "hanpun.xyz",
    "moapick24.com", "eventhouse.kr", "suto.co.kr", "moadeuk.com", "events.kr",
    "zzalzzalboard.xyz", "ssalmeok.net", "event.lalatap.kr", "lalatap.kr",
    "eventro.kr", "freeticket.co.kr",
    "eungcheon.com", "myevent.kr", "oneulcheheomdan.netlify.app",
    "today-joopjoop-bsi.pages.dev", "event.bapdodi.cloud", "bapdodi.cloud",
}

CATEGORY_LABEL = {
    "survey": "설문", "quiz": "퀴즈", "vote": "투표", "comment": "댓글",
    "follow": "팔로우", "trial": "체험단", "apptech": "앱테크",
    "coupon": "쿠폰", "event": "참여", "contest": "공모전", "other": "기타",
}

# 문구·아이디어로 바로 응모할 수 있는 공모전 표시(제목·설명에서 찾는다)
CONTEST_TAG_RULES: tuple[tuple[str, re.Pattern], ...] = (
    ("문구", re.compile(r"네이밍|슬로건|표어|문구|카피|캐치프레이즈|브랜드명|명칭|이름\s*공모|제명|교명|애칭")),
    ("아이디어", re.compile(r"아이디어|제안\s*공모|정책\s*제안|기획\s*공모|네이밍\s*아이디어")),
    ("글쓰기", re.compile(r"4행시|사행시|삼행시|행시|시\s*공모|시나리오|수기|에세이|감상문|독후감|편지|소설|문학|글쓰기|스토리\s*공모")),
)

PLATFORM_LABEL = {
    "naver_form": "네이버폼",
    "google_form": "구글폼",
    "moaform": "모아폼",
    "smore": "스모어폼",
    "instagram": "인스타그램",
    "x": "X(트위터)",
    "youtube": "유튜브",
    "kakao": "카카오톡",
    "naver_blog": "네이버블로그",
    "facebook": "페이스북",
    "threads": "스레드",
    "own_site": "자체사이트",
    "unknown": "응모처 미확인",
}

FORM_RE = re.compile(
    r"https?://(?:"
    r"form\.naver\.com/response/[A-Za-z0-9]+"
    r"|forms\.gle/[A-Za-z0-9_-]+"
    r"|docs\.google\.com/forms/d/e/[A-Za-z0-9_-]+(?:/(?:viewform|formResponse))?"
    r"|docs\.google\.com/forms/d/[A-Za-z0-9_-]+"
    r"|smore\.im/form/[A-Za-z0-9]+"
    r"|(?:www\.)?moaform\.com/[^\"'<>\\ ]+"
    r")"
)
TRACK_PARAMS = {
    "utm_source", "utm_medium", "utm_campaign", "utm_content", "utm_term",
    "fbclid", "gclid", "igshid", "ref", "referer", "referrer", "naver_query",
    "t_ch", "f", "from", "_ga", "spm",
}


# ──────────────────────────────────────────────────────────────
# 기본 도구
# ──────────────────────────────────────────────────────────────
def http_get(url: str, timeout: float = 25, retries: int = 2, encoding: str | None = None) -> str:
    """공개 페이지 GET. 실패하면 마지막 예외를 올린다."""
    last: Exception | None = None
    for attempt in range(retries + 1):
        try:
            req = urllib.request.Request(url, headers={
                "User-Agent": UA,
                "Accept": "text/html,application/xhtml+xml,application/xml,application/json;q=0.9,*/*;q=0.8",
                "Accept-Language": "ko-KR,ko;q=0.9",
                "Accept-Encoding": "gzip, deflate",
            })
            with urllib.request.urlopen(req, timeout=timeout) as res:
                raw = res.read()
                if (res.headers.get("Content-Encoding") or "").lower() == "gzip":
                    import gzip
                    raw = gzip.decompress(raw)
                charset = encoding or res.headers.get_content_charset() or "utf-8"
                for enc in ([charset, "cp949", "utf-8"] if charset.lower().replace("_", "-") != "utf-8"
                            else ["utf-8", "cp949"]):
                    try:
                        return raw.decode(enc)
                    except (UnicodeDecodeError, LookupError):
                        continue
                return raw.decode("utf-8", "replace")
        except Exception as exc:  # noqa: BLE001
            last = exc
            if attempt < retries:
                time.sleep(1.2 * (attempt + 1))
    raise RuntimeError(f"GET 실패 {url}: {last}")


class NoRedirect(urllib.request.HTTPRedirectHandler):
    """302를 따라가지 않고 Location 헤더를 직접 확인하기 위한 핸들러."""

    def redirect_request(self, req, fp, code, msg, headers, newurl):  # noqa: D401
        return None


def resolve_redirect(url: str, base: str = "https://ssalmeok.net", hops: int = 3) -> str:
    """'/go/<slug>' 같은 상대 링크를 절대 주소로 바꾸고 302 목적지까지 따라간다.

    쌀먹냥 등 모음 사이트의 응모 링크가 내부 리다이렉트('/go/…')로 바뀌어
    원래 폼 주소가 사라지는 경우가 있어, Location 헤더를 따라 실제 폼 URL을 얻는다.
    실패하면 절대 주소로만 바꿔 돌려준다.
    """
    if not url:
        return url
    if url.startswith("/"):
        url = base.rstrip("/") + url
    if not re.match(r"^https?://", url):
        return url
    target = url
    for _ in range(hops):
        try:
            req = urllib.request.Request(target, headers={"User-Agent": UA}, method="HEAD")
            opener = urllib.request.build_opener(NoRedirect)
            with opener.open(req, timeout=10) as res:  # 200이면 더 갈 곳 없음
                return target
        except urllib.error.HTTPError as exc:
            loc = exc.headers.get("Location") if exc.headers else None
            if exc.code in (301, 302, 303, 307, 308) and loc:
                target = urllib.parse.urljoin(target, loc)
                continue
            return target
        except Exception:  # noqa: BLE001
            return target
    return target


def tidy_prize(s: str) -> str:
    """'1 만원권 ( 추첨 170 명 )' 같은 표기 정리."""
    s = s or ""
    s = re.sub(r"([(\[])\s+", r"\1", s)
    s = re.sub(r"\s+([,.)\]])", r"\1", s)
    s = re.sub(r"(\d)\s*,\s*(\d{3})", r"\1,\2", s)
    s = re.sub(r"(\d)\s+(만|천)\s*원", r"\1\2원", s)
    s = re.sub(r"(\d)\s+(명|개|원|만원|천원|차)", r"\1\2", s)
    s = re.sub(r"(\d)\s*~", r"\1~", s)
    return re.sub(r"\s{2,}", " ", s).strip()


def clean_text(s: str, limit: int = 300) -> str:
    """HTML 태그·엔티티·중복 공백 정리."""
    if not s:
        return ""
    s = html.unescape(str(s))
    s = re.sub(r"<[^>]{0,200}>", " ", s)
    s = s.replace("\u200b", "").replace("\xa0", " ")
    s = re.sub(r"\s+", " ", s).strip()
    s = re.sub(r"^(경품|참여|마감|주최|대상|당첨\s*선물|당첨|상품|경품내역)\s*[:：]\s*", "", s)
    if len(s) > limit:
        s = s[:limit].rstrip() + "…"
    return s


def parse_date(raw: str, today: date) -> tuple[str | None, str]:
    """여러 표기를 (YYYY-MM-DD, HH:MM) 으로. 못 읽으면 (None, '')."""
    if not raw:
        return None, ""
    s = str(raw)
    m = re.search(r"(\d{4})[-./](\d{1,2})[-./](\d{1,2})", s)
    if m:
        y, mo, d = int(m.group(1)), int(m.group(2)), int(m.group(3))
    else:
        m2 = re.search(r"(\d{1,2})\s*월\s*(\d{1,2})\s*일", s)
        if m2:
            y, mo, d = today.year, int(m2.group(1)), int(m2.group(2))
            # 12월에 1월 마감이 적힌 경우 등은 다음 해로
            try:
                if date(y, mo, d) < today - timedelta(days=150):
                    y += 1
            except ValueError:
                return None, ""
        else:
            return None, ""
    try:
        day = date(y, mo, d)
    except ValueError:
        return None, ""
    tm = ""
    tail = s[m.end():] if m else (s[m2.end():] if m2 else "")
    t = re.search(r"(\d{1,2})\s*[:시]\s*(\d{2})?\s*분?\s*(?:까지)?", tail)
    if t:
        hh, mi = int(t.group(1)), int(t.group(2) or 0)
        if hh == 24:
            hh, mi = 23, 59
        if 0 <= hh < 24 and 0 <= mi < 60:
            tm = f"{hh:02d}:{mi:02d}"
    return day.isoformat(), tm


def winners_of(text: str) -> int | None:
    nums = [int(n.replace(",", "")) for n in re.findall(r"([0-9][0-9,]{0,8})\s*명", text or "")]
    nums = [n for n in nums if 0 < n <= 2_000_000]
    return max(nums) if nums else None


def url_key(url: str) -> str | None:
    """같은 응모 폼인지 판단하는 키. 집계 사이트 URL 이면 None."""
    if not url or not re.match(r"^https?://", url):
        return None
    p = urllib.parse.urlparse(url)
    host = p.netloc.lower()
    if host.startswith("www."):
        host = host[4:]
    if host in AGGREGATOR_HOSTS:
        return None
    path = p.path or "/"
    if host == "form.naver.com":
        m = re.search(r"/response/([A-Za-z0-9]+)", path)
        if m:
            return "naverform:" + m.group(1)
    if host == "forms.gle":
        m = re.match(r"/([A-Za-z0-9_-]+)", path)
        if m:
            return "gshort:" + m.group(1)
    if host in {"docs.google.com"}:
        m = re.search(r"/forms/d/e/([A-Za-z0-9_-]+)", path) or re.search(r"/forms/d/([A-Za-z0-9_-]+)", path)
        if m:
            return "gform:" + m.group(1)
    if host == "smore.im":
        m = re.search(r"/form/([A-Za-z0-9]+)", path)
        if m:
            return "smore:" + m.group(1)
    if host.endswith("moaform.com"):
        return "moaform:" + path.strip("/").split("/")[0]
    if host in {"instagram.com"}:
        m = re.search(r"/(?:p|reel)/([A-Za-z0-9_-]+)", path)
        if m:
            return "insta:" + m.group(1)
    if host in {"youtube.com", "m.youtube.com"}:
        m = (re.search(r"[?&]v=([A-Za-z0-9_-]{6,})", p.query)
             or re.search(r"/(?:shorts|live|embed)/([A-Za-z0-9_-]{6,})", path))
        if m:
            return "yt:" + m.group(1)
    if host == "youtu.be":
        m = re.match(r"/([A-Za-z0-9_-]{6,})", path)
        if m:
            return "yt:" + m.group(1)
    if host in {"x.com", "twitter.com"}:
        m = re.search(r"/status/(\d+)", path)
        if m:
            return "x:" + m.group(1)
    if host == "blog.naver.com":
        m = re.match(r"/([A-Za-z0-9_-]+)/(\d{6,})", path)
        if m:
            return "nblog:" + m.group(1) + "/" + m.group(2)
    if host.endswith("tistory.com"):
        m = re.match(r"/(\d+)", path)
        if m:
            return f"tistory:{host}/{m.group(1)}"
    # 일반 페이지: 추적 파라미터만 떼고 경로·식별 파라미터는 유지
    q = [(k, v) for k, vs in urllib.parse.parse_qs(p.query, keep_blank_values=True).items()
         for k in [k] if k.lower() not in TRACK_PARAMS for v in vs]
    q.sort()
    qs = urllib.parse.urlencode(q, doseq=True) if q else ""
    return f"url:{host}{path}" + (f"?{qs}" if qs else "")


# ──────────────────────────────────────────────────────────────
# 지역(시·도 / 시·군·구) 판별 — 체험단·지역 제한 이벤트용
# ──────────────────────────────────────────────────────────────
SIDO_ALIASES: dict[str, tuple[str, ...]] = {
    "서울": ("서울특별시", "서울"),
    "부산": ("부산광역시", "부산"),
    "대구": ("대구광역시", "대구"),
    "인천": ("인천광역시", "인천"),
    "광주": ("광주광역시", "광주"),
    "대전": ("대전광역시", "대전"),
    "울산": ("울산광역시", "울산"),
    "세종": ("세종특별자치시", "세종"),
    "경기": ("경기도", "경기"),
    "강원": ("강원특별자치도", "강원도", "강원"),
    "충북": ("충청북도", "충북"),
    "충남": ("충청남도", "충남"),
    "전북": ("전북특별자치도", "전라북도", "전북"),
    "전남": ("전라남도", "전남"),
    "경북": ("경상북도", "경북"),
    "경남": ("경상남도", "경남"),
    "제주": ("제주특별자치도", "제주도", "제주"),
}

# 시·도별 시·군·구(많이 올라오는 곳 위주). 괄호 안은 표시용 기본 이름.
SUBREGIONS: dict[str, tuple[str, ...]] = {
    "서울": ("종로", "중", "용산", "성동", "광진", "동대문", "중랑", "성북", "강북", "도봉",
             "노원", "은평", "서대문", "마포", "양천", "강서", "구로", "금천", "영등포",
             "동작", "관악", "서초", "강남", "송파", "강동"),
    "부산": ("중", "서", "동", "영도", "부산진", "동래", "남", "북", "해운대", "사하", "금정",
             "강서", "연제", "수영", "사상", "기장"),
    "대구": ("중", "동", "서", "남", "북", "수성", "달서", "달성", "군위"),
    "인천": ("중", "동", "미추홀", "연수", "남동", "부평", "계양", "서", "강화", "옹진"),
    "광주": ("동", "서", "남", "북", "광산"),
    "대전": ("동", "중", "서", "유성", "대덕"),
    "울산": ("중", "남", "동", "북", "울주"),
    "경기": ("수원", "성남", "고양", "용인", "부천", "안산", "안양", "남양주", "화성", "평택",
             "의정부", "시흥", "파주", "김포", "광명", "군포", "하남", "오산", "이천", "안성",
             "구리", "포천", "양주", "동두천", "과천", "여주", "광주", "가평", "양평", "연천"),
    "강원": ("춘천", "원주", "강릉", "동해", "태백", "속초", "삼척", "홍천", "횡성", "영월", "평창",
             "정선", "철원", "화천", "양구", "인제", "고성", "양양"),
    "충북": ("청주", "충주", "제천", "보은", "옥천", "영동", "증평", "진천", "괴산", "음성", "단양"),
    "충남": ("천안", "공주", "보령", "아산", "서산", "논산", "계룡", "당진", "금산", "부여", "서천",
             "청양", "홍성", "예산", "태안"),
    "전북": ("전주", "군산", "익산", "정읍", "남원", "김제", "완주", "진안", "무주", "장수", "임실",
             "순창", "고창", "부안"),
    "전남": ("목포", "여수", "순천", "나주", "광양", "담양", "곡성", "구례", "고흥", "보성", "화순",
             "장흥", "강진", "해남", "영암", "무안", "함평", "영광", "장성", "완도", "진도", "신안"),
    "경북": ("포항", "경주", "김천", "안동", "구미", "영주", "영천", "상주", "문경", "경산", "의성",
             "청송", "영양", "영덕", "청도", "고령", "성주", "칠곡", "예천", "봉화", "울진", "울릉"),
    "경남": ("창원", "진주", "통영", "사천", "김해", "밀양", "거제", "양산", "의령", "함안", "창녕",
             "고성", "남해", "하동", "산청", "함양", "거창", "합천", "진해"),
    "제주": ("제주", "서귀포"),
}

# 시·도 이름과 시·군·구 형식이 같은 곳(중·동·서·남·북·고성·광주 등)은 껍데기 제외
_SUB_AMBIGUOUS = {"중", "동", "서", "남", "북", "고성", "광주", "제주"}
TRIAL_SHIP_RE = re.compile(r"배송형|택배형|온라인\s*체험|배송\s*체험|비대면|집에서\s*체험|포장형")
TRIAL_VISIT_RE = re.compile(r"방문형|방문\s*체험|매장\s*방문|지점\s*방문|오프라인\s*체험")
TRIAL_PRESS_RE = re.compile(r"기자단")
REGION_LIMIT_RE = re.compile(
    r"거주|거주자|주민|시민|도민|지역\s*한정|지역민|재학|소재|지역\s*(?:및|과|외)?\s*제외|지역만")
# 지자체·공공기관이 주최하는 건은 그 지역 이벤트로 본다(대상은 전국이어도 지역을 붙여 준다)
LOCAL_HOST_RE = re.compile(
    r"(?:특별시|광역시|특별자치시|특별자치도|도|시|군|구|시청|군청|구청|시의회|도의회|교육청|공단|재단|"
    r"문화원|복지관|수자원|농협|수협|지역본부|지사)$")
TOKEN_TAIL = (r"(?:특별시|광역시|특별자치시|특별자치도|도청|시청|군청|구청|도의회|시의회|군의회|"
              r"교육청|재단|공단|문화원|복지관)?")


def _tok_re(name: str) -> re.Pattern:
    return re.compile(rf"(?<![가-힣]){re.escape(name)}{TOKEN_TAIL}(?![가-힣])")


def _compile_region_patterns():
    sido: dict[str, list[re.Pattern]] = {
        canon: [re.compile(rf"(?<![가-힣]){re.escape(a)}{TOKEN_TAIL}(?![가-힣])") for a in aliases]
        for canon, aliases in SIDO_ALIASES.items()
    }
    sub: dict[str, list[tuple[str, list[tuple[int, re.Pattern]]]]] = {}
    for canon, names in SUBREGIONS.items():
        sub[canon] = []
        for n in names:
            pats = []
            for rank, suf in ((3, "시"), (3, "군"), (2, "구"), (1, "")):
                pats.append((rank, re.compile(rf"(?<![가-힣]){re.escape(n + suf)}{TOKEN_TAIL}(?![가-힣])")))
            sub[canon].append((n, pats))
    return sido, sub


_SIDO_PAT, _SUB_PAT = _compile_region_patterns()


def detect_region(*texts: str) -> tuple[str, str, str]:
    """문구에서 (시·도, 시·군·구, 체험 유형) 을 뽑는다. 없으면 빈 문자열."""
    blob = " ".join(t for t in texts if t)
    if not blob:
        return "", "", ""
    blob = re.sub(r"\s+", " ", blob)

    ttype = ""
    if TRIAL_SHIP_RE.search(blob):
        ttype = "배송형"
    elif TRIAL_VISIT_RE.search(blob):
        ttype = "방문형"
    elif TRIAL_PRESS_RE.search(blob):
        ttype = "기자단"

    region = ""
    for canon, pats in _SIDO_PAT.items():
        if any(p.search(blob) for p in pats):
            region = canon
            break

    # 시·군·구: 시·도가 먼저 잡혔으면 그 안에서, 아니면 전체에서. 접미사 있는 표기를 우선.
    found: list[tuple[int, int, str, str]] = []
    order = [region] if region else list(_SUB_PAT)
    for canon in order:
        for name, pats in _SUB_PAT.get(canon, ()):
            for rank, pat in pats:
                if pat.search(blob):
                    found.append((rank, len(name), canon, name))
                    break
    if found:
        found.sort(key=lambda x: (-x[0], -x[1]))
        _, _, parent, sub = found[0]
        region = region or parent
        return region, sub, ttype
    return region, "", ttype


def apply_region(rec: "Rec") -> None:
    """체험단·지역 제한·지자체 주최 이벤트에만 지역을 붙인다(전국 일반 이벤트 오탐 방지)."""
    blob = " ".join([rec.eligibility or "", rec.title or "", rec.note or "",
                     " ".join(p.get("name", "") for p in rec.prizes)])
    if not blob.strip():
        return
    is_trial = rec.category == "trial"
    local = bool((rec.host or "") and LOCAL_HOST_RE.search(rec.host.strip()))
    if not (is_trial or local or REGION_LIMIT_RE.search(blob)):
        return
    region, sub, ttype = detect_region(blob)
    if (not region) and local:
        region, sub, ttype2 = detect_region(rec.host or "")
        ttype = ttype or ttype2
    if is_trial:
        rec.trial_type = ttype or rec.trial_type
    if not region and is_trial and rec.trial_type == "배송형":
        region = "전국"
    rec.region = region
    rec.subregion = sub


def form_url_in(page_html: str) -> str | None:
    """이벤트 페이지 HTML 안에서 실제 응모 폼 URL 을 찾는다."""
    best = None
    for m in FORM_RE.finditer(page_html):
        u = m.group(0).replace("\\/", "/").replace("&amp;", "&")
        if url_key(u):
            if "moaform" in u or "naver" in u or "google" in u or "smore" in u:
                return u
            best = best or u
    return best


PRIZE_TAIL_RE = re.compile(
    r"\s*[—–\-·|:：]\s*(?=[^—–\-·|:：]{0,40}?(?:\d[\d,]*\s*명|\d[\d,]*\s*원|추첨|경품|상품권|쿠폰|기프티콘|기프트카드))")


PRIZE_WORDS_RE = re.compile(
    r"\d[\d,]*\s*명|\d[\d,]*\s*원|추첨|당첨|경품|상품권|상품|금액권|교환권|이용권|입장권|쿠폰|기프티콘|기프트카드|증정")


META_TAIL_RE = re.compile(
    r"(?:\s+(?:관리자|작성자|담당부서|조회\s*수?|작성일|등록일|댓글\s*\d+)\b.*$)"
    r"|(?:\s+NEW\s*새글.*$)|(?:\s+NEW\s*$)|(?:\s{2,}.*$)")
DATE_META_RE = re.compile(r"\s*\d{4}[-.]\d{2}[-.]\d{2}\s+\d{1,2}:\d{2}.*$|\s*\d{4}\.\d{2}\.\d{2}\s*$")


def core_title(title: str) -> str:
    """제목 뒤에 붙은 경품 홍보 꼬리('— 커피 쿠폰 1,500명')를 떼어낸 본문."""
    t = html.unescape(title or "").strip()
    t = DATE_META_RE.sub("", t)
    t = META_TAIL_RE.sub("", t)
    parts = re.split(r"\s+[—–]\s+", t)
    if len(parts) > 1 and PRIZE_WORDS_RE.search(parts[-1]) and len(parts[0]) >= 6:
        t = " — ".join(parts[:-1]) if len(parts) > 2 else parts[0]
    m = PRIZE_TAIL_RE.search(t)
    if m and m.start() > 6:
        t = t[:m.start()]
    return t.strip()


def title_key(title: str) -> str:
    """제목 비교용 정규화 문자열."""
    t = html.unescape(core_title(title)).lower()
    t = re.sub(r"<[^>]{0,100}>", " ", t)
    t = re.sub(r"\[[^\]]{1,40}\]", " ", t)
    t = re.sub(r"[「『][^」』]{1,40}[」』]", " ", t)
    t = re.sub(r"[（(][^)）]{0,40}[)）]", " ", t)
    t = re.sub(r"[^0-9a-z가-힣]+", "", t)
    t = re.sub(r"^(20)?2[0-9]년?", "", t)
    t = re.sub(r"(20)?2[0-9]년", "", t)
    for w in ("이벤트", "응모", "참여", "공지", "안내", "공모전", "콘테스트", "공모", "event"):
        t = t.replace(w, "")
    return t


def trigrams(s: str) -> set[str]:
    if len(s) < 3:
        return {s} if s else set()
    return {s[i:i + 3] for i in range(len(s) - 2)}


def detect_platform(url: str, title: str = "", text: str = "") -> str:
    """응모처 판별 — URL 우선, 없으면 제목·조건 문구."""
    aggregator = False
    if url:
        p = urllib.parse.urlparse(url)
        host = p.netloc.lower()
        if host.startswith("www."):
            host = host[4:]
        if host in AGGREGATOR_HOSTS:
            # 집계 사이트 주소는 '응모처'가 아니다 — 본문 단서로만 판단한다
            aggregator = True
        mapping = [
            ("form.naver.com", "naver_form"),
            ("docs.google.com", "google_form"),
            ("forms.gle", "google_form"),
            ("moaform.com", "moaform"),
            ("smore.im", "smore"),
            ("instagram.com", "instagram"),
            ("x.com", "x"),
            ("twitter.com", "x"),
            ("youtube.com", "youtube"),
            ("youtu.be", "youtube"),
            ("pf.kakao.com", "kakao"),
            ("open.kakao.com", "kakao"),
            ("kakaotalk.com", "kakao"),
            ("talk.kakao.com", "kakao"),
            ("blog.naver.com", "naver_blog"),
            ("facebook.com", "facebook"),
            ("threads.net", "threads"),
        ]
        if not aggregator:
            for frag, key in mapping:
                if host == frag or host.endswith("." + frag):
                    return key
            # URL 로는 못 가릴 때: 공공 사이트·기관 홈페이지 = 자체사이트
            if re.search(r"\.(go\.kr|or\.kr|ac\.kr|re\.kr|kr)$", host) or host:
                return "own_site"
    blob = f"{title} {text}"
    if re.search(r"인스타(그램)?|instagram", blob, re.I):
        return "instagram"
    if re.search(r"유튜브|youtube", blob, re.I):
        return "youtube"
    if re.search(r"(트위터|X\(구 트위터\)|twitter)", blob, re.I):
        return "x"
    if re.search(r"카카오(톡)?\s*채널|카카오톡", blob):
        return "kakao"
    if aggregator:
        return "unknown"
    if re.search(r"네이버\s*폼|네이버폼", blob):
        return "naver_form"
    if re.search(r"구글\s*폼|구글폼", blob):
        return "google_form"
    if url and not aggregator:
        return "own_site"
    return "unknown"


def condition_of(req: dict) -> tuple[str, str]:
    """참여 조건 요약 (키, 라벨). 위험한 순서대로."""
    if req.get("purchase"):
        return "purchase", "구매 필요"
    if req.get("identity"):
        return "identity", "본인인증 필요"
    if req.get("app"):
        return "app", "앱 설치 필요"
    if req.get("sns"):
        return "sns", "SNS·팔로우 필요"
    if req.get("login"):
        return "login", "로그인 필요"
    return "direct", "바로 참여"


def merge_requires(a: dict, b: dict) -> dict:
    keys = ("login", "sns", "identity", "app", "captcha", "purchase")
    return {k: bool(a.get(k)) or bool(b.get(k)) for k in keys}


def infer_requires(text: str, platform: str = "") -> dict:
    """문구에서 참여 조건 추론."""
    t = text or ""
    req = {"login": False, "sns": False, "identity": False, "app": False,
           "captcha": False, "purchase": False}
    if re.search(r"로그인", t) or platform in {"naver_form", "kakao"}:
        req["login"] = platform in {"naver_form", "kakao"}
    if platform == "naver_form":
        req["login"] = True  # 네이버폼 응모는 네이버 로그인이 필요하다
    if re.search(r"팔로우|구독|SNS|인스타|유튜브|트위터|리포스트|리그램|태그", t):
        req["sns"] = True
    if platform in {"instagram", "youtube", "x", "facebook", "threads"}:
        req["sns"] = True
    if re.search(r"본인인증|간편인증|PASS|공동인증서|휴대폰\s*인증", t):
        req["identity"] = True
    if re.search(r"앱\s*(설치|다운로드)|어플\s*(설치|다운로드)", t):
        req["app"] = True
    if re.search(r"구매|결제|고향사랑기부|유료", t):
        req["purchase"] = True
    return req


# ──────────────────────────────────────────────────────────────
# 레코드
# ──────────────────────────────────────────────────────────────
@dataclass
class Rec:
    source: str
    title: str
    entry_url: str | None = None
    host: str = ""
    category: str = "other"
    deadline: str | None = None
    deadline_time: str = ""
    prizes: list[dict] = field(default_factory=list)
    winners: int | None = None
    requires: dict = field(default_factory=lambda: {
        "login": False, "sns": False, "identity": False, "app": False,
        "captcha": False, "purchase": False})
    eligibility: str = ""
    est_minutes: int | None = None
    added_at: str | None = None
    source_url: str = ""
    source_id: str = ""
    agent_forbidden: bool = False
    note: str = ""
    platform_hint: str = ""
    region: str = ""
    subregion: str = ""
    trial_type: str = ""
    announced_at: str = ""  # 당첨자 발표일(원본이 알려 준 경우만)
    tags: list[str] = field(default_factory=list)  # 공모전 성격 태그(문구·아이디어·글쓰기 등)

    def prize_text(self) -> str:
        parts = []
        for p in self.prizes:
            name = tidy_prize(clean_text(p.get("name", ""), 100))
            w = p.get("winners")
            if not name:
                continue
            has_count = bool(re.search(r"\d[\d,]*\s*명", name))
            parts.append(f"{name} ({w}명)" if w and not has_count else name)
        if parts:
            text = " / ".join(parts[:3])
            if len(parts) > 3:
                text += f" 외 {len(parts) - 3}종"
            return text
        return ""

    def key(self) -> str | None:
        k = url_key(self.entry_url or "")
        if k:
            return k
        return None


# ──────────────────────────────────────────────────────────────
# 소스별 수집기
# ──────────────────────────────────────────────────────────────
def src_ddalkak(today: date, fetch_pages: bool) -> list[Rec]:
    data = json.loads(http_get("https://ddalkak.work/events.json"))
    events = data.get("events", [])
    out: list[Rec] = []

    def one(e: dict) -> Rec | None:
        deadline, dtime = parse_date(e.get("endsAt", ""), today)
        if not deadline:
            return None
        entry = None
        if fetch_pages and e.get("page"):
            try:
                entry = form_url_in(http_get(e["page"], timeout=20))
            except Exception:
                entry = None
        req = e.get("requires") or {}
        rec = Rec(
            source="ddalkak",
            title=clean_text(e.get("title", ""), 160),
            entry_url=entry,
            host=clean_text((e.get("host") or {}).get("name", ""), 60),
            category=e.get("entryType") or "other",
            deadline=deadline,
            deadline_time=e.get("endsAtTime") or dtime,
            prizes=[{"name": clean_text(p.get("name", ""), 90), "winners": p.get("winners")}
                    for p in (e.get("prizes") or [])],
            winners=e.get("totalWinners") or winners_of(
                " ".join(p.get("name", "") for p in (e.get("prizes") or []))),
            requires={
                "login": bool(req.get("login")),
                "sns": bool(req.get("snsAccount")),
                "identity": bool(req.get("identityVerification")),
                "app": bool(req.get("appInstall")),
                "captcha": bool(req.get("captcha")),
                "purchase": False,
            },
            eligibility=clean_text(e.get("eligibility") or "", 80),
            est_minutes=e.get("estMinutes"),
            added_at=e.get("addedAt"),
            source_url=e.get("page", ""),
            source_id=e.get("id", ""),
            agent_forbidden=(e.get("agentPolicy") == "forbidden"),
        )
        if not rec.title:
            return None
        return rec

    with ThreadPoolExecutor(max_workers=8) as ex:
        for rec in ex.map(one, events):
            if rec:
                out.append(rec)
    return out


def src_hanpun(today: date, fetch_pages: bool) -> list[Rec]:
    xml = http_get("https://hanpun.xyz/rss.xml")
    items = re.findall(r"<item>(.*?)</item>", xml, re.S)
    out: list[Rec] = []
    cat_map = {"퀴즈": "quiz", "설문": "survey", "투표": "vote", "댓글": "comment",
               "체험단": "trial", "앱테크": "apptech", "팔로우": "follow"}
    for it in items:
        title = clean_text(re.search(r"<title>(.*?)</title>", it, re.S).group(1), 160) \
            if re.search(r"<title>(.*?)</title>", it, re.S) else ""
        link_m = re.search(r"<link>(.*?)</link>", it, re.S)
        link = html.unescape(link_m.group(1).strip()) if link_m else ""
        if not title or not link.startswith("http"):
            continue
        desc = clean_text((re.search(r"<description>(.*?)</description>", it, re.S) or [""])[0]
                          if re.search(r"<description>(.*?)</description>", it, re.S) else "", 400)
        cat_raw = (re.search(r"<category>(.*?)</category>", it, re.S) or [None, ""])[1]
        cat = cat_map.get(clean_text(cat_raw, 20), "other")
        deadline, dtime = parse_date(
            (re.search(r"마감\s*:\s*([^\n<]+)", desc) or [None, ""])[1], today)
        prize = (re.search(r"경품\s*:\s*([^\n<]+?)(?:\s*참여\s*:|\s*주최\s*:|\s*마감\s*:|$)", desc)
                 or [None, ""])[1]
        how = (re.search(r"참여\s*:\s*([^\n<]+?)(?:\s*주최\s*:|\s*마감\s*:|$)", desc) or [None, ""])[1]
        host = (re.search(r"주최\s*:\s*([^\n<]+?)(?:\s*마감\s*:|$)", desc) or [None, ""])[1]
        platform = detect_platform(link, title, how)
        req = infer_requires(how, platform)
        rec = Rec(
            source="hanpun",
            title=title,
            entry_url=link,
            host=clean_text(host, 60),
            category=cat,
            deadline=deadline,
            deadline_time=dtime,
            prizes=[{"name": clean_text(prize, 90), "winners": winners_of(prize)}] if prize else [],
            winners=winners_of(prize),
            requires=req,
            source_url=link,
            note=clean_text(how, 80),
        )
        out.append(rec)
    return out


def src_yeokdaega(today: date, fetch_pages: bool) -> list[Rec]:
    page = http_get("https://yeokdaega.pages.dev/events/")
    cards = re.findall(r'<article class="ev-card[^"]*"(.*?)</article>', page, re.S)
    out: list[Rec] = []
    type_map = {"survey": "survey", "quiz": "quiz", "apptech": "apptech",
                "trial": "trial", "coupon": "coupon", "vote": "vote", "comment": "comment"}
    for c in cards:
        def attr(name):
            m = re.search(rf'{name}="([^"]*)"', c)
            return html.unescape(m.group(1)) if m else ""
        title_m = re.search(r'<h3 class="ev-title">(.*?)</h3>', c, re.S)
        title = clean_text(title_m.group(1), 160) if title_m else ""
        if not title:
            continue
        end = attr("data-end")
        deadline, dtime = parse_date(end, today) if end else (None, "")
        if not deadline:
            mdd = re.search(r"<dt>마감</dt>\s*<dd>(.*?)</dd>", c, re.S)
            deadline, dtime = parse_date(clean_text(mdd.group(1), 40), today) if mdd else (None, "")
        prize_m = re.search(r'<p class="ev-prize">(.*?)</p>', c, re.S)
        prize_html = re.sub(r'<span class="ev-ptype[^"]*">.*?</span>', '',
                            prize_m.group(1) if prize_m else '', flags=re.S)
        em = re.search(r"<em>(.*?)</em>", prize_html, re.S)
        prize_main = clean_text(re.sub(r"<em>.*?</em>", "", prize_html), 120)
        prize_who = clean_text(em.group(1), 60) if em else ""
        conds_html = re.search(r'<ul class="ev-conds">(.*?)</ul>', c, re.S)
        conds = [clean_text(li, 120) for li in re.findall(r"<li>(.*?)</li>", conds_html.group(1), re.S)] \
            if conds_html else []
        cta = re.search(r'<a class="ev-cta" href="([^"]+)"', c)
        entry = html.unescape(cta.group(1)) if cta else ""
        host_m = re.search(r'<span class="ev-host"[^>]*title="([^"]*)"', c) or \
                 re.search(r'<span class="ev-host"[^>]*>(.*?)</span>', c, re.S)
        host = clean_text(host_m.group(1), 60) if host_m else ""
        cond_text = " ".join(conds)
        platform = detect_platform(entry, title, cond_text)
        req = infer_requires(cond_text, platform)
        # 조건 문구에 '결제·구매 없이' 처럼 부정문이 있으면 구매 요구로 잡지 않는다
        if re.search(r"구매\s*없이|결제\s*없이|무료", cond_text):
            req["purchase"] = False
        rec = Rec(
            source="yeokdaega",
            title=title,
            entry_url=entry or None,
            host=host,
            category=type_map.get(attr("data-type"), "other"),
            deadline=deadline,
            deadline_time=dtime,
            prizes=[{"name": prize_main, "winners": winners_of(prize_who or prize_main)}]
            if prize_main else [],
            winners=winners_of(prize_who or prize_main),
            requires=req,
            eligibility=conds[0] if conds else "",
            source_url="https://yeokdaega.pages.dev/events/",
            note=clean_text(" · ".join(conds[1:3]), 160),
        )
        out.append(rec)
    return out


def generic_title(title: str) -> bool:
    """카드에 제목 대신 'EVENT'·'알림'·'협찬 광고'만 적힌 건 — 내용이 없어 카드를 만들 수 없다."""
    t = re.sub(r"[\s\W_]+", "", title or "")
    return len(t) < 3 or t.upper() in {
        "EVENT", "이벤트", "알림", "공지", "광고", "협찬광고", "체험단", "서포터즈", "SNS",
    }


def clean_prize(raw: str) -> str:
    """목록에서 긁혀 온 경품 문구 정리 — 페이지 꼬리글 같은 잡음은 버린다."""
    s = tidy_prize(clean_text(raw, 110)).strip("… .·")
    if not s:
        return ""
    if re.search(r"대표전화|이용약관|개인정보|바로가기|copyright|가이드북|전북소개", s, re.I):
        return ""
    if len(s) <= 3:  # 'GO' 같은 조각
        return ""
    if s in {"경품 공지 참고", "공지 참고", "품목 공지에 없음"}:
        return ""
    return s


def src_moapick(today: date, fetch_pages: bool) -> list[Rec]:
    # 2026-12-12 확인: moapick24.com 은 Cloudflare 가 이 실행 환경(미국 출발지)을
    # 엣지에서 403 "Sorry, you have been blocked" 로 막는다. 브라우저(국내 출발지)로는
    # llms-full.txt 가 열리므로 사이트 자체가 죽은 것은 아니지만, 헤더·리퍼러·쿠키를
    # 바꿔도 서버 수집은 통하지 않아 소스는 실패로 남긴다(관리 화면에 실패로 표시됨).
    doc = http_get("https://moapick24.com/llms-full.txt", timeout=40)
    start = doc.find("## 5. 이벤트 전체 목록")
    body = doc[start:] if start >= 0 else doc
    rows = [ln for ln in body.splitlines() if ln.startswith("|") and ln.count("|") >= 10]
    out: list[Rec] = []
    cat_map = {"설문": "survey", "퀴즈": "quiz", "투표": "vote", "댓글": "comment",
               "체험단": "trial", "앱테크": "apptech"}
    for row in rows:
        cells = [c.strip() for c in row.strip().strip("|").split("|")]
        if len(cells) < 10 or not cells[0].isdigit():
            continue
        _, host, title, cat, prize, winners, deadline_raw, audience, login, detail = cells[:10]
        title = clean_text(title, 160)
        if not title:
            continue
        deadline, dtime = parse_date(deadline_raw, today)
        w = winners_of(winners) or (int(re.sub(r"[^0-9]", "", winners)) if winners.isdigit() else None)
        prize_clean = clean_prize(prize)
        entry = detail if detail.startswith("http") else ""
        platform = detect_platform(entry, title, "")
        req = {"login": False, "sns": False, "identity": False, "app": False,
               "captcha": False, "purchase": False}
        if "필요" in login and "불필요" not in login:
            req["login"] = True
        if re.search(r"인스타|SNS|팔로우|구독|유튜브", audience or ""):
            req["sns"] = True
        rec = Rec(
            source="moapick",
            title=title,
            entry_url=entry or None,
            host=clean_text(host, 60),
            category=cat_map.get(cat, "other"),
            deadline=deadline,
            deadline_time=dtime,
            prizes=[{"name": prize_clean, "winners": w}] if prize_clean else [],
            winners=w,
            requires=req,
            eligibility=clean_text(audience, 80),
            source_url=entry,
        )
        out.append(rec)
    return out


def src_rewardrank(today: date, fetch_pages: bool) -> list[Rec]:
    page = http_get("https://rewardrank.co.kr/events", timeout=35)
    items = re.findall(
        r'\{"@type":"ListItem","position":\d+,"name":"((?:[^"\\]|\\.)*)","url":"(https://rewardrank\.co\.kr/events/[^"]+)"\}',
        page)
    out: list[Rec] = []

    def one(pair: tuple[str, str]) -> Rec | None:
        name, url = pair
        name = clean_text(name.encode().decode("unicode_escape", "ignore") if "\\u" in name else name, 160)
        rec = Rec(source="rewardrank", title=name, source_url=url,
                  source_id=url.rsplit("/", 1)[-1])
        if not fetch_pages:
            return rec
        try:
            detail = http_get(url, timeout=20)
        except Exception:
            return None
        eyebrow = re.search(r'<p class="eyebrow">(.*?)</p>', detail, re.S)
        if eyebrow:
            eb = clean_text(eyebrow.group(1), 80)
            cat = eb.split("·")[0].strip()
            cat_map = {"설문": "survey", "퀴즈": "quiz", "투표": "vote", "댓글": "comment",
                       "체험단": "trial", "앱테크": "apptech", "팔로우": "follow"}
            rec.category = cat_map.get(cat, "other")
            d, t = parse_date(eb, today)
            rec.deadline, rec.deadline_time = d, t
        h1 = re.search(r"<h1>(.*?)</h1>", detail, re.S)
        if h1:
            rec.title = clean_text(h1.group(1), 160) or rec.title
        lead = re.search(r'<p class="lead">(.*?)</p>', detail, re.S)
        if lead:
            prize = clean_prize(lead.group(1))
            if prize:
                rec.prizes = [{"name": prize, "winners": winners_of(prize)}]
                rec.winners = winners_of(prize)
        facts = re.findall(r"<dt>(.*?)</dt><dd>(.*?)</dd>", detail, re.S)
        for k, v in facts:
            k, v = clean_text(k, 20), clean_text(v, 80)
            if k == "주최":
                rec.host = v
            elif k == "참여 대상":
                rec.eligibility = v
        join = re.search(r'<a class="button primary" href="([^"]+)"[^>]*data-event-join', detail)
        if join:
            rec.entry_url = html.unescape(join.group(1))
        cond = re.search(r"<h2>참여 방법</h2>\s*<p[^>]*>(.*?)</p>", detail, re.S)
        cond_text = clean_text(cond.group(1), 200) if cond else ""
        platform = detect_platform(rec.entry_url or "", rec.title, cond_text)
        rec.requires = infer_requires(cond_text, platform)
        rec.note = cond_text[:120]
        return rec

    with ThreadPoolExecutor(max_workers=6) as ex:
        for rec in ex.map(one, items):
            if rec and rec.title:
                out.append(rec)
    return out


# 이벤트하우스(eventhouse.kr) — 2026-12-12 새 레이아웃(/sites/) + 회원 로그인
# ------------------------------------------------------------------
# 목록(/sites/index.php?p=N)은 비회원에게도 열리지만, 응모 주소(fgo.php?fnum=…&go=2)는
# /login/index.php 로 302 되어 실제 주최사 링크를 알 수 없다. 그래서 2026-12-12 에
# 계정(leejinho526)을 만들어 로그인 세션으로 fgo.php 의 302 목적지를 따라간다.
# 비밀번호는 저장소에 두지 않는다 — vault 의 명명된 비밀값 EVENTHOUSE_PASSWORD 를
# 환경변수로만 읽고, 없으면 예전처럼 정보만(entry_url 없이) 모은다.
EVENTHOUSE_CACHE = TOOLS / "cache" / "eventhouse_pages.json"
EVENTHOUSE_USER = "leejinho526"
EVENTHOUSE_MAX_PAGES = 5          # 목록 한 쪽에 40건
EVENTHOUSE_ENTRY_CAP = 160        # 한 실행에서 새로 풀어 볼 응모 링크 수
EVENTHOUSE_CAT = {
    "댓글/단문": "comment", "설문/투표": "survey", "퀴즈/퍼즐": "quiz", "퀴즈": "quiz",
    "투표": "vote", "소문내기": "follow", "팔로우": "follow", "단순응모": "event",
    "체험단": "trial", "앱테크": "apptech", "공모전": "contest", "출석": "apptech",
}


class _NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):  # noqa: D401
        return None


def eventhouse_date(raw: str, today: date) -> tuple[str | None, str]:
    """'12.18 (D-6)' 처럼 연도가 빠진 마감일을 올해(지났으면 내년)로 읽는다."""
    m = re.search(r"(\d{4})[-./년]\s*(\d{1,2})[-./월]\s*(\d{1,2})", raw or "")
    if m:
        return parse_date(f"{m.group(1)}.{m.group(2)}.{m.group(3)}", today)
    m = re.search(r"(\d{1,2})\s*[./]\s*(\d{1,2})", raw or "")
    if not m:
        return None, ""
    mo, d = int(m.group(1)), int(m.group(2))
    for year in (today.year, today.year + 1):
        try:
            day = date(year, mo, d)
        except ValueError:
            return None, ""
        if day >= today - timedelta(days=20):
            return day.isoformat(), ""
    return None, ""


def eventhouse_login() -> tuple[object, object] | None:
    """아이디·비밀번호로 로그인해 (쿠키 jar, opener) 를 돌려준다. 실패하면 None."""
    pw = os.environ.get("EVENTHOUSE_PASSWORD") or ""
    if not pw:
        return None
    jar = http.cookiejar.CookieJar()
    opener = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(jar))
    head = {"User-Agent": UA, "Accept-Language": "ko-KR,ko;q=0.9"}
    try:
        opener.open(urllib.request.Request("https://www.eventhouse.kr/login/index.php",
                                           headers=head), timeout=20).read()
        body = urllib.parse.urlencode({"user_name": EVENTHOUSE_USER, "user_password": pw,
                                       "gourl": "", "login": "로그인"}).encode()
        opener.open(urllib.request.Request(
            "https://www.eventhouse.kr/login/index.php", data=body,
            headers={**head, "Content-Type": "application/x-www-form-urlencoded",
                     "Referer": "https://www.eventhouse.kr/login/index.php"}), timeout=20).read()
    except Exception:  # noqa: BLE001
        return None
    if not any(c.name == "login_autoid" for c in jar):
        return None
    return jar, opener


def eventhouse_entry(jar, fnum: str, go: int = 2) -> str:
    """fgo.php 의 302 목적지(주최사 실제 응모 주소)를 읽는다. 못 읽으면 빈 문자열."""
    url = f"https://www.eventhouse.kr/sites/fgo.php?fnum={fnum}&go={go}"
    opener = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(jar), _NoRedirect)
    try:
        with opener.open(urllib.request.Request(url, headers={
                "User-Agent": UA, "Referer": "https://www.eventhouse.kr/sites/"}), timeout=15) as res:
            return ""
    except urllib.error.HTTPError as exc:
        loc = exc.headers.get("Location") if exc.headers else ""
        if exc.code in (301, 302, 303, 307, 308) and loc:
            target = urllib.parse.urljoin(url, loc)
            if "eventhouse.kr/login" in target or "/login/" in target:
                return ""
            return target
        return ""
    except Exception:  # noqa: BLE001
        return ""


def eventhouse_parse_rows(page: str) -> list[dict]:
    """목록 한 쪽 → 이벤트 행 목록(안쪽 상세 블록의 경품·기간까지 함께 읽는다)."""
    parts = re.split(r"(?=<div class='list_row)", page)
    rows: list[dict] = []
    for seg in parts:
        mf = re.search(r"data-eh-inline-no='(\d+)'", seg)
        if not mf:
            continue
        fnum = mf.group(1)
        subj = re.search(r"<div class='list_subject'.*?</div>", seg, re.S)
        subj_html = subj.group(0) if subj else ""
        host_m = re.search(r"<span class='eh-company-desktop'>\s*\[\s*<strong>(.*?)</strong>\s*\]", subj_html, re.S)
        host = clean_text(host_m.group(1), 60) if host_m else ""
        title_html = re.sub(r"<span class='eh-company[^>]*>.*?</span>", " ", subj_html, flags=re.S)
        title_html = re.sub(r"<img[^>]*>", " ", title_html)
        title_html = re.sub(r"<sup[^>]*>.*?</sup>", " ", title_html, flags=re.S)
        title = clean_text(title_html, 200)
        title = re.sub(r"^\s*(\[[^\]]*\]\s*)?", "", title) if not title.startswith("[") else title
        win_m = re.search(r"title='당첨자수'>\s*([0-9,]+)", seg)
        winners = int(win_m.group(1).replace(",", "")) if win_m else None
        cat_m = re.search(r"<div class='list_cates'>\s*(.*?)\s*</div>", seg, re.S)
        cat_raw = clean_text(cat_m.group(1), 20) if cat_m else ""
        gift_m = re.findall(r"class='eh-gift-name'>(.*?)</span>", seg, re.S)
        gift_short = re.search(r"<div class='list_gift'>(.*?)</div>", seg, re.S)
        prize = clean_prize(" / ".join(clean_text(g, 60) for g in gift_m)) if gift_m else \
            (clean_prize(gift_short.group(1)) if gift_short else "")
        gift_kind = re.search(r"<span class='eh-method-label-title'>([^<]{1,20})</span>\s*</div>\s*<div class='td_r td_g eh-gift-full'", seg)
        if prize and gift_kind and gift_kind.group(1) and gift_kind.group(1) not in prize:
            prize = f"{gift_kind.group(1)} {prize}"
        dead_m = re.search(r"<span>마감일</span><i></i><strong>([^<]+)</strong>", seg)
        if not dead_m:
            dead_m = re.search(r"<span class='eh-list-dday-normal'>([^<]+)</span>", seg)
        ann_m = re.search(r"<span>발표일</span><i></i><strong>([^<]+)</strong>", seg)
        form = re.search(r"href='\./fgo\.php\?fnum=([0-9a-f-]+)&amp;go=4'", seg)
        entry_link = re.search(r'href="\./fgo\.php\?fnum=([0-9a-f-]+)&amp;go=2"', seg) or \
            re.search(r"href='\./fgo\.php\?fnum=([0-9a-f-]+)&amp;go=2'", seg)
        rows.append({
            "fnum": fnum,
            "fnum_key": entry_link.group(1) if entry_link else "",
            "form_key": form.group(1) if form else "",
            "host": host,
            "title": title,
            "winners": winners,
            "cat": cat_raw,
            "prize": prize,
            "deadline_raw": clean_text(dead_m.group(1), 20) if dead_m else "",
            "announce_raw": clean_text(ann_m.group(1), 20) if ann_m else "",
        })
    return rows


def src_eventhouse(today: date, fetch_pages: bool) -> list[Rec]:
    """이벤트하우스 — 로그인하면 fgo.php 의 실제 응모 링크까지, 없으면 정보만."""
    cache: dict[str, dict] = {}
    if EVENTHOUSE_CACHE.exists():
        try:
            cache = json.loads(EVENTHOUSE_CACHE.read_text("utf-8"))
        except Exception:  # noqa: BLE001
            cache = {}

    rows: list[dict] = []
    seen: set[str] = set()
    for page_no in range(1, EVENTHOUSE_MAX_PAGES + 1):
        # view=1 은 진행경품 목록(최근 등록 순). 281쪽까지 있지만 새로 올라온 200건만 본다.
        url = "https://www.eventhouse.kr/sites/index.php?view=1&p=1&page=" + str(page_no)
        try:
            page = http_get(url, timeout=45, retries=1)
        except Exception:  # noqa: BLE001
            break
        got = eventhouse_parse_rows(page)
        fresh = [r for r in got if r["fnum"] not in seen]
        if not fresh:
            break
        for r in fresh:
            seen.add(r["fnum"])
            rows.append(r)
        # 이 쪽이 전부 마감 지난 이벤트면 더 넘기지 않는다
        if got and all(eventhouse_date(r["deadline_raw"], today)[0] and
                       eventhouse_date(r["deadline_raw"], today)[0] < today.isoformat()
                       for r in got):
            break

    session = eventhouse_login() if fetch_pages else None
    if session:
        jar, _ = session
        todo = [r for r in rows
                if not (cache.get(r["fnum"]) or {}).get("entry")
                and (eventhouse_date(r["deadline_raw"], today)[0] or "") >= today.isoformat()]
        todo.sort(key=lambda r: eventhouse_date(r["deadline_raw"], today)[0] or "9999")
        for r in todo[:EVENTHOUSE_ENTRY_CAP]:
            time.sleep(0.1)
            entry = eventhouse_entry(jar, r["fnum_key"] or r["fnum"], 2)
            platform_form = eventhouse_entry(jar, r["form_key"], 4) if not entry and r["form_key"] else ""
            if entry or platform_form:
                cache[r["fnum"]] = {"entry": entry, "form": platform_form,
                                    "at": datetime.now(KST).date().isoformat()}
        EVENTHOUSE_CACHE.parent.mkdir(parents=True, exist_ok=True)
        EVENTHOUSE_CACHE.write_text(json.dumps(cache, ensure_ascii=False, indent=1, sort_keys=True), "utf-8")

    out: list[Rec] = []
    for r in rows:
        if not r["title"]:
            continue
        deadline, dtime = eventhouse_date(r["deadline_raw"], today)
        if not deadline:
            continue
        info = cache.get(r["fnum"]) or {}
        entry = info.get("entry") or ""
        form = info.get("form") or ""
        platform = detect_platform(entry or form, r["title"], r["prize"])
        req = infer_requires(f"{r['title']} {r['prize']}", platform)
        announce, _ = eventhouse_date(r["announce_raw"], today)
        out.append(Rec(
            source="eventhouse",
            title=r["title"],
            entry_url=entry or None,
            host=r["host"],
            category=EVENTHOUSE_CAT.get(r["cat"], "other"),
            deadline=deadline,
            deadline_time=dtime,
            prizes=[{"name": r["prize"], "winners": r["winners"]}] if r["prize"] else [],
            winners=r["winners"],
            requires=req,
            platform_hint=platform if platform != "unknown" else "",
            source_url=f"https://www.eventhouse.kr/sites/index.php?p=1#d{r['fnum']}",
            source_id=r["fnum"],
            announced_at=announce or "",
            note=clean_text(f"{r['cat']} · {r['prize']}", 120),
        ))
    return out


# 슈퍼투데이(suto.co.kr)는 푸터에 "게시물과 이벤트 정보·응모 링크·목록을 크롤러·수집
# 프로그램 등 자동화된 수단으로 수집하거나 다른 서비스에 이용하는 것을 허용하지 않는다"고
# 명시하고 있고, Cloudflare 가 비브라우저 요청을 403 으로 막는다. 그래서 수집하지 않는다.
# (사용자가 화면으로 직접 보는 것은 막지 않으며, 나중에 개별 제공을 받으면 그때 다룬다.)

def src_zzalzzal(today: date, fetch_pages: bool) -> list[Rec]:
    """짤짤보드(zzalzzalboard.xyz) — robots.txt 가 `/api/events` 만 허용한 공개 목록 API.

    각 이벤트의 applyUrl 이 주최 측 실제 응모 주소(인스타·유튜브 게시물 등)라
    그대로 쓸 수 있다. 카테고리는 한국어(댓글·설문·퀴즈…)로 온다.
    """
    data = json.loads(http_get("https://zzalzzalboard.xyz/api/events", timeout=45))
    cat_map = {"댓글": "comment", "설문": "survey", "퀴즈": "quiz", "블루": "vote",
               "투표": "vote", "팔로우": "follow", "체험단": "trial", "앱테크": "apptech",
               "공유": "follow", "방문": "event", "구매": "event"}
    out: list[Rec] = []
    for e in data.get("events", []):
        if e.get("status") not in (None, "published"):
            continue
        deadline, dtime = parse_date((e.get("applicationPeriod") or {}).get("endDate", ""), today)
        entry = (e.get("applyUrl") or "").strip()
        if not re.match(r"^https?://", entry):
            entry = (e.get("sourceUrl") or "").strip()
        prizes = []
        for p in (e.get("prizes") or []):
            q = str(p.get("quantity") or "")
            prizes.append({"name": clean_text(p.get("item", ""), 90),
                           "winners": int(q) if q.isdigit() else None})
        title = clean_text(e.get("title", ""), 160)
        if not title:
            continue
        how = " ".join([e.get("entryMethod") or "", " ".join(e.get("entrySteps") or [])])
        platform = detect_platform(entry, title, how)
        rec = Rec(
            source="zzalzzal",
            title=title,
            entry_url=entry or None,
            host=clean_text(e.get("organizer", ""), 60),
            category=cat_map.get((e.get("category") or "").strip(), "other"),
            deadline=deadline,
            deadline_time=dtime,
            prizes=prizes,
            winners=max([p["winners"] for p in prizes if p.get("winners")], default=None),
            requires=infer_requires(how, platform),
            source_url=e.get("sourceUrl", "") or entry,
            source_id=e.get("id", ""),
            note=clean_text(e.get("summary", ""), 120),
            platform_hint=platform,
        )
        apply_region(rec)
        out.append(rec)
    return out


def src_lalatap(today: date, fetch_pages: bool) -> list[Rec]:
    """줍줍노트(event.lalatap.kr) — 사이트가 AI 용으로 공개한 ai.json.

    url 은 주최 기관의 실제 응모 페이지다. 목록 갱신이 뜸해 마감 지난 건이 섞여 오므로
    마감일 필터를 거친다.
    """
    d = json.loads(http_get("https://event.lalatap.kr/ai.json", timeout=25))
    out: list[Rec] = []
    for e in d.get("events", []):
        title = clean_text(e.get("title", ""), 160)
        entry = (e.get("url") or "").strip()
        deadline, dtime = parse_date(e.get("deadline", ""), today)
        if not title or not re.match(r"^https?://", entry) or not deadline:
            continue
        prize = clean_text(e.get("prize", ""), 90)
        who = clean_text(e.get("winners", ""), 40)
        blob = f"{title} {prize} {e.get('needs', '')}"
        if re.search(r"퀴즈", blob):
            cat = "quiz"
        elif re.search(r"투표|뽑", blob):
            cat = "vote"
        else:
            cat = "survey"
        how = " ".join([e.get("how") or "", e.get("needs") or "", e.get("tip") or ""])
        platform = detect_platform(entry, title, how)
        rec = Rec(
            source="lalatap",
            title=title,
            entry_url=entry,
            host=clean_text(e.get("org", ""), 60),
            category=cat,
            deadline=deadline,
            deadline_time=dtime,
            prizes=[{"name": prize, "winners": winners_of(who)}] if prize else [],
            winners=winners_of(who),
            requires=infer_requires(how, platform),
            source_url=entry,
            source_id=e.get("id", ""),
            note=clean_text(how, 120),
            platform_hint=platform,
        )
        apply_region(rec)
        out.append(rec)
    return out


def src_ssalmeok(today: date, fetch_pages: bool) -> list[Rec]:
    """쌀먹냥(ssalmeok.net) — 공공기관 설문·퀴즈·투표 경품 모음.

    목록 줄(`li[data-key]`)의 `a.row-go.apply-link` 가 곧 실제 응모 폼 주소다.
    메인과 /today/ 두 목록을 합치고 data-key 로 중복을 지운다.
    """
    seen: dict[str, Rec] = {}
    for path in ("", "today/"):
        try:
            page = http_get("https://ssalmeok.net/" + path, timeout=25)
        except Exception:
            continue
        for row in re.findall(r"<li [^>]*data-key=\"[^\"]*\"[^>]*>.*?</li>", page, re.S):
            def attr(name: str) -> str:
                m = re.search(rf'{name}="([^"]*)"', row)
                return html.unescape(m.group(1)) if m else ""
            key = attr("data-key")
            if not key or key in seen:
                continue
            h3 = re.search(r"<h3>(.*?)</h3>", row, re.S)
            title = clean_text(h3.group(1), 160) if h3 else ""
            if not title:
                continue
            deadline, dtime = parse_date(attr("data-deadline"), today)
            meta_m = re.search(r'<p class="meta">(.*?)</p>', row, re.S)
            meta = [clean_text(x, 40) for x in meta_m.group(1).split("·")] if meta_m else []
            host = ""
            winners = None
            login = "로그인 필요" in (meta_m.group(1) if meta_m else "")
            for part in meta:
                if re.fullmatch(r"[\d,]+\s*명", part):
                    winners = winners_of(part)
                elif part in {"오늘", "내일", "모레"} or re.match(r"\d+월\s*\d+일", part):
                    continue
                elif re.search(r"로그인", part):
                    continue
                elif part and not host:
                    host = part
            apply_m = re.search(r'class="[^"]*apply-link" href="([^"]+)"', row)
            entry = html.unescape(apply_m.group(1)) if apply_m else ""
            if entry.startswith("/"):
                entry = resolve_redirect(entry)
            detail_m = re.search(r'<a class="row" href="([^"]+)"', row)
            kind = attr("data-kind")
            cat = {"quiz": "quiz", "vote": "vote", "survey": "survey"}.get(kind, "survey")
            if re.search(r"댓글", title):
                cat = "comment"
            amt = attr("data-amt")
            prize = f"{int(amt):,}원 상당" if amt.isdigit() and int(amt) > 0 else ""
            prize_m = re.search(r'<b class="long">(.*?)</b>', row, re.S)
            if prize_m:
                prize = clean_text(prize_m.group(1), 40)
                sub_m = re.search(r'<b class="long">.*?</b><span>(.*?)</span>', row, re.S)
                if sub_m:
                    prize = (prize + " " + clean_text(sub_m.group(1), 20)).strip()
            platform = detect_platform(entry, title)
            req = infer_requires("", platform)
            req["login"] = login or platform == "naver_form"
            rec = Rec(
                source="ssalmeok",
                title=title,
                entry_url=entry or None,
                host=host,
                category=cat,
                deadline=deadline,
                deadline_time=dtime,
                prizes=[{"name": prize, "winners": winners}] if prize else [],
                winners=winners,
                requires=req,
                source_url="https://ssalmeok.net" + (html.unescape(detail_m.group(1)) if detail_m else "/"),
                source_id=key,
                added_at=attr("data-added") or None,
                platform_hint=platform,
            )
            apply_region(rec)
            seen[key] = rec
    return list(seen.values())


def js_array_after(page: str, marker: str) -> list | None:
    """페이지에 심긴 `const X = [...]` JS 배열을 문자열 규칙 지키며 떼어 낸다."""
    i = page.find(marker)
    if i < 0:
        return None
    j = page.find("[", i)
    if j < 0:
        return None
    depth, in_str, esc = 0, False, False
    for k in range(j, len(page)):
        ch = page[k]
        if in_str:
            if esc:
                esc = False
            elif ch == "\\":
                esc = True
            elif ch == '"':
                in_str = False
            continue
        if ch == '"':
            in_str = True
        elif ch == "[":
            depth += 1
        elif ch == "]":
            depth -= 1
            if depth == 0:
                try:
                    return json.loads(page[j:k + 1])
                except Exception:
                    return None
    return None


def src_eventro(today: date, fetch_pages: bool) -> list[Rec]:
    """이벤트로(eventro.kr) — 인스타그램·유튜브 경품만 모은 사이트.

    첫 화면에 `const EVENTS = [...]` 전체 목록이 들어 있다. 이벤트의 `out[]` 은
    프로필·게시물에서 확인한 실제 응모 폼 주소라 있으면 그쪽을 응모 링크로 쓴다.
    """
    page = http_get("https://eventro.kr/", timeout=35)
    events = js_array_after(page, "const EVENTS") or []
    cat_map = {"댓글": "comment", "설문": "survey", "투표": "vote", "설문·투표": "survey",
               "퀴즈": "quiz", "공유": "follow", "서포터즈": "follow", "인증": "event",
               "간단 응모": "event", "간편공모": "other"}
    out: list[Rec] = []
    for e in events:
        title = clean_text(e.get("title", ""), 160)
        if not title:
            continue
        deadline, dtime = parse_date(e.get("end", ""), today)
        forms = [o.get("u") for o in (e.get("out") or []) if fmt_is_form(o.get("u") or "")]
        entry = forms[0] if forms else (e.get("link") or "").strip()
        if not re.match(r"^https?://", entry):
            continue
        steps = e.get("steps") or []
        how = " ".join(steps)
        platform = detect_platform(entry, title, how)
        prize = clean_text(e.get("prize", ""), 90)
        w = e.get("winners")
        rec = Rec(
            source="eventro",
            title=title,
            entry_url=entry,
            host=clean_text(e.get("host", ""), 60),
            category=cat_map.get((e.get("type") or "").strip(), "other"),
            deadline=deadline,
            deadline_time=dtime,
            prizes=[{"name": prize, "winners": w if isinstance(w, int) else winners_of(str(w or ""))}]
            if prize else [],
            winners=w if isinstance(w, int) else winners_of(str(w or "")),
            requires=infer_requires(how, platform),
            source_url=(e.get("link") or entry),
            source_id=str(e.get("id", "")),
            note=clean_text(how, 120),
            platform_hint=platform,
            announced_at=announce_date(e.get("announce", ""), today),
        )
        apply_region(rec)
        out.append(rec)
    return out


def announce_date(raw, today: date) -> str:
    """원본이 알려 준 당첨자 발표일을 YYYY-MM-DD 로. 못 읽으면 빈 문자열."""
    d, _ = parse_date(str(raw or ""), today)
    return d or ""


def fmt_is_form(url: str) -> bool:
    k = url_key(url) or ""
    return k.split(":")[0] in {"naverform", "gshort", "gform", "smore", "moaform"}


def src_freeticket(today: date, fetch_pages: bool) -> list[Rec]:
    """프리티켓(freeticket.co.kr) — 구매 조건 없는 무료응모만 모은 사이트.

    목록 카드에 주최·경품·참여 자격·난이도·당첨 인원·마감이 모두 있어 상세를 따로
    받지 않는다. '공식 페이지에서 참여'(data-go)는 로그인 없는 리다이렉트(/go/)지만
    robots 가 /go/ 를 막아 두었으므로 카드는 프리티켓 상세 페이지로 보낸다.
    """
    page = http_get("https://freeticket.co.kr/", timeout=35)
    rows = re.findall(r'<article class="deal deal-row"(.*?)</article>', page, re.S)
    out: list[Rec] = []
    cat_map = {"coffee": "coupon", "giftcard": "coupon", "beauty": "other", "living": "other",
               "goods": "other", "travel": "other", "etc": "other", "electronics": "other",
               "game": "other", "culture": "other", "food": "other"}
    for r in rows:
        def attr(name: str) -> str:
            m = re.search(rf'{name}="([^"]*)"', r)
            return html.unescape(m.group(1)) if m else ""
        link_m = re.search(r'<h3 class="benefit"><a href="([^"]+)"', r)
        if not link_m:
            continue
        entry = urllib.parse.urljoin("https://freeticket.co.kr/", html.unescape(link_m.group(1)))
        title = clean_text(re.search(r'<h3 class="benefit"><a[^>]*>(.*?)</a>', r, re.S).group(1), 160)
        if not title:
            continue
        org_m = re.search(r'<p class="organizer">(.*?)</p>', r, re.S)
        host = re.sub(r"<[^>]*>", "", org_m.group(1)) if org_m else ""
        host = clean_text(host, 60)
        deadline, dtime = parse_date(attr("data-ends"), today)
        winners = int(attr("data-winners")) if attr("data-winners").isdigit() else None
        facts = {}
        for dt, dd in re.findall(r"<dt>(.*?)</dt>\s*<dd>(.*?)</dd>", r, re.S):
            facts[clean_text(dt, 12)] = clean_text(dd, 160)
        prize = facts.get("경품", "")
        eligibility = facts.get("참여 자격", "")
        steps_m = re.search(r'<p class="row-steps">(.*?)</p>', r, re.S)
        how = clean_text(steps_m.group(1), 160) if steps_m else ""
        est = None
        em = re.search(r"약\s*(\d+)\s*분", facts.get("난이도", ""))
        if em:
            est = int(em.group(1))
        platform = detect_platform(entry, title, how)
        rec = Rec(
            source="freeticket",
            title=title,
            entry_url=entry,
            host=host,
            category=cat_map.get(attr("data-category"), "other"),
            deadline=deadline,
            deadline_time=dtime,
            prizes=[{"name": prize, "winners": winners_of(prize) or winners}] if prize else [],
            winners=winners or winners_of(prize),
            requires=infer_requires(" ".join([eligibility, how]), platform),
            eligibility=eligibility,
            est_minutes=est,
            source_url=entry,
            source_id=attr("data-deal"),
            note=clean_text(how, 120),
            platform_hint=platform,
        )
        apply_region(rec)
        out.append(rec)
    return out


# ──────────────────────────────────────────────────────────────
# 체험단·공모전 공통 도구 — 상세 캐시, 기간 표기, 태그
# ──────────────────────────────────────────────────────────────
CACHE_DIR = TOOLS / "cache"


def detail_cache(name: str) -> dict:
    """상세 페이지에서 뽑은 값을 id 별로 기억한다(같은 페이지를 반복해 받지 않도록)."""
    p = CACHE_DIR / f"{name}_detail.json"
    try:
        return json.loads(p.read_text("utf-8")) if p.exists() else {}
    except Exception:
        return {}


def save_detail_cache(name: str, cache: dict) -> None:
    p = CACHE_DIR / f"{name}_detail.json"
    try:
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(json.dumps(cache, ensure_ascii=False, indent=0, sort_keys=True), "utf-8")
    except Exception:
        pass


def cached_details(ids: list[str], cache: dict, fetch_one, ttl_days: int = 7,
                   workers: int = 4) -> int:
    """캐시에 없는 id 만 상세 페이지를 받아 cache 를 채운다. 실패한 건은 건너뛴다."""
    now = datetime.now(KST)
    todo = []
    for i in ids:
        hit = cache.get(i)
        if not hit or not hit.get("at"):
            todo.append(i)
            continue
        try:
            if (now - datetime.fromisoformat(hit["at"])).days >= ttl_days:
                todo.append(i)
        except Exception:
            todo.append(i)
    todo = list(dict.fromkeys(todo))
    if not todo:
        return 0

    def one(i: str):
        try:
            got = fetch_one(i)
        except Exception as exc:  # noqa: BLE001
            print(f"  · 상세 실패 {i}: {str(exc)[:80]}", file=sys.stderr)
            return i, None
        time.sleep(0.15)
        return i, got

    done = 0
    with ThreadPoolExecutor(max_workers=workers) as ex:
        for i, got in ex.map(one, todo):
            if not isinstance(got, dict):
                continue
            got["at"] = now.isoformat(timespec="seconds")
            cache[i] = got
            done += 1
    return done


def plain_text(page: str, limit: int | None = None) -> str:
    """HTML 에서 스크립트·스타일·태그를 걷어 낸 한 줄 텍스트."""
    s = re.sub(r"<script.*?</script>", " ", page or "", flags=re.S)
    s = re.sub(r"<style.*?</style>", " ", s, flags=re.S)
    s = re.sub(r"<[^>]{0,300}>", " ", s)
    s = html.unescape(s).replace("\u200b", "")
    s = re.sub(r"\s+", " ", s).strip()
    return s[:limit] if limit else s


def short_date(year: int, month: int, day: int) -> date | None:
    try:
        return date(year, month, day)
    except ValueError:
        return None


def range_end(period: str, today: date) -> tuple[str | None, str]:
    """'12.07~12.13' / '26.11.30~26.12.14' / '2026.12.01 ~ 2026.12.14' 의 끝 날짜."""
    s = clean_text(period, 60)
    m = re.search(r"(\d{2,4})[.\-/](\d{1,2})[.\-/](\d{1,2})\s*[~–—-]\s*(\d{2,4})[.\-/](\d{1,2})[.\-/](\d{1,2})", s)
    if m:
        y1, m1, d1 = int(m.group(1)), int(m.group(2)), int(m.group(3))
        y2, m2, d2 = int(m.group(4)), int(m.group(5)), int(m.group(6))
    else:
        # 연도 없이 '12.07~12.13' 으로 적힌 경우
        m = re.search(r"(?<!\d)(\d{1,2})\.(\d{1,2})\s*[~–—-]\s*(\d{1,2})\.(\d{1,2})(?!\d)", s)
        if not m:
            return None, ""
        y1 = y2 = today.year
        m1, d1, m2, d2 = (int(m.group(i)) for i in (1, 2, 3, 4))
    if y1 < 100:
        y1 += 2000
    if y2 < 100:
        y2 += 2000
    start = short_date(y1, m1, d1)
    end = short_date(y2, m2, d2)
    if not end:
        return None, ""
    # 연도 없이 적힌 '12.20~01.05' 처럼 끝이 앞으로 돌아가면 해를 넘긴 것
    if end < today - timedelta(days=200) and not (start and end.year > start.year):
        end = short_date(end.year + 1, m2, d2) or end
    return end.isoformat(), ""


def contest_tags(*texts: str) -> list[str]:
    blob = " ".join(clean_text(t or "", 400) for t in texts)
    return [name for name, pat in CONTEST_TAG_RULES if pat.search(blob)][:3]


def unescape_js(s: str) -> str:
    """Next.js 페이로드에 남은 \\u0026 같은 이스케이프를 글자로 되돌린다."""
    return re.sub(r"\\u([0-9a-fA-F]{4})", lambda m: chr(int(m.group(1), 16)), s or "")


def prize_from_award(text: str, limit: int = 120) -> str:
    """'총 1천만원이하 · 1등 20만원' 같은 상금 요약."""
    s = clean_text(text, limit)
    return s.strip(" ·,-")


def normalize_contest_prize(text: str) -> str:
    """콘테스트코리아의 '상금(총상금 : 2,800만원 / 1위 : 1,000만원)' 표기를 짧게."""
    s = clean_text(text, 150)
    s = re.sub(r"^기타\s*[:：]\s*", "", s)
    s = re.sub(
        r"^상금(?:\+상품)?\s*\(\s*총상금\s*:\s*([^/)]+?)\s*/\s*1위\s*:\s*([^/)\s]+)[^)]*\)",
        r"총 \1 · 1위 \2", s)
    if s.strip() in {"없음", "-", "N/A", "없슴"}:
        return ""
    return s.strip(" ·,-")


# ──────────────────────────────────────────────────────────────
# 체험단 — 세이뷰
# ──────────────────────────────────────────────────────────────
SAYVIEW_RE = {
    "href": re.compile(r'\{"href":"/campaigns/([0-9a-f-]{36})"'),
    "alt": re.compile(r'"alt":"([^"]*)"'),
    "type": re.compile(r'badge shrink-0 bg-emerald-50 text-emerald-700","children":"([^"]*)"'),
    "title": re.compile(r'line-clamp-2 min-h-\[2\.6em\][^"]*","children":"([^"]*)"'),
    "desc": re.compile(r'line-clamp-1 text-sm text-gray-500","children":"([^"]*)"'),
    "cap": re.compile(r'"children":\[" / ",(\d+),"명"\]'),
    "days": re.compile(r'"children":"([^"]*?일 남음|[^"]*?마감)"'),
    "value": re.compile(r'"children":\["([\d,]+원)",false\]'),
    "category": re.compile(r'truncate text-xs text-gray-400","children":"([^"]*)"'),
}


def src_sayview(today: date, fetch_pages: bool) -> list[Rec]:
    """세이뷰(sayview.co.kr) — 방문형·배송형 체험단 공개 목록.

    robots.txt 가 /campaigns 공개 페이지는 허용하고 /api/ 는 금지하므로,
    목록(/campaigns)과 상세(/campaigns/{id}) HTML 만 읽는다. 정확한 마감일과
    방문 주소는 상세에만 있어서, 처음 보는 캠페인만 상세를 받아 캐시에 남긴다.
    """
    page = http_get("https://sayview.co.kr/campaigns", timeout=35).replace('\\"', '"')
    blocks = re.split(r'\{"href":"/campaigns/', page)[1:]
    cache = detail_cache("sayview") if fetch_pages else {}
    basic: list[tuple[str, Rec]] = []

    for b in blocks:
        uid = b.split('"', 1)[0]
        if not re.fullmatch(r"[0-9a-f-]{36}", uid):
            continue

        def grab(key: str) -> str:
            m = SAYVIEW_RE[key].search(b)
            return unescape_js(html.unescape(m.group(1))) if m else ""

        title = clean_text(grab("title") or grab("alt"), 160)
        if not title:
            continue
        days = grab("days")
        if "모집 마감" in days or "마감됨" in days:
            continue
        deadline, dtime = None, ""
        m = re.search(r"(\d+)\s*일\s*남음", days)
        if m:
            deadline = (today + timedelta(days=int(m.group(1)))).isoformat()
        elif "오늘" in days:
            deadline = today.isoformat()
        elif "내일" in days:
            deadline = (today + timedelta(days=1)).isoformat()

        ttype = grab("type")
        if not ttype and re.match(r"^\[재택\]", title):
            ttype = "배송형"
        value = grab("value")
        desc = clean_text(grab("desc"), 90)
        cap = grab("cap")
        prize = value or desc
        prize = re.sub(r"^체험\s*제공\s*", "", prize).strip()
        rec = Rec(
            source="sayview",
            title=title,
            entry_url=f"https://sayview.co.kr/campaigns/{uid}",
            category="trial",
            deadline=deadline,
            deadline_time=dtime,
            prizes=[{"name": prize, "winners": int(cap) if cap.isdigit() else None}] if prize else [],
            winners=int(cap) if cap.isdigit() else None,
            requires={"login": True, "sns": True, "identity": False, "app": False,
                      "captcha": False, "purchase": False},
            source_url=f"https://sayview.co.kr/campaigns/{uid}",
            source_id=uid,
            note=desc,
            platform_hint="own_site",
            trial_type=ttype,
        )
        basic.append((uid, rec))

    if fetch_pages and basic:
        def one(uid: str) -> dict:
            text = plain_text(http_get(f"https://sayview.co.kr/campaigns/{uid}", timeout=25), 20000)
            got: dict = {}
            m = re.search(r"신청 기간\s*(\d{4}\.\d{2}\.\d{2})\s*~\s*(\d{4}\.\d{2}\.\d{2})", text)
            if m:
                got["deadline"] = m.group(2).replace(".", "-")
            m = re.search(r"신청\s*\d+\s*/\s*모집\s*(\d+)", text)
            if m:
                got["cap"] = m.group(1)
            m = re.search(r"방문 장소\s*(.+?)\s*지도보기", text)
            if m:
                got["addr"] = clean_text(m.group(1), 100)
            m = re.search(r"등록 업체\s*(.+?)\s*제공 내역", text)
            if m:
                got["host"] = clean_text(m.group(1), 60)
            m = re.search(r"제공 내역\s*(.+?)\s*제공 가치", text)
            if m:
                got["prize"] = clean_text(m.group(1), 90)
            return got

        cached_details([u for u, _ in basic], cache, one)
        save_detail_cache("sayview", cache)

    out: list[Rec] = []
    for uid, rec in basic:
        d = cache.get(uid) or {}
        if d.get("deadline"):
            rec.deadline = d["deadline"]
        if d.get("cap", "").isdigit():
            rec.winners = int(d["cap"])
            if rec.prizes:
                rec.prizes[0]["winners"] = int(d["cap"])
        if d.get("host"):
            rec.host = d["host"]
        if d.get("prize"):
            prize = re.sub(r"^체험\s*제공\s*", "", d["prize"]).strip()
            if rec.prizes:
                rec.prizes[0]["name"] = prize
            if not rec.note:
                rec.note = prize
        if d.get("addr"):
            rec.note = (rec.note + " · " + d["addr"]).strip(" ·")
        out.append(rec)
    return out


# ──────────────────────────────────────────────────────────────
# 체험단 — 디너의여왕
# ──────────────────────────────────────────────────────────────
DQ_CARD_RE = re.compile(r'<div class="qz-dq-card campaign(.*?)(?=<div class="qz-dq-card campaign|$)', re.S)


def src_dinnerqueen(today: date, fetch_pages: bool) -> list[Rec]:
    """디너의여왕(dinnerqueen.net) — 맛집·릴스·배송 체험단 공개 목록.

    robots.txt 의 'User-agent: * Allow: /' 규칙을 따르고, 목록(/taste)과
    상세(/taste/{id})만 읽는다(검색·마이페이지는 건드리지 않는다).
    """
    page = http_get("https://dinnerqueen.net/taste", timeout=35)
    cache = detail_cache("dinnerqueen") if fetch_pages else {}
    basic: list[tuple[str, Rec]] = []
    seen: set[str] = set()

    for card in DQ_CARD_RE.findall(page):
        m = re.search(r'<a class="qz-dq-card__link[^"]*" href="([^"]+)" title="([^"]*)"', card)
        if not m:
            continue
        link = html.unescape(m.group(1))
        sid = re.search(r"/taste/(\d+)", link)
        if not sid or sid.group(1) in seen:
            continue
        seen.add(sid.group(1))
        title = clean_text(html.unescape(m.group(2)), 160)
        title = re.sub(r"\s*신청하기$", "", title).strip()
        if not title:
            continue
        # [프리미엄]·[릴스] 같은 형식 표시는 떼고 지역 표시는 남긴다
        title = re.sub(r"\[(프리미엄|릴스|클립|랜덤픽|배송|기자단|신규)\]", "", title)
        title = clean_text(title, 160)

        dday = re.search(r'<strong class="w-800">(?:<span[^>]*>(\d+)</span>일 남음|오늘까지|내일까지)', card)
        deadline = None
        raw_day = re.search(r'<strong class="w-800">(.*?)</strong>', card, re.S)
        day_txt = clean_text(raw_day.group(1), 20) if raw_day else ""
        if dday and dday.group(1):
            deadline = (today + timedelta(days=int(dday.group(1)))).isoformat()
        elif "오늘" in day_txt:
            deadline = today.isoformat()
        elif "내일" in day_txt:
            deadline = (today + timedelta(days=1)).isoformat()

        sub = re.search(r'<p class="qz-caption-kr color-placeholder ellipsis w-500">(.*?)</p>', card, re.S)
        prize = clean_text(sub.group(1), 90) if sub else ""
        cnt = re.search(r'<strong class="color-title">신청 \d+</strong>.*?<span class="color-subtitle">(\d+)</span>', card, re.S)
        cap = int(cnt.group(1)) if cnt and cnt.group(1).isdigit() else None
        badges = " ".join(re.findall(r"<strong[^>]*>([^<]{1,6})</strong>", card))
        if "배송" in badges:
            ttype = "배송형"
        elif "기자단" in badges:
            ttype = "기자단"
        else:
            ttype = ""
        rec = Rec(
            source="dinnerqueen",
            title=title,
            entry_url="https://dinnerqueen.net" + link,
            category="trial",
            deadline=deadline,
            prizes=[{"name": prize, "winners": cap}] if prize else [],
            winners=cap,
            requires={"login": True, "sns": True, "identity": False, "app": False,
                      "captcha": False, "purchase": False},
            source_url="https://dinnerqueen.net" + link,
            source_id=sid.group(1),
            note=prize,
            platform_hint="own_site",
            trial_type=ttype,
        )
        basic.append((sid.group(1), rec))

    if fetch_pages and basic:
        def one(ev_id: str) -> dict:
            text = plain_text(http_get(f"https://dinnerqueen.net/taste/{ev_id}", timeout=25), 20000)
            got: dict = {}
            m = re.search(r"신청 기간.{0,40}?(\d{2})\.(\d{2})\.(\d{2})\s*[–~\-]\s*(\d{2})\.(\d{2})\.(\d{2})", text)
            if m:
                y, mo, d = 2000 + int(m.group(4)), int(m.group(5)), int(m.group(6))
                got["deadline"] = f"{y:04d}-{mo:02d}-{d:02d}"
            m = re.search(r"(\d+)\s*/\s*(\d+)명", text)
            if m:
                got["cap"] = m.group(2)
            m = re.search(r"방문 위치\s*:\s*(.+?)\s*(?:-->|인스타 해시태그)", text)
            if m:
                got["addr"] = clean_text(m.group(1), 100)
            m = re.search(r"제공 내역\s*(.+?)\s*참여 전 필수", text)
            if m:
                got["prize"] = clean_text(m.group(1), 90)
            return got

        cached_details([i for i, _ in basic], cache, one)
        save_detail_cache("dinnerqueen", cache)

    out: list[Rec] = []
    for ev_id, rec in basic:
        d = cache.get(ev_id) or {}
        if d.get("deadline"):
            rec.deadline = d["deadline"]
        if d.get("cap", "").isdigit():
            rec.winners = int(d["cap"])
            if rec.prizes:
                rec.prizes[0]["winners"] = int(d["cap"])
        if d.get("prize"):
            rec.note = d["prize"]
            if rec.prizes:
                rec.prizes[0]["name"] = d["prize"]
        if d.get("addr"):
            rec.note = (rec.note + " · " + d["addr"]).strip(" ·")
        out.append(rec)
    return out


# ──────────────────────────────────────────────────────────────
# 공모전 — 위비티
# ──────────────────────────────────────────────────────────────
WV_ROW_RE = re.compile(
    r'<li[^>]*>\s*<!--class="bg" -->\s*<div class="tit">(.*?)</li>', re.S)


def src_wevity(today: date, fetch_pages: bool) -> list[Rec]:
    """위비티(wevity.com) — 공모전 공개 목록 3쪽 + 상세의 접수기간·상금.

    robots.txt 는 Allow:/ 만 둔다. 목록의 D-day 는 일 단위라 정확하고,
    상세에서 접수 마감일과 시상내역을 한 번만 받아 캐시에 남긴다.
    """
    cache = detail_cache("wevity") if fetch_pages else {}
    basic: list[tuple[str, Rec]] = []
    seen: set[str] = set()
    for gp in (1, 2, 3):
        try:
            page = http_get(f"https://www.wevity.com/?c=find&s=1&gub=1&gp={gp}", timeout=30)
        except Exception:
            if gp == 1:
                raise
            break
        i = page.find('<div class="ms-list">')
        if i < 0:
            continue
        seg = page[i:page.find("<!-- section6 end -->", i) if page.find("<!-- section6 end -->", i) > 0 else len(page)]
        for row in WV_ROW_RE.findall(seg):
            a = re.search(r'<a href="([^"]*)">(.*?)</a>', row, re.S)
            if not a:
                continue
            url = html.unescape(a.group(1))
            if "gbn=view" not in url:
                continue
            ix = re.search(r"ix=(\d+)", url)
            if not ix or ix.group(1) in seen:
                continue
            seen.add(ix.group(1))
            raw_title = re.sub(r"<span[^>]*stat[^>]*>.*?</span>", " ", a.group(2), flags=re.S)
            title = clean_text(raw_title, 160)
            if not title:
                continue
            status_m = re.search(r'<span class="dday[^"]*">([^<]*)</span>', row)
            status = clean_text(status_m.group(1), 10) if status_m else ""
            if status in {"마감", "접수예정"}:
                continue
            field_m = re.search(r"분야\s*:\s*([^<]*)", row)
            fields = clean_text(field_m.group(1), 120) if field_m else ""
            # 서포터즈·봉사 모집만 있는 건은 공모전이 아니라 대외활동이므로 뺀다
            fset = {f.strip() for f in fields.split(",") if f.strip()}
            if fset and fset <= {"대외활동/서포터즈", "봉사활동", "취업/창업", "기타"}:
                continue
            dday_m = re.search(r"(D-\d+|D-DAY)", row)
            deadline = None
            if dday_m:
                n = re.search(r"D-(\d+)", dday_m.group(1))
                deadline = (today + timedelta(days=int(n.group(1)))).isoformat() if n else today.isoformat()
            organ = re.search(r'<div class="organ">([^<]*)</div>', row)
            host = clean_text(organ.group(1), 60) if organ else ""
            tags = contest_tags(title)
            rec = Rec(
                source="wevity",
                title=title,
                entry_url="https://www.wevity.com/" + url,
                host=host,
                category="contest",
                deadline=deadline,
                eligibility="",
                source_url="https://www.wevity.com/" + url,
                source_id=ix.group(1),
                note=("분야 " + fields) if fields else "",
                platform_hint="own_site",
                tags=tags[:3],
            )
            rec.requires = {"login": False, "sns": False, "identity": False, "app": False,
                            "captcha": False, "purchase": False}
            basic.append((ix.group(1), rec))

    if fetch_pages and basic:
        def one(ix: str) -> dict:
            text = plain_text(http_get(
                f"https://www.wevity.com/?c=find&s=1&gub=1&gbn=view&gp=1&ix={ix}", timeout=25), 20000)
            got: dict = {}
            m = re.search(r"접수기간\s*(\d{4}-\d{2}-\d{2})\s*~\s*(\d{4}-\d{2}-\d{2})", text)
            if m:
                got["deadline"] = m.group(2)
            m = re.search(r"주최/주관\s*(.{2,40}?)\s*(?:후원/협찬|접수기간)", text)
            if m:
                got["host"] = clean_text(m.group(1), 60)
            m = re.search(r"응모대상\s*(.{1,30}?)\s*주최/주관", text)
            if m:
                got["who"] = clean_text(m.group(1), 40)
            parts = []
            m = re.search(r"총 상금\s*((?:(?!1등 상금|홈페이지|첨부파일).){0,40}?)\s*1등 상금\s*((?:(?!홈페이지|첨부파일).){0,80}?)\s*(?:홈페이지|첨부파일)", text)
            if m:
                total, first = clean_text(m.group(1), 20), clean_text(m.group(2), 20)
                if total and total not in {"전체", "다양한 혜택", "없음", "-"}:
                    parts.append("총 " + total)
                if first and first not in {"다양한 혜택", "없음", "-"}:
                    parts.append("1등 " + first)
            m = re.search(r"■\s*시상내역\s*[:：]\s*(.{5,120}?)(?:\s*[-■]|\s*문의)", text)
            if m:
                got["award"] = clean_text(m.group(1), 120)
            if parts:
                got["prize"] = prize_from_award(" · ".join(parts))
            elif got.get("award"):
                got["prize"] = got["award"]
            m = re.search(r"홈페이지\s*(https?://[^\s]+)", text)
            if m:
                got["home"] = m.group(1)
            return got

        cached_details([i for i, _ in basic], cache, one)
        save_detail_cache("wevity", cache)

    out: list[Rec] = []
    for ix, rec in basic:
        d = cache.get(ix) or {}
        if d.get("deadline"):
            rec.deadline = d["deadline"]
        if d.get("host"):
            rec.host = d["host"]
        if d.get("who"):
            rec.eligibility = d["who"]
        prize = d.get("prize") or ""
        if prize:
            rec.prizes = [{"name": prize, "winners": winners_of(prize)}]
            rec.winners = rec.winners or winners_of(prize)
        if d.get("home"):
            rec.note = (rec.note + " 홈페이지 " + d["home"]).strip()
        # 상금이 없고 '모집' 안내만 있는 건은 공모전이 아니라 대외활동이다
        if not rec.prizes and re.search(r"모집|서포터즈|기자단|멘토|봉사|모니터단|교육생", rec.title):
            continue
        out.append(rec)
    return out


# ──────────────────────────────────────────────────────────────
# 공모전 — 씽굿(thinkcontest)
# ──────────────────────────────────────────────────────────────
def src_thinkcontest(today: date, fetch_pages: bool) -> list[Rec]:
    """씽굿(thinkcontest.com) — 공개 목록 JSON.

    목록 화면이 쓰는 subList.do 를 그대로 호출한다(로그인 불필요, robots Allow).
    응답에 접수기간·주최·상금·응모대상이 모두 들어 있어 상세를 따로 받지 않는다.
    최근 등록 4쪽까지 보고 '접수중·마감임박'만 남긴다.
    """
    payloads = [{"recordsPerPage": 10, "currentPageNo": p, "searchStatus": "Y",
                 "sidx": "", "sord": ""} for p in (1, 2, 3, 4)]
    out: list[Rec] = []
    seen: set[str] = set()
    for body in payloads:
        req = urllib.request.Request(
            "https://www.thinkcontest.com/thinkgood/user/contest/subList.do",
            data=json.dumps(body).encode("utf-8"),
            headers={"User-Agent": UA, "Content-Type": "application/json",
                     "Accept": "application/json",
                     "Referer": "https://www.thinkcontest.com/thinkgood/user/contest/index.do"})
        with urllib.request.urlopen(req, timeout=30) as res:
            data = json.loads(res.read().decode("utf-8", "replace"))
        rows = data.get("listJsonData") or []
        if not rows:
            break
        for r in rows:
            if (r.get("reg_type") or "contest") != "contest":
                continue
            pk = str(r.get("contest_pk") or "")
            if not pk or pk in seen:
                continue
            seen.add(pk)
            title = clean_text(r.get("program_nm") or "", 160)
            if not title:
                continue
            process = clean_text(r.get("process_nm") or "", 10)
            if process and process not in {"접수중", "마감임박"}:
                continue
            deadline, _ = parse_date(r.get("finish_dt") or r.get("receive_period") or "", today)
            if not deadline:
                continue
            prize = clean_text(r.get("prize_money") or "", 60)
            award = clean_text(r.get("award_type_etc") or "", 40)
            if prize and prize not in "총상금":
                if "원" not in prize and not re.search(r"[A-Za-z]", prize):
                    prize = prize + "원"
                if not prize.startswith("상금"):
                    prize = "상금 " + prize
            who = clean_text(r.get("enter_qualified_etc") or "", 50)
            host = clean_text(r.get("host_company") or r.get("supervises_company") or "", 60)
            syllabus = plain_text(r.get("competition_syllabus") or "", 1200)
            tags = contest_tags(title, syllabus)
            rec = Rec(
                source="thinkcontest",
                title=title,
                entry_url=f"https://www.thinkcontest.com/thinkgood/user/contest/view.do?contest_pk={pk}",
                host=host,
                category="contest",
                deadline=deadline,
                prizes=[{"name": prize or award, "winners": None}] if (prize or award) else [],
                eligibility=who,
                requires={"login": False, "sns": False, "identity": False, "app": False,
                          "captcha": False, "purchase": False},
                source_url=f"https://www.thinkcontest.com/thinkgood/user/contest/view.do?contest_pk={pk}",
                source_id=pk,
                note=clean_text(r.get("homepage_nm") or "", 40),
                platform_hint="own_site",
                tags=tags,
            )
            home = (r.get("hompage_url") or "").strip()
            if home.startswith("http"):
                rec.note = (rec.note + " " + home).strip()
            # 상금이 없고 모집·오디션 안내만 있는 건은 공모전이 아니라 대외활동이다
            if not rec.prizes and re.search(r"모집|오디션|서포터즈|기자단|멘토|모니터", title):
                continue
            out.append(rec)
    return out


# ──────────────────────────────────────────────────────────────
# 공모전 — 콘테스트코리아
# ──────────────────────────────────────────────────────────────
CK_ROW_RE = re.compile(
    r'<li[^>]*>(?:(?!</li>).)*?<div class="title">\s*<a href="(view\.php[^"]*)">(.*?)</a>'
    r'.*?<li class="icon_1"><strong>주최</strong>\s*\.\s*(.*?)</li>'
    r'.*?<span class="step-1"><em>접수</em>\s*(.*?)</span>'
    r'.*?<span class="day"[^>]*>(.*?)</span>\s*<span class="condition"[^>]*>(.*?)</span>', re.S)


def src_contestkorea(today: date, fetch_pages: bool) -> list[Rec]:
    """콘테스트코리아(contestkorea.com) — 마감 임박순 목록 2쪽 + 상세 시상내역.

    로그인 없이 열리는 목록(/sub/list.php)을 쓰고, 상세에서 시상내역·접수기간을
    한 번만 받아 캐시한다. robots.txt 는 Allow:/ 뿐이다.
    """
    cache = detail_cache("contestkorea") if fetch_pages else {}
    basic: list[tuple[str, Rec]] = []
    seen: set[str] = set()
    base = ("https://www.contestkorea.com/sub/list.php?displayrow=12&int_gbn=1&Txt_sGn=1"
            "&Txt_key=all&Txt_word=&Txt_bcode=&Txt_code1=&Txt_aarea=&Txt_area="
            "&Txt_sortkey=a.str_aedate&Txt_sortword=asc&Txt_ahost=&Txt_host=&Txt_award="
            "&Txt_award2=&Txt_code3=&Txt_tipyn=&Txt_comment=&Txt_resultyn=&Txt_actcode=&page={}")
    for page_no in (1, 2):
        try:
            page = http_get(base.format(page_no), timeout=30)
        except Exception:
            if page_no == 1:
                raise
            break
        i = page.find("list_style_2")
        if i < 0:
            continue
        for url, title_html, host, period, dday, cond in CK_ROW_RE.findall(page[i:]):
            cond = clean_text(cond, 10)
            if cond in {"접수예정", "마감", "심사중", "발표"}:
                continue
            title_m = re.search(r'<span class="txt">(.*?)</span>', title_html, re.S)
            title = clean_text(title_m.group(1) if title_m else title_html, 160)
            if not title:
                continue
            entry = "https://www.contestkorea.com/sub/" + html.unescape(url)
            if entry in seen:
                continue
            seen.add(entry)
            sid = re.search(r"str_no=([^&]+)", entry)
            deadline, _ = range_end(period, today)
            if not deadline and "D-" in dday:
                n = re.search(r"D-(\d+)", dday)
                if n:
                    deadline = (today + timedelta(days=int(n.group(1)))).isoformat()
            if not deadline:
                continue
            cat_m = re.search(r'<span class="category">([^<]*)</span>', title_html)
            field = clean_text(cat_m.group(1), 40) if cat_m else ""
            host = clean_text(host, 60)
            tags = contest_tags(title, field)
            rec = Rec(
                source="contestkorea",
                title=title,
                entry_url=entry,
                host=host,
                category="contest",
                deadline=deadline,
                source_url=entry,
                source_id=sid.group(1) if sid else entry,
                note=("분야 " + field) if field else "",
                platform_hint="own_site",
                tags=tags[:3],
            )
            rec.requires = {"login": False, "sns": False, "identity": False, "app": False,
                            "captcha": False, "purchase": False}
            basic.append((rec.source_id, rec))

    if fetch_pages and basic:
        by_id = {i: r for i, r in basic}

        def one(sid: str) -> dict:
            rec = by_id[sid]
            text = plain_text(http_get(rec.entry_url, timeout=25), 20000)
            got: dict = {}
            m = re.search(r"접수기간\s*(\d{4})\.(\d{2})\.(\d{2})\s*~\s*(\d{4})\.(\d{2})\.(\d{2})", text)
            if m:
                got["deadline"] = f"{m.group(4)}-{m.group(5)}-{m.group(6)}"
            m = re.search(r"시상내역\s*(.{2,130}?)\s*(?:홈페이지|접수방법|참가비용|콘코)", text)
            if m:
                got["prize"] = normalize_contest_prize(m.group(1))
            m = re.search(r"참가대상\s*(.{0,60}?)\s*접수기간", text)
            if m:
                who = re.sub(r"\s*,\s*", ", ", clean_text(m.group(1), 60)).strip()
                who = re.sub(r"^해당자\s*▶?\s*\(", "", who)
                if ")" in who:
                    who = who.split(")")[0]
                got["who"] = who.strip(" ,")
            m = re.search(r"주최\s*\.\s*주관\s*(.{2,40}?)\s*대표분야", text)
            if m:
                got["host"] = clean_text(m.group(1), 60)
            m = re.search(r"(https?%3A[^\s\"']+|https?://(?!www\.contestkorea)[^\s\"']+)", text)
            if m and "contestkorea" not in m.group(1):
                got["home"] = urllib.parse.unquote(m.group(1))
            return got

        cached_details([i for i, _ in basic], cache, one)
        save_detail_cache("contestkorea", cache)

    out: list[Rec] = []
    for sid, rec in basic:
        d = cache.get(sid) or {}
        if d.get("deadline"):
            rec.deadline = d["deadline"]
        if d.get("prize"):
            rec.prizes = [{"name": d["prize"], "winners": winners_of(d["prize"])}]
            rec.winners = winners_of(d["prize"])
        if d.get("who"):
            rec.eligibility = d["who"]
        if d.get("host"):
            rec.host = d["host"]
        if d.get("home"):
            rec.note = (rec.note + " 홈페이지 " + d["home"]).strip()
        # 상금 없이 모집·오디션 안내만 있는 건은 공모전이 아니라 대외활동이다
        if not rec.prizes and re.search(r"모집|오디션|서포터즈|기자단|멘토|봉사|모니터", rec.title):
            continue
        out.append(rec)
    return out


# ──────────────────────────────────────────────────────────────
# 공모전 — 올콘
# ──────────────────────────────────────────────────────────────
def src_allcon(today: date, fetch_pages: bool) -> list[Rec]:
    """올콘(all-con.co.kr) — 진행 중 공모전 목록(공개 JSON) 전체.

    목록 화면이 쓰는 ajax.contest_list.php 를 그대로 읽는다(로그인 불필요).
    응답에 기간·주최·진행상태가 있고, 상세는 /view/contest/{번호} 로 바로 열린다.
    """
    out: list[Rec] = []
    seen: set[str] = set()
    for page_no in range(1, 9):
        url = ("https://www.all-con.co.kr/page/ajax.contest_list.php"
               f"?dataRows=15&page={page_no}&t=1")
        req = urllib.request.Request(url, headers={
            "User-Agent": UA, "Accept": "application/json",
            "Referer": "https://www.all-con.co.kr/list/contest/1",
            "X-Requested-With": "XMLHttpRequest"})
        with urllib.request.urlopen(req, timeout=25) as res:
            data = json.loads(res.read().decode("utf-8", "replace"))
        rows = data.get("rows") or []
        if not rows:
            break
        for r in rows:
            srl = str(r.get("cl_srl") or "").strip()
            if not srl or srl in seen:
                continue
            seen.add(srl)
            title = clean_text(r.get("cl_title") or "", 160)
            title = re.sub(r"\s*(새글|N새글)$", "", title).strip()
            if not title:
                continue
            status = plain_text(r.get("cl_status") or "", 20)
            if status and "접수중" not in status and "마감임박" not in status:
                continue
            deadline, _ = range_end(r.get("cl_date") or "", today)
            if not deadline:
                continue
            host = clean_text(r.get("cl_host") or "", 60)
            cate = plain_text(r.get("cl_cate") or "", 60)
            field = cate.split(" ")[0] if cate else ""
            tags = contest_tags(title)
            rec = Rec(
                source="allcon",
                title=title,
                entry_url=f"https://www.all-con.co.kr/view/contest/{srl}",
                host=host,
                category="contest",
                deadline=deadline,
                source_url=f"https://www.all-con.co.kr/view/contest/{srl}",
                source_id=srl,
                note=("분야 " + cate) if cate else "",
                platform_hint="own_site",
                tags=tags[:3],
            )
            rec.requires = {"login": False, "sns": False, "identity": False, "app": False,
                            "captcha": False, "purchase": False}
            out.append(rec)
        if page_no >= int(data.get("totalPage") or 1):
            break
    return out


# ──────────────────────────────────────────────────────────────
# 모아득 (moadeuk.com) — 공개 목록 + 상세 페이지
# ──────────────────────────────────────────────────────────────
# 모아득은 Next.js 앱이라 첫 목록 화면에 20건만 그리고 나머지는 /api/giveaways/list 로
# 더 불러온다. robots.txt 가 /api/ 를 금지하므로 API 는 쓰지 않고, 공개된 sitemap.xml 의
# 상세 주소(/giveaways/auto-…)를 따라가 상세 페이지에서 응모 정보를 읽는다.
# 상세 페이지는 거의 바뀌지 않으므로 cache/moadeuk_pages.json 에 파싱 결과를 남겨
# 다음 실행부터는 새 주소만 받는다. 응모하러 가기 버튼의 href 가 주최사 실제 응모 링크다.
MOADEUK_CACHE = TOOLS / "cache" / "moadeuk_pages.json"
MOADEUK_TTL_DAYS = 10

MOADEUK_CATEGORY = {
    "간단 응모": "event", "설문·투표": "survey",
    "작품 공모전": "contest", "방문·구매·기타": "other",
}


def moadeuk_category(tag: str, text: str) -> str:
    """모아득 목록의 유형 배지 → 레이더 분류. 배지가 없으면 참여 방식 문구로 추정."""
    if tag in MOADEUK_CATEGORY:
        return MOADEUK_CATEGORY[tag]
    t = text or ""
    if re.search(r"투표", t):
        return "vote"
    if re.search(r"퀴즈|퍼즐|정답\s*맞히|넌센스", t):
        return "quiz"
    if re.search(r"설문|만족도\s*조사|서베이|알림\s*받기", t):
        return "survey"
    if re.search(r"콘테스트|contest", t, re.I):
        return "contest"
    if re.search(r"공모전|공모|작품\s*공모|릴스|영상\s*공모", t):
        return "contest"
    if re.search(r"체험단|서포터즈|기자단|테스터", t):
        return "trial"
    if re.search(r"앱테크|출석\s*체크|걷기|리워드\s*앱", t):
        return "apptech"
    return "event"


def moadeuk_parse_detail(url: str, h: str, tag: str = "") -> dict | None:
    """모아득 상세 페이지 1장 → 캐시에 넣을 레코드."""
    body = re.sub(r"<svg.*?</svg>", " ", h, flags=re.S)
    facts: dict[str, str] = {}
    for dt, dd in re.findall(r"<dt>(.*?)</dt>\s*<dd>(.*?)</dd>", body, re.S):
        key = clean_text(dt, 20)
        if key and key not in facts:
            facts[key] = clean_text(dd, 300)

    m = re.search(r"<h1>(.*?)</h1>", body, re.S)
    title = clean_text(m.group(1), 160) if m else ""
    if not title:
        m = re.search(r'<meta property="og:title" content="([^"]+)"', h)
        title = clean_text(m.group(1), 160) if m else ""
    if not title:
        return None

    host = facts.get("주최사", "") or facts.get("주최", "")
    prize = ""
    mp = re.search(r'class="_91Ikpa_prize">(.*?)</p>', body, re.S)
    if mp:
        prize = clean_text(mp.group(1), 140)
    period = facts.get("응모기간", "")
    tail = period.split("~")[-1] if "~" in period else period
    deadline, dtime = parse_date(tail, today_hint(period))
    how = facts.get("참여 방식", "")
    winners = winners_of(facts.get("총 당첨자 수", "")) or winners_of(prize)
    announce, _ = parse_date(facts.get("당첨자 발표일", ""), today_hint(period)) if facts.get("당첨자 발표일") else (None, "")

    entry = ""
    me = re.search(r'class="_91Ikpa_primary"[^>]*href="([^"]+)"', h)
    if me:
        entry = html.unescape(me.group(1)).strip()
    else:
        me = re.search(r'href="(https?://[^"]+)"[^>]*>\s*응모하러 가기', h)
        if me:
            entry = html.unescape(me.group(1)).strip()
    if entry and "moadeuk.com" in entry:
        entry = ""

    return {
        "title": title,
        "host": host,
        "category": moadeuk_category(tag, " ".join([title, prize, how])),
        "prize": prize,
        "winners": winners,
        "deadline": deadline,
        "deadlineTime": dtime,
        "entry": entry,
        "how": clean_text(how, 200),
        "announcedAt": announce or "",
        "period": clean_text(period, 60),
    }


def today_hint(text: str) -> date:
    """연도가 안 적힌 날짜를 읽을 때 쓸 기준일(연도가 적혀 있으면 상관없다)."""
    return datetime.now(KST).date()


def src_moadeuk(today: date, fetch_pages: bool) -> list[Rec]:
    if not fetch_pages:
        return []
    urls: list[str] = []
    seen: set[str] = set()
    sm = http_get("https://moadeuk.com/sitemap.xml", timeout=45)
    for u in re.findall(r"<loc>(https://moadeuk\.com/giveaways/auto-[^<]+)</loc>", sm):
        if u not in seen:
            seen.add(u)
            urls.append(u)
    tags: dict[str, str] = {}
    try:
        lst = http_get("https://moadeuk.com/giveaways", timeout=35)
        for art in re.findall(r'<article class="IjjphG_event">(.*?)</article>', lst, re.S):
            mu = re.search(r'href="(/giveaways/auto-[^"]+)"', art)
            mt = re.search(r'class="IjjphG_tag[^"]*">(.*?)</span>', art, re.S)
            if mu:
                u = "https://moadeuk.com" + html.unescape(mu.group(1))
                if mt:
                    tags[u] = clean_text(mt.group(1), 20)
                if u not in seen:
                    seen.add(u)
                    urls.append(u)
    except Exception:  # noqa: BLE001 — 목록 페이지는 보강용, 실패해도 sitemap 으로 진행
        pass

    cache: dict[str, dict] = {}
    if MOADEUK_CACHE.exists():
        try:
            cache = json.loads(MOADEUK_CACHE.read_text("utf-8"))
        except Exception:  # noqa: BLE001
            cache = {}

    fresh_after = (datetime.now(KST).date() - timedelta(days=MOADEUK_TTL_DAYS)).isoformat()
    todo = [u for u in urls
            if u not in cache or not (cache[u].get("rec") or {}).get("title")
            or (cache[u].get("at") or "") < fresh_after]

    def one(u: str) -> tuple[str, dict | None]:
        try:
            time.sleep(0.12)
            rec = moadeuk_parse_detail(u, http_get(u, timeout=25, retries=1), tags.get(u, ""))
            return u, rec
        except Exception:  # noqa: BLE001 — 한 장 실패는 다음 실행에서 다시
            return u, None

    if todo:
        with ThreadPoolExecutor(max_workers=6) as ex:
            for u, rec in ex.map(one, todo):
                if rec:
                    cache[u] = {"at": datetime.now(KST).date().isoformat(), "rec": rec}

    # sitemap 에서 사라진(1년 넘은) 주소는 캐시에서도 정리한다
    live = set(urls)
    cache = {u: v for u, v in cache.items() if u in live or (v.get("rec") or {}).get("deadline", "") >= today.isoformat()}
    MOADEUK_CACHE.parent.mkdir(parents=True, exist_ok=True)
    MOADEUK_CACHE.write_text(json.dumps(cache, ensure_ascii=False, indent=1, sort_keys=True), "utf-8")

    out: list[Rec] = []
    for u in urls:
        rec = (cache.get(u) or {}).get("rec") or {}
        if not rec.get("title"):
            continue
        prize = rec.get("prize", "")
        w = rec.get("winners")
        req = infer_requires(" ".join([rec.get("how", ""), rec.get("title", "")]),
                             detect_platform(rec.get("entry", ""), rec.get("title", "")))
        out.append(Rec(
            source="moadeuk",
            title=rec["title"],
            entry_url=rec.get("entry") or None,
            host=rec.get("host", ""),
            category=rec.get("category", "event"),
            deadline=rec.get("deadline"),
            deadline_time=rec.get("deadlineTime", ""),
            prizes=[{"name": clean_prize(prize), "winners": w}] if clean_prize(prize) else [],
            winners=w,
            requires=req,
            source_url=u,
            source_id=u.rsplit("/", 1)[-1],
            announced_at=rec.get("announcedAt", ""),
            note=rec.get("how", ""),
        ))
    return out


# ──────────────────────────────────────────────────────────────
# 이벤트 코리아 (events.kr) — 공개 목록 16쪽 + 상세 페이지
# ──────────────────────────────────────────────────────────────
# robots.txt 가 / 만 막고 목록·상세는 허용한다. 목록(/?page=N)에 유형·주최·경품·마감이,
# 상세(event.php?id=N)에 기간·당첨자·발표일과 본문 안의 실제 응모 링크가 있다.
EVENTSKR_CACHE = TOOLS / "cache" / "eventskr_pages.json"
EVENTSKR_CATEGORY = {
    "공모전": "contest", "공유/초대": "follow", "단순응모": "event", "사전신청": "event",
    "설문/투표": "survey", "세미나": "event", "소문내기": "follow", "인증샷": "comment",
    "작문/댓글": "comment", "체험단/테스터": "trial", "퀴즈응모": "quiz", "회원가입": "event",
}


def eventskr_date(raw: str, today: date) -> tuple[str | None, str]:
    """'12/15', '2026.12.15', '2026년 12월 15일' 표기를 날짜로."""
    s = raw or ""
    m = re.search(r"(\d{4})[-./년]\s*(\d{1,2})[-./월]\s*(\d{1,2})", s)
    if m:
        return parse_date(f"{m.group(1)}.{m.group(2)}.{m.group(3)}", today)
    m = re.search(r"(\d{1,2})/(\d{1,2})", s)
    if m:
        mo, d = int(m.group(1)), int(m.group(2))
        try:
            day = date(today.year, mo, d)
        except ValueError:
            return None, ""
        if day < today - timedelta(days=120):
            try:
                day = date(today.year + 1, mo, d)
            except ValueError:
                return None, ""
        return day.isoformat(), ""
    return parse_date(s, today)


def eventskr_entry(h: str, eid: str = "") -> str:
    """상세의 '응모 페이지로 이동'(event_outlink.php) 목적지 → 본문 링크 순으로 고른다."""
    if eid and re.search(rf'event_outlink\.php\?id={eid}', h):
        real = resolve_redirect(f"https://events.kr/event_outlink.php?id={eid}",
                                base="https://events.kr", hops=3)
        if real and "events.kr" not in real:
            return real
    links = [html.unescape(x) for x in re.findall(r'href="(https?://[^"]+)"', h)]
    keep = []
    for u in links:
        host = urllib.parse.urlparse(u).netloc.lower()
        if not host or "events.kr" in host or host in {"webworks.co.kr", "www.webworks.co.kr"}:
            continue
        if any(k in host for k in ("jsdelivr", "googleapis", "gstatic", "google.com", "bootstrap")):
            continue
        keep.append(u)
    for u in keep:
        if FORM_RE.match(u) or "naver.me" in u:
            return u
    pref = ("form.", "docs.google", "smore", "moaform", "naver.me", "instagram.com", "youtube.com",
            "blog.naver", "facebook.com", "kakao")
    for k in pref:
        for u in keep:
            if k in u:
                return u
    return keep[0] if keep else ""


def src_eventskr(today: date, fetch_pages: bool) -> list[Rec]:
    cards: dict[str, dict] = {}
    for page_no in range(1, 26):
        page = http_get(f"https://events.kr/?page={page_no}", timeout=35)
        rows = re.findall(r'<tr class="event-list-row">(.*?)</tr>', page, re.S)
        if not rows:
            break
        new = 0
        for row in rows:
            mi = re.search(r'event\.php\?id=(\d+)', row)
            if not mi:
                continue
            eid = mi.group(1)
            if eid in cards:
                continue
            new += 1
            mc = re.search(r'class="category-badge">\s*(.*?)\s*</span>', row, re.S)
            mh = re.search(r'class="text-muted event-host">(.*?)</span>', row, re.S)
            mt = re.search(r'class="event-title-text"[^>]*>(.*?)</strong>', row, re.S)
            mp = re.search(r'title="([^"]{4,400})"', row, re.S)
            md = re.search(r'마감:\s*([0-9./년월일 ]+)', row)
            cards[eid] = {
                "id": eid,
                "category": clean_text(mc.group(1), 20) if mc else "",
                "host": clean_text(mh.group(1), 60).strip("[] ") if mh else "",
                "title": clean_text(mt.group(1), 160) if mt else "",
                "prize": clean_text(mp.group(1), 200) if mp else "",
                "deadline_raw": clean_text(md.group(1), 30) if md else "",
            }
        if not new:
            break

    cache: dict[str, dict] = {}
    if EVENTSKR_CACHE.exists():
        try:
            cache = json.loads(EVENTSKR_CACHE.read_text("utf-8"))
        except Exception:  # noqa: BLE001
            cache = {}

    todo = [eid for eid in cards if eid not in cache]

    def one(eid: str) -> tuple[str, dict]:
        try:
            time.sleep(0.1)
            h = http_get(f"https://events.kr/event.php?id={eid}", timeout=25, retries=1)
            facts = {clean_text(dt, 12): clean_text(dd, 200) for dt, dd in
                     re.findall(r"<dt>\s*(?:<i[^>]*></i>)?\s*([^<]{1,12})\s*</dt>\s*<dd[^>]*>(.*?)</dd>", h, re.S)}
            body = re.sub(r"<svg.*?</svg>", " ", h, flags=re.S)
            mi = re.search(r"<h1[^>]*>(.*?)</h1>", body, re.S)
            return eid, {
                "entry": eventskr_entry(h, eid),
                "title": clean_text(mi.group(1), 160) if mi else "",
                "host": facts.get("주최", ""),
                "winners": winners_of(facts.get("당첨자", "")),
                "announcedAt": (eventskr_date(facts.get("발표일", ""), today)[0] or "") if facts.get("발표일") else "",
            }
        except Exception:  # noqa: BLE001
            return eid, {}

    if fetch_pages and todo:
        with ThreadPoolExecutor(max_workers=6) as ex:
            for eid, info in ex.map(one, todo):
                if info:
                    cache[eid] = info
        EVENTSKR_CACHE.parent.mkdir(parents=True, exist_ok=True)
        EVENTSKR_CACHE.write_text(json.dumps(cache, ensure_ascii=False, indent=1, sort_keys=True), "utf-8")

    out: list[Rec] = []
    for eid, c in cards.items():
        if c["category"] == "세미나":  # 유료 교육·설명회 안내는 경품 응모가 아니다
            continue
        info = cache.get(eid) or {}
        title = c["title"] or info.get("title", "")
        if not title:
            continue
        entry = info.get("entry", "")
        deadline, dtime = eventskr_date(c["deadline_raw"], today)
        prize = c["prize"]
        w = info.get("winners") or winners_of(prize)
        out.append(Rec(
            source="eventskr",
            title=title,
            entry_url=entry or None,
            host=c["host"] or info.get("host", ""),
            category=EVENTSKR_CATEGORY.get(c["category"], "event"),
            deadline=deadline,
            deadline_time=dtime,
            prizes=[{"name": clean_prize(prize), "winners": w}] if clean_prize(prize) else [],
            winners=w,
            requires=infer_requires(" ".join([title, prize]), detect_platform(entry, title)),
            source_url=f"https://events.kr/event.php?id={eid}",
            source_id=eid,
            announced_at=info.get("announcedAt", ""),
        ))
    return out


# ──────────────────────────────────────────────────────────────
# JS 리터럴 읽기 — 이벤트 데이터를 JS 파일로 공개한 사이트용
# ──────────────────────────────────────────────────────────────
def js_value(s: str, i: int = 0) -> tuple[object, int]:
    r"""JS 객체·배열 리터럴의 한 값을 읽는다(작은따옴표·따옴표 없는 키·주석·끝 쉼표 허용).

    data.js 처럼 JSON 이 아니라 JS 객체로 데이터를 공개한 사이트에서 쓴다.
    문자열 이스케이프(\' \" \n \uXXXX)까지 처리하고, 읽지 못하면 ValueError 를 올린다.
    """
    n = len(s)

    def skip(j: int) -> int:
        while j < n:
            if s[j] in " \t\r\n":
                j += 1
            elif s.startswith("//", j):
                k = s.find("\n", j)
                j = n if k < 0 else k + 1
            elif s.startswith("/*", j):
                k = s.find("*/", j + 2)
                j = n if k < 0 else k + 2
            else:
                break
        return j

    i = skip(i)
    if i >= n:
        raise ValueError("리터럴 끝")
    ch = s[i]
    if ch in "'\"":
        quote, j, buf = ch, i + 1, []
        while j < n:
            c = s[j]
            if c == "\\":
                nxt = s[j + 1:j + 2]
                if nxt == "u":
                    try:
                        buf.append(chr(int(s[j + 2:j + 6], 16)))
                        j += 6
                        continue
                    except ValueError:
                        buf.append(nxt)
                        j += 2
                        continue
                buf.append({"n": "\n", "t": "\t", "r": "\r", "b": "\b", "f": "\f"}.get(nxt, nxt))
                j += 2
                continue
            if c == quote:
                return "".join(buf), j + 1
            buf.append(c)
            j += 1
        raise ValueError("문자열 닫히지 않음")
    if ch == "[":
        out: list = []
        j = skip(i + 1)
        while j < n and s[j] != "]":
            val, j = js_value(s, j)
            out.append(val)
            j = skip(j)
            if j < n and s[j] == ",":
                j = skip(j + 1)
        return out, j + 1
    if ch == "{":
        out_d: dict = {}
        j = skip(i + 1)
        while j < n and s[j] != "}":
            if s[j] in "'\"":
                key, j = js_value(s, j)
            else:
                m = re.match(r"[A-Za-z_$][\w$]*", s[j:])
                if not m:
                    raise ValueError(f"키를 읽을 수 없음: {s[j:j + 20]!r}")
                key, j = m.group(0), j + m.end()
            j = skip(j)
            if j >= n or s[j] != ":":
                raise ValueError(f"':' 가 없음: {s[j:j + 20]!r}")
            val, j = js_value(s, j + 1)
            out_d[str(key)] = val
            j = skip(j)
            if j < n and s[j] == ",":
                j = skip(j + 1)
        return out_d, j + 1
    m = re.match(r"-?\d+(?:\.\d+)?(?:[eE][+-]?\d+)?", s[i:])
    if m:
        raw = m.group(0)
        return (float(raw) if any(c in raw for c in ".eE") else int(raw)), i + m.end()
    m = re.match(r"(true|false|null|undefined)", s[i:])
    if m:
        word = m.group(1)
        return {"true": True, "false": False}.get(word), i + m.end()
    raise ValueError(f"값을 읽을 수 없음: {s[i:i + 30]!r}")


def js_object_after(text: str, marker: str) -> dict:
    """'window.X = {...}' 처럼 이름이 붙은 JS 객체 리터럴을 읽는다."""
    i = text.find(marker)
    if i < 0:
        raise ValueError(f"{marker} 없음")
    j = text.find("{", i)
    if j < 0:
        raise ValueError(f"{marker} 뒤에 객체 없음")
    val, _ = js_value(text, j)
    if not isinstance(val, dict):
        raise ValueError(f"{marker} 는 객체가 아님")
    return val


# ──────────────────────────────────────────────────────────────
# 응모천국 (eungcheon.com) — 공개 목록 JSON
# ──────────────────────────────────────────────────────────────
# 응모천국은 첫 화면이 https://eungcheon.com/events.json 을 그대로 읽어 카드를 그린다.
# 이 공개 파일의 url 이 주최 측 실제 응모 링크(인스타 게시물·유튜브·네이버폼·공식 페이지)이고,
# 마감일·경품·주최·참여 방식이 함께 들어 있어 상세 페이지를 따로 받지 않는다.
# 상세 페이지는 같은 값을 다시 그리므로 sourceUrl 로만 남 모자란 곳을 열어 볼 수 있게 한다.
EUNGCHEON_CAT = {
    "댓글/구독": "comment", "설문/퀴즈": "survey", "공모전": "contest",
    "래플": "event", "서포터즈": "trial", "기타": "other",
}


def src_eungcheon(today: date, fetch_pages: bool) -> list[Rec]:
    data = json.loads(http_get("https://eungcheon.com/events.json", timeout=45))
    rows = data if isinstance(data, list) else (data.get("events") or [])
    out: list[Rec] = []
    for e in rows:
        if not isinstance(e, dict):
            continue
        title = clean_text(e.get("title", ""), 160)
        entry = (e.get("url") or "").strip()
        if not title or generic_title(title) or not re.match(r"^https?://", entry):
            continue
        deadline, dtime = parse_date(e.get("deadline", ""), today)
        kind = clean_text(e.get("kind", ""), 12)
        cat = EUNGCHEON_CAT.get(kind, "other")
        method = clean_text(e.get("method", ""), 40)
        blob = " ".join([title, method, e.get("prize") or ""])
        if cat == "survey" and re.search(r"퀴즈|퍼즐|정답", blob):
            cat = "quiz"
        elif cat == "other" and re.search(r"투표", blob):
            cat = "vote"
        prize = clean_text(e.get("prize_line") or e.get("prize") or "", 110)
        w = winners_of(prize)
        platform = detect_platform(entry, title, method)
        slug = (e.get("slug") or "").strip()
        rec = Rec(
            source="eungcheon",
            title=title,
            entry_url=entry,
            host=clean_text(e.get("host", ""), 60),
            category=cat,
            deadline=deadline,
            deadline_time=dtime,
            prizes=[{"name": prize, "winners": w}] if prize else [],
            winners=w,
            requires=infer_requires(" ".join([method, e.get("type") or "", e.get("note") or ""]), platform),
            source_url=f"https://eungcheon.com/event/{slug}.html" if slug else "https://eungcheon.com/",
            source_id=slug or url_key(entry) or entry,
            note=clean_text(" · ".join(x for x in (kind, method) if x), 120),
            platform_hint=platform,
        )
        apply_region(rec)
        out.append(rec)
    return out


# ──────────────────────────────────────────────────────────────
# 오늘의 줍줍판 (today-joopjoop-bsi.pages.dev) — 공개 목록 data
# ──────────────────────────────────────────────────────────────
# 첫 화면이 data/events.json 을 읽어 목록을 그린다. 각 항목의 url 이 원문 응모 링크이고
# org·prize·who(당첨 인원)·deadline·auth(참여 조건)가 들어 있다.
JOOPJOOP_CAT = {"이벤트": "event", "체험단": "trial", "설문": "survey",
                "퀴즈": "quiz", "투표": "vote"}


def src_joopjoop(today: date, fetch_pages: bool) -> list[Rec]:
    d = json.loads(http_get("https://today-joopjoop-bsi.pages.dev/data/events.json", timeout=50))
    out: list[Rec] = []
    for e in (d.get("events") or []):
        flags = e.get("flags") or []
        if "sales_promo" in flags:  # 판매·제휴 홍보 글은 경품 응모가 아니다
            continue
        title = clean_text(e.get("title", ""), 160)
        entry = (e.get("url") or "").strip()
        if not title or generic_title(title) or not re.match(r"^https?://", entry):
            continue
        deadline, dtime = parse_date(e.get("deadline", ""), today)
        cat = JOOPJOOP_CAT.get(clean_text(e.get("cat", ""), 10), "other")
        prize = clean_text(e.get("prize", ""), 110)
        if cat == "survey" and re.search(r"퀴즈|퍼즐|정답", f"{title} {prize}"):
            cat = "quiz"
        who = clean_text(e.get("who", ""), 20)
        w = winners_of(who) or winners_of(prize)
        platform = detect_platform(entry, title, e.get("authLabel") or "")
        req = infer_requires("", platform)
        auth = (e.get("auth") or "").strip()
        if auth == "sns":
            req["sns"] = True
        elif auth == "login":
            req["login"] = True
        rec = Rec(
            source="joopjoop",
            title=title,
            entry_url=entry,
            host=clean_text(e.get("org", ""), 60),
            category=cat,
            deadline=deadline,
            deadline_time=dtime,
            prizes=[{"name": prize, "winners": w}] if prize else [],
            winners=w,
            requires=req,
            source_url="https://today-joopjoop-bsi.pages.dev/",
            source_id=url_key(entry) or entry,
            note=clean_text(e.get("authLabel", ""), 60),
            platform_hint=platform,
        )
        if cat == "trial":
            rec.trial_type = "배송형"
        apply_region(rec)
        out.append(rec)
    return out


# ──────────────────────────────────────────────────────────────
# 이벤트모아 (event.bapdodi.cloud) — 목록 카드 + 상세의 공식 응모 링크
# ──────────────────────────────────────────────────────────────
# robots.txt 는 /api/ 만 금지하고 페이지는 모두 허용하므로 목록·상세 HTML 만 읽는다.
# 첫 화면(/) 한 장에 진행 중 이벤트 카드가 전부(1,200여 건) 들어 있고, 카드의 data-* 에
# 마감일·당첨 인원·응모 형태·경품이 있다. 원문 응모 링크는 상세(/event/{id})의 #go 밖에
# 없어서, 처음 보는 상세만 하루 상한(BAPDODI_ENTRY_CAP)까지 받아 캐시에 남긴다.
BAPDODI_CACHE = TOOLS / "cache" / "bapdodi_pages.json"
BAPDODI_TTL_DAYS = 10
BAPDODI_ENTRY_CAP = 400
BAPDODI_CAT = {"quiz": "quiz", "comment": "comment", "survey": "survey", "follow": "follow",
               "photo": "comment", "share": "follow", "simple": "event", "buy": "event",
               "offline": "event", "etc": "other"}


def bapdodi_cards(page: str) -> list[dict]:
    """목록 한 장의 카드들 → data-* 와 카드 안 글자만 뽑은 dict 목록."""
    cards: list[dict] = []
    for seg in re.split(r'(?=<li class="card)', page)[1:]:
        head = re.match(r'<li class="card[^"]*"([^>]*)>', seg)
        if not head:
            continue
        attrs = head.group(1)

        def attr(name: str) -> str:
            m = re.search(rf'{name}="([^"]*)"', attrs)
            return html.unescape(m.group(1)) if m else ""

        eid = attr("data-id")
        if not eid:
            continue
        block = seg[:seg.find("</li>")] if "</li>" in seg else seg
        org = re.search(r'<span class="org">(.*?)</span>', block, re.S)
        title = re.search(rf'<a class="t" href="/event/{eid}">(.*?)</a>', block, re.S)
        gift = re.search(r'<p class="gift-line"><span>경품</span>(.*?)</p>', block, re.S)
        how = re.search(r'<p class="action-line">(.*?)</p>', block, re.S)
        cards.append({
            "id": eid,
            "cat": attr("data-cat"),
            "pf": attr("data-pf"),
            "deadline": attr("data-dl"),
            "winners": attr("data-win"),
            "summary": attr("data-s"),
            "announce": attr("data-r"),
            "host": clean_text(org.group(1), 60) if org else "",
            "title": clean_text(title.group(1), 160) if title else "",
            "prize": clean_text(gift.group(1), 110) if gift else "",
            "how": clean_text(how.group(1), 90) if how else "",
        })
    return cards


def bapdodi_detail(eid: str) -> dict | None:
    """이벤트모아 상세 1장 → 캐시에 넣을 레코드(원문 응모 링크 포함)."""
    h = http_get(f"https://event.bapdodi.cloud/event/{eid}", timeout=25, retries=1)
    head = re.search(r'<article class="ev"([^>]*)>', h)
    h1 = re.search(r'<h1 class="t">(.*?)</h1>', h, re.S)
    if not h1:
        return None
    org = re.search(r'<p class="org org-big">(.*?)</p>', h, re.S)
    gift = re.search(r'<p class="gift-big"><small>경품</small>(.*?)</p>', h, re.S)
    go = re.search(r'<a class="go" id="go" href="([^"]+)"', h)
    how = re.search(r'<section class="box"><h2>참여 방법</h2>\s*<p>(.*?)</p>', h, re.S)
    facts = {clean_text(k, 10): clean_text(v, 40) for k, v in
             re.findall(r"<span>([^<]{1,10})</span><b>(.*?)</b>", h, re.S)}
    attrs = head.group(1) if head else ""
    return {
        "title": clean_text(h1.group(1), 160),
        "host": clean_text(org.group(1), 60) if org else "",
        "prize": clean_text(gift.group(1), 110) if gift else "",
        "entry": html.unescape(go.group(1)).strip() if go else "",
        "how": clean_text(how.group(1), 160) if how else "",
        "deadline": (re.search(r'data-dl="([^"]*)"', attrs).group(1)
                     if re.search(r'data-dl="([^"]*)"', attrs) else ""),
        "announce": (re.search(r'data-r="([^"]*)"', attrs).group(1)
                     if re.search(r'data-r="([^"]*)"', attrs) else ""),
        "winners": facts.get("당첨 인원", ""),
    }


def src_bapdodi(today: date, fetch_pages: bool) -> list[Rec]:
    page = http_get("https://event.bapdodi.cloud/", timeout=60)
    cards = [c for c in bapdodi_cards(page) if c["title"]]

    cache: dict[str, dict] = {}
    if BAPDODI_CACHE.exists():
        try:
            cache = json.loads(BAPDODI_CACHE.read_text("utf-8"))
        except Exception:  # noqa: BLE001
            cache = {}

    fresh_after = (datetime.now(KST).date() - timedelta(days=BAPDODI_TTL_DAYS)).isoformat()
    todo = [c for c in cards
            if (c["deadline"] or "") >= today.isoformat()
            and (c["id"] not in cache or not (cache[c["id"]] or {}).get("entry")
                 or (cache[c["id"]].get("at") or "") < fresh_after)]
    todo.sort(key=lambda c: c["deadline"] or "9999-12-31")
    todo = todo[:BAPDODI_ENTRY_CAP]

    def one(c: dict) -> tuple[str, dict | None]:
        try:
            time.sleep(0.12)
            return c["id"], bapdodi_detail(c["id"])
        except Exception:  # noqa: BLE001 — 한 장 실패는 다음 실행에서 다시
            return c["id"], None

    if fetch_pages and todo:
        with ThreadPoolExecutor(max_workers=5) as ex:
            for eid, info in ex.map(one, todo):
                if isinstance(info, dict):
                    cache[eid] = {**info, "at": datetime.now(KST).date().isoformat()}
        # 오래 보지 않은(이미 지난) 항목은 캐시에서 정리한다
        cache = {k: v for k, v in cache.items()
                 if (v.get("deadline") or "") >= today.isoformat()}
        BAPDODI_CACHE.parent.mkdir(parents=True, exist_ok=True)
        BAPDODI_CACHE.write_text(json.dumps(cache, ensure_ascii=False, indent=0, sort_keys=True), "utf-8")

    out: list[Rec] = []
    for c in cards:
        info = cache.get(c["id"]) or {}
        entry = (info.get("entry") or "").strip()
        prize = c["prize"] or info.get("prize") or c["summary"]
        if re.search(r"공식\s*페이지에서\s*확인|공지\s*참고|상세\s*참고", prize):
            prize = clean_text(c["summary"], 110)
        w = int(c["winners"]) if (c["winners"] or "").isdigit() else winners_of(info.get("winners", ""))
        cat = BAPDODI_CAT.get(c["cat"], "other")
        blob = " ".join([c["title"], prize, c["how"], info.get("how", "")])
        if cat == "other" and re.search(r"퀴즈", blob):
            cat = "quiz"
        elif cat == "other" and re.search(r"설문|만족도", blob):
            cat = "survey"
        elif cat == "other" and re.search(r"투표", blob):
            cat = "vote"
        platform = detect_platform(entry, c["title"], c["how"] + " " + info.get("how", ""))
        rec = Rec(
            source="bapdodi",
            title=c["title"],
            entry_url=entry or None,
            host=c["host"] or info.get("host", ""),
            category=cat,
            deadline=c["deadline"] or None,
            prizes=[{"name": prize, "winners": w}] if prize else [],
            winners=w,
            requires=infer_requires(" ".join([c["how"], info.get("how", "")]), platform),
            source_url=f"https://event.bapdodi.cloud/event/{c['id']}",
            source_id=c["id"],
            announced_at=c["announce"] or info.get("announce", ""),
            note=clean_text(c["how"], 90),
            platform_hint=platform,
        )
        apply_region(rec)
        out.append(rec)
    return out


# ──────────────────────────────────────────────────────────────
# 마이이벤트 (www.myevent.kr) — 진행 이벤트 목록 + 상세의 '참여하기'
# ──────────────────────────────────────────────────────────────
# 목록(/events?status=active)은 서버가 그려 주고, 상세(/events/{id})의 '참여하기' 버튼이
# 주최 측 실제 응모 주소다. 상세는 거의 바뀌지 않아 캐시(TTL 3일)에 남긴다.
# 보험·대출 상담 같은 제휴 광고 글은 경품 응모가 아니라 걸러 낸다.
MYEVENT_CAT = {"퀴즈": "quiz", "설문": "survey", "댓글": "comment", "팔로우": "follow",
               "구독": "follow", "공유": "follow", "인증샷": "comment", "사진": "comment",
               "선착순": "event", "응모": "event", "즉석당첨": "event", "라이브방송": "event",
               "앱설치": "apptech", "기타": "other"}
MYEVENT_CAT_ORDER = ["quiz", "survey", "comment", "follow", "trial", "event", "apptech", "vote", "other"]
MYEVENT_AD_RE = re.compile(r"보험|대출|카드\s*발급|투자\s*상담|펀드|부동산|렌탈|상조|다단계|리딩방")
MYEVENT_AD_CTX_RE = re.compile(r"상담|점검|가입\s*유도|문의|무료\s*진단|전화\s*완료|신청\s*완료")


def myevent_is_ad(*texts: str) -> bool:
    """제휴 광고 성격(보험·대출 상담 등) 글인지 — 상담·가입을 같이 요구하는 경우만."""
    blob = " ".join(t for t in texts if t)
    return bool(MYEVENT_AD_RE.search(blob) and MYEVENT_AD_CTX_RE.search(blob))


def myevent_cat(badges: str, title: str) -> str:
    if re.search(r"배송형|체험단|체험\s*모집|서포터즈|기자단", title):
        return "trial"
    cats = {MYEVENT_CAT[b.strip()] for b in re.findall(r"(?:📲|💡|🎁|📷|💬|🔁|✅|🎯)?\s*([가-힣]{2,5})", badges)
            if b.strip() in MYEVENT_CAT}
    if re.search(r"퀴즈", f"{badges} {title}"):
        cats.add("quiz")
    for c in MYEVENT_CAT_ORDER:
        if c in cats:
            return c
    return "other"


def myevent_detail(eid: str) -> dict:
    """마이이벤트 상세 1장 → 응모 링크·경품·마감·발표일·참여 형태."""
    h = http_get(f"https://www.myevent.kr/events/{eid}", timeout=25, retries=1)
    title_m = re.search(r'<h4 class="ev-header__title">(.*?)</h4>', h, re.S)
    give = re.search(r'ev-header__give-cnt">\s*총 당첨자 수\s*([0-9,]+)', h)
    host = re.search(r'ev-header__user-host">(.*?)</div>', h, re.S)
    times = re.findall(r'<time datetime="([0-9-]{10})"', h)
    ann = re.search(r"당첨자 발표일\s*</div>\s*<div class=\"ev-info__list-value\">\s*([0-9.]+)", h)
    shapes = re.search(r'ev-info__list-label">\s*응모 형태\s*</div>\s*<div class="ev-info__list-value[^"]*">(.*?)</div>', h, re.S)
    join = re.search(r'href="([^"]+)"[^>]*class="ev-info__action-btn submit', h)
    body = ""
    i = h.find('class="editor-contents"')
    if i >= 0:
        body = plain_text(h[i:i + 12000], 1200)
    prize = ""
    pm = re.search(r"경품\s*[:：]\s*(.{2,80}?)(?:\.|\s*기간\s*:|\s*\d+\.\d+|$)", body)
    if pm:
        prize = clean_text(pm.group(1), 90)
    prize = re.sub(r"\s*(?:이벤트\s*)?참여하기\s*[:：]?.*$", "", prize)
    prize = re.sub(r"\s*[🗓📅🗓\ufe0f].*$", "", prize)
    prize = re.sub(r"\s*https?://.*$", "", prize).strip(" ·,:/-")
    return {
        "title": clean_text(title_m.group(1), 160) if title_m else "",
        "winners": int(give.group(1).replace(",", "")) if give else None,
        "host": clean_text((host.group(1) if host else "").split("/")[0], 60),
        "deadline": times[-1] if times else "",
        "announce": (ann.group(1).replace(".", "-") if ann else ""),
        "shapes": clean_text(shapes.group(1), 120) if shapes else "",
        "entry": html.unescape(join.group(1)).strip() if join else "",
        "prize": prize,
        "desc": clean_text(body, 200),
    }


def src_myevent(today: date, fetch_pages: bool) -> list[Rec]:
    items: dict[str, dict] = {}
    for page_no in range(1, 21):
        url = "https://www.myevent.kr/events?status=active" + (f"&p={page_no}" if page_no > 1 else "")
        page = http_get(url, timeout=30)
        rows = re.findall(r'<li class="item">(.*?)</li>', page, re.S)
        if not rows:
            break
        new = 0
        for row in rows:
            m = re.search(r'<a href="/events/([0-9]+)', row)
            if not m or m.group(1) in items:
                continue
            new += 1
            t = re.search(r'class="str">(.*?)</span>', row, re.S)
            rng = re.search(r'class="date-range">(.*?)</span>', row, re.S)
            badges = re.findall(r'class="badge-common[^"]*">(.*?)</span>', row, re.S)
            items[m.group(1)] = {
                "id": m.group(1),
                "title": clean_text(t.group(1), 160) if t else "",
                "range": clean_text(rng.group(1), 40) if rng else "",
                "badges": [clean_text(b, 10) for b in badges],
            }
        if not new:
            break
        time.sleep(0.25)

    cache = detail_cache("myevent") if fetch_pages else {}
    if fetch_pages and items:
        cached_details(list(items), cache, myevent_detail, ttl_days=3, workers=4)
        save_detail_cache("myevent", {k: v for k, v in cache.items()
                                      if k in items or (v.get("deadline") or "") >= today.isoformat()})

    out: list[Rec] = []
    for eid, it in items.items():
        d = cache.get(eid) or {}
        if "마감" in it["badges"] and not d:
            continue
        title = it["title"] or d.get("title", "")
        if not title:
            continue
        badges = " ".join(it["badges"])
        if myevent_is_ad(title, d.get("desc", ""), d.get("prize", "")):
            continue
        deadline, dtime = parse_date(d.get("deadline", "") or (it["range"].split("~")[-1]), today)
        prize = d.get("prize", "") or ""
        entry = d.get("entry", "") or ""
        platform = detect_platform(entry, title, d.get("shapes", ""))
        rec = Rec(
            source="myevent",
            title=title,
            entry_url=entry or None,
            host=d.get("host", ""),
            category=myevent_cat(f"{badges} {d.get('shapes', '')}", title),
            deadline=deadline,
            deadline_time=dtime,
            prizes=[{"name": clean_text(prize, 110), "winners": d.get("winners")}] if prize else [],
            winners=d.get("winners"),
            requires=infer_requires(" ".join([d.get("shapes", ""), d.get("desc", "")]), platform),
            source_url=f"https://www.myevent.kr/events/{eid}",
            source_id=eid,
            announced_at=announce_date(d.get("announce", ""), today),
            note=clean_text(d.get("desc", "") or " ".join(it["badges"]), 120),
            platform_hint=platform,
        )
        apply_region(rec)
        out.append(rec)
    return out


# ──────────────────────────────────────────────────────────────
# 오늘체험단 (oneulcheheomdan.netlify.app) — 공개 데이터 파일 data.js
# ──────────────────────────────────────────────────────────────
# 사이트가 data.js 한 파일에 window.CLEANPICK = { ... campaigns: [...] } 로 전체 목록을
# 공개한다(JSON 이 아니라 JS 객체라 작은따옴표·주석을 읽는 파서를 쓴다).
# 카톡·인스타·선결제 없이 끝나는 무료 배송형 체험단·선착순·설문·온라인 공모전만 싣는다.
ONUEL_CAT = {"firstcome": "event", "delivery": "trial", "survey": "survey",
             "contest": "contest", "apptech": "apptech"}


def src_oneulcheheomdan(today: date, fetch_pages: bool) -> list[Rec]:
    js = http_get("https://oneulcheheomdan.netlify.app/data.js", timeout=40)
    data = js_object_after(js, "window.CLEANPICK")
    out: list[Rec] = []
    for e in (data.get("campaigns") or []):
        if not isinstance(e, dict):
            continue
        title = clean_text(e.get("title", ""), 160)
        entry = (e.get("url") or "").strip()
        if not title or generic_title(title) or not re.match(r"^https?://", entry):
            continue
        cat = ONUEL_CAT.get((e.get("category") or "").strip(), "other")
        note = clean_text(e.get("note", ""), 200)
        benefit = clean_text(e.get("benefit", ""), 110)
        if cat == "survey" and re.search(r"퀴즈", f"{title} {note}"):
            cat = "quiz"
        deadline, dtime = parse_date(e.get("deadline", ""), today)
        if not dtime and e.get("time"):
            dtime = clean_text(e.get("time"), 10)
        w = e.get("winners")
        if not isinstance(w, int):
            w = winners_of(benefit)
        platform = detect_platform(entry, title, f"{e.get('platform') or ''} {note}")
        req = infer_requires(f"{e.get('platform') or ''} {note}", platform)
        if re.search(r"인증\s*(요구)?가?\s*없|팔로우\s*없|SNS\s*인증\s*없|카톡X", " ".join([note, " ".join(e.get("tags") or [])])):
            req["sns"] = req["sns"] and not re.search(r"인증\s*(요구)?가?\s*없|SNS\s*인증\s*없", note)
        if re.search(r"선결제\s*없|결제\s*없|무료", " ".join([note, " ".join(e.get("tags") or [])])):
            req["purchase"] = False
        rec = Rec(
            source="oneulcheheomdan",
            title=title,
            entry_url=entry,
            host=clean_text(e.get("host", ""), 60),
            category=cat,
            deadline=deadline,
            deadline_time=dtime,
            prizes=[{"name": benefit, "winners": w}] if benefit else [],
            winners=w,
            requires=req,
            eligibility=clean_text(" ".join(e.get("tags") or []), 60),
            source_url="https://oneulcheheomdan.netlify.app/",
            source_id=str(e.get("id", "")) or (url_key(entry) or entry),
            added_at=e.get("addedAt") or None,
            announced_at=announce_date(e.get("announce", ""), today),
            note=note[:120],
            platform_hint=platform,
            trial_type="배송형" if cat == "trial" else "",
        )
        apply_region(rec)
        out.append(rec)
    return out


SOURCE_FUNCS = {
    "ddalkak": src_ddalkak,
    "hanpun": src_hanpun,
    "yeokdaega": src_yeokdaega,
    "moapick": src_moapick,
    "moadeuk": src_moadeuk,
    "eventskr": src_eventskr,
    "rewardrank": src_rewardrank,
    "eventhouse": src_eventhouse,
    "zzalzzal": src_zzalzzal,
    "ssalmeok": src_ssalmeok,
    "lalatap": src_lalatap,
    "eventro": src_eventro,
    "freeticket": src_freeticket,
    "sayview": src_sayview,
    "dinnerqueen": src_dinnerqueen,
    "wevity": src_wevity,
    "thinkcontest": src_thinkcontest,
    "contestkorea": src_contestkorea,
    "allcon": src_allcon,
    "eungcheon": src_eungcheon,
    "joopjoop": src_joopjoop,
    "bapdodi": src_bapdodi,
    "myevent": src_myevent,
    "oneulcheheomdan": src_oneulcheheomdan,
}


# ──────────────────────────────────────────────────────────────
# 병합
# ──────────────────────────────────────────────────────────────
def similar(a: Rec, b: Rec, ka: str, kb: str, ga: set[str], gb: set[str]) -> bool:
    if ka and ka == kb:
        # 제목이 같은 공모전이라도 주최가 다르고 마감이 크게 어긋나면 다른 공모전이다
        if (a.category == "contest" and b.category == "contest"
                and a.host and b.host and a.host[:6] != b.host[:6]
                and a.deadline and b.deadline
                and abs((date.fromisoformat(a.deadline) - date.fromisoformat(b.deadline)).days) > 3):
            return False
        return True
    if not ka or not kb:
        return False
    # 한쪽 제목이 다른 쪽을 그대로 품고 있으면 같은 이벤트로 본다
    # ('서울온 만족도 조사' ⊂ '서울온 만족도 조사 — 커피 쿠폰 1,500명')
    short, long_ = (ka, kb) if len(ka) <= len(kb) else (kb, ka)
    if len(short) < 8 or short not in long_:
        if abs(len(ka) - len(kb)) > max(10, int(0.4 * max(len(ka), len(kb)))):
            return False
    if len(short) >= 8 and short in long_:
        ratio_c = len(short) / len(long_)
        if ratio_c >= 0.45:
            return True
    # 같은 주최가 올린 같은 사업의 변형 제목('... 정책홍보 만족도 조사' ⊂ '방송미디어통신위원회 대국민 정책홍보 만족도 조사')
    if len(short) >= 8 and short in long_ and len(short) / len(long_) >= 0.34:
        same_host = a.host and b.host and (
            a.host[:4] == b.host[:4] or a.host in b.host or b.host in a.host)
        if same_host:
            return True
        # 한쪽 주최가 비어 있어도 마감일이 같으면 같은 이벤트로 본다
        if (not a.host or not b.host) and a.deadline and a.deadline == b.deadline:
            return True
    inter = len(ga & gb)
    if inter == 0:
        return False
    jac = inter / len(ga | gb)
    if jac < 0.38:
        return False
    ratio = SequenceMatcher(None, ka, kb).ratio()
    if ratio >= 0.88:
        return True
    if ratio >= 0.76:
        # 제목이 조금 다르면 마감일·주최가 맞아야 같은 이벤트로 본다
        same_day = a.deadline and b.deadline and abs(
            (date.fromisoformat(a.deadline) - date.fromisoformat(b.deadline)).days) <= 2
        same_host = a.host and b.host and (
            a.host[:4] == b.host[:4] or a.host in b.host or b.host in a.host)
        if same_day or same_host:
            return True
    return False


def merge_group(recs: list[Rec]) -> dict:
    recs = sorted(recs, key=lambda r: ENTRY_RANK.index(r.source) if r.source in ENTRY_RANK else 99)
    entry_rec = next((r for r in recs if r.entry_url and url_key(r.entry_url)), None)
    if entry_rec is None:
        entry_rec = next((r for r in recs if r.entry_url), None)

    titles = [r for r in recs if r.title]
    primary = titles[0]
    title = core_title(primary.title) or primary.title
    if len(title) < 6:
        title = primary.title

    deadlines = [(r.deadline, r.deadline_time) for r in recs if r.deadline]
    deadline, dtime = min(deadlines, key=lambda x: x[0]) if deadlines else (None, "")

    prize_rec = max(recs, key=lambda r: (len([p for p in r.prizes if p.get("name")]),
                                         len(r.prize_text())))
    prize_text = prize_rec.prize_text()
    if len(prize_text) > 158:
        prize_text = prize_text[:155].rstrip(" ,·/") + "…"
    prizes = [p for p in prize_rec.prizes if p.get("name")][:6]
    winners = max([r.winners for r in recs if r.winners], default=None)

    req = {"login": False, "sns": False, "identity": False, "app": False,
           "captcha": False, "purchase": False}
    for r in recs:
        req = merge_requires(req, r.requires)

    entry_url = entry_rec.entry_url if entry_rec else None
    platform = detect_platform(entry_url or "", title, " ".join(r.note for r in recs))
    if platform == "unknown":
        for r in recs:
            if r.platform_hint:
                platform = r.platform_hint
                break

    host = next((r.host for r in recs if r.host), "")
    category = next((r.category for r in recs if r.category not in ("other", "")), "other")
    eligibility = next((r.eligibility for r in recs if r.eligibility), "")
    # 지역: 시·군·구까지 나온 건을 우선, 그다음 '전국'이 아닌 시·도, 마지막으로 전국
    reg_cands = [(r.region, r.subregion) for r in recs if r.region]
    reg_cands.sort(key=lambda x: (bool(x[1]), x[0] != "전국"), reverse=True)
    region, subregion = reg_cands[0] if reg_cands else ("", "")
    trial_type = next((r.trial_type for r in recs if r.trial_type), "")
    if category == "trial" and not trial_type:
        trial_type = "방문형" if subregion else ""
    tags: list[str] = []
    for r in recs:
        for tg in r.tags:
            if tg and tg not in tags:
                tags.append(tg)
    tags = tags[:3]
    est = next((r.est_minutes for r in recs if r.est_minutes), None)
    added = max([r.added_at for r in recs if r.added_at], default=None)
    agent_forbidden = any(r.agent_forbidden for r in recs)
    announced_at = next((r.announced_at for r in recs if r.announced_at), "")

    cond_key, cond_label = condition_of(req)
    sources = [r.source for r in recs]
    sources = [s for i, s in enumerate(sources) if s not in sources[:i]]
    src_names = [SOURCES[s]["name"] for s in sources if s in SOURCES]

    key = url_key(entry_url or "") or "title:" + title_key(title)
    eid = hashlib.sha1(key.encode("utf-8")).hexdigest()[:10]

    return {
        "id": eid,
        "key": key,
        "title": title,
        "host": host,
        "category": category,
        "categoryLabel": CATEGORY_LABEL.get(category, "기타"),
        "prize": prize_text or ("상금·시상내역은 공모전 상세 참고" if category == "contest" else "경품 공지 참고"),
        "prizes": prizes,
        "winners": winners,
        "deadline": deadline,
        "deadlineTime": dtime,
        "condition": cond_key,
        "conditionLabel": cond_label,
        "platform": platform,
        "platformLabel": PLATFORM_LABEL.get(platform, "기타"),
        "requires": req,
        "eligibility": eligibility,
        "region": region,
        "subregion": subregion,
        "trialType": trial_type,
        "tags": tags,
        "entryUrl": entry_url or "",
        "entryLabel": entry_button_label(entry_rec.source if entry_rec else "", platform),
        "sources": sources,
        "sourceNames": src_names,
        "sourceUrl": (entry_rec.source_url if entry_rec else (recs[0].source_url if recs else "")),
        "estMinutes": est,
        "addedAt": added,
        "announcedAt": announced_at,
        "agentForbidden": agent_forbidden,
    }


def entry_button_label(source: str, platform: str) -> str:
    if source == "moapick":
        return "모아픽에서 응모"
    if source == "freeticket":
        return "프리티켓에서 보기"
    if source == "rewardrank":
        return "공식 페이지에서 응모"
    if source == "yeokdaega":
        return "신청 페이지로"
    if source == "sayview":
        return "세이뷰에서 신청"
    if source == "dinnerqueen":
        return "디너의여왕에서 신청"
    if source in {"wevity", "thinkcontest", "contestkorea", "allcon"}:
        return "공모전 보러 가기"
    return "바로 응모"


# ──────────────────────────────────────────────────────────────
# 모아픽 단독 건의 응모처 확인
# ──────────────────────────────────────────────────────────────
MOA_CACHE_PATH = TOOLS / "cache" / "moapick_platform.json"


def enrich_moapick_platform(events: list[dict], cap: int = 140) -> int:
    """모아픽에만 있는 건의 응모처(네이버폼·구글폼·자체사이트…)를 상세 페이지에서 확인한다.

    모아픽은 외부 직행 URL 을 목록에 싣지 않기 때문에 카드 링크는 모아픽 상세 페이지로 둔다.
    여기서는 상세 페이지가 쓰는 폼 주소(data-url)를 보고 응모처 이름만 알아낸다.
    """
    cache: dict[str, str] = {}
    if MOA_CACHE_PATH.exists():
        try:
            cache = json.loads(MOA_CACHE_PATH.read_text("utf-8"))
        except Exception:
            cache = {}

    todo = []
    for e in events:
        if e["platform"] != "unknown" or e["sources"] != ["moapick"]:
            continue
        m = re.search(r"/e/([A-Za-z0-9]+)/", e["entryUrl"])
        if not m:
            continue
        todo.append((e, m.group(1)))
    todo.sort(key=lambda x: x[0]["deadline"] or "9999")
    todo = todo[:cap]

    def one(pair):
        e, ev_id = pair
        if ev_id in cache:
            return e, cache[ev_id]
        try:
            page = http_get(f"https://moapick24.com/e/{ev_id}/", timeout=18, retries=1)
        except Exception:
            return e, None
        m = re.search(r'data-url="([^"]+)"', page)
        if not m:
            return e, None
        return e, detect_platform(html.unescape(m.group(1)), e["title"])

    done = 0
    with ThreadPoolExecutor(max_workers=6) as ex:
        for e, plat in ex.map(one, todo):
            if not plat or plat == "unknown":
                continue
            e["platform"] = plat
            e["platformLabel"] = PLATFORM_LABEL.get(plat, "기타")
            m = re.search(r"/e/([A-Za-z0-9]+)/", e["entryUrl"])
            if m:
                cache[m.group(1)] = plat
            done += 1
    if done:
        MOA_CACHE_PATH.parent.mkdir(parents=True, exist_ok=True)
        MOA_CACHE_PATH.write_text(json.dumps(cache, ensure_ascii=False, indent=0), "utf-8")
    return done


ANNOUNCE_RE = re.compile(
    r"공모전|공모\s*안내|모집\s*(안내|공고)|채용|접수\s*안내|행사\s*안내|캠페인\s*안내|설명회|당첨자\s*발표")


def is_non_giveaway(e: dict) -> bool:
    """경품이 없고 공모·모집 안내문인 건은 카드에서 뺈다."""
    return (e["prize"] == "경품 공지 참고" and not e["winners"]
            and bool(ANNOUNCE_RE.search(e["title"])) and e.get("category") != "contest")


# ──────────────────────────────────────────────────────────────
# 검증
# ──────────────────────────────────────────────────────────────
def validate(events: list[dict], today: date) -> list[str]:
    problems: list[str] = []
    seen_ids: dict[str, str] = {}
    seen_keys: dict[str, str] = {}
    for e in events:
        tag = f"{e['id']} {e['title'][:28]}"
        if not e["title"] or len(e["title"]) < 4:
            problems.append(f"{tag}: 제목 없음")
        if re.search(r"<[a-zA-Z/][^>]{0,80}>", e["title"]):
            problems.append(f"{tag}: 제목에 HTML 태그")
        if not re.match(r"^https?://[^\s]+$", e["entryUrl"] or ""):
            problems.append(f"{tag}: 응모 URL 없음/형식 오류 ({e['entryUrl']!r})")
        if e["deadline"]:
            try:
                if date.fromisoformat(e["deadline"]) < today:
                    problems.append(f"{tag}: 마감 지난 이벤트 포함")
            except ValueError:
                problems.append(f"{tag}: 마감일 형식 오류 {e['deadline']}")
        else:
            problems.append(f"{tag}: 마감일 없음")
        if re.search(r"\s{2,}", e["prize"]):
            problems.append(f"{tag}: 경품 문구 공백 중복")
        if len(e["prize"]) > 160:
            problems.append(f"{tag}: 경품 문구 과다 ({len(e['prize'])}자)")
        if e["id"] in seen_ids:
            problems.append(f"{tag}: id 중복 ({seen_ids[e['id']]})")
        seen_ids[e["id"]] = e["title"]
        if e["key"] and not e["key"].startswith("title:") and e["key"] in seen_keys:
            problems.append(f"{tag}: 응모 폼 키 중복 ({seen_keys[e['key']]})")
        if e["key"]:
            seen_keys[e["key"]] = e["title"]
        if not e["platformLabel"]:
            problems.append(f"{tag}: 응모처 없음")
    return problems


def candidate_pairs(prepared: list, max_bucket: int = 600) -> set[tuple[int, int]]:
    """비교할 만한 쌍만 골라 낸다 — 공유 3-gram 색인(titles 가 겹치지 않면 같은 이벤트일 수 없다)."""
    inv: dict[str, list[int]] = {}
    for i, (_r, _ka, ga) in enumerate(prepared):
        for g in ga:
            inv.setdefault(g, []).append(i)
    pairs: set[tuple[int, int]] = set()
    for lst in inv.values():
        if len(lst) > max_bucket:
            continue
        n = len(lst)
        for x in range(n):
            ix = lst[x]
            for y in range(x + 1, n):
                pairs.add((ix, lst[y]) if ix < lst[y] else (lst[y], ix))
    return pairs


def duplicate_pairs(events: list[dict]) -> list[tuple[str, str, float]]:
    """병합 후에도 남은 '사실상 같은' 이벤트 쌍을 찾아 보고한다."""
    out = []
    keys = [(e, title_key(e["title"]), trigrams(title_key(e["title"]))) for e in events]
    for i, j in candidate_pairs(keys):
        a, ka, ga = keys[i]
        b, kb, gb = keys[j]
        if not ka or not kb or abs(len(ka) - len(kb)) > max(10, int(0.4 * max(len(ka), len(kb)))):
            continue
        inter = len(ga & gb)
        if not inter:
            continue
        jac = inter / len(ga | gb)
        if jac < 0.40:
            continue
        ratio = SequenceMatcher(None, ka, kb).ratio()
        if ratio >= 0.90:
            out.append((a["title"][:40], b["title"][:40], ratio))
    return out


# ──────────────────────────────────────────────────────────────
# 장부(선택) — 이미 응모한 건 표시
# ──────────────────────────────────────────────────────────────
def ledger_keys(path: Path) -> set[str]:
    if not path.exists():
        return set()
    keys: set[str] = set()
    try:
        with open(path, newline="", encoding="utf-8-sig") as f:
            rows = list(csv.reader(f))
    except Exception:
        return set()
    if not rows:
        return set()
    header = rows[0]
    if "응모URL" not in header:
        return set()
    idx = header.index("응모URL")
    tidx = header.index("이벤트명") if "이벤트명" in header else None
    for r in rows[1:]:
        if len(r) > idx:
            k = url_key(r[idx].strip())
            if k:
                keys.add(k)
        if tidx is not None and len(r) > tidx:
            tk = title_key(r[tidx])
            if tk:
                keys.add("title:" + tk)
    return keys


# ──────────────────────────────────────────────────────────────
# main
# ──────────────────────────────────────────────────────────────
def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=str(SITE / "events.json"))
    ap.add_argument("--today", default=None, help="기준일 YYYY-MM-DD")
    ap.add_argument("--all", action="store_true", help="마감 지난 이벤트 포함")
    ap.add_argument("--only", default="", help="쉼표로 소스 지정 (ddalkak,hanpun,...)")
    ap.add_argument("--no-page", action="store_true", help="상세 페이지 조회 생략")
    ap.add_argument("--ledger", default=str(SITE.parent / "경품응모_장부.csv"))
    ap.add_argument("--no-ledger", action="store_true", help="장부 대조 생략")
    ap.add_argument("--applied-out", default=str(SITE / "applied.json"))
    ap.add_argument("--check", action="store_true", help="산출물 검증만")
    args = ap.parse_args()

    curation = {}
    cur_path = TOOLS / "curation.json"
    if cur_path.exists():
        try:
            curation = json.loads(cur_path.read_text("utf-8"))
        except Exception:
            curation = {}
    hidden = [h.lower() for h in curation.get("hidden", []) if h]

    today = date.fromisoformat(args.today) if args.today else datetime.now(KST).date()
    targets = [s.strip() for s in args.only.split(",") if s.strip()] or list(SOURCE_FUNCS)
    fetch_pages = not args.no_page

    if args.check:
        data = json.loads(Path(args.out).read_text("utf-8"))
        events = data.get("events", [])
        problems = validate(events, today)
        dups = duplicate_pairs(events)
        print(f"이벤트 {len(events)}건 · 문제 {len(problems)}건 · 의심 중복쌍 {len(dups)}")
        for p in problems[:40]:
            print("  !", p)
        for a, b, r in dups[:20]:
            print(f"  ≈ {r:.2f} {a} | {b}")
        sys.exit(1 if problems or dups else 0)

    all_recs: list[Rec] = []
    status: list[dict] = []

    def run_source(name: str) -> tuple[str, list[Rec], str, float]:
        fn = SOURCE_FUNCS.get(name)
        if not fn:
            return name, [], "알 수 없는 소스", 0.0
        t0 = time.time()
        try:
            recs, err = fn(today, fetch_pages), ""
        except Exception as exc:  # noqa: BLE001
            recs, err = [], str(exc)[:200]
        recs = [r for r in recs if r.title]
        if not args.all:
            recs = [r for r in recs if not r.deadline or date.fromisoformat(r.deadline) >= today]
        return name, recs, err, time.time() - t0

    # 소스끼리는 서로 다른 사이트라 병렬로 받는다(한 곳이 느려도 전체가 늘어지지 않게)
    with ThreadPoolExecutor(max_workers=5) as ex:
        results = list(ex.map(run_source, targets))
    for name, recs, err, secs in results:
        print(f"[{name}] {len(recs)}건 · {secs:.1f}s" + (f" · 실패: {err}" if err else ""))
        all_recs.extend(recs)
        status.append({
            "id": name,
            "name": SOURCES.get(name, {}).get("name", name),
            "home": SOURCES.get(name, {}).get("home", ""),
            "count": len(recs),
            "ok": not err,
            "error": err,
            "fetchedAt": datetime.now(KST).isoformat(timespec="seconds"),
        })

    # ── 병합 (같은 폼/URL 또는 비슷한 제목 → 한 건) ──
    for r in all_recs:
        apply_region(r)  # 모든 소스 공통으로 체험단·지역 제한·지자체 건에 지역을 붙인다
    prepared = []
    for r in all_recs:
        ka = title_key(r.title)
        prepared.append((r, ka, trigrams(ka)))
    parent = list(range(len(prepared)))

    def find(i: int) -> int:
        while parent[i] != i:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i

    def union(i: int, j: int) -> None:
        ri, rj = find(i), find(j)
        if ri != rj:
            parent[rj] = ri

    akey_map: dict[str, int] = {}
    for i, (r, ka, ga) in enumerate(prepared):
        k = r.key()
        if k:
            if k in akey_map:
                union(akey_map[k], i)
            else:
                akey_map[k] = i
    for i, j in candidate_pairs(prepared):
        a, ka, ga = prepared[i]
        b, kb, gb = prepared[j]
        bkey = b.key()
        akey = a.key()
        if akey and bkey and akey == bkey:
            union(i, j)
            continue
        if similar(a, b, ka, kb, ga, gb):
            union(i, j)

    groups: dict[int, list[Rec]] = {}
    for i, (r, _, _) in enumerate(prepared):
        groups.setdefault(find(i), []).append(r)

    events: list[dict] = []
    dropped_no_entry = 0
    dropped_notice = 0
    for recs in groups.values():
        merged = merge_group(recs)
        if not merged["entryUrl"]:
            # 공개 응모 링크가 없는 건(이벤트하우스 단독 등)은 카드로 내보내지 않는다
            dropped_no_entry += 1
            continue
        if not merged["deadline"] and not args.all:
            continue
        if generic_title(merged["title"]):  # 제목이 'EVENT'·'알림' 뿐인 카드는 내용이 없다
            dropped_notice += 1
            continue
        if is_non_giveaway(merged):
            dropped_notice += 1
            continue
        blob = f"{merged['title']} {merged['entryUrl']}".lower()
        if hidden and any(h in blob for h in hidden):
            dropped_notice += 1
            continue
        events.append(merged)

    enriched = 0
    if fetch_pages and "moapick" in targets and not args.all:
        enriched = enrich_moapick_platform(events)
        if enriched:
            print(f"모아픽 상세에서 응모처 확인: {enriched}건")

    events.sort(key=lambda e: (e["deadline"] or "9999-12-31", -(e["winners"] or 0), e["title"]))

    # ── 이미 응모한 건(장부) ──
    # --out 으로 다른 파일에 쓰는 점검 실행은 applied.json·my_entries.json 을 건드리지 않는다
    applied_path = Path(args.applied_out)
    is_site_run = Path(args.out).resolve() == (SITE / "events.json").resolve()
    if not args.no_ledger and is_site_run:
        keys = ledger_keys(Path(args.ledger))
        if keys:
            hit = [e["key"] for e in events if e["key"] in keys]
            applied_path.write_text(json.dumps({
                "generatedAt": datetime.now(KST).isoformat(timespec="seconds"),
                "note": "경품응모_장부.csv 와 폼 ID/URL·제목이 일치하는 건. 프론트에서 '봇 응모됨' 배지로 표시한다.",
                "keys": sorted(hit),
            }, ensure_ascii=False, indent=1), "utf-8")
            print(f"장부 대조: {len(hit)}건 표시 → {applied_path.name}")
        elif applied_path.exists():
            print("장부 대조: 일치 없음(기존 applied.json 유지)")
        # 내 응모 내역(공개용, 개인정보 제거) → my_entries.json
        try:
            import export_entries  # 같은 tools/ 폴더
            export_entries.build(Path(args.ledger), SITE / "my_entries.json", today)
        except SystemExit as exc:
            print(f"! 내 응모 내역 생성 실패: {exc}", file=sys.stderr)
        except Exception as exc:  # noqa: BLE001
            print(f"! 내 응모 내역 생성 실패: {exc}", file=sys.stderr)

    counts = {c: sum(1 for e in events if e["condition"] == c) for c in
              ("direct", "login", "sns", "identity", "app", "purchase")}
    by_source: dict[str, int] = {}
    for e in events:
        for s in e["sources"]:
            by_source[s] = by_source.get(s, 0) + 1
    by_platform: dict[str, int] = {}
    for e in events:
        by_platform[e["platformLabel"]] = by_platform.get(e["platformLabel"], 0) + 1

    payload = {
        "site": "경품 레이더",
        "generatedAt": datetime.now(KST).isoformat(timespec="seconds"),
        "today": today.isoformat(),
        "count": len(events),
        "mode": "external",
        "sources": [{**s, "mergedCount": by_source.get(s["id"], 0)} for s in status],
        "counts": {"conditions": counts, "platforms": by_platform, "sources": by_source},
        "dropped": {
            "noEntry": dropped_no_entry,
            "notice": dropped_notice,
            "dupMerged": len(prepared) - len(groups),
        },
        "events": [
            {k: v for k, v in e.items() if k not in ("sourceUrl",) or v}
            for e in events
        ],
    }
    out = Path(args.out)
    if len(events) < 20 and out.exists() and not args.all:
        # 소스가 통째로 막혀 목록이 거의 비었을 때, 정상 동작하던 데이터를 지우지 않는다
        print(f"\n수집 결과가 {len(events)}건뿐이라 {out.name} 을 덮어쓰지 않았습니다. "
              f"(직전 파일 유지) 소스를 확인하세요.", file=sys.stderr)
        sys.exit(2)
    out.write_text(json.dumps(payload, ensure_ascii=False, indent=1), "utf-8")

    print(f"\nevents.json → {len(events)}건 (기준일 {today})")
    print("조건:", counts)
    print("응모처:", by_platform)
    print("출처(병합 포함):", by_source)
    print(f"공개 응모 링크 없어 제외: {dropped_no_entry}건 · 경품 없는 안내문 제외: {dropped_notice}건")

    problems = validate(events, today)
    dups = duplicate_pairs(events)
    print(f"검증: 문제 {len(problems)}건 · 의심 중복쌍 {len(dups)}건")
    for p in problems[:15]:
        print("  !", p)
    for a, b, r in dups[:8]:
        print(f"  ≈ {r:.2f} {a} | {b}")


if __name__ == "__main__":
    main()
