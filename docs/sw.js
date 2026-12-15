const CACHE="silcab-shell-v1";
self.addEventListener("install",e=>e.waitUntil(caches.open(CACHE).then(c=>c.addAll(["./","./manifest.webmanifest","../static/silcab-icon.png"]))));
self.addEventListener("activate",e=>e.waitUntil(self.clients.claim()));
self.addEventListener("fetch",e=>{const u=new URL(e.request.url);if(u.origin===location.origin&&u.pathname.includes("/static/"))e.respondWith(caches.match(e.request).then(r=>r||fetch(e.request)));});