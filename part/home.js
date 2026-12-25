/* Star Show at its own address. This runs before the game. The game is the same build as on the main page. */
(()=>{
'use strict';
const LS='starshow.v3',IN='starshow.incoming',DONE='starshow.brought',BUILD='@@BUILD@@',NUM='@@NUM@@';
const $=(t,a,...k)=>{const e=document.createElement(t);for(const n in a||{}){if(n==='on')for(const v in a.on)e.addEventListener(v,a.on[v]);else e.setAttribute(n,a[n]);}k.flat().forEach(x=>x!=null&&e.append(x));return e;};
const get=k=>{try{return localStorage.getItem(k);}catch(e){return null;}},put=(k,v)=>{try{localStorage.setItem(k,v);return true;}catch(e){return false;}};
const isIOS='standalone' in navigator,isApp=()=>navigator.standalone===true||['fullscreen','standalone'].some(m=>matchMedia('(display-mode:'+m+')').matches);
const base=()=>location.origin+location.pathname;

/* A save that has to join one already on this device goes in through the game's own joining code, which never loses stars. */
const waiting=get(IN);
if(waiting){
  let rec=null;try{rec=JSON.parse(waiting);}catch(e){}
  const snap=d=>({exists:!!d,data:()=>d,metadata:{fromCache:false}});
  window.claude={use:async n=>n==='user'?{id:async()=>'home'}:n==='db'?{doc:p=>({get:async()=>snap(/\/progress$/.test(p)?rec:null),set:async()=>{try{localStorage.removeItem(IN);}catch(e){}}})}:null};
}

/* ---- packing a save into a link, and opening one ---- */
const enc=b=>{let s='';b.forEach(x=>{s+=String.fromCharCode(x);});return btoa(s).replace(/\+/g,'-').replace(/\//g,'_').replace(/=+$/,'');};
const dec=t=>Uint8Array.from(atob(t.replace(/-/g,'+').replace(/_/g,'/')),c=>c.charCodeAt(0));
const pipe=async(bytes,S)=>new Uint8Array(await new Response(new Blob([bytes]).stream().pipeThrough(S)).arrayBuffer());
async function pack(text){
  const b=new TextEncoder().encode(text);
  if(typeof CompressionStream==='function'){try{return 'z'+enc(await pipe(b,new CompressionStream('deflate-raw')));}catch(e){}}
  return 'p'+enc(b);
}
async function unpack(t){
  const b=dec(t.slice(1));
  return JSON.parse(new TextDecoder().decode(t[0]==='z'?await pipe(b,new DecompressionStream('deflate-raw')):b));
}
const clean=c=>String(c||'').toUpperCase().replace(/[^A-Z0-9]/g,'');
async function unlock(code){
  const r=await fetch('save.bin?'+Date.now(),{cache:'no-store'});if(!r.ok)throw new Error('nofile');
  const f=new Uint8Array(await r.arrayBuffer());
  const k=await crypto.subtle.importKey('raw',new TextEncoder().encode(clean(code)),'PBKDF2',false,['deriveKey']);
  const key=await crypto.subtle.deriveKey({name:'PBKDF2',salt:f.slice(0,16),iterations:600000,hash:'SHA-256'},k,{name:'AES-GCM',length:256},false,['decrypt']);
  return JSON.parse(new TextDecoder().decode(await crypto.subtle.decrypt({name:'AES-GCM',iv:f.slice(16,28)},key,f.slice(28))));
}
const sum=r=>Object.values(r.starsBy||{}).reduce((a,b)=>a+(+b||0),0);
function take(rec){
  if(!rec||rec.v!==3||typeof rec.starsBy!=='object')throw new Error('notasave');
  const t=JSON.stringify(rec);
  if(!(get(LS)?put(IN,t):put(LS,t)))throw new Error('nospace');
}

/* ---- the card that shows while stars are on their way ---- */
let install=null;
addEventListener('beforeinstallprompt',e=>{e.preventDefault();install=e;document.dispatchEvent(new Event('caninstall'));});
function card(){
  const box=$('div',{class:'hm-card',role:'status'}),cover=$('div',{class:'hm-cover'},box);
  (document.body||document.documentElement).append(cover);
  return {box,cover,say(...k){box.replaceChildren(...k.flat().filter(Boolean));}};
}
const btn=(t,f,c)=>$('button',{type:'button',class:'hm-btn '+(c||''),on:{click:f}},t);
const go=()=>{location.reload();};
function hint(){
  if(isApp())return null;
  const p=$('p',{});
  const draw=()=>{p.replaceChildren(install?btn('Put it on this tablet',async()=>{const i=install;install=null;i.prompt();try{await i.userChoice;}catch(e){}draw();}):
    isIOS?'To keep it on this iPad: tap Share, then Add to Home Screen, before you tap Start.':'To keep it on this tablet: open the browser menu, then Add to Home screen.');};
  document.addEventListener('caninstall',draw);draw();return p;
}
async function bring(how,arg){
  const c=card();
  c.say($('h2',{},'Bringing the stars over\u2026'));
  try{
    const rec=how==='code'?await unlock(arg):await unpack(arg),had=!!get(LS);
    take(rec);if(how==='code')put(DONE,clean(arg).slice(0,4));
    const n=sum(rec),k=(rec.stickers||[]).length;
    c.say($('h2',{},had?'The stars are joining in!':'The stars are here!'),$('p',{class:'hm-big'},n.toLocaleString()+' gold '+(n===1?'star':'stars')),
      $('p',{},k+(k===1?' sticker':' stickers')+' and every level came too.'),hint(),btn('Start',go,'hm-go'));
    if(!isIOS||isApp())history.replaceState(null,'',base());
    else{const m=document.querySelector('link[rel=manifest]');if(m)m.remove();}
    return true;
  }catch(e){
    const why=e&&e.message;
    c.say($('h2',{},'That didn\u2019t work'),$('p',{},why==='nofile'||/fetch/i.test(why||'')?'The star file could not be reached. Check the internet and try again.':why==='nospace'?'This browser would not save anything. Turn off private browsing and try again.':'That code or link doesn\u2019t match. Nothing on this tablet changed.'),
      btn('Close',()=>{history.replaceState(null,'',base());c.cover.remove();},'hm-go'));
    return false;
  }
}
const q=new URLSearchParams(location.hash.slice(1)),code=q.get('bring'),link=q.get('stars');
const start=()=>{if(code){if(get(DONE)===clean(code).slice(0,4)&&get(LS)){if(!isIOS||isApp())history.replaceState(null,'',base());}else bring('code',code);}else if(link)bring('link',link);};
if(document.body)start();else addEventListener('DOMContentLoaded',start);

/* ---- two extra boxes at the end of the grown-ups page ---- */
function extra(main){
  if(main.querySelector('.hm-extra'))return;
  const note=$('p',{class:'muted',role:'status'}),box=$('textarea',{class:'hm-text',readonly:'',rows:'3','aria-label':'Private link',hidden:''});
  const make=btn('Make the link',async()=>{
    const t=get(LS);if(!t){note.textContent='There is nothing saved on this device yet.';return;}
    const url=base()+'#stars='+await pack(t);
    if(navigator.share){try{await navigator.share({title:'Star Show stars',url});note.textContent='Sent. Anyone with that link can load these stars, so keep it private.';return;}catch(e){if(e&&e.name==='AbortError')return;}}
    try{await navigator.clipboard.writeText(url);note.textContent='Copied. Paste it somewhere private, like an email to yourself.';}
    catch(e){box.hidden=false;box.value=url;box.select();note.textContent='Press and hold the words above to copy them.';}
  },'btn2');
  const inp=$('input',{type:'text',id:'hm-code',autocomplete:'off',autocapitalize:'characters',maxlength:'20',placeholder:'ABCD-EFGH-JKMN'}),err=$('p',{class:'muted',id:'hm-err','aria-live':'polite'});
  inp.setAttribute('aria-describedby','hm-err');inp.addEventListener('input',()=>{err.textContent='';});
  main.append($('section',{class:'panel hm-extra'},$('h2',{},'Move or back up the stars'),
    $('p',{class:'muted'},'This makes a private link that holds the stars, stickers and levels. Open it on another device and they join what is there. Or keep it as a backup.'),make,box,note,
    $('label',{for:'hm-code',class:'hm-label'},'Have a star code?'),inp,btn('Bring them here',()=>{if(clean(inp.value).length<8){err.textContent='Type the whole code first.';return;}bring('code',inp.value);},'btn2'),err,
    $('p',{class:'muted'},'Star Show build '+NUM+'. New builds load by themselves when this tablet is online.')));
}
new MutationObserver(()=>{const m=document.querySelector('main.grown');if(m)extra(m);}).observe(document.documentElement,{childList:true,subtree:true});

/* ---- keep the save, work without internet, and pick up new builds ---- */
addEventListener('pointerdown',()=>{try{if(navigator.storage&&navigator.storage.persist)navigator.storage.persist();}catch(e){}},{once:true});
if('serviceWorker' in navigator)addEventListener('load',()=>{navigator.serviceWorker.register('sw.js',{updateViaCache:'none'}).catch(()=>{});});
let last=0;
async function newer(){
  if(document.hidden||navigator.onLine===false||Date.now()-last<60000)return;last=Date.now();
  try{
    const v=await(await fetch('version.json?'+Date.now(),{cache:'no-store'})).json();
    if(!v||!v.id||v.id===BUILD||sessionStorage.getItem('hm.tried')===v.id)return;
    if(document.querySelector('main.home')&&!document.querySelector('.hm-cover')){sessionStorage.setItem('hm.tried',v.id);location.reload();}
    else last=0;
  }catch(e){}
}
document.addEventListener('visibilitychange',newer);setInterval(newer,5*60000);addEventListener('online',newer);
window.__home={build:BUILD,num:NUM,newer:()=>{last=0;return newer();},pack,unpack};
})();
