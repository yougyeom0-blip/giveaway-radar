/* 경품 레이더 — 입장 잠금 + '선택받은 용사님' 환영 연출
   ─ 정책 ────────────────────────────────────────────────────────────────
   · 비밀번호 평문은 두지 않는다. 입력값의 SHA-256 을 상수 해시와 비교한다.
     (github.io 는 HTTPS 이므로 crypto.subtle 을 쓸 수 있다. file:// 로 열면 확인 불가.)
   · 통과하면 localStorage(radar.unlocked.v1)에 해시를 남겨, 같은 기기·브라우저에서는
     다시 입력하지 않아도 바로 열린다.
   · 한 번 풀 때는 '선택받은 용사님 어서오세요' 환영 카드를 잠깐 띄운 뒤 목록을 보여 주고,
     재방문(자동 통과)에는 같은 문구를 가벼운 토스트로만 띄운다. */
(() => {
  "use strict";

  const HASH = "5ff91b3bf4723b3351e70beff702a36c937bb24b3c461515bbc3cf2dfca49aac"; // sha256("agumon")
  const KEY = "radar.unlocked.v1";
  const HOLD_MS = 2400;   // 환영 카드를 보여 주는 시간

  const root = document.documentElement;
  const gate = document.getElementById("lockGate");
  const form = document.getElementById("lockForm");
  const input = document.getElementById("lockPw");
  const btn = document.getElementById("lockBtn");
  const msg = document.getElementById("lockMsg");
  const welcome = document.getElementById("welcome");

  const store = {
    get() {
      try { return localStorage.getItem(KEY); } catch (e) { return null; }
    },
    set(value) {
      try { localStorage.setItem(KEY, value); } catch (e) { /* 저장이 막혀도 이번 방문은 열린다 */ }
    },
  };

  const hex = (bytes) => Array.from(new Uint8Array(bytes))
    .map((b) => b.toString(16).padStart(2, "0")).join("");

  async function sha256(text) {
    if (!(window.crypto && window.crypto.subtle && window.crypto.subtle.digest)) {
      throw new Error("subtle-unavailable");
    }
    const data = new TextEncoder().encode(text);
    return hex(await crypto.subtle.digest("SHA-256", data));
  }

  /* ── 환영 연출 ─────────────────────────── */
  let timers = [];
  function clearTimers() {
    timers.forEach(clearTimeout);
    timers = [];
  }

  function showWelcome(mode) {
    if (!welcome) return;
    clearTimers();
    welcome.className = "welcome" + (mode === "toast" ? " is-toast" : "");
    welcome.hidden = false;
    const hold = mode === "toast" ? 3200 : HOLD_MS;
    timers.push(setTimeout(() => {
      welcome.classList.add("is-out");
      timers.push(setTimeout(() => {
        welcome.hidden = true;
        welcome.className = "welcome";
      }, 460));
    }, hold));
  }

  if (welcome) {
    /* 한 번 풀 때의 카드는 눌러서 바로 넘길 수 있다 */
    welcome.addEventListener("click", () => {
      if (welcome.classList.contains("is-toast")) return;
      clearTimers();
      welcome.classList.add("is-out");
      welcome.hidden = false;
      timers.push(setTimeout(() => { welcome.hidden = true; welcome.className = "welcome"; }, 460));
    });
  }

  /* ── 잠금 해제 ─────────────────────────── */
  function open({ viaPassword }) {
    root.classList.remove("is-locked");
    if (gate) {
      gate.hidden = true;
      gate.setAttribute("aria-hidden", "true");
    }
    /* 화면 낭독기·키보드 초점이 잠금 화면에 남지 않게 본문으로 옮긴다 */
    const main = document.querySelector("main");
    if (main) {
      main.setAttribute("tabindex", "-1");
      try { main.focus({ preventScroll: true }); } catch (e) { /* 무시 */ }
    }
    showWelcome(viaPassword ? "overlay" : "toast");
  }

  function fail(text) {
    if (msg) msg.textContent = text;
    const card = gate && gate.querySelector(".lock-card");
    if (card) {
      card.classList.remove("is-shake");
      void card.offsetWidth;          // 애니메이션 재시작
      card.classList.add("is-shake");
    }
    if (input) {
      input.value = "";
      input.focus();
    }
  }

  if (form && input) {
    form.addEventListener("submit", async (e) => {
      e.preventDefault();
      const value = input.value;
      if (!value) {
        fail("비밀번호를 입력해 주세요.");
        return;
      }
      if (btn) { btn.disabled = true; btn.textContent = "확인 중…"; }
      if (msg) msg.textContent = "";
      let ok = false;
      try {
        ok = (await sha256(value)) === HASH;
      } catch (err) {
        if (btn) { btn.disabled = false; btn.textContent = "입장하기"; }
        fail("이 브라우저에서는 확인할 수 없습니다. 최신 브라우저로 다시 열어 주세요.");
        return;
      }
      if (btn) { btn.disabled = false; btn.textContent = "입장하기"; }
      if (!ok) {
        fail("비밀번호가 맞지 않습니다. 다시 확인해 주세요.");
        return;
      }
      if (msg) msg.textContent = "";
      input.value = "";
      store.set(HASH);
      open({ viaPassword: true });
    });
  }

  /* ── 시작 상태 ─────────────────────────── */
  function start() {
    if (store.get() === HASH) {
      /* 이미 통과한 기록이 있으면 잠금을 걷고 가벼운 토스트만 */
      if (root.classList.contains("is-locked")) root.classList.remove("is-locked");
      if (gate) gate.hidden = true;
      showWelcome("toast");
      return;
    }
    /* 잠금 유지 */
    root.classList.add("is-locked");
    if (gate) gate.hidden = false;
    if (input) {
      try { input.focus({ preventScroll: true }); } catch (e) { input.focus(); }
    }
  }

  if (document.readyState !== "loading") start();
  else document.addEventListener("DOMContentLoaded", start);
})();
