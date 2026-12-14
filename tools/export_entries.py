#!/usr/bin/env python3
"""경품 레이더 — 장부(경품응모_장부.csv) → my_entries.json (공개용 '내 응모 내역')

경품 레이더 사이트가 구글 시트 장부 없이도 '내가 응모한 내역 + 당첨 결과 + 발표일'을
한 화면에서 보여 줄 수 있도록, 워크스페이스의 장부를 읽어 공개용 JSON 한 벌을 만든다.

원칙
----
* 장부는 **읽기만** 한다(절대 쓰지 않는다).
* 공개 사이트에 올라가는 파일이므로 이름·전화번호·이메일·주민번호 같은 개인정보는
  쓰기 전에 지우고, 그래도 남아 있으면 파일을 만들지 않고 실패한다(2차 검사).
* 장부에 없는 정보(당첨자 발표일 등)를 만들어 넣지 않는다. 비고에 적힌 날짜만 읽는다.

사용
----
  python3 tools/export_entries.py                    # ../경품응모_장부.csv → ../my_entries.json
  python3 tools/export_entries.py --ledger 경로 --out 경로
  python3 tools/export_entries.py --dry-run          # 파일을 쓰지 않고 요약만
"""
from __future__ import annotations

import argparse
import csv
import json
import re
import sys
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

TOOLS = Path(__file__).resolve().parent
SITE = TOOLS.parent
KST = timezone(timedelta(hours=9))
DEFAULT_LEDGER = SITE.parent / "경품응모_장부.csv"
DEFAULT_OUT = SITE / "my_entries.json"

RESULT_WON, RESULT_LOST, RESULT_WAIT = "당첨", "미당첨", "대기"

# ── 개인정보 제거 ──────────────────────────────────────────────
PII_RULES: list[tuple[re.Pattern, str]] = [
    # 휴대전화 (010-5855-5709 / 01058555709 / 010 5855 5709) — 01로 시작하는 번호만
    (re.compile(r"\b01[016789][-.\s]?\d{3,4}[-.\s]?\d{4}\b"), "***-****-****"),
    # 유선번호 — 구분자가 있는 형태만(URL 의 긴 숫자 열과 구분하기 위해)
    (re.compile(r"\b0\d{1,2}[-.]\d{3,4}[-.]\d{4}\b"), "***-****-****"),
    # 이메일
    (re.compile(r"[\w.+-]+@[\w-]+\.[\w.-]{2,}"), "***@***"),
    # 주민등록번호
    (re.compile(r"\b\d{6}[-.\s]?\d{7}\b"), "******-*******"),
    # 카드번호 모양(16자리)
    (re.compile(r"\b\d{4}[-.\s]?\d{4}[-.\s]?\d{4}[-.\s]?\d{4}\b"), "****-****-****-****"),
]
# 이름은 고정 문자열로 지운다(장부 소유자). 다른 사람 이름은 장부에 없다.
NAME_WORDS = ("이진호",)

