/* 경품 레이더 · 서비스 워커 (홈 화면에 추가 / 앱처럼 열기)
   ─ 정책 ────────────────────────────────────────────────────────────────
   · HTML 문서와 데이터(events.json·applied.json·my_entries.json·sub1~5_entries.json): 네트워크 우선 — 항상 최신 경품 목록을 먼저 받는다.
     연결이 없을 때만 마지막으로 받아 둔 목록을 보여 준다.
   · 앱 셸(index·css·js·아이콘·manifest): 설치할 때 미리 받아 두고, 뒤에서 조용히 갱신한다.
   · 다른 출처(CDN 폰트)는 가로채지 않는다.
   · VERSION 을 올리면 활성화될 때 예전 캐시를 지운다.
   · events.json 은 4MB 안팎(3,300여 건)이라 캐시는 '최근 한 벌'만 남기도록 이름을 고정해 덮어쓴다. */
const VERSION = "radar-v7";
const SHELL = VERSION + "-shell";
const ASSET = VERSION + "-asset";

const PRECACHE = [
  "./",
  "./index.html",
  "./styles.css",
  "./app.js",
  "./lock.js",
  "./manifest.webmanifest",
  "./icon.svg",
  "./icon-192.png",
  "./icon-512.png",
  "./apple-touch-icon.png",
];

const DATA = [
  "./events.json",
  "./applied.json",
  "./my_entries.json",
  /* 서브폰(다른 피클) 기록 — 파일이 없으면 fetch 가 404 로 끝나고 화면에는 탭이 뜨지 않는다 */
  "./sub1_entries.json",
  "./sub2_entries.json",
  "./sub3_entries.json",
  "./sub4_entries.json",
  "./sub5_entries.json",
];

/* 첫 설치 때 목록도 한 벌 받아 둔다 — 설치 직후 비행기 모드로 열어도 마지막 목록이 보이도록. */
const DATA_PRECACHE = DATA;

const OFFLINE_HTML =
  '<!doctype html><html lang="ko"><head><meta charset="utf-8">' +
  '<meta name="viewport" content="width=device-width,initial-scale=1">' +
  '<title>경품 레이더 · 오프라인</title><style>' +
  "html,body{margin:0;height:100%}body{display:grid;place-items:center;text-align:center;padding:24px;" +
  "background:#17130f;color:#f8f1e6;font:16px/1.7 -apple-system,BlinkMacSystemFont,'Apple SD Gothic Neo','Malgun Gothic',system-ui,sans-serif}" +
  "h1{font-size:20px;margin:0 0 8px}p{margin:0 0 18px;color:#b8a893;font-size:14px}" +
  "button{font:inherit;font-size:14px;font-weight:800;padding:10px 18px;border-radius:999px;border:1px solid #4a3a2c;" +
  "background:#241c15;color:#f8f1e6}code{font-size:12px;color:#8b7962}</style></head><body><div>" +
  "<h1>지금은 연결이 없어요</h1>" +
  "<p>마지막으로 받아 둔 경품 목록이 없습니다.<br>인터넷이 연결되면 다시 열어 주세요.</p>" +
  "<button onclick='location.reload()'>다시 시도</button>" +
  "<p style='margin-top:22px'><code>GIVEAWAY RADAR</code></p>" +
  "</div></body></html>";

self.addEventListener("install", (event) => {
  event.waitUntil(
    (async () => {
      const cache = await caches.open(SHELL);
      await Promise.all(
        PRECACHE.map((url) =>
          cache.add(new Request(url, { cache: "reload" })).catch(() => {})
        )
      );
      /* 목록은 늦게 갱신되므로 실패해도 설치는 계속한다. */
      await Promise.all(
        DATA_PRECACHE.map((url) =>
          cache.add(new Request(url, { cache: "reload" })).catch(() => {})
        )
      );
      await self.skipWaiting();
    })()
  );
});

self.addEventListener("activate", (event) => {
  event.waitUntil(
    (async () => {
      const keys = await caches.keys();
      await Promise.all(
        keys.filter((k) => k.indexOf(VERSION) !== 0).map((k) => caches.delete(k))
      );
      await self.clients.claim();
    })()
  );
});

self.addEventListener("message", (event) => {
  if (event.data && event.data.type === "SKIP_WAITING") self.skipWaiting();
});

/* 네트워크 우선: 최신 목록을 먼저 받고, 연결이 없을 때만 캐시로 물러난다. */
async function networkFirst(request, cacheName, fallbacks) {
  const cache = await caches.open(cacheName);
  try {
    const response = await fetch(request);
    if (response && response.ok) cache.put(request, response.clone()).catch(() => {});
    return response;
  } catch (err) {
    let hit = await cache.match(request, { ignoreSearch: true });
    if (!hit && fallbacks) {
      for (const url of fallbacks) {
        hit = await cache.match(url);
        if (hit) break;
      }
    }
    return hit || null;
  }
}

/* 캐시 우선 + 뒤에서 갱신: 화면은 즉시, 파일은 다음 방문에 최신. */
async function staleWhileRevalidate(request) {
  const cache = await caches.open(ASSET);
  const shell = await caches.open(SHELL);
  const cached = (await cache.match(request)) || (await shell.match(request));
  const network = fetch(request)
    .then((response) => {
      if (response && response.ok && response.type === "basic") {
        cache.put(request, response.clone()).catch(() => {});
      }
      return response;
    })
    .catch(() => null);
  return cached || (await network) || Response.error();
}

self.addEventListener("fetch", (event) => {
  const request = event.request;
  if (request.method !== "GET") return;

  let url;
  try {
    url = new URL(request.url);
  } catch (e) {
    return;
  }
  if (url.origin !== self.location.origin) return; // CDN 등 외부 자원은 그대로 통과

  /* 데이터: 항상 최신을 먼저 (오프라인일 때만 캐시) */
  if (DATA.some((path) => url.pathname.endsWith(path.slice(1)))) {
    event.respondWith(
      (async () => {
        const hit = await networkFirst(request, SHELL);
        if (hit) return hit;
        return new Response(
          JSON.stringify({ error: "offline", events: [] }),
          { status: 503, headers: { "Content-Type": "application/json; charset=utf-8" } }
        );
      })()
    );
    return;
  }

  if (request.mode === "navigate" || (request.headers.get("accept") || "").includes("text/html")) {
    event.respondWith(
      (async () => {
        const hit = await networkFirst(request, SHELL, ["./index.html", "./"]);
        if (hit) return hit;
        return new Response(OFFLINE_HTML, {
          status: 503,
          headers: { "Content-Type": "text/html; charset=utf-8", "Cache-Control": "no-store" },
        });
      })()
    );
    return;
  }

  event.respondWith(staleWhileRevalidate(request));
});
