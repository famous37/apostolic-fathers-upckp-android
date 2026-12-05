'use strict';
const PREFIX='apostolic-fathers-web-';
const CACHE=PREFIX+'__CACHE_REVISION__';
const FILES=__PRECACHE__;
const HASHES=__CHECKSUMS__;
self.addEventListener('install',e=>e.waitUntil((async()=>{
 const c=await caches.open(CACHE);
 try{
  for(const file of FILES){
   const response=await fetch(new Request(new URL(file,self.registration.scope),{cache:'reload'}));
   if(!response.ok)throw Error('Unable to cache '+file);
   const digest=Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',await response.clone().arrayBuffer())),b=>b.toString(16).padStart(2,'0')).join('');
   if(digest!==HASHES[file])throw Error('Stale or invalid asset '+file);
   await c.put(file,response);
  }
 }catch(err){await caches.delete(CACHE);throw err;}
 await self.skipWaiting();
})()));
self.addEventListener('activate',e=>e.waitUntil((async()=>{
 const older=(await caches.keys()).filter(key=>key.startsWith(PREFIX)&&key!==CACHE);
 await Promise.all(older.map(key=>caches.delete(key)));
 await self.clients.claim();
 // Migrate older cache-first clients, which did not listen for controllerchange.
 if(older.length){
  const windows=await self.clients.matchAll({type:'window'});
  for(const client of windows){
   if(client.url.startsWith(self.registration.scope))client.postMessage({type:'FATHERS_UPDATED'});
  }
 }
})()));
self.addEventListener('fetch',e=>{
 const u=new URL(e.request.url),scope=new URL(self.registration.scope);
 if(e.request.method!=='GET'||u.origin!==scope.origin||!u.pathname.startsWith(scope.pathname))return;
 if(e.request.mode==='navigate'){e.respondWith((async()=>{const c=await caches.open(CACHE);const requested=u.pathname.endsWith('privacy.html')?'./privacy.html':'./index.html';return await c.match(requested)||fetch(e.request);})());return;}
 const relative='./'+u.pathname.slice(scope.pathname.length);
 if(FILES.includes(relative))e.respondWith(caches.open(CACHE).then(async c=>await c.match(relative)||fetch(e.request)));
});