# 주소·계정처럼 정규식으로 잡히는 것들
PLACE_RULES: list[tuple[re.Pattern, str]] = [
    # 도로명 주소와 뒤따르는 건물·호수 (진주 상대로143번길 6 대명원룸 301호)
    # '프로 3세대' 같은 경품 표기를 주소로 오인하지 않도록, 번길·호·동이 뒤따를 때만 잡는다.
    (re.compile(r"[가-힣]{2,6}(?:로|길)\s*\d+(?:-\d+)?(?:번길)?(?=[^\n,)。)]{0,24}(?:번길|호|동))(?:[^\n,)。)]{0,40})"), "[주소 비공개]"),
    # 우편번호 + 시·도로 시작하는 주소
    (re.compile(r"\b5\d{4}\s+(?:서울|경기|인천|부산|대구|광주|대전|울산|세종|강원|충북|충남|전북|전남|경북|경남|제주)[^\n,)]{0,60}"), "[주소 비공개]"),
    # '우편번호 52779' 처럼 번호만 적힌 경우
    (re.compile(r"(?:우편번호|우편)\s*[(（:：]?\s*5\d{4}"), "우편번호 [비공개]"),
    # 시·도 + 시·군 + 동·읍·면 (경남 진주시 상대동)
    (re.compile(r"(?:서울|부산|대구|인천|광주|대전|울산|세종|경기|강원|충북|충남|전북|전남|경북|경남|제주)?\s*[가-힣]{1,4}(?:시|군)\s+[가-힣]{1,4}(?:동|읍|면)(?!\s*(?:이벤트|축제|지역|주민))?"), "[거주지 비공개]"),
    # 건물 이름 + 호수 (대명원룸 301호 / ○○아파트 101동 203호)
    (re.compile(r"[가-힣0-9]{2,10}(?:원룸|빌라|아파트|오피스텔|맨션|하우스|타워)\s*\d{1,4}(?:동)?\s*\d{0,4}호?"), "[주소 비공개]"),
    # '○○원룸'처럼 건물 이름만 적힌 경우
    (re.compile(r"[가-힣]{2,6}원룸"), "[주소 비공개]"),
]
# 계정 아이디 — 이 사용자의 공개 핸들
HANDLE_WORDS = ("yougyeom0-blip", "yougyeom0", "yougyeom526", "homin1069")
ACCOUNT_RE = re.compile(r"(?:아이디|계정|ID|id)\s*[:=：]?\s*[A-Za-z0-9_.-]{4,}")
NICK_RE = re.compile(r"(?:닉네임|별명)\s*[:=：]?\s*\S+")
DONG_RE = re.compile(r"(?:주소|거주동|거주지|사는\s*동)([^\n]{0,6}?)([가-힣]{2,3}동)")


def tidy_parens(s: str) -> str:
    """홀로 남은 ')' 를 지운다(가린 주소 때문에 괄호가 깨진 경우 정리)."""
    out: list[str] = []
    depth = 0
    for ch in s:
        if ch == "(":
            depth += 1
        elif ch == ")":
            if depth == 0:
                continue
            depth -= 1
        out.append(ch)
    return "".join(out)


def scrub(text: str) -> str:
    """문자열에서 개인정보(이름·연락처·주소·계정)를 지운다."""
    s = str(text or "")
    for name in NAME_WORDS:
        s = s.replace(name, "응모자")
    for word in HANDLE_WORDS:
        s = s.replace(word, "[계정 비공개]")
    for pat, repl in PII_RULES:
        s = pat.sub(repl, s)
    for pat, repl in PLACE_RULES:
        s = pat.sub(repl, s)
    s = NICK_RE.sub("닉네임 [비공개]", s)
    s = ACCOUNT_RE.sub(lambda m: re.sub(r"[A-Za-z0-9_.-]{4,}$", "[계정 비공개]", m.group(0)), s)
    s = DONG_RE.sub(lambda m: m.group(0).replace(m.group(2), "[동 비공개]"), s)
    # 가린 자리에 남는 괄호 정리 — 짝이 맞는 괄호는 두고, 홀로 남은 ')' 만 지운다
    s = tidy_parens(s)
    s = re.sub(r"\[주소 비공개\]\]", "[주소 비공개]", s)
    s = re.sub(r"(\[[^\]]{1,12}\](?:\s*[,·/]?\s*))+\s*\1", r"\1", s)
    return re.sub(r"\s{2,}", " ", s).strip()


def has_pii(text: str) -> bool:
    s = text or ""
    if any(name in s for name in NAME_WORDS):
        return True
    if any(word in s for word in HANDLE_WORDS):
        return True
    if any(pat.search(s) for pat, _ in PII_RULES):
        return True
    return any(pat.search(s) for pat, _ in PLACE_RULES)


# ── 값 정리 ────────────────────────────────────────────────────
def norm_result(raw: str) -> str:
    s = (raw or "").strip()
    if not s:
        return RESULT_WAIT
    if "미당첨" in s or "낙첨" in s or "탈락" in s:
        return RESULT_LOST
    if "당첨" in s:
        return RESULT_WON
    return RESULT_WAIT


