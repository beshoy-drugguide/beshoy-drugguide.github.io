const CACHE = 'bkam-v51';
const BASE = ['/', '/index.html', '/style.css', '/about.html', '/mydrugs.html', '/manifest.webmanifest',
  '/icons/icon-192.png', '/icons/icon-512.png', '/icons/apple-touch-icon.png', '/thumbs.json'];
const THUMBS = ["10", "100", "1001", "10017", "10021", "10023", "10029", "10030", "10032", "1004", "10041", "10043", "10045", "10048", "10054", "10056", "10057", "10061", "10062", "10074", "10079", "1008", "10089", "1009", "10094", "10095", "10096", "10097", "10098", "10109", "1011", "10116", "1012", "10120", "10122", "10123", "1013", "10132", "10133", "10135", "10137", "10141", "10142", "10151", "10153", "10158", "10163", "1017", "10173", "10176", "1018", "10181", "1019", "10197", "10199", "10204", "10208", "1021", "10213", "10219", "10237", "10239", "10242", "10244", "10247", "10249", "1025", "10250", "10252", "10253", "10268", "10269", "1027", "10271", "1028", "10284", "10299", "103", "1030", "10300"];

self.addEventListener('install', event => {
  event.waitUntil(caches.open(CACHE).then(cache => {
    const files = BASE.concat(THUMBS.map(id => '/thumbs/' + id));
    return Promise.allSettled(files.map(url => cache.add(new Request(url, {cache:'reload'}))));
  }).then(() => self.skipWaiting()));
});

self.addEventListener('activate', event => {
  event.waitUntil(caches.keys().then(keys => Promise.all(keys
    .filter(key => key.startsWith('bkam-') && key !== CACHE)
    .map(key => caches.delete(key)))).then(() => self.clients.claim()));
});

self.addEventListener('fetch', event => {
  const request = event.request;
  if (request.method !== 'GET') return;
  const url = new URL(request.url);
  if (url.origin !== self.location.origin) return;

  const fresh = request.mode === 'navigate' || /\.(?:html|json|js|css|webmanifest)$/.test(url.pathname);
  event.respondWith((async () => {
    const cache = await caches.open(CACHE);
    if (!fresh) {
      const stored = await cache.match(request);
      if (stored) return stored;
    }
    try {
      const response = fresh ? await fetch(request, {cache:'no-store'}) : await fetch(request);
      if (response.ok) {
        await cache.put(request, response.clone()).catch(() => {});
      }
      return response;
    } catch (error) {
      const stored = await cache.match(request);
      return stored || Response.error();
    }
  })());
});
