const CACHE="silcab-shell-v3";
self.addEventListener("install",e=>e.waitUntil(caches.open(CACHE).then(c=>c.addAll(["./","./manifest.webmanifest","./silcab-icon.png"]))));
self.addEventListener("activate",e=>e.waitUntil(self.clients.claim()));
