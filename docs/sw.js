const CACHE="silcab-shell-v11";
self.addEventListener("install",e=>e.waitUntil(caches.open(CACHE).then(c=>c.addAll(["./","./manifest.webmanifest","./silcab-icon.svg"]))));
self.addEventListener("activate",e=>e.waitUntil((async()=>{for(const k of await caches.keys())if(k.startsWith("silcab-shell-")&&k!==CACHE)await caches.delete(k);await self.clients.claim();})()));
