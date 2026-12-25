/* Star Show: opens the newest build when there is internet, and the last one when there is none. */
const C='starshow-07e24efc97',F=['./','manifest.webmanifest','fonts/andika-400.woff2','fonts/andika-700.woff2','fonts/bagel-fat-one.woff2','icons/icon-192.png','icons/icon-512.png','icons/maskable-512.png','icons/apple-180.png'];
self.addEventListener('install',e=>{e.waitUntil(caches.open(C).then(c=>c.addAll(F.map(u=>new Request(u,{cache:'reload'})))).then(()=>self.skipWaiting()));});
self.addEventListener('activate',e=>{e.waitUntil(caches.keys().then(k=>Promise.all(k.filter(x=>x.startsWith('starshow-')&&x!==C).map(x=>caches.delete(x)))).then(()=>self.clients.claim()));});
self.addEventListener('fetch',e=>{
  const u=new URL(e.request.url);
  if(e.request.method!=='GET'||u.origin!==self.location.origin||/\/(version\.json|save\.bin|sw\.js)$/.test(u.pathname))return;
  e.respondWith(e.request.mode==='navigate'?page(e):caches.match(e.request,{ignoreSearch:true}).then(r=>r||fetch(e.request)));
});
async function page(e){
  const c=await caches.open(C);
  try{
    const r=await Promise.race([fetch(e.request.url,{cache:'no-store'}),new Promise((_,no)=>setTimeout(no,5000))]);
    if(r.ok&&(r.headers.get('content-type')||'').includes('text/html')){e.waitUntil(c.put('./',r.clone()));return r;}
  }catch(_){}
  return (await c.match('./'))||fetch(e.request);
}
