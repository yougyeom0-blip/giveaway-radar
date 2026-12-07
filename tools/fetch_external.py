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
  moapick     https://moapick24.com/llms-full.txt   (전체 목록 표, 응모는 모아픽 상세 페이지 경유)
  eventhouse  https://www.eventhouse.kr/site/       (정보 보강 전용 — 응모 링크는 로그인 필요)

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
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import html
import json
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
    "moapick":    {"name": "모아픽",      "home": "https://moapick24.com/"},
    "eventhouse": {"name": "이벤트하우스", "home": "https://www.eventhouse.kr/site/"},
}
# 응모 URL 을 그대로 쓸 수 있는 순서(원본 → 집계 사이트)
ENTRY_RANK = ["ddalkak", "rewardrank", "yeokdaega", "hanpun", "moapick", "eventhouse"]
# 집계 사이트 도메인 — 이 URL 은 '응모 폼'이 아니므로 중복 판정 키로 쓰지 않는다
AGGREGATOR_HOSTS = {
    "ddalkak.work", "rewardrank.co.kr", "yeokdaega.pages.dev", "hanpun.xyz",
    "moapick24.com", "eventhouse.kr", "suto.co.kr",
}

CATEGORY_LABEL = {
    "survey": "설문", "quiz": "퀴즈", "vote": "투표", "comment": "댓글",
    "follow": "팔로우", "trial": "체험단", "apptech": "앱테크",
    "coupon": "쿠폰", "event": "참여", "other": "기타",
}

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
            })
            with urllib.request.urlopen(req, timeout=timeout) as res:
                raw = res.read()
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
    # 일반 페이지: 추적 파라미터만 떼고 경로·식별 파라미터는 유지
    q = [(k, v) for k, vs in urllib.parse.parse_qs(p.query, keep_blank_values=True).items()
         for k in [k] if k.lower() not in TRACK_PARAMS for v in vs]
    q.sort()
    qs = urllib.parse.urlencode(q, doseq=True) if q else ""
    return f"url:{host}{path}" + (f"?{qs}" if qs else "")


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
    r"|(?:\s*NEW\s*새?\s*글?.*$)|(?:\s{2,}.*$)")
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
    t = re.sub(r"[（(][^)）]{0,40}[)）]", " ", t)
    t = re.sub(r"[^0-9a-z가-힣]+", "", t)
    t = re.sub(r"^(20)?2[0-9]년?", "", t)
    t = re.sub(r"(20)?2[0-9]년", "", t)
    for w in ("이벤트", "응모", "참여", "공지", "안내", "event"):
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


def src_eventhouse(today: date, fetch_pages: bool) -> list[Rec]:
    """이벤트하우스 — 정보 보강용.

    목록·경품·기간·응모방법은 공개지만, '응모 주소'(fgo.php)는 로그인으로 302 되므로
    공개 응모 링크를 줄 수 없다. 그래서 이 소스는 entry_url 없이 정보만 모으고,
    다른 소스와 제목이 겹치는 건에 경품·당첨인원·마감을 보강하는 데만 쓴다.
    """
    out: list[Rec] = []
    cat_map = {"설문": "survey", "퀴즈": "quiz", "투표": "vote", "댓글": "comment",
               "체험단": "trial", "앱테크": "apptech", "팔로우": "follow"}
    for page_no in (1, 2, 3):
        url = "https://www.eventhouse.kr/site/index.php" + ("" if page_no == 1 else f"?p={page_no}")
        try:
            page = http_get(url, timeout=30)
        except Exception:
            break
        rows = re.findall(r"<div class='list_row'(.*?)<div class='list_row'", page, re.S)
        if not rows:
            break
        for r in rows:
            subj = re.search(r"<div class='list_subject'[^>]*>(.*?)</div>", r, re.S)
            if not subj:
                continue
            raw_title = clean_text(subj.group(1), 200)
            raw_title = re.sub(r"\s*N\s*\d*\s*$", "", raw_title).strip()
            host_m = re.search(r"\[([^\]]{1,40})\]", raw_title)
            host = clean_text(host_m.group(1), 60) if host_m else ""
            title = clean_text(re.sub(r"^\[[^\]]*\]\s*", "", raw_title), 160)
            if not title:
                continue
            cat_raw = (re.search(r"<div class='list_cates'>(.*?)</div>", r, re.S) or [None, ""])[1]
            cat_text = clean_text(cat_raw, 20)
            cat = cat_map.get(cat_text.split("/")[0].strip(), "other")
            period = re.search(r"응모기간</div>\s*<div class='td_rd'>(.*?)</div>", r, re.S)
            deadline, dtime = None, ""
            if period:
                ptxt = clean_text(period.group(1), 80)
                dates = re.findall(r"(\d{4}-\d{2}-\d{2})", ptxt)
                if len(dates) >= 2:
                    deadline, dtime = parse_date(ptxt.split(dates[0], 1)[1], today)
                else:
                    deadline, dtime = parse_date(ptxt, today)
            gift = re.search(r"경품내역</div>\s*<div class='td_r\s+td_g'>(.*?)</div>", r, re.S)
            prize = clean_prize(gift.group(1)) if gift else ""
            win_m = re.search(r"title='당첨자수'[^>]*>\s*([\d,]+)", r)
            winners = int(win_m.group(1).replace(",", "")) if win_m else winners_of(prize)
            how = re.search(r"응모방법</div>\s*<div class='td_rd'[^>]*>(.*?)</div>", r, re.S)
            cond_text = clean_text(how.group(1), 200) if how else ""
            platform = detect_platform("", title, cond_text)
            req = infer_requires(cond_text, platform)
            req["login"] = True  # 이벤트하우스 응모 페이지 자체가 로그인을 요구한다
            if not deadline:
                continue
            out.append(Rec(
                source="eventhouse",
                title=title,
                entry_url=None,
                host=host,
                category=cat,
                deadline=deadline,
                deadline_time=dtime,
                prizes=[{"name": prize, "winners": winners}] if prize else [],
                winners=winners,
                requires=req,
                source_url="https://www.eventhouse.kr/site/",
                note=cond_text[:120],
            ))
    return out


