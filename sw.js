// AION 4.64 — private pilot: no persistent copy of the app shell in Cache Storage.
self.addEventListener('install',e=>e.waitUntil(self.skipWaiting()));
self.addEventListener('activate',e=>e.waitUntil((async()=>{for(const key of await caches.keys())if(key.startsWith('peladeiros-'))await caches.delete(key);await self.clients.claim();})()));
async function serve410(req){try{return await fetch(req,{cache:'no-store',credentials:'same-origin'});}catch{return new Response('Ambiente privado: conexão necessária para reabrir o AION.',{status:503,headers:{'Content-Type':'text/plain; charset=utf-8','Cache-Control':'no-store','X-AION-Offline':'1'}});}}
self.addEventListener('fetch',e=>{if(new URL(e.request.url).origin===location.origin&&e.request.method==='GET')e.respondWith(serve410(e.request));});
