/* 경품 레이더 — 목록 렌더링/필터/정렬
   데이터: events.json (tools/build_events.py 가 생성)
   - D-day 는 방문 시점 날짜로 매번 다시 계산하므로, 데이터를 다시 올리지 않아도
     마감이 지난 카드는 자동으로 목록에서 빠진다. */
(() => {
  "use strict";

  const $ = (sel) => document.querySelector(sel);
  const listEl = $("#list");
  const emptyEl = $("#empty");
  const errorEl = $("#loadError");
  const resultEl = $("#result");
  const qEl = $("#q");
  const qClear = $("#qClear");
  const filtersEl = $("#filters");
  const sortEl = $("#sort");

  const state = { filter: "all", sort: "dday", q: "" };
  let ALL = [];        // 마감 살아있는 이벤트
  let MAXID = 0;

  const DAY = 86400000;
  const WEEKDAYS = ["일", "월", "화", "수", "목", "금", "토"];

  const pad = (n) => String(n).padStart(2, "0");

  /** 기기 로컬 기준 오늘 00:00 */
  function startOfToday() {
    const d = new Date();
    d.setHours(0, 0, 0, 0);
    return d;
  }

  function parseDay(str) {
    const [y, m, d] = str.split("-").map(Number);
    return new Date(y, m - 1, d);
  }

  function ddayOf(ev) {
    return Math.round((parseDay(ev.deadline) - startOfToday()) / DAY);
  }

  function fmtDate(ev) {
    const d = parseDay(ev.deadline);
    const base = `${d.getMonth() + 1}.${pad(d.getDate())}(${WEEKDAYS[d.getDay()]})`;
    return ev.deadlineTime ? `${base} ${ev.deadlineTime}` : base;
  }

  function ddayLabel(n) {
    if (n === 0) return "오늘 마감";
    if (n > 0) return `D-${n}`;
    return "마감";
  }

  function esc(s) {
    return String(s).replace(/[&<>"']/g, (c) => (
      { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]
    ));
  }

  function winnersText(n) {
    if (!n) return "당첨 인원 미표기";
    return `당첨 ${n.toLocaleString("ko-KR")}명`;
  }

  /** 필터 정의 */
  const FILTERS = {
    all: () => true,
    today: (e) => e._dday === 0,
    week: (e) => e._dday >= 0 && e._dday <= 6,
    free: (e) => !e.needsLogin,
    survey: (e) => e.category === "survey",
    quiz: (e) => e.category === "quiz",
    etc: (e) => ["vote", "event", "sign"].includes(e.category),
  };

  const SORTERS = {
    dday: (a, b) => a._dday - b._dday || (b.winners || 0) - (a.winners || 0) || a.title.localeCompare(b.title, "ko"),
    winners: (a, b) => (b.winners || -1) - (a.winners || -1) || a._dday - b._dday,
    new: (a, b) => b.id - a.id,
  };

  function matchesQuery(ev, q) {
    if (!q) return true;
    const hay = `${ev.title} ${ev.prize} ${ev.platform} ${ev.categoryLabel}`.toLowerCase();
    return q.split(/\s+/).filter(Boolean).every((w) => hay.includes(w));
  }

  function cardHTML(ev, idx) {
    const n = ev._dday;
    const hot = n === 0;
    const soon = n > 0 && n <= 3;
    const isNew = MAXID - ev.id < 5 && n > 0;

    const cls = ["card"];
    if (hot) cls.push("is-today");

    const badges = [
      `<span class="badge dday${hot ? " hot" : soon ? " soon" : ""}">${ddayLabel(n)}</span>`,
      `<span class="badge plat">${esc(ev.platform)}<i class="cat">${esc(ev.categoryLabel)}</i></span>`,
    ];
    if (!ev.needsLogin) badges.push(`<span class="badge login">로그인 없이</span>`);
    if (isNew) badges.push(`<span class="badge new">NEW</span>`);

    return `<li class="${cls.join(" ")}" style="animation-delay:${Math.min(idx, 9) * 22}ms">
      <div class="card-top">${badges.join("")}</div>
      <h3 class="card-title">${esc(ev.title)}</h3>
      <p class="card-prize"><span class="gift" aria-hidden="true">🎁</span>${esc(ev.prize)}</p>
      <div class="card-foot">
        <div class="meta">
          <span class="when">${hot ? '<span class="late">오늘</span> ' : ""}${fmtDate(ev)} 마감</span>
          <span class="who">${winnersText(ev.winners)}</span>
        </div>
        <a class="cta" href="${esc(ev.url)}" target="_blank" rel="noopener noreferrer"
           aria-label="${esc(ev.title)} 응모 페이지 새 창으로 열기">
          바로 응모 <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.6"
             stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M7 17 17 7M9 7h8v8"/></svg>
        </a>
      </div>
    </li>`;
  }

  function render() {
    const f = FILTERS[state.filter] || FILTERS.all;
    const q = state.q.trim().toLowerCase();
    const items = ALL.filter((e) => f(e) && matchesQuery(e, q)).sort(SORTERS[state.sort]);

    listEl.innerHTML = items.map(cardHTML).join("");
    emptyEl.hidden = items.length > 0;
    listEl.hidden = items.length === 0;

    const sortLabel = sortEl.options[sortEl.selectedIndex].textContent;
    resultEl.innerHTML = q
      ? `‘${esc(state.q.trim())}’ 검색 결과 <b>${items.length}</b>건 · ${sortLabel}`
      : `<b>${items.length}</b>건 · ${sortLabel}`;
  }

  function countFor(key) {
    const f = FILTERS[key];
    return ALL.filter(f).length;
  }

  function updateCounts() {
    document.querySelectorAll("[data-c]").forEach((b) => {
      b.textContent = countFor(b.dataset.c).toLocaleString("ko-KR");
    });
    $("#statToday").textContent = countFor("today");
    $("#statWeek").textContent = countFor("week");
    $("#statAll").textContent = ALL.length;
    $("#statFree").textContent = countFor("free");
  }

  function setFilter(key) {
    state.filter = key;
    filtersEl.querySelectorAll(".chip").forEach((c) => {
      c.classList.toggle("is-on", c.dataset.f === key);
    });
    render();
  }

  // ── 이벤트 연결 ─────────────────────────────
  filtersEl.addEventListener("click", (e) => {
    const btn = e.target.closest(".chip");
    if (btn) setFilter(btn.dataset.f);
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

  $("#reset").addEventListener("click", () => {
    qEl.value = "";
    qClear.hidden = true;
    state.q = "";
    setFilter("all");
  });

  // "/" 로 검색창 포커스
  document.addEventListener("keydown", (e) => {
    if (e.key === "/" && document.activeElement !== qEl && !/input|textarea|select/i.test(document.activeElement.tagName)) {
      e.preventDefault();
      qEl.focus();
    }
  });

  // ── 데이터 로드 ─────────────────────────────
  async function boot() {
    try {
      const res = await fetch("./events.json", { cache: "no-cache" });
      if (!res.ok) throw new Error(`HTTP ${res.status}`);
      const data = await res.json();
      const events = Array.isArray(data.events) ? data.events : [];

      ALL = events
        .map((e) => ({ ...e, _dday: ddayOf(e) }))
        .filter((e) => e._dday >= 0)
        .filter((e) => e.url && /^https?:\/\//.test(e.url));
      MAXID = ALL.reduce((m, e) => Math.max(m, e.id || 0), 0);

      const now = new Date();
      $("#heroDate").textContent =
        `${now.getMonth() + 1}월 ${now.getDate()}일 (${WEEKDAYS[now.getDay()]})`;
      $("#footCount").textContent = `진행 중 ${ALL.length}건`;
      const gen = data.generatedAt ? new Date(data.generatedAt) : null;
      const genTxt = gen && !isNaN(gen)
        ? `${gen.getMonth() + 1}월 ${gen.getDate()}일 ${pad(gen.getHours())}:${pad(gen.getMinutes())}`
        : "—";
      $("#footDate").textContent = genTxt;
      $("#updated").textContent = `${genTxt} 갱신`;

      updateCounts();
      render();
    } catch (err) {
      console.error("이벤트 목록을 불러오지 못했습니다:", err);
      errorEl.hidden = false;
      $("#updated").textContent = "갱신 정보 없음";
      $("#result").textContent = "";
    }
  }

  boot();
})();
