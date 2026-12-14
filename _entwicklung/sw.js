/* LKW Begleiter – offline cache. VERSION is set by the build.
   Pages (HTML): newest from the network first; the saved copy only when offline or the network is too slow.
   Other files (icons, manifest): saved copy first, refreshed in the background. */
const VERSION='__VERSION__';
const CACHE='lkw-'+VERSION;
const FILES=['./','index.html','de.html','en.html','impressum.html','datenschutz.html','manifest.webmanifest','icon-192.png','icon-512.png','icon-180.png'];
self.addEventListener('install',e=>{e.waitUntil(caches.open(CACHE).then(c=>c.addAll(FILES.map(f=>new Request(f,{cache:'reload'})))).then(()=>self.skipWaiting()))});
self.addEventListener('activate',e=>{e.waitUntil(caches.keys().then(ks=>Promise.all(ks.filter(k=>k.startsWith('lkw-')&&k!==CACHE).map(k=>caches.delete(k)))).then(()=>self.clients.claim()))});
self.addEventListener('fetch',e=>{const r=e.request;if(r.method!=='GET')return;const u=new URL(r.url);if(u.origin!==location.origin)return;
 const page=r.mode==='navigate'||/\.html$|\/$/.test(u.pathname);
 if(page){e.respondWith(caches.open(CACHE).then(c=>{
   const net=fetch(r,{cache:'no-cache'}).then(res=>{if(res&&res.ok&&res.type==='basic')c.put(r,res.clone());return res});
   const slow=new Promise(ok=>setTimeout(ok,6000)).then(()=>c.match(r,{ignoreSearch:true}));
   return Promise.race([net,slow.then(h=>h||net)]).catch(()=>c.match(r,{ignoreSearch:true}).then(h=>h||c.match('index.html')))}));return}
 e.respondWith(caches.open(CACHE).then(c=>c.match(r,{ignoreSearch:true}).then(hit=>{
  const net=fetch(r).then(res=>{if(res&&res.ok&&res.type==='basic')c.put(r,res.clone());return res}).catch(()=>hit);
  return hit||net})))});
