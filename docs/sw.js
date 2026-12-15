const CACHE="silcab-shell-v2";
self.addEventListener("install",e=>e.waitUntil(caches.open(CACHE).then(c=>c.addAll(["./","./manifest.webmanifest"]))));
self.addEventListener("activate",e=>e.waitUntil(self.clients.claim()));
