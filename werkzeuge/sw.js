// HeLP Manager · Offline-Speicher (nur, damit sich die App installieren lässt und schnell startet)
// Zuerst aus dem Netz (immer die neueste Version), ohne Netz aus dem Speicher.
const CACHE = 'help-manager-__KANAL__-__VERSION__';
const DATEIEN = ['./', './index.html', './manifest.webmanifest', './neuigkeiten.json', './logo.png', './karte-hintergrund.jpg', './schullogo.png', './icons/icon-192.png', './icons/icon-512.png', './icons/favicon-64.png', './icons/apple-touch-icon.png'];
self.addEventListener('install', e => {
  e.waitUntil(caches.open(CACHE).then(c => c.addAll(DATEIEN.map(u => new Request(u, { cache: 'reload' })))).then(() => self.skipWaiting()));
});
self.addEventListener('activate', e => {
  e.waitUntil(caches.keys().then(keys => Promise.all(keys.filter(k => k !== CACHE && k.startsWith('help-manager-__KANAL__-')).map(k => caches.delete(k)))).then(() => self.clients.claim()));
});
self.addEventListener('fetch', e => {
  const req = e.request, url = new URL(req.url);
  if (req.method !== 'GET' || url.origin !== self.location.origin) return;
  e.respondWith(fetch(req).then(antwort => {
    if (antwort.ok && url.pathname.startsWith(new URL('./', self.location).pathname)) caches.open(CACHE).then(c => c.put(req, antwort.clone()));
    return antwort;
  }).catch(() => caches.match(req, { ignoreSearch: true }).then(t => t || (req.mode === 'navigate' ? caches.match('./index.html') : Response.error()))));
});
