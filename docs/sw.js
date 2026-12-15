const CACHE="silcab-shell-v10";
self.addEventListener("install",e=>e.waitUntil(caches.open(CACHE).then(c=>c.addAll(["./","./manifest.webmanifest","./silcab-icon.svg","./silcab-icon.png"]))));
self.addEventListener("activate",e=>e.waitUntil((async()=>{for(const k of await caches.keys())if(k.startsWith("silcab-shell-")&&k!==CACHE)await caches.delete(k);await self.clients.claim();})()));
