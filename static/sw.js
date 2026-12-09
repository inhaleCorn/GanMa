/* GanMa?! Service Worker — Offline Shell & To-Do Reminder Notifications */

const CACHE_NAME = "ganma-pwa-v20";
const APP_SHELL = [
  "/",
  "/static/css/styles.css?v=19",
  "/static/js/app.js?v=20",
  "/static/assets/illustrations/peranakan-shophouse.png",
  "/static/assets/florals/peranakan-floral-border.png",
  "/static/assets/florals/peranakan-floral-left.png",
  "/static/assets/florals/peranakan-floral-right.png",
  "/static/manifest.webmanifest",
  "/static/icons/icon.svg",
  "/static/icons/icon-192.png",
  "/static/icons/icon-512.png"
];

self.addEventListener("install", (event) => {
  event.waitUntil(
    caches.open(CACHE_NAME).then((cache) => cache.addAll(APP_SHELL)).catch(() => null)
  );
  self.skipWaiting();
});

self.addEventListener("activate", (event) => {
  event.waitUntil(
    caches.keys().then((keys) =>
      Promise.all(keys.filter((k) => k !== CACHE_NAME).map((k) => caches.delete(k)))
    )
  );
  self.clients.claim();
});

self.addEventListener("fetch", (event) => {
  const req = event.request;
  if (req.method !== "GET") return;

  const url = new URL(req.url);
  if (url.pathname.startsWith("/api/")) {
    event.respondWith(
      fetch(req).catch(() => caches.match(req))
    );
    return;
  }

  // Network-first for app shell so UI updates apply immediately, falling back to cache offline.
  event.respondWith(
    fetch(req)
      .then((networkRes) => {
        if (networkRes && networkRes.status === 200) {
          const copy = networkRes.clone();
          caches.open(CACHE_NAME).then((cache) => cache.put(req, copy));
        }
        return networkRes;
      })
      .catch(() => caches.match(req))
  );
});

// Background reminders (Milestone 3.2): the server sends a push even when the
// app/tab is closed, and the service worker shows it as a phone notification.
self.addEventListener("push", (event) => {
  let payload = {};
  try {
    payload = event.data ? event.data.json() : {};
  } catch (_) {
    payload = { body: event.data ? event.data.text() : "" };
  }
  const title = payload.title || "GanMa?! Reminder";
  event.waitUntil(
    self.registration.showNotification(title, {
      body: payload.body || "You have a reminder.",
      icon: "/static/icons/icon-192.png",
      badge: "/static/icons/icon-192.png",
      tag: payload.tag || "ganma-reminder",
      renotify: true,
      requireInteraction: true,
      data: { route: payload.route || "todos" },
    })
  );
});

// If the browser rotates the push subscription, re-register it with the server.
self.addEventListener("pushsubscriptionchange", (event) => {
  const oldSub = event.oldSubscription;
  event.waitUntil(
    (async () => {
      const keyRes = await fetch("/api/push/public-key");
      const keyData = await keyRes.json();
      if (!keyData.enabled) return;
      const pad = "=".repeat((4 - (keyData.public_key.length % 4)) % 4);
      const raw = atob((keyData.public_key + pad).replace(/-/g, "+").replace(/_/g, "/"));
      const appKey = Uint8Array.from(raw, (c) => c.charCodeAt(0));
      const newSub = await self.registration.pushManager.subscribe({ userVisibleOnly: true, applicationServerKey: appKey });
      if (oldSub) {
        await fetch("/api/push/unsubscribe", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ endpoint: oldSub.endpoint }),
          credentials: "include",
        });
      }
      await fetch("/api/push/subscribe", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(newSub.toJSON()),
        credentials: "include",
      });
    })().catch(() => null)
  );
});

self.addEventListener("notificationclick", (event) => {
  event.notification.close();
  const targetRoute = (event.notification.data && event.notification.data.route) || "todos";
  event.waitUntil(
    self.clients.matchAll({ type: "window", includeUncontrolled: true }).then((clients) => {
      for (const client of clients) {
        if ("focus" in client) {
          client.postMessage({ type: "GANMA_NAVIGATE", route: targetRoute });
          return client.focus();
        }
      }
      if (self.clients.openWindow) {
        return self.clients.openWindow(`/#${targetRoute}`);
      }
    })
  );
});