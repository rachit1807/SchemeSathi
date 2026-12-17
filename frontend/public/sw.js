const cacheName = 'schemesathi-public-v1'
self.addEventListener('install', (event) => {
  event.waitUntil(
    (async () => {
      const cache = await caches.open(cacheName)
      await cache.addAll([
        '/',
        '/compass.svg',
        '/manifest.webmanifest',
        '/icon-192.png',
        '/icon-512.png',
      ])
      const html = await (await cache.match('/')).text()
      const assets = [...html.matchAll(/(?:src|href)="(\/assets\/[^"]+)"/g)].map((match) => match[1])
      await cache.addAll(assets)
      await self.skipWaiting()
    })(),
  )
})
self.addEventListener('activate', (event) => {
  event.waitUntil(
    (async () => {
      for (const name of await caches.keys()) {
        if (name.startsWith('schemesathi-public-') && name !== cacheName) await caches.delete(name)
      }
      await self.clients.claim()
    })(),
  )
})
self.addEventListener('fetch', (event) => {
  const request = event.request
  const url = new URL(request.url)
  if (
    request.method !== 'GET' ||
    url.origin !== self.location.origin ||
    request.headers.has('Authorization')
  )
    return
  const catalog = !url.search && /^\/api\/(metadata|schemes(?:\/[a-z0-9-]+)?)$/.test(url.pathname)
  if (!catalog && request.mode !== 'navigate' && !url.pathname.startsWith('/assets/')) return
  event.respondWith(
    (async () => {
      const cache = await caches.open(cacheName)
      try {
        const response = await fetch(request)
        if (response.ok && request.mode !== 'navigate') await cache.put(request, response.clone())
        return response
      } catch {
        return (await cache.match(request.mode === 'navigate' ? '/' : request)) ?? Response.error()
      }
    })(),
  )
})