DATE_RE = re.compile(r"(20\d{2})[-./](\d{1,2})[-./](\d{1,2})")
MD_RE = re.compile(r"(\d{1,2})\s*[/.]\s*(\d{1,2})")
KO_MD_RE = re.compile(r"(\d{1,2})\s*월\s*(\d{1,2})\s*일")
ANNOUNCE_NEAR = re.compile(r"발표|당첨자|추첨|선정")


def split_deadline(raw: str) -> tuple[str, str]:
    """'2026-12-02 23:30' → ('2026-12-02', '23:30')"""
    s = (raw or "").strip()
    m = DATE_RE.search(s)
    if not m:
        return "", ""
    d = f"{m.group(1)}-{int(m.group(2)):02d}-{int(m.group(3)):02d}"
    t = re.search(r"(\d{1,2}):(\d{2})", s[m.end():])
    return d, (f"{int(t.group(1)):02d}:{t.group(2)}" if t else "")


def _date_or_none(y: int, m: int, d: int) -> str | None:
    try:
        return date(y, m, d).isoformat()
    except ValueError:
        return None


def find_announced(note: str, applied: str, deadline: str) -> str:
    """비고에서 '당첨자 발표일'로 보이는 날짜만 뽑는다. 못 읽으면 빈 문자열."""
    s = scrub(note or "")
    if not s or not ANNOUNCE_NEAR.search(s):
        return ""
    base_year = int((deadline or applied or "2026")[:4])
    # 1) 연도까지 적힌 날짜 + 발표
    for m in DATE_RE.finditer(s):
        tail = s[max(0, m.start() - 12): m.end() + 14]
        head = s[max(0, m.start() - 14): m.start()]
        if ANNOUNCE_NEAR.search(tail) or ANNOUNCE_NEAR.search(head):
            d = _date_or_none(int(m.group(1)), int(m.group(2)), int(m.group(3)))
            if d:
                return d
    # 2) '12/18 발표' · '발표: 12/18' · '12.18 발표'
    for m in MD_RE.finditer(s):
        around = s[max(0, m.start() - 10): m.end() + 10]
        if not ANNOUNCE_NEAR.search(around):
            continue
        mo, da = int(m.group(1)), int(m.group(2))
        if not (1 <= mo <= 12 and 1 <= da <= 31):
            continue
        d = _date_or_none(base_year, mo, da)
        if not d:
            continue
        if applied and d < applied and (date.fromisoformat(applied) - date.fromisoformat(d)).days > 30:
            d = _date_or_none(base_year + 1, mo, da) or d
        return d
    # 3) '12월 18일 발표'
    m = KO_MD_RE.search(s)
    if m:
        around = s[max(0, m.start() - 10): m.end() + 10]
        if ANNOUNCE_NEAR.search(around):
            d = _date_or_none(base_year, int(m.group(1)), int(m.group(2)))
            if d:
                if applied and d < applied and (date.fromisoformat(applied) - date.fromisoformat(d)).days > 30:
                    d = _date_or_none(base_year + 1, int(m.group(1)), int(m.group(2))) or d
                return d
    return ""


# events.json 과 카드-장부를 이어 주는 키 (fetch_external 의 규칙을 그대로 쓴다)
try:
    from fetch_external import title_key, url_key  # type: ignore
except Exception:  # 단독 실행 환경에서도 죽지 않게
    def url_key(u: str):  # type: ignore
        return None

    def title_key(t: str):  # type: ignore
        return ""


