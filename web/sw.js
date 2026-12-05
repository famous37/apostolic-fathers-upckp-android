'use strict';
const CACHE='apostolic-fathers-web-__CACHE_REVISION__';
const FILES=__PRECACHE__;
self.addEventListener('install',e=>e.waitUntil(caches.open(CACHE).then(c=>c.addAll(FILES))));
self.addEventListener('activate',e=>e.waitUntil((async()=>{for(const key of await caches.keys()){if(key.startsWith('apostolic-fathers-web-')&&key!==CACHE)await caches.delete(key);}await self.clients.claim();})()));
self.addEventListener('fetch',e=>{
 const u=new URL(e.request.url),scope=new URL(self.registration.scope);
 if(e.request.method!=='GET'||u.origin!==scope.origin||!u.pathname.startsWith(scope.pathname))return;
 if(e.request.mode==='navigate'){e.respondWith((async()=>{const c=await caches.open(CACHE);const requested=u.pathname.endsWith('privacy.html')?'./privacy.html':'./index.html';return await c.match(requested)||fetch(e.request);})());return;}
 const relative='./'+u.pathname.slice(scope.pathname.length);
 if(FILES.includes(relative))e.respondWith(caches.open(CACHE).then(async c=>await c.match(relative)||fetch(e.request)));
});
