/* 경품 레이더 — 목록 렌더링 · 필터 · 개별 응모 기록
   데이터: events.json (tools/fetch_external.py 가 생성), applied.json (장부 대조, 선택)
   - D-day 는 방문 시점 날짜로 다시 계산하므로 마감 지난 카드는 자동으로 빠진다.
   - '응모 완료' 표시는 localStorage 에만 저장된다(서버로 보내지 않는다). */
(() => {
  "use strict";

  const $ = (sel) => document.querySelector(sel);
  const listEl = $("#list");
  const emptyEl = $("#empty");
  const errorEl = $("#loadError");
  const resultEl = $("#result");
  const qEl = $("#q");
  const qClear = $("#qClear");
  const sortEl = $("#sort");

  const STORE = "radar.applied.v1";      // { [eventId]: ISO 시각 }
  const DAY = 86400000;
  const WEEKDAYS = ["일", "월", "화", "수", "목", "금", "토"];
  const pad = (n) => String(n).padStart(2, "0");

  const state = { type: "all", region: "all", plat: "all", cond: "all", done: "all", sort: "dday", q: "", sub: "" };
  let ALL = [];
  let BOT = new Set();          // 장부로 이미 응모한 건의 key
  let MARKS = loadMarks();
  let MAXID = 0;
  let MY = null;                // my_entries.json (장부 기준 내 응모 내역)
  let RESULTS = {};             // key → { result, announcedAt }

  /* ── 저장 ─────────────────────────────── */
  function loadMarks() {
    try {
      const raw = localStorage.getItem(STORE);
      const obj = raw ? JSON.parse(raw) : {};
      return obj && typeof obj === "object" ? obj : {};
    } catch (e) {
      return {};
    }
  }
  function saveMarks() {
    try {
      localStorage.setItem(STORE, JSON.stringify(MARKS));
    } catch (e) {
      /* 저장 공간이 막혀도 화면은 그대로 동작한다 */
    }
  }
  const isMine = (ev) => Boolean(MARKS[ev.id]);
  const isBot = (ev) => BOT.has(ev.key) || (ev.botApplied === true);
  const isDone = (ev) => isMine(ev) || isBot(ev);

  /* ── 날짜 ─────────────────────────────── */
  function startOfToday() {
    const d = new Date();
    d.setHours(0, 0, 0, 0);
    return d;
  }
  function parseDay(str) {
    const [y, m, d] = String(str || "").split("-").map(Number);
    return new Date(y, (m || 1) - 1, d || 1);
  }
  const ddayOf = (ev) => Math.round((parseDay(ev.deadline) - startOfToday()) / DAY);

  function fmtDate(ev) {
    const d = parseDay(ev.deadline);
    const base = `${d.getMonth() + 1}.${pad(d.getDate())}(${WEEKDAYS[d.getDay()]})`;
    return ev.deadlineTime ? `${base} ${ev.deadlineTime}` : base;
  }
  function fmtStamp(iso) {
    const d = new Date(iso);
    if (isNaN(d)) return "";
    return `${d.getMonth() + 1}/${d.getDate()} ${pad(d.getHours())}:${pad(d.getMinutes())}`;
  }
  /* '2026-12-18' → '12.18(금)' */
  function fmtDay(day, withYear) {
    if (!day) return "";
    const d = parseDay(day);
    if (isNaN(d)) return "";
    const base = `${withYear ? d.getFullYear() + "." : ""}${d.getMonth() + 1}.${pad(d.getDate())}`;
    return `${base}(${WEEKDAYS[d.getDay()]})`;
  }
  function ddayLabel(n) {
    if (n === 0) return "오늘 마감";
    if (n > 0) return `D-${n}`;
    return "마감";
  }
  const esc = (s) => String(s == null ? "" : s).replace(/[&<>"']/g, (c) => (
    { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]
  ));
  const winnersText = (n) => (n ? `당첨 ${Number(n).toLocaleString("ko-KR")}명` : "당첨 인원 미표기");

  /* ── 필터 정의 ────────────────────────── */
  const TYPES = {
    all: () => true,
    today: (e) => e._dday === 0,
    week: (e) => e._dday >= 0 && e._dday <= 6,
    survey: (e) => e.category === "survey",
    quiz: (e) => e.category === "quiz",
    chat: (e) => ["vote", "comment", "follow"].includes(e.category),
    trial: (e) => e.category === "trial",
    contest: (e) => e.category === "contest",
    apptech: (e) => ["apptech", "coupon"].includes(e.category),
  };
  const SIDO = ["서울", "경기", "인천", "부산", "대구", "대전", "광주", "울산", "세종",
                "강원", "충북", "충남", "전북", "전남", "경북", "경남", "제주"];
  const REGIONS = { all: () => true };
  REGIONS["전국"] = (e) => e.region === "전국" || e.trialType === "배송형";
  SIDO.forEach((r) => { REGIONS[r] = (e) => e.region === r; });
  const PLATS = {
    all: () => true,
    naver_form: (e) => e.platform === "naver_form",
    google_form: (e) => e.platform === "google_form",
    instagram: (e) => e.platform === "instagram",
    x: (e) => e.platform === "x",
    youtube: (e) => e.platform === "youtube",
    kakao: (e) => e.platform === "kakao",
    own_site: (e) => e.platform === "own_site",
    other: (e) => ["moaform", "smore", "naver_blog", "facebook", "threads", "unknown"].includes(e.platform),
  };
  const CONDS = {
    all: () => true,
    direct: (e) => e.condition === "direct",
    login: (e) => e.condition === "login",
    sns: (e) => e.condition === "sns",
    etc: (e) => ["identity", "app", "purchase"].includes(e.condition),
  };
  const DONE = {
    all: () => true,
    todo: (e) => !isDone(e),
    done: (e) => isDone(e),
  };

  const SORTERS = {
    dday: (a, b) => a._dday - b._dday || (b.winners || 0) - (a.winners || 0) || a.title.localeCompare(b.title, "ko"),
    winners: (a, b) => (b.winners || -1) - (a.winners || -1) || a._dday - b._dday,
    new: (a, b) => String(b.addedAt || "").localeCompare(String(a.addedAt || "")) || a._dday - b._dday,
  };

  const haystack = (ev) => `${ev.title} ${ev.prize} ${ev.host} ${ev.platformLabel} ${ev.categoryLabel} ${ev.region || ""} ${ev.subregion || ""} ${ev.trialType || ""} ${(ev.tags || []).join(" ")}`.toLowerCase();
  function matchesQuery(ev, q) {
    if (!q) return true;
    const hay = haystack(ev);
    return q.split(/\s+/).filter(Boolean).every((w) => hay.includes(w));
  }
  /* 세부 지역 검색: '진주' 처럼 시·군·구 이름으로 바로 걸러 낸다 */
  function matchesSub(ev, s) {
    if (!s) return true;
    return `${ev.region || ""} ${ev.subregion || ""}`.toLowerCase().includes(s);
  }

  /* 카드 지역 배지 — '배송형' / '방문 · 경남 진주' / '경남 진주' */
  function regionBadge(ev) {
    const t = ev.trialType, r = ev.region, s = ev.subregion;
    const place = [r, s].filter(Boolean).join(" ");
    if (t === "배송형") return { text: place && place !== "전국" ? `배송형 · ${place}` : "배송형", kind: "ship" };
    if (t === "방문형") return { text: place ? `방문 · ${place}` : "방문형", kind: "visit" };
    if (t === "기자단") return { text: place ? `기자단 · ${place}` : "기자단", kind: "visit" };
    if (place) return { text: place, kind: "area" };
    return null;
  }

  /* ── 카드 ─────────────────────────────── */
  const COND_CLASS = { direct: "ok", login: "login", sns: "sns", identity: "etc", app: "etc", purchase: "etc" };

  function cardHTML(ev, idx) {
    const n = ev._dday;
    const hot = n === 0;
    const soon = n > 0 && n <= 3;
    const mine = isMine(ev);
    const bot = isBot(ev);
    const res = RESULTS[ev.key];
    const announced = ev.announcedAt || (res && res.announcedAt) || "";
    const isNew = MAXID - (ev._order || 0) < 4 && n > 1;

    const cls = ["card"];
    if (hot) cls.push("is-today");
    if (isDone(ev)) cls.push("is-applied");

    const badges = [
      `<span class="badge dday${hot ? " hot" : soon ? " soon" : ""}">${ddayLabel(n)}</span>`,
      `<span class="badge plat">${esc(ev.platformLabel)}</span>`,
      `<span class="badge cond ${COND_CLASS[ev.condition] || "etc"}">${esc(ev.conditionLabel)}</span>`,
    ];
    if (bot) badges.push(`<span class="badge bot" title="경품응모 장부와 일치하는 건">봇 응모됨</span>`);
    if (res && res.result && res.result !== "대기") {
      badges.push(`<span class="badge res ${res.result === "당첨" ? "won" : "lost"}" title="장부에 기록된 당첨 결과">${esc(res.result)}</span>`);
    }
    const rb = regionBadge(ev);
    if (rb) badges.push(`<span class="badge region ${rb.kind}" title="체험·지역 정보">${esc(rb.text)}</span>`);
    if (ev.tags && ev.tags.length) badges.push(`<span class="badge tag" title="글(문구·아이디어)로 응모하는 공모전">${ev.tags.map(esc).join(" · ")}</span>`);
    if (mine) badges.push(`<span class="badge mine">내가 응모 · ${fmtStamp(MARKS[ev.id])}</span>`);
    if (isNew) badges.push(`<span class="badge new">NEW</span>`);
    if (ev.agentForbidden) badges.push(`<span class="badge warn" title="주최 측이 자동 응모를 금지한 이벤트">자동응모 금지</span>`);

    // 출처(어디서 모았는지)는 화면에 드러내지 않는다 — 데이터에는 남지만 카드에는 표시하지 않음

    return `<li class="${cls.join(" ")}" style="animation-delay:${Math.min(idx, 9) * 22}ms" data-id="${esc(ev.id)}">
      <div class="card-top">${badges.join("")}</div>
      <h3 class="card-title">${esc(ev.title)}</h3>
      <p class="card-host">${esc(ev.host || "주최 미표기")}${ev.eligibility ? ` · ${esc(ev.eligibility)}` : ""}</p>
      <p class="card-prize"><span class="gift" aria-hidden="true">🎁</span>${esc(ev.prize)}</p>
      <div class="card-foot">
        <div class="meta">
          <span class="when">${fmtDate(ev)} 마감</span>
          ${announced ? `<span class="when ann">${fmtDay(announced)} 발표</span>` : ""}
          <span class="who">${winnersText(ev.winners)}</span>
        </div>
        <div class="acts">
          <button class="mark${mine ? " on" : ""}" type="button" data-mark="${esc(ev.id)}"
                  aria-pressed="${mine ? "true" : "false"}"
                  title="${mine ? "응모 완료 표시 해제" : "응모 완료로 표시"}">
            <span class="tick" aria-hidden="true">✓</span><span class="mk-txt">${mine ? "응모 완료" : "응모 완료?"}</span>
          </button>
          <a class="cta" href="${esc(ev.entryUrl)}" target="_blank" rel="noopener noreferrer"
             data-entry="${esc(ev.id)}"
             aria-label="${esc(ev.title)} 응모 페이지 새 창으로 열기">
            ${esc(ev.entryLabel || "바로 응모")} <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.6"
               stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M7 17 17 7M9 7h8v8"/></svg>
          </a>
        </div>
      </div>
    </li>`;
  }

  /* ── 렌더 ─────────────────────────────── */
  function currentItems() {
    const q = state.q.trim().toLowerCase();
    const sub = state.sub.trim().toLowerCase();
    return ALL
      .filter((e) => TYPES[state.type](e) && REGIONS[state.region](e) && PLATS[state.plat](e)
        && CONDS[state.cond](e) && DONE[state.done](e) && matchesQuery(e, q) && matchesSub(e, sub))
      .sort(SORTERS[state.sort]);
  }

  /* 3천 건을 한 번에 그리면 폰이 버벅인다 — 첫 화면만 바로 그리고 나머지는 이어 붙인다 */
  const RENDER_FIRST = 80;
  const RENDER_CHUNK = 200;
  let renderToken = 0;

  function render() {
    const items = currentItems();
    const token = ++renderToken;
    listEl.innerHTML = items.slice(0, RENDER_FIRST).map(cardHTML).join("");
    emptyEl.hidden = items.length > 0;
    listEl.hidden = items.length === 0;

    if (items.length > RENDER_FIRST) {
      let at = RENDER_FIRST;
      const step = () => {
        if (token !== renderToken) return;  // 그 사이 필터가 바뀌었으면 중단한다
        const slice = items.slice(at, at + RENDER_CHUNK);
        listEl.insertAdjacentHTML("beforeend",
          slice.map((ev, k) => cardHTML(ev, at + k)).join(""));
        at += RENDER_CHUNK;
        if (at < items.length) setTimeout(step, 16);
      };
      setTimeout(step, 16);
    }

    const sortLabel = sortEl.options[sortEl.selectedIndex].textContent;
    const bits = [`<b>${items.length}</b>건`, sortLabel];
    if (state.region !== "all") bits.push(state.region === "전국" ? "배송형·전국" : state.region + " 지역");
    if (state.sub.trim()) bits.push(`‘${esc(state.sub.trim())}’`);
    if (state.done === "todo") bits.push("미응모만");
    if (state.done === "done") bits.push("응모 완료만");
    resultEl.innerHTML = state.q.trim()
      ? `‘${esc(state.q.trim())}’ 검색 결과 <b>${items.length}</b>건 · ${sortLabel}`
      : bits.join(" · ");
  }

  function updateCounts() {
    document.querySelectorAll("[data-c]").forEach((b) => {
      b.textContent = ALL.filter(TYPES[b.dataset.c]).length.toLocaleString("ko-KR");
    });
    document.querySelectorAll("[data-cp]").forEach((b) => {
      b.textContent = ALL.filter(PLATS[b.dataset.cp]).length.toLocaleString("ko-KR");
    });
    document.querySelectorAll("[data-cc]").forEach((b) => {
      b.textContent = ALL.filter(CONDS[b.dataset.cc]).length.toLocaleString("ko-KR");
    });
    document.querySelectorAll("[data-cd]").forEach((b) => {
      b.textContent = ALL.filter(DONE[b.dataset.cd]).length.toLocaleString("ko-KR");
    });
    document.querySelectorAll("[data-cg]").forEach((b) => {
      b.textContent = ALL.filter(REGIONS[b.dataset.cg]).length.toLocaleString("ko-KR");
    });
    $("#statToday").textContent = ALL.filter(TYPES.today).length;
    $("#statWeek").textContent = ALL.filter(TYPES.week).length;
    $("#statAll").textContent = ALL.length;
    $("#statFree").textContent = ALL.filter(CONDS.direct).length;
    $("#tabAllCount").textContent = ALL.length.toLocaleString("ko-KR");

    const mineCount = ALL.filter((e) => isMine(e)).length;
    if (MY) paintMySummary();
    else {
      $("#myCount").textContent = mineCount.toLocaleString("ko-KR");
      $("#mySum").hidden = mineCount === 0;
    }
  }

  /* 장부 기반 요약(히어로) — my_entries.json 이 오면 그 수치로 바꾼다 */
  function paintMySummary() {
    if (!MY) return;
    const s = MY.summary || {};
    $("#myCount").textContent = Number(s.total || 0).toLocaleString("ko-KR");
    $("#myWon").textContent = Number(s.won || 0).toLocaleString("ko-KR");
    $("#myLost").textContent = Number(s.lost || 0).toLocaleString("ko-KR");
    $("#myWait").textContent = Number(s.wait || 0).toLocaleString("ko-KR");
    $("#mySum").hidden = false;
    $("#tabMyCount").textContent = Number(s.total || 0).toLocaleString("ko-KR");
  }

  function setFilter(group, key) {
    state[group] = key;
    const box = { type: "#f-type", region: "#f-region", plat: "#f-plat", cond: "#f-cond", done: "#f-done" }[group];
    $(box).querySelectorAll(".chip").forEach((c) => {
      const on = c.dataset.f === key;
      c.classList.toggle("is-on", on);
      c.setAttribute("aria-pressed", on ? "true" : "false");
    });
    render();
  }

  /* ── 이벤트 연결 ──────────────────────── */
  const groupOf = (el) => ({ "#f-type": "type", "#f-region": "region", "#f-plat": "plat", "#f-cond": "cond", "#f-done": "done" }[
    `#${el.closest(".chips").id}`
  ]);

  document.querySelectorAll(".chips").forEach((box) => {
    box.addEventListener("click", (ev) => {
      const btn = ev.target.closest(".chip");
      if (!btn) return;
      setFilter(groupOf(btn), btn.dataset.f);
    });
  });

  sortEl.addEventListener("change", () => {
    state.sort = sortEl.value;
    render();
  });

  let tId;
  qEl.addEventListener("input", () => {
    qClear.hidden = !qEl.value;
    clearTimeout(tId);
    tId = setTimeout(() => {
      state.q = qEl.value;
      render();
    }, 110);
  });
  qClear.addEventListener("click", () => {
    qEl.value = "";
    qClear.hidden = true;
    state.q = "";
    qEl.focus();
    render();
  });

  const subEl = $("#subq");
  let subId;
  subEl.addEventListener("input", () => {
    clearTimeout(subId);
    subId = setTimeout(() => {
      state.sub = subEl.value;
      render();
    }, 110);
  });

  $("#reset").addEventListener("click", () => {
    qEl.value = "";
    qClear.hidden = true;
    state.q = "";
    subEl.value = "";
    state.sub = "";
    setFilter("type", "all");
    setFilter("region", "all");
    setFilter("plat", "all");
    setFilter("cond", "all");
    setFilter("done", "all");
  });

  $("#myOnly").addEventListener("click", () => {
    if (window.RadarTabs) window.RadarTabs.show("mine");
    else document.querySelector(".board").scrollIntoView({ behavior: "smooth", block: "start" });
  });

  /* 카드 안: 응모 완료 토글 */
  listEl.addEventListener("click", (e) => {
    const btn = e.target.closest("[data-mark]");
    if (!btn) return;
    const id = btn.dataset.mark;
    if (MARKS[id]) delete MARKS[id];
    else MARKS[id] = new Date().toISOString();
    saveMarks();
    const ev = ALL.find((x) => x.id === id);
    if (ev) btn.closest(".card").classList.toggle("is-applied", isDone(ev));
    updateCounts();
    if (state.done !== "all") render();
    else if (ev) {
      // 카드만 다시 그려 시각적 상태를 맞춘다
      const li = btn.closest(".card");
      if (li) li.outerHTML = cardHTML(ev, 0);
    }
  });

  /* "/" 로 검색창 포커스 */
  document.addEventListener("keydown", (e) => {
    if (e.key === "/" && document.activeElement !== qEl && !/input|textarea|select/i.test(document.activeElement.tagName)) {
      e.preventDefault();
      qEl.focus();
    }
  });

  /* ── 데이터 로드 ──────────────────────── */
  async function loadBot(keys) {
    BOT = new Set(keys || []);
  }

  async function boot() {
    paintVisitors();  // 목록 로딩과 별개로 방문자 수는 먼저 그린다
    try {
      const [res, bot, mine] = await Promise.all([
        fetch("./events.json", { cache: "no-cache" }),
        fetch("./applied.json", { cache: "no-cache" }).catch(() => null),
        fetch("./my_entries.json", { cache: "no-cache" }).catch(() => null),
      ]);
      if (!res.ok) throw new Error(`HTTP ${res.status}`);
      const data = await res.json();
      if (bot && bot.ok) {
        try {
          const bd = await bot.json();
          await loadBot(bd.keys);
        } catch (e) { /* 장부 대조 파일이 없거나 깨져도 목록은 보여 준다 */ }
      }
      if (mine && mine.ok) {
        try {
          MY = await mine.json();
          RESULTS = (MY && MY.byKey) || {};
        } catch (e) { MY = null; RESULTS = {}; }
      }

      const events = Array.isArray(data.events) ? data.events : [];
      ALL = events
        .map((e) => ({ ...e, _dday: ddayOf(e) }))
        .filter((e) => e._dday >= 0)
        .filter((e) => e.entryUrl && /^https?:\/\//.test(e.entryUrl))
        .sort((a, b) => (a.addedAt || "").localeCompare(b.addedAt || ""))
        .map((e, i) => ({ ...e, _order: i }));
      MAXID = ALL.length;

      const now = new Date();
      $("#heroDate").textContent = `${now.getMonth() + 1}월 ${now.getDate()}일 (${WEEKDAYS[now.getDay()]})`;
      $("#footCount").textContent = `진행 중 ${ALL.length}건`;
      const gen = data.generatedAt ? new Date(data.generatedAt) : null;
      const genTxt = gen && !isNaN(gen)
        ? `${gen.getMonth() + 1}월 ${gen.getDate()}일 ${pad(gen.getHours())}:${pad(gen.getMinutes())}`
        : "—";
      $("#footDate").textContent = genTxt;
      $("#updated").textContent = `${genTxt} 자동 수집`;

      renderSrcLine(data);
      paintVisitors();
      updateCounts();
      paintMySummary();
      render();
      if (window.RadarMine) window.RadarMine.setData(MY);
    } catch (err) {
      console.error("이벤트 목록을 불러오지 못했습니다:", err);
      errorEl.hidden = false;
      $("#updated").textContent = "갱신 정보 없음";
      $("#result").textContent = "";
    }
  }

  function renderSrcLine(data) {
    /* 출처(어디서 모았는지)는 화면에 드러내지 않는다. 수집 상태는 데이터에만 남긴다. */
    const el = $("#srcLine");
    if (el) {
      el.textContent = "";
      el.hidden = true;
    }
  }

  /* ── 방문자 수 ────────────────────────────────────────────────────────
     Abacus(https://abacus.jasoncameron.dev) — 무료·무인증 카운터.
     · KST 기준 오늘 키(day-YYYYMMDD)와 누적 키(total) 두 개만 쓴다.
     · 하루에 한 번만 /hit 하고, 같은 날 다시 열면 /get 만 불러 중복 집계를 막는다.
     · localhost·127.0.0.1 미리보기에서는 /hit 없이 /get 만 쓴다.
     · 404(아직 0명)는 0으로, 4초 타임아웃이면 직전에 받은 값을 보여 준다. */
  const VISIT_API = "https://abacus.jasoncameron.dev";
  const VISIT_NS = "yougyeom0-giveaway-radar-v1";
  const VISIT_DAY_KEY = "radar.visit.day";
  const VISIT_TOTAL_KEY = "radar.visit.total";
  const VISIT_LAST_KEY = "radar.visit.last";

  function kstDay(dateObj) {
    const d = dateObj || new Date();
    const k = new Date(d.getTime() + 9 * 3600000);
    return `${k.getUTCFullYear()}${pad(k.getUTCMonth() + 1)}${pad(k.getUTCDate())}`;
  }

  async function abacusValue(path) {
    const ctl = new AbortController();
    const timer = setTimeout(() => ctl.abort(), 4000);
    try {
      const res = await fetch(`${VISIT_API}/${path}`, { signal: ctl.signal, cache: "no-store" });
      if (res.status === 404) return 0;
      if (!res.ok) return null;
      const data = await res.json();
      const n = Number(data && data.value);
      return Number.isFinite(n) ? n : null;
    } catch (e) {
      return null;
    } finally {
      clearTimeout(timer);
    }
  }

  async function paintVisitors() {
    const el = $("#visitLine");
    if (!el) return;
    const local = /^(localhost|127\.0\.0\.1|\[?::1\]?)$/.test(location.hostname);
    const day = kstDay();
    let firstDay = true;
    let firstTotal = true;
    let cached = null;
    try {
      firstDay = localStorage.getItem(VISIT_DAY_KEY) !== day;
      firstTotal = !localStorage.getItem(VISIT_TOTAL_KEY);
      cached = JSON.parse(localStorage.getItem(VISIT_LAST_KEY) || "null");
    } catch (e) {
      /* 저장소가 막혀도 /get 으로만 보여 준다 */
    }
    const dayPath = `${!local && firstDay ? "hit" : "get"}/${VISIT_NS}/day-${day}`;
    const totalPath = `${!local && firstTotal ? "hit" : "get"}/${VISIT_NS}/total`;
    const [dayN, totalN] = await Promise.all([abacusValue(dayPath), abacusValue(totalPath)]);

    try {
      if (!local && firstDay) localStorage.setItem(VISIT_DAY_KEY, day);
      if (!local && firstTotal) localStorage.setItem(VISIT_TOTAL_KEY, "1");
    } catch (e) {
      /* 무시 */
    }

    if (dayN === null && totalN === null) {
      // 응답이 없으면 조용히 숨긴다(직전에 받은 값이 있으면 그것만 보여 준다)
      if (cached && cached.day === day && Number.isFinite(cached.total)) {
        el.innerHTML = `오늘 방문 <b>${Number(cached.dayN || 0).toLocaleString()}</b>명 · 누적 <b>${cached.total.toLocaleString()}</b>명`;
        el.hidden = false;
      } else {
        el.hidden = true;
      }
      return;
    }

    const shownDay = dayN === null ? (cached && cached.day === day ? cached.dayN : 0) : dayN;
    const shownTotal = totalN === null ? (cached ? cached.total : 0) : totalN;
    el.innerHTML = `오늘 방문 <b>${Number(shownDay || 0).toLocaleString()}</b>명 · 누적 <b>${Number(shownTotal || 0).toLocaleString()}</b>명`;
    el.hidden = false;
    try {
      localStorage.setItem(VISIT_LAST_KEY, JSON.stringify({ day: day, dayN: shownDay, total: shownTotal }));
    } catch (e) {
      /* 무시 */
    }
  }

  boot();
})();

/* ── 홈 화면에 추가(PWA) ────────────────────────────────────────────────
   · 서비스 워커 등록: 첫 방문에서 셸을 받아 두고, 이후엔 오프라인에서도 열린다.
     (목록 events.json 은 네트워크 우선 — 최신을 먼저, 연결이 없을 때만 캐시)
   · beforeinstallprompt: 설치를 허용하는 브라우저에서만 '앱 설치' 버튼을 노출. */
(() => {
  if ("serviceWorker" in navigator) {
    window.addEventListener("load", () => {
      navigator.serviceWorker.register("./sw.js").catch((err) => {
        console.warn("서비스 워커 등록에 실패했습니다:", err);
      });
    });
  }

  const btn = document.getElementById("installBtn");
  let deferred = null;
  const standalone =
    (window.matchMedia && window.matchMedia("(display-mode: standalone)").matches) ||
    window.navigator.standalone === true;

  window.addEventListener("beforeinstallprompt", (e) => {
    e.preventDefault();
    deferred = e;
    if (btn && !standalone) btn.hidden = false;
  });

  if (btn) {
    btn.addEventListener("click", () => {
      if (!deferred) return;
      deferred.prompt();
      deferred.userChoice
        .then((choice) => {
          if (choice && choice.outcome === "accepted") btn.hidden = true;
          deferred = null;
        })
        .catch(() => {});
    });
  }

  window.addEventListener("appinstalled", () => {
    if (btn) btn.hidden = true;
    deferred = null;
  });
})();

/* ── 탭 + '내 응모 내역' (my_entries.json) ────────────────────────────────
   · 전체 이벤트: 오늘 기준 진행 중인 경품(마감 지난 건은 빠진다)
   · 내 응모 내역: 경품응모_장부.csv 에서 만든 공개용 기록 — 마감이 지나도 그대로 남는다.
   · 개인정보는 파일에 없다(이름·전화·주소는 tools/export_entries.py 가 지운다). */
(() => {
  "use strict";

  const $ = (sel) => document.querySelector(sel);
  const paneAll = $("#paneAll");
  const paneMine = $("#paneMine");
  const listEl = $("#myList");
  const emptyEl = $("#myEmpty");
  const resultEl = $("#myResult");
  const errEl = $("#myError");
  const qEl = $("#mq");
  const qClear = $("#mqClear");
  const sortEl = $("#msort");
  const DAY = 86400000;
  const WEEKDAYS = ["일", "월", "화", "수", "목", "금", "토"];
  const pad = (n) => String(n).padStart(2, "0");
  const esc = (s) => String(s == null ? "" : s).replace(/[&<>"']/g, (c) => (
    { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]
  ));

  const state = { result: "all", q: "", sort: "applied" };
  let ALL = [];
  let tab = "all";

  /* ── 보기(장부) 정의 ────────────────────────
     · mine : my_entries.json (이 계정 장부)
     · sub1~sub5 : 서브폰(다른 피클 계정)이 각자 커밋하는 sub1~5_entries.json
       파일이 없거나(404) 비어 있으면 탭을 아예 띄우지 않는다 — 빈 탭 방지. */
  const SUBS = ["sub1", "sub2", "sub3", "sub4", "sub5"];
  const VIEWS = {
    mine: { file: "./my_entries.json", label: "내 응모", tabId: "tabMine" },
  };
  SUBS.forEach((name) => {
    const n = name.slice(3);
    VIEWS[name] = { file: `./${name}_entries.json`, label: `서브폰 ${n}`, tabId: `tabSub${n}` };
  });
  const DATA = {};   // name → my_entries.json 과 같은 모양의 payload
  const viewOf = (name) => (Object.prototype.hasOwnProperty.call(VIEWS, name) ? VIEWS[name] : null);

  function startOfToday() {
    const d = new Date();
    d.setHours(0, 0, 0, 0);
    return d;
  }
  function parseDay(s) {
    const [y, m, d] = String(s || "").split("-").map(Number);
    return new Date(y, (m || 1) - 1, d || 1);
  }
  const daysFromToday = (s) => (s ? Math.round((parseDay(s) - startOfToday()) / DAY) : null);

  function fmtDay(day) {
    if (!day) return "";
    const d = parseDay(day);
    if (isNaN(d)) return "";
    return `${d.getFullYear()}.${pad(d.getMonth() + 1)}.${pad(d.getDate())}(${WEEKDAYS[d.getDay()]})`;
  }
  /* 카드 안에서는 짧게: 올해면 '12.18(금)', 해가 바뀌면 '2027.1.30(토)' */
  function fmtShort(day) {
    if (!day) return "";
    const d = parseDay(day);
    if (isNaN(d)) return "";
    const yr = d.getFullYear() === new Date().getFullYear() ? "" : `${d.getFullYear()}.`;
    return `${yr}${d.getMonth() + 1}.${pad(d.getDate())}(${WEEKDAYS[d.getDay()]})`;
  }
  function ddayText(s) {
    const n = daysFromToday(s);
    if (n === null) return "";
    if (n === 0) return "오늘";
    return n > 0 ? `D-${n}` : `${-n}일 지남`;
  }
  const RES_CLASS = { "당첨": "won", "미당첨": "lost", "대기": "wait" };

  /* ── 탭 ─────────────────────────────── */
  /* 보기가 바뀌면 앞 보기의 검색어·결과 필터가 따라가지 않게 초기화한다 */
  function resetMineFilters() {
    state.q = "";
    state.result = "all";
    qEl.value = "";
    qClear.hidden = true;
    const box = $("#f-result");
    if (box) box.querySelectorAll(".chip").forEach((c) => {
      const on = c.dataset.r === "all";
      c.classList.toggle("is-on", on);
      c.setAttribute("aria-pressed", on ? "true" : "false");
    });
  }

  function show(name) {
    const next = viewOf(name) ? name : "all";
    const changed = next !== tab;
    tab = next;
    const mine = tab !== "all";
    paneAll.hidden = mine;
    paneMine.hidden = !mine;
    const view = mine ? viewOf(tab) : null;
    if (view) paneMine.setAttribute("aria-labelledby", view.tabId);
    document.querySelectorAll(".tabs .tab").forEach((b) => {
      const on = b.dataset.tab === tab;
      b.classList.toggle("is-on", on);
      b.setAttribute("aria-selected", on ? "true" : "false");
    });
    try {
      const url = new URL(location.href);
      if (view) url.hash = tab;
      else url.hash = "";
      history.replaceState(null, "", url);
    } catch (e) { /* 해시가 막혀도 화면은 바뀐다 */ }
    if (view) {
      if (changed) resetMineFilters();
      paintView(tab);
      const board = document.querySelector(".board");
      if (board) board.scrollIntoView({ behavior: "smooth", block: "start" });
    }
  }
  window.RadarTabs = { show, current: () => tab };

  document.querySelectorAll(".tabs .tab").forEach((b) => {
    b.addEventListener("click", () => show(b.dataset.tab));
  });

  /* ── 카드 ─────────────────────────────── */
  function cardHTML(e, idx) {
    const cls = RES_CLASS[e.result] || "wait";
    const annIn = daysFromToday(e.announcedAt);
    const annPassed = annIn !== null && annIn < 0 && e.result === "대기";
    const deadlineIn = daysFromToday(e.deadline);
    const urlOk = /^https?:\/\//.test(e.url || "");
    const bits = [
      `<span class="badge res ${cls}">${esc(e.result)}</span>`,
    ];
    if (e.announcedAt) {
      const d = parseDay(e.announcedAt);
      const short = `${d.getMonth() + 1}.${pad(d.getDate())}`;
      bits.push(`<span class="badge ann${annIn === 0 ? " today" : annPassed ? " passed" : ""}">발표 ${short}${annIn === 0 ? " · 오늘" : annPassed ? " · 지남" : ""}</span>`);
    }
    if (e.platform) bits.push(`<span class="badge plat">${esc(e.platform)}</span>`);
    if (e.no) bits.push(`<span class="badge no">#${e.no}</span>`);

    return `<li class="card mcard res-${cls}${annPassed ? " is-annpass" : ""}" style="animation-delay:${Math.min(idx, 9) * 20}ms">
      <div class="card-top">${bits.join("")}</div>
      <h3 class="card-title">${esc(e.title)}</h3>
      <p class="card-prize"><span class="gift" aria-hidden="true">🎁</span>${esc(e.prize || "경품 미기재")}</p>
      <dl class="mtimes">
        <div><dt>응모</dt><dd>${e.appliedAt ? fmtShort(e.appliedAt) : "—"}</dd></div>
        <div><dt>마감</dt><dd${deadlineIn !== null && deadlineIn < 0 ? ' class="late"' : ""}>${e.deadline ? fmtShort(e.deadline) : "—"}${deadlineIn !== null ? ` <em>${ddayText(e.deadline)}</em>` : ""}</dd></div>
        <div><dt>발표</dt><dd${annPassed ? ' class="late"' : ""}>${e.announcedAt ? fmtShort(e.announcedAt) : "미정"}${e.announcedAt ? ` <em>${ddayText(e.announcedAt)}</em>` : ""}</dd></div>
      </dl>
      ${e.note ? `<p class="mnote">${esc(e.note)}</p>` : ""}
      <div class="card-foot">
        <span class="who">${e.result === "당첨" ? "당첨 — 안내 확인" : e.result === "미당첨" ? "다음 기회에" : annPassed ? "발표일 지남 · 확인 필요" : "결과 기다리는 중"}</span>
        ${urlOk
          ? `<a class="cta" href="${esc(e.url)}" target="_blank" rel="noopener noreferrer">응모 페이지 <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M7 17 17 7M9 7h8v8"/></svg></a>`
          : ""}
      </div>
    </li>`;
  }

  /* ── 필터·정렬·렌더 ─────────────────────── */
  const MATCH = {
    all: () => true,
    "당첨": (e) => e.result === "당첨",
    "미당첨": (e) => e.result === "미당첨",
    "대기": (e) => e.result === "대기",
  };
  const SORTS = {
    applied: (a, b) => String(b.appliedAt || "").localeCompare(String(a.appliedAt || "")) || (b.no || 0) - (a.no || 0),
    announce: (a, b) => {
      const av = a.announcedAt || "9999-12-31";
      const bv = b.announcedAt || "9999-12-31";
      return av.localeCompare(bv) || String(b.appliedAt || "").localeCompare(String(a.appliedAt || ""));
    },
    deadline: (a, b) => String(b.deadline || "").localeCompare(String(a.deadline || "")) || (b.no || 0) - (a.no || 0),
  };

  function currentItems() {
    const q = state.q.trim().toLowerCase();
    return ALL
      .filter((e) => MATCH[state.result](e))
      .filter((e) => !q || `${e.title} ${e.prize} ${e.platform} ${e.note}`.toLowerCase().includes(q))
      .sort(SORTS[state.sort] || SORTS.applied);
  }

  function render() {
    const items = currentItems();
    listEl.innerHTML = items.map(cardHTML).join("");
    emptyEl.hidden = items.length > 0 || !ALL.length;
    listEl.hidden = items.length === 0;
    const sortLabel = sortEl.options[sortEl.selectedIndex].textContent;
    const bits = [`<b>${items.length}</b>건`];
    if (state.result !== "all") bits.push(`‘${state.result}’만`);
    if (state.q.trim()) bits.push(`‘${esc(state.q.trim())}’ 검색`);
    bits.push(sortLabel);
    resultEl.innerHTML = bits.join(" · ");
  }

  function updateCounts() {
    document.querySelectorAll("[data-mc]").forEach((b) => {
      const k = b.dataset.mc;
      b.textContent = (k === "all" ? ALL.length : ALL.filter(MATCH[k]).length).toLocaleString("ko-KR");
    });
    const box = $("#f-result");
    if (box) box.querySelectorAll(".chip").forEach((c) => {
      const on = c.dataset.r === state.result;
      c.classList.toggle("is-on", on);
      c.setAttribute("aria-pressed", on ? "true" : "false");
    });
  }

  /* summary 가 없는 서브폰 파일도 같은 요약 UI 로 보여 주기 위해 직접 센다 */
  function summarize(entries) {
    const s = { total: entries.length, won: 0, lost: 0, wait: 0, announcePassed: 0 };
    entries.forEach((e) => {
      if (e.result === "당첨") s.won += 1;
      else if (e.result === "미당첨") s.lost += 1;
      else s.wait += 1;
      const n = daysFromToday(e.announcedAt);
      if (e.result === "대기" && n !== null && n < 0) s.announcePassed += 1;
    });
    return s;
  }

  /* 지금 고른 보기(mine·subN)의 기록으로 카드·요약을 그린다 */
  function paintView(name) {
    const view = viewOf(name);
    if (!view) return;
    const payload = DATA[name];
    if (!payload || !Array.isArray(payload.entries)) {
      ALL = [];
      errEl.hidden = false;
      $("#myUpdated").textContent = `${view.label} 기록을 아직 불러오지 못했습니다.`;
      ["#msTotal", "#msWon", "#msLost", "#msWait"].forEach((sel) => { $(sel).textContent = "—"; });
      listEl.innerHTML = "";
      emptyEl.hidden = true;
      resultEl.textContent = "";
      updateCounts();
      return;
    }
    ALL = payload.entries;
    const s = payload.summary || summarize(ALL);
    $("#msTotal").textContent = Number(s.total || ALL.length).toLocaleString("ko-KR");
    $("#msWon").textContent = Number(s.won || 0).toLocaleString("ko-KR");
    $("#msLost").textContent = Number(s.lost || 0).toLocaleString("ko-KR");
    $("#msWait").textContent = Number(s.wait || 0).toLocaleString("ko-KR");
    const gen = payload.generatedAt ? new Date(payload.generatedAt) : null;
    const genTxt = gen && !isNaN(gen)
      ? `${gen.getMonth() + 1}월 ${gen.getDate()}일 ${pad(gen.getHours())}:${pad(gen.getMinutes())}`
      : "—";
    const srcLabel = name === "mine"
      ? `장부 ${esc(payload.source || "경품응모_장부.csv")} 기준`
      : `${esc(view.label)} · ${esc(payload.source || view.file)} 기준`;
    $("#myUpdated").innerHTML = `${srcLabel} <b>${ALL.length.toLocaleString("ko-KR")}</b>건 · ${genTxt} 갱신 · 발표일 지난 대기 <b>${Number(s.announcePassed || 0)}</b>건`;
    errEl.hidden = true;
    updateCounts();
    render();
  }

  function setData(payload) {
    DATA.mine = payload;
    if (tab === "mine") paintView("mine");
  }
  window.RadarMine = { setData };

  /* ── 서브폰 파일 읽기 ─────────────────────
     파일이 없으면(404) 조용히 넘어가 탭을 띄우지 않는다 — 화면에 오류도, JS 예외도 남기지 않는다. */
  async function loadSubs() {
    await Promise.all(SUBS.map(async (name) => {
      const view = VIEWS[name];
      let res;
      try {
        res = await fetch(view.file, { cache: "no-cache" });
      } catch (e) {
        return; // 연결이 없으면 이번 방문에서는 숨김
      }
      if (!res || !res.ok) return;            // 404 · 권한 없음 → 숨김
      let data;
      try { data = await res.json(); } catch (e) { return; }
      if (!data || !Array.isArray(data.entries) || !data.entries.length) return;  // 빈 파일 → 숨김
      DATA[name] = data;
      const btn = document.getElementById(view.tabId);
      if (btn) {
        const cnt = btn.querySelector("b");
        if (cnt) cnt.textContent = data.entries.length.toLocaleString("ko-KR");
        btn.hidden = false;
      }
      if ((location.hash || "").replace(/^#/, "").toLowerCase() === name) show(name);
    }));
  }

  /* ── 이벤트 ─────────────────────────────── */
  $("#f-result").addEventListener("click", (ev) => {
    const btn = ev.target.closest(".chip");
    if (!btn) return;
    state.result = btn.dataset.r;
    updateCounts();
    render();
  });
  sortEl.addEventListener("change", () => {
    state.sort = sortEl.value;
    render();
  });
  let tId;
  qEl.addEventListener("input", () => {
    qClear.hidden = !qEl.value;
    clearTimeout(tId);
    tId = setTimeout(() => {
      state.q = qEl.value;
      render();
    }, 110);
  });
  qClear.addEventListener("click", () => {
    qEl.value = "";
    qClear.hidden = true;
    state.q = "";
    qEl.focus();
    render();
  });

  /* 주소의 해시로 바로 열기: #mine / #sub1 … #sub5 */
  function hashView() {
    const h = (location.hash || "").replace(/^#/, "").toLowerCase();
    if (h === "mine" || h === "my") return "mine";
    if (SUBS.indexOf(h) >= 0) return h;
    return "";
  }
  if (hashView() === "mine") show("mine");
  /* #subN 은 파일을 읽은 뒤 loadSubs 가 연다(없으면 전체 이벤트 그대로) */
  window.addEventListener("hashchange", () => {
    const h = hashView();
    if (h === "mine") show("mine");
    else if (h) { if (DATA[h]) show(h); else show("all"); }   // 파일 없는 서브폰 해시는 전체 이벤트로
    else if (tab !== "all") show("all");
  });
  loadSubs();
})();