def read_ledger(path: Path) -> list[dict]:
    if not path.exists():
        raise SystemExit(f"장부를 찾을 수 없습니다: {path}")
    with open(path, newline="", encoding="utf-8-sig") as f:
        rows = list(csv.reader(f))
    if not rows:
        raise SystemExit("장부가 비어 있습니다.")
    header = [h.strip() for h in rows[0]]
    want = ("번호", "응모일", "플랫폼", "이벤트명", "경품", "마감일", "응모URL", "당첨여부", "비고")
    missing = [w for w in want if w not in header]
    if missing:
        raise SystemExit(f"장부 열이 바뀌었습니다(없는 열: {', '.join(missing)}). export_entries.py 를 확인하세요.")
    col = {w: header.index(w) for w in want}
    entries: list[dict] = []
    for r in rows[1:]:
        if not any(c.strip() for c in r):
            continue
        def cell(name: str) -> str:
            i = col[name]
            return (r[i].strip() if i < len(r) else "")
        title = scrub(cell("이벤트명"))
        if not title:
            continue
        deadline, dtime = split_deadline(cell("마감일"))
        applied = cell("응모일")[:10]
        note_raw = cell("비고")
        note = scrub(note_raw)
        url = cell("응모URL")
        announced = find_announced(note, applied, deadline)
        no_raw = re.sub(r"[^0-9]", "", cell("번호"))
        keys: list[str] = []
        k = url_key(url) if url else None
        if k:
            keys.append(k)
        tk = title_key(title)
        if tk:
            keys.append("title:" + tk)
        entries.append({
            "no": int(no_raw) if no_raw else None,
            "appliedAt": applied,
            "platform": scrub(cell("플랫폼")),
            "title": title,
            "prize": scrub(cell("경품")),
            "deadline": deadline,
            "deadlineTime": dtime,
            "url": url,
            "result": norm_result(cell("당첨여부")),
            "announcedAt": announced,
            "note": note,
            "keys": keys,
        })
    entries.sort(key=lambda e: (e["no"] or 0), reverse=True)
    return entries


def _scrub_entry(e: dict) -> dict:
    """기존 파일에서 가져온 항목도 개인정보를 한 번 더 지운다."""
    out = dict(e)
    for f in ("title", "prize", "note", "platform"):
        if out.get(f):
            out[f] = scrub(str(out[f]))
    keys = [k for k in (out.get("keys") or []) if isinstance(k, str)]
    out["keys"] = list(dict.fromkeys(keys))
    return out


def _entry_keys(e: dict) -> set[str]:
    ks = set(k for k in (e.get("keys") or []) if isinstance(k, str))
    if e.get("url"):
        k = url_key(e["url"])
        if k:
            ks.add(k)
    tk = title_key(e.get("title") or "")
    if tk:
        ks.add("title:" + tk)
    return ks


def merge_existing(entries: list[dict], path: Path) -> tuple[list[dict], int, int]:
    """장부로 다시 만든 목록에 기존 파일의 항목을 합친다.

    장부에 없는 항목(응모 팀이 my_entries.json 에 바로 넣은 #365~370 같은 건)은 그대로
    살리고, 장부에도 있는 항목은 비어 있는 값만 기존 파일에서 채운다. 이미 정해진
    당첨 결과·발표일은 빈 값이 아닌 한 덮어쓰지 않는다.
    """
    if not path.exists():
        return entries, 0, 0
    try:
        old = json.loads(path.read_text("utf-8")).get("entries") or []
    except Exception:  # noqa: BLE001
        return entries, 0, 0
    index: dict[str, dict] = {}
    for e in entries:
        for k in _entry_keys(e):
            index[k] = e
    added = merged = 0
    for raw in old:
        if not isinstance(raw, dict) or not raw.get("title"):
            continue
        o = _scrub_entry(raw)
        match = next((index[k] for k in _entry_keys(o) if k in index), None)
        # 번호가 다르면 다른 응모 건이다. 키가 겹쳐(잘못 복사된 keys 등) 엉뚱한 행에
        # 흡수되어 사라지는 일을 막는다(#577/#578 사례). 같은 번호의 행이 있으면 그 행을 쓴다.
        if match is not None and o.get("no") is not None and match.get("no") is not None \
                and match.get("no") != o.get("no"):
            match = next((e for e in entries if e.get("no") == o.get("no")), None)
        if match is None:
            entries.append(o)
            for k in _entry_keys(o):
                index[k] = o
            added += 1
            continue
        merged += 1
        if o.get("result") and o["result"] != RESULT_WAIT and match.get("result") == RESULT_WAIT:
            match["result"] = o["result"]
        for f in ("announcedAt", "url", "deadline", "deadlineTime", "prize", "note", "appliedAt"):
            if o.get(f) and not match.get(f):
                match[f] = o[f]
        match["keys"] = list(dict.fromkeys(list(match.get("keys") or []) + list(o.get("keys") or [])))
        if match.get("no") is None and o.get("no") is not None:
            match["no"] = o["no"]
        for k in _entry_keys(o):
            index.setdefault(k, match)
    entries.sort(key=lambda e: (e.get("no") or 0), reverse=True)
    return entries, added, merged


