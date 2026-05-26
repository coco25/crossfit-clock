// CrossFit Clock — service worker
// Caches all app assets so the timer works offline (e.g. mid-WOD with no signal).

const VERSION = 'cfc-v1';

// App shell — relative to the SW scope.
const APP_SHELL = [
  './',
  './index.html',
  './manifest.webmanifest',
  './icons/icon-192.png',
  './icons/icon-512.png',
  './icons/apple-touch-icon.png',
  './icons/favicon-16.png',
  './icons/favicon-32.png',
];

// CDN deps we want cached too (so first install -> always offline).
const RUNTIME_CACHE_HOSTS = [
  'unpkg.com',
  'fonts.googleapis.com',
  'fonts.gstatic.com',
];

self.addEventListener('install', (event) => {
  event.waitUntil(
    caches.open(VERSION).then((cache) => cache.addAll(APP_SHELL))
      .then(() => self.skipWaiting())
  );
});

self.addEventListener('activate', (event) => {
  event.waitUntil(
    caches.keys().then((keys) =>
      Promise.all(keys.filter((k) => k !== VERSION).map((k) => caches.delete(k)))
    ).then(() => self.clients.claim())
  );
});

// Strategy: cache-first for everything, with stale-while-revalidate for CDN deps.
// If the network responds and we cached a different version, we update the cache.
self.addEventListener('fetch', (event) => {
  const req = event.request;
  if (req.method !== 'GET') return;

  const url = new URL(req.url);
  const isRuntime = RUNTIME_CACHE_HOSTS.some((h) => url.host.endsWith(h));

  event.respondWith(
    caches.match(req).then((cached) => {
      const fetchPromise = fetch(req).then((resp) => {
        // Only cache successful, same-origin or whitelisted CDN responses
        if (resp && resp.status === 200 && (url.origin === location.origin || isRuntime)) {
          const respClone = resp.clone();
          caches.open(VERSION).then((cache) => cache.put(req, respClone)).catch(() => {});
        }
        return resp;
      }).catch(() => cached); // offline -> fall back to cache

      return cached || fetchPromise;
    })
  );
});
