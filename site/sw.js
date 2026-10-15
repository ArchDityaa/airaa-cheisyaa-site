/* Static re-host service worker for the mikewilcockdesign.com mirror.
 * - maps Next.js image-optimizer URLs and Vercel Blob URLs to local /media files
 * - resolves pretty navigation URLs to /route/index.html
 * - blocks third-party analytics / vercel live
 * Keeps the original SSR HTML byte-identical so React hydration is exact.
 */
const BLOB = 'https://9jombptrb8huankv.public.blob.vercel-storage.com/';
const BLOCK = ['googletagmanager.com', 'google-analytics.com', 'vercel.live', 'vercel-insights.com'];

self.addEventListener('install', () => self.skipWaiting());
self.addEventListener('activate', e => e.waitUntil(self.clients.claim()));

function toLocal(u) {
  if (!u) return null;
  if (u.startsWith(BLOB)) return '/media/' + u.slice(BLOB.length).split('#')[0];
  if (u.startsWith('/')) return u.split('#')[0];
  try { return new URL(u, self.location.origin).pathname; } catch (_) { return null; }
}

self.addEventListener('fetch', event => {
  const req = event.request;
  let url;
  try { url = new URL(req.url); } catch (_) { return; }

  // 1. block analytics / vercel live
  for (const b of BLOCK) {
    if (url.hostname === b || url.hostname.endsWith('.' + b)) {
      event.respondWith(new Response(null, { status: 204 }));
      return;
    }
  }

  // 2. Next.js image optimizer -> local original
  if (url.origin === self.location.origin && url.pathname === '/_next/image') {
    const u = url.searchParams.get('url');
    const p = toLocal(u);
    if (p) { event.respondWith(fetch(p, { cache: 'force-cache' }).catch(() => fetch(req))); return; }
  }

  // 3. Vercel Blob (images + videos served natively) -> local media
  if (req.url.startsWith(BLOB)) {
    const p = toLocal(req.url);
    if (p) { event.respondWith(fetch(p).catch(() => fetch(req))); return; }
  }

  // 4. pretty-URL navigation fallback (/about -> /about/index.html)
  if (req.mode === 'navigate' && url.origin === self.location.origin) {
    const p = url.pathname;
    if (!/\.[a-z0-9]+$/i.test(p) && p !== '/') {
      const target = (p.endsWith('/') ? p : p + '/') + 'index.html';
      event.respondWith(fetch(target).catch(() => fetch(req)));
    }
  }
});
