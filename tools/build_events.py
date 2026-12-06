#!/usr/bin/env python3
"""경품응모_장부.csv → events.json (공개용 경품 레이더 데이터)

원칙
----
* 공개 사이트용이므로 **이벤트 정보만** 내보낸다.
  (이벤트명 · 경품 · 마감일 · 플랫폼 · 공개 응모 URL)
  장부의 비고/이름/전화번호/이메일/응모일/당첨여부는 절대 출력하지 않는다.
* 마감이 지난 이벤트는 버리고, 같은 응모 폼이 여러 번 들어 있으면 하나만 남긴다.
* 분류(설문/퀴즈/투표/응원·서명)와 당첨 인원은 제목·경품 문구에서 규칙으로 뽑는다.
  규칙으로 안 잡히는 건 tools/curation.json 의 수동 지정이 이긴다.

사용
----
  python3 tools/build_events.py                 # 오늘 기준, 사이트 폴더에 events.json 생성
  python3 tools/build_events.py --all           # 마감 지난 것도 포함(검수용)
  python3 tools/build_events.py --ledger ../경품응모_장부.csv --out events.json
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from datetime import date, datetime
from pathlib import Path

TOOLS = Path(__file__).resolve().parent
SITE = TOOLS.parent
DEFAULT_LEDGER = SITE.parent / "경품응모_장부.csv"

# ── 분류 규칙 ────────────────────────────────────────────────
CATEGORY_RULES = [
    # (정규식, 분류) — 위에서부터 먼저 맞는 것
    (r"퀴즈|초성|OX|십자말|낱말|듣기평가|캐박사|정답", "quiz"),
    (r"서명|응원", "sign"),
    (r"투표|뽑는|선정|선호도|BEST\s*\d|베스트", "vote"),
    (r"4행시|댓글|챌린지|릴레이|후기|사연", "event"),
    (r"설문|만족도|조사|의견|인지도|평가|수렴|체감도|이용자|독자", "survey"),
]
CATEGORY_FALLBACK = "event"

CATEGORY_LABEL = {
    "survey": "설문",
    "quiz": "퀴즈",
    "vote": "투표",
    "event": "참여",
    "sign": "응원",
}

# 로그인 없이 바로 응모할 수 있는 것으로 확인된 플랫폼
LOGIN_FREE_PLATFORMS = (
    "구글폼", "기관 홈페이지", "기관 자체 설문", "smore", "노션 폼",
    "설문플랫폼", "공익캠페인", "기타",
)
LOGIN_PLATFORMS = ("네이버폼",)

WINNER_RE = re.compile(r"([0-9][0-9,]*)\s*명")
DATE_RE = re.compile(r"(\d{4})-(\d{2})-(\d{2})(?:[ T](\d{1,2}):(\d{2}))?")


def clean(s: str) -> str:
    s = (s or "").replace("\u200b", "").strip()
    s = re.sub(r"\s+", " ", s)
    # '아이패드 에어1명' → '아이패드 에어 1명'
    s = re.sub(r"([가-힣A-Za-z])(\d+)\s*명", r"\1 \2명", s)
    # 장부에서 강조용으로 쓴 <...> 는 공개 화면에서 「...」 로
    s = re.sub(r"<([^<>]{1,30})>", r"「\1」", s)
    return s


def parse_deadline(raw: str) -> tuple[str, str] | None:
    """'2026-12-10', '2026-12-06 23:30', '2026-12-14 24:00' → (날짜, 표시용 시각)"""
    m = DATE_RE.search(raw or "")
    if not m:
        return None
    y, mo, d = m.group(1), m.group(2), m.group(3)
    hh, mm = m.group(4), m.group(5)
    time_txt = ""
    if hh and mm:
        h, mi = int(hh), int(mm)
        if h == 24:
            h, mi = 23, 59
        time_txt = f"{h:02d}:{mi:02d}"
    day = f"{y}-{mo}-{d}"
    date.fromisoformat(day)  # 형식 검증
    return day, time_txt


def winners_of(prize: str) -> int | None:
    nums = [int(n.replace(",", "")) for n in WINNER_RE.findall(prize or "")]
    nums = [n for n in nums if 0 < n <= 1000000]
    return max(nums) if nums else None


def category_of(title: str, platform: str) -> str:
    for pattern, cat in CATEGORY_RULES:
        if re.search(pattern, title or "", re.I):
            return cat
    return CATEGORY_FALLBACK


def url_key(url: str) -> str:
    """같은 응모 폼인지 판단하는 키."""
    u = url.strip()
    m = re.search(r"form\.naver\.com/response/([A-Za-z0-9]+)", u)
    if m:
        return "naver:" + m.group(1)
    m = re.search(r"docs\.google\.com/forms/d/e/([A-Za-z0-9_-]+)", u)
    if m:
        return "gform:" + m.group(1)
    m = re.search(r"docs\.google\.com/forms/d/([A-Za-z0-9_-]+)", u)
    if m:
        return "gform:" + m.group(1)
    m = re.search(r"forms\.gle/([A-Za-z0-9_-]+)", u)
    if m:
        return "gle:" + m.group(1)
    m = re.search(r"smore\.im/form/([A-Za-z0-9]+)", u)
    if m:
        return "smore:" + m.group(1)
    return "url:" + re.sub(r"[?#].*$", "", u).rstrip("/")


def resolve_gle(url: str) -> str | None:
    """forms.gle 단축 링크를 실제 구글폼 ID로 풀어 본다(중복 판별용)."""
    import urllib.error
    import urllib.request

    class NoRedirect(urllib.request.HTTPRedirectHandler):
        def redirect_request(self, *a, **k):
            return None

    opener = urllib.request.build_opener(NoRedirect)
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    try:
        opener.open(req, timeout=12)
        return None
    except urllib.error.HTTPError as e:
        loc = e.headers.get("Location")
    except Exception:
        return None
    if not loc:
        return None
    return url_key(loc) if "docs.google.com/forms" in loc else None


def platform_bucket(platform: str) -> str:
    p = clean(platform)
    if "네이버" in p:
        return "네이버폼"
    if "구글" in p:
        return "구글폼"
    if "smore" in p.lower():
        return "smore폼"
    if "노션" in p:
        return "노션폼"
    if "설문플랫폼" in p or "esurvey" in p or "research" in p or "survey." in p:
        return "설문플랫폼"
    if "공익캠페인" in p or "daum" in p:
        return "공익캠페인"
    if "홈페이지" in p or "자체" in p:
        return "기관 홈페이지"
    return "기타"


def needs_login(bucket: str, url: str) -> bool:
    if bucket in LOGIN_PLATFORMS:
        return True
    if bucket in LOGIN_FREE_PLATFORMS:
        return False
    return False


def read_ledger(path: Path) -> list[list[str]]:
    import csv

    with open(path, newline="", encoding="utf-8-sig") as f:
        rows = list(csv.reader(f))
    if not rows:
        return []
    header = rows[0]
    need = ["번호", "플랫폼", "이벤트명", "경품", "마감일", "응모URL"]
    idx = {h: header.index(h) for h in need if h in header}
    missing = [h for h in need if h not in header]
    if missing:
        sys.exit(f"장부 형식이 바뀌었습니다. 없는 열: {missing}")
    out = []
    for r in rows[1:]:
        if len(r) <= max(idx.values()):
            continue
        out.append([r[idx[h]] for h in need])
    return out


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--ledger", default=str(DEFAULT_LEDGER))
    ap.add_argument("--out", default=str(SITE / "events.json"))
    ap.add_argument("--all", action="store_true", help="마감 지난 이벤트도 포함")
    ap.add_argument("--today", default=None, help="기준일 YYYY-MM-DD (기본: 오늘)")
    args = ap.parse_args()

    today = date.fromisoformat(args.today) if args.today else date.today()
    curation_path = TOOLS / "curation.json"
    curation = json.loads(curation_path.read_text("utf-8")) if curation_path.exists() else {}
    overrides = curation.get("overrides", {})
    hidden = set(curation.get("hidden", []))

    rows = read_ledger(Path(args.ledger))
    seen: dict[str, dict] = {}
    skipped = {"no_url": 0, "no_date": 0, "expired": 0, "hidden": 0, "dup": 0}

    for number, platform, title, prize, deadline, url in rows:
        title, prize, url = clean(title), clean(prize), (url or "").strip()
        if not url.startswith("http"):
            skipped["no_url"] += 1
            continue
        parsed = parse_deadline(deadline)
        if not parsed:
            skipped["no_date"] += 1
            continue
        day, time_txt = parsed
        if not args.all and date.fromisoformat(day) < today:
            skipped["expired"] += 1
            continue

        key = url_key(url)
        if key.startswith("gle:") and resolve_gle:
            resolved = resolve_gle(url)
            if resolved:
                key = resolved
        if any(h in url for h in hidden):
            skipped["hidden"] += 1
            continue

        bucket = platform_bucket(platform)
        cat = category_of(title, bucket)
        item = {
            "id": int(number) if number.isdigit() else 0,
            "title": title,
            "prize": prize or "경품 미표기",
            "platform": bucket,
            "category": cat,
            "categoryLabel": CATEGORY_LABEL[cat],
            "deadline": day,
            "deadlineTime": time_txt,
            "winners": winners_of(prize),
            "needsLogin": needs_login(bucket, url),
            "url": url,
        }
        ov = overrides.get(url) or overrides.get(key) or {}
        item.update({k: v for k, v in ov.items() if k in
                     {"category", "needsLogin", "prize", "title", "hidden", "hot"}})
        if item.get("hidden"):
            skipped["hidden"] += 1
            continue
        if ov.get("category"):
            item["categoryLabel"] = CATEGORY_LABEL.get(item["category"], item["categoryLabel"])

        if key in seen:
            skipped["dup"] += 1
            old = seen[key]
            # 같은 폼이 여러 번 들어온 경우: 정보가 더 많은 쪽을 남긴다
            if (len(item["prize"]) + len(item["title"])) > (len(old["prize"]) + len(old["title"])):
                item["id"] = max(item["id"], old["id"])
                seen[key] = item
            continue
        seen[key] = item

    events = list(seen.values())

    payload = {
        "site": "경품 레이더",
        "generatedAt": datetime.now().astimezone().isoformat(timespec="seconds"),
        "today": today.isoformat(),
        "count": len(events),
        "events": sorted(events, key=lambda e: (e["deadline"], -(e["winners"] or 0), e["title"])),
    }
    out = Path(args.out)
    out.write_text(json.dumps(payload, ensure_ascii=False, indent=1), "utf-8")

    print(f"events.json → {len(events)}건 (기준일 {today})")
    print("건너뜀:", ", ".join(f"{k}={v}" for k, v in skipped.items()))
    by_cat: dict[str, int] = {}
    for e in events:
        by_cat[e["categoryLabel"]] = by_cat.get(e["categoryLabel"], 0) + 1
    print("분류:", by_cat)
    print("로그인 필요:", sum(1 for e in events if e["needsLogin"]),
          "/ 불필요:", sum(1 for e in events if not e["needsLogin"]))


if __name__ == "__main__":
    main()
