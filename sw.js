const CACHE = 'bkam-v50';
const BASE = ['/', '/index.html', '/style.css', '/about.html', '/mydrugs.html', '/manifest.webmanifest',
  '/icons/icon-192.png', '/icons/icon-512.png', '/icons/apple-touch-icon.png', '/thumbs.json'];
const THUMBS = ["10", "100", "1001", "10017", "10021", "10023", "10029", "10030", "10032", "1004", "10041", "10043", "10045", "10048", "10054", "10056", "10057", "10061", "10062", "10074", "10079", "1008", "10089", "1009", "10094", "10095", "10096", "10097", "10098", "10109", "1011", "10116", "1012", "10120", "10122", "10123", "1013", "10132", "10133", "10135", "10137", "10141", "10142", "10151", "10153", "10158", "10163", "1017", "10173", "10176", "1018", "10181", "1019", "10197", "10199", "10204", "10208", "1021", "10213", "10219", "10237", "10239", "10242", "10244", "10247", "10249", "1025", "10250", "10252", "10253", "10268", "10269", "1027", "10271", "1028", "10284", "10299", "103", "1030", "10300"];
const CORE = BASE.concat(THUMBS.map((f) => '/thumbs/' + f));

self.addEventListener('install', (e) => {
  e.waitUntil(
    caches.open(CACHE).then((c) =>
      c.addAll(BASE).catch(() => {}).then(() =>
        Promise.all(THUMBS.map((f) => c.add('/thumbs/' + f).catch(() => {})))
      )
    ).then(() => self.skipWaiting())
  );
});

self.addEventListener('activate', (e) => {
  e.waitUntil(caches.keys().then((ks) => Promise.all(ks.filter((k) => k !== CACHE).map((k) => caches.delete(k)))).then(() => self.clients.claim()));
});

self.addEventListener('fetch', (e) => {
  const req = e.request;
  if (req.method !== 'GET') return;
  let url;
  try { url = new URL(req.url); } catch (err) { return; }
  if (url.origin !== self.location.origin) return;

  if (req.mode === 'navigate') {
    e.respondWith(
      fetch(new Request(req.url, { cache: 'no-store', credentials: 'same-origin', redirect: 'follow' })).then((r) => {
        const cp = r.clone();
        caches.open(CACHE).then((c) => c.put(req, cp));
        return r;
      }).catch(() => caches.match(req).then((m) => m || caches.match('/index.html') || caches.match('/')))
    );
    return;
  }

  e.respondWith(
    caches.match(req).then((m) => {
      const net = fetch(req).then((r) => {
        if (r && r.ok) {
          const cp = r.clone();
          caches.open(CACHE).then((c) => c.put(req, cp));
        }
        return r;
      }).catch(() => m);
      return m || net;
    })
  );
});
