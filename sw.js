// Офлайн-режим Kulak Kombat. Оболочка (страница, иконки) обновляется из сети,
// 3D-файлы берутся из кэша: их версия записана в адресе (?v=…).
const SHELL = 'kk-v5-a965554', ASSETS = 'kk-assets-a965554';
const CORE = ['./', './index.html', './manifest.webmanifest?v=4', './icons/icon-192-v2.png', './icons/icon-512-v2.png', './icons/maskable-512-v2.png'];
const HEAD = ['assets/kk3d.js?v=a965554', 'assets/anim.json?v=a965554', 'assets/f/x9c.woff2', 'assets/f/x9l.woff2', 'assets/f/sc.woff2', 'assets/f/sl.woff2'];

self.addEventListener('install', e => {
  e.waitUntil((async () => {
    await (await caches.open(SHELL)).addAll(CORE);
    const a = await caches.open(ASSETS);
    await Promise.all(HEAD.map(u => a.add(u).catch(() => {})));
    await self.skipWaiting();
  })());
});

self.addEventListener('activate', e => {
  e.waitUntil((async () => {
    for (const k of await caches.keys()) if (k !== SHELL && k !== ASSETS) await caches.delete(k);
    await self.clients.claim();
  })());
});

// установленная игра просит докачать всё
self.addEventListener('message', e => {
  if (e.data !== 'all') return;
  e.waitUntil((async () => {
    const list = await (await fetch('assets/files.json', { cache: 'no-cache' })).json(), a = await caches.open(ASSETS);
    for (const u of list) if (!(await a.match(u))) await a.add(u).catch(() => {});
  })());
});

self.addEventListener('fetch', e => {
  const req = e.request, url = new URL(req.url);
  if (req.method !== 'GET' || url.origin !== location.origin) return;
  if (url.pathname.includes('/assets/') && !url.pathname.endsWith('files.json')) {
    e.respondWith((async () => {
      const a = await caches.open(ASSETS), hit = await a.match(req);
      if (hit) return hit;
      const res = await fetch(req);
      if (res.ok && res.status === 200) a.put(req, res.clone());
      return res;
    })());
    return;
  }
  const isPage = req.mode === 'navigate';
  e.respondWith((async () => {
    const c = await caches.open(SHELL), key = isPage ? './index.html' : req, cached = await c.match(key, { ignoreSearch: true });
    const fresh = fetch(req).then(r => { if (r && r.ok) c.put(key, r.clone()); return r; }).catch(() => null);
    if (isPage) return (await fresh) || cached || Response.error();
    return cached || (await fresh) || Response.error();
  })());
});