# 슈퍼투데이(suto.co.kr)는 푸터에 "게시물과 이벤트 정보·응모 링크·목록을 크롤러·수집
# 프로그램 등 자동화된 수단으로 수집하거나 다른 서비스에 이용하는 것을 허용하지 않는다"고
# 명시하고 있고, Cloudflare 가 비브라우저 요청을 403 으로 막는다. 그래서 수집하지 않는다.
# (사용자가 화면으로 직접 보는 것은 막지 않으며, 나중에 개별 제공을 받으면 그때 다룬다.)

SOURCE_FUNCS = {
    "ddalkak": src_ddalkak,
    "hanpun": src_hanpun,
    "yeokdaega": src_yeokdaega,
    "moapick": src_moapick,
    "rewardrank": src_rewardrank,
    "eventhouse": src_eventhouse,
}


# ──────────────────────────────────────────────────────────────
# 병합
# ──────────────────────────────────────────────────────────────
def similar(a: Rec, b: Rec, ka: str, kb: str, ga: set[str], gb: set[str]) -> bool:
    if ka and ka == kb:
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
    est = next((r.est_minutes for r in recs if r.est_minutes), None)
    added = max([r.added_at for r in recs if r.added_at], default=None)
    agent_forbidden = any(r.agent_forbidden for r in recs)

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
        "prize": prize_text or "경품 공지 참고",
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
        "entryUrl": entry_url or "",
        "entryLabel": entry_button_label(entry_rec.source if entry_rec else "", platform),
        "sources": sources,
        "sourceNames": src_names,
        "sourceUrl": (entry_rec.source_url if entry_rec else (recs[0].source_url if recs else "")),
        "estMinutes": est,
        "addedAt": added,
        "agentForbidden": agent_forbidden,
    }


def entry_button_label(source: str, platform: str) -> str:
    if source == "moapick":
        return "모아픽에서 응모"
    if source == "rewardrank":
        return "공식 페이지에서 응모"
    if source == "yeokdaega":
        return "신청 페이지로"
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
            and bool(ANNOUNCE_RE.search(e["title"])))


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


def duplicate_pairs(events: list[dict]) -> list[tuple[str, str, float]]:
    """병합 후에도 남은 '사실상 같은' 이벤트 쌍을 찾아 보고한다."""
    out = []
    keys = [(e, title_key(e["title"]), trigrams(title_key(e["title"]))) for e in events]
    for i in range(len(keys)):
        for j in range(i + 1, len(keys)):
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
    for name in targets:
        fn = SOURCE_FUNCS.get(name)
        if not fn:
            print(f"알 수 없는 소스: {name}", file=sys.stderr)
            continue
        t0 = time.time()
        try:
            recs = fn(today, fetch_pages)
            err = ""
        except Exception as exc:  # noqa: BLE001
            recs, err = [], str(exc)[:200]
        recs = [r for r in recs if r.title]
        if not args.all:
            recs = [r for r in recs if not r.deadline or date.fromisoformat(r.deadline) >= today]
        print(f"[{name}] {len(recs)}건 · {time.time() - t0:.1f}s" + (f" · 실패: {err}" if err else ""))
        all_recs.extend(recs)
        status.append({
            "id": name,
            "name": SOURCES[name]["name"],
            "home": SOURCES[name]["home"],
            "count": len(recs),
            "ok": not err,
            "error": err,
            "fetchedAt": datetime.now(KST).isoformat(timespec="seconds"),
        })

    # ── 병합 (같은 폼/URL 또는 비슷한 제목 → 한 건) ──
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

    for i in range(len(prepared)):
        a, ka, ga = prepared[i]
        akey = a.key()
        for j in range(i + 1, len(prepared)):
            b, kb, gb = prepared[j]
            bkey = b.key()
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
    applied_path = Path(args.applied_out)
    if not args.no_ledger:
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
