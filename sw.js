const C='recomp-v5';
const IDS=['a1','a2','a3','a4','a5','a6h','a6t','a7','b1','b2','b3','b4','b5c','b5t','b7'];
const CORE=['./','index.html','foods.js','manifest.webmanifest','icon-192.png','icon-512.png',...IDS.map(i=>`img/${i}.webp`)];
const LATER=IDS.map(i=>`anim/${i}.webp`);
self.addEventListener('install',e=>{e.waitUntil(caches.open(C).then(c=>c.addAll(CORE).then(()=>c.addAll(LATER).catch(()=>{}))));self.skipWaiting()});
self.addEventListener('activate',e=>{e.waitUntil(caches.keys().then(k=>Promise.all(k.filter(x=>x!==C).map(x=>caches.delete(x)))).then(()=>self.clients.claim()))});
self.addEventListener('fetch',e=>{
  const r=e.request;if(r.method!=='GET')return;
  const u=new URL(r.url);
  if(r.mode==='navigate'||u.pathname.endsWith('/index.html')||u.pathname.endsWith('/')){
    // network first for the page so updates show up, cache when offline
    e.respondWith(fetch(r).then(res=>{const cp=res.clone();caches.open(C).then(c=>c.put('index.html',cp));return res}).catch(()=>caches.match('index.html')));return}
  e.respondWith(caches.match(r,{ignoreSearch:true}).then(hit=>hit||fetch(r).then(res=>{if(res.ok&&u.origin===location.origin){const cp=res.clone();caches.open(C).then(c=>c.put(r,cp))}return res})));
});