def build_payload(entries: list[dict], today: date) -> dict:
    won = sum(1 for e in entries if e["result"] == RESULT_WON)
    lost = sum(1 for e in entries if e["result"] == RESULT_LOST)
    wait = sum(1 for e in entries if e["result"] == RESULT_WAIT)
    dated = [e for e in entries if e["announcedAt"]]
    overdue_wait = [e for e in entries if e["result"] == RESULT_WAIT
                    and e["announcedAt"] and e["announcedAt"] < today.isoformat()]
    by_key: dict[str, dict] = {}
    for e in entries:
        if e["result"] == RESULT_WAIT and not e["announcedAt"]:
            continue  # 전체 목록 배지는 '결과가 나온 건'만 붙인다
        for k in e["keys"]:
            by_key[k] = {"result": e["result"], "announcedAt": e["announcedAt"]}
    return {
        "generatedAt": datetime.now(KST).isoformat(timespec="seconds"),
        "today": today.isoformat(),
        "source": "경품응모_장부.csv",
        "private": False,
        "note": "공개용 파일입니다. 이름·전화번호·이메일·주민번호 등 개인정보는 싣지 않습니다.",
        "count": len(entries),
        "summary": {
            "total": len(entries),
            "won": won,
            "lost": lost,
            "wait": wait,
            "withAnnounce": len(dated),
            "announcePassed": len(overdue_wait),
        },
        "byKey": by_key,
        "entries": entries,
    }


def build(ledger: Path = DEFAULT_LEDGER, out: Path = DEFAULT_OUT, today: date | None = None,
          dry_run: bool = False) -> dict:
    today = today or datetime.now(KST).date()
    entries = read_ledger(Path(ledger))
    entries, added, merged = merge_existing(entries, Path(out))
    if added or merged:
        print(f"기존 파일 병합: 장부에 없던 항목 {added}건 유지 · 같은 건 {merged}건 값 보충")
    payload = build_payload(entries, today)
    text = json.dumps(payload, ensure_ascii=False, indent=1)
    # 2차 검사 — 남은 개인정보가 있으면 파일을 쓰지 않는다
    leaked = [ln for ln in text.splitlines() if has_pii(ln)]
    if leaked:
        raise SystemExit("개인정보가 남아 있어 my_entries.json 을 쓰지 않았습니다: "
                         + leaked[0][:120])
    if not dry_run:
        Path(out).write_text(text, "utf-8")
    s = payload["summary"]
    print(f"내 응모 내역 {s['total']}건 (당첨 {s['won']} · 미당첨 {s['lost']} · 대기 {s['wait']}) "
          f"· 발표일 있음 {s['withAnnounce']}건 → {Path(out).name}")
    return payload


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--ledger", default=str(DEFAULT_LEDGER))
    ap.add_argument("--out", default=str(DEFAULT_OUT))
    ap.add_argument("--today", default=None)
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args()
    today = date.fromisoformat(a.today) if a.today else None
    build(Path(a.ledger), Path(a.out), today, a.dry_run)


if __name__ == "__main__":
    main()
