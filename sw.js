const CACHE='peladeiros-v2-53-teste';
const CORE=['./','index.html','dados.js','manifest.json','manifest.json?v=253','aion-192.png','aion-512.png'];
self.addEventListener('install',e=>e.waitUntil(caches.open(CACHE).then(c=>c.addAll(CORE.map(url=>new Request(url,{cache:'reload'})))).then(()=>self.skipWaiting())));
self.addEventListener('activate',e=>e.waitUntil(caches.keys().then(ks=>Promise.all(ks.filter(k=>k.startsWith('peladeiros-')&&k!==CACHE).map(k=>caches.delete(k)))).then(()=>self.clients.claim())));
self.addEventListener('fetch',e=>{if(new URL(e.request.url).origin===location.origin&&e.request.method==='GET')e.respondWith(fetch(e.request).catch(()=>caches.match(e.request)));});
