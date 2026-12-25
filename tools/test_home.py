import asyncio,json,subprocess,sys,time,pathlib,re
from playwright.async_api import async_playwright
R=pathlib.Path(__file__).resolve().parent.parent;code=(R/'private/code.txt').read_text();rec=json.loads((R/'private/save.txt').read_text().splitlines()[0]);rec=rec.get('data',rec);ST,SK,SH=sum(rec['starsBy'].values()),len(rec['stickers']),len(rec['shows'])
A,B=str(R/('site' if (R/'site').exists() else 'docs')),str(R/'work/b15');ptr=R/'work/root.txt';ptr.write_text(A);PORT=8799;U=f'http://localhost:{PORT}/star-show/'
ok=bad=0
def t(c,msg):
    global ok,bad
    if c: ok+=1
    else: bad+=1
    print(('ok   ' if c else 'FAIL ')+msg)
SAVE="JSON.parse(localStorage.getItem('starshow.v3')||'null')"
async def ctx(b,w=800,h=1280,**k):
    c=await b.new_context(viewport={'width':w,'height':h},has_touch=True,reduced_motion='reduce',**k);c.out=[];c.errs=[]
    c.on('request',lambda r:c.out.append(r.url) if not r.url.startswith((U,'data:','blob:')) else None)
    p=await c.new_page();p.on('pageerror',lambda e:c.errs.append(str(e)[:200]));p.on('console',lambda m:c.errs.append(m.text[:200]) if m.type=='error' else None)
    return c,p
async def txt(p,s='#app'): return re.sub(r'\s+',' ',await p.inner_text(s))
async def until(p,js,ms=15000):
    for _ in range(ms//150):
        try:
            if await p.evaluate(js): return True
        except Exception: pass
        await p.wait_for_timeout(150)
    return False
async def main():
    srv=subprocess.Popen([sys.executable,str(R/'tools/serve.py'),str(ptr),str(PORT)]);time.sleep(.8)
    try:
        async with async_playwright() as pw:
            b=await pw.chromium.launch()
            # 1 a stranger
            c,p=await ctx(b);await p.goto(U);await p.wait_for_timeout(900)
            t('Pick your stage' in await txt(p),'stranger: starts at the color screen');await p.click('.thm >> nth=0');await p.wait_for_timeout(2600);x=await txt(p)
            t('0 gold stars' in x and 'Superstar' in x and rec['name'] not in x,'stranger: 0 stars and no name: '+x[:70].replace('\n',' '))
            t(not c.out,'stranger: nothing loads from another site '+str(c.out[:2]));t(not c.errs,'stranger: no errors '+str(c.errs[:2]));await c.close()
            # 2 her code
            c,p=await ctx(b);await p.goto(U+'#bring='+code);await p.wait_for_selector('.hm-go',timeout=20000);x=await txt(p,'.hm-card')
            t(f'{ST} gold stars' in x and f'{SK} stickers' in x,'code: card says '+x.replace('\n',' ')[:150]);await p.screenshot(path=str(R/'work/card.png'))
            await p.click('.hm-go');await p.wait_for_timeout(1500);x=await txt(p)
            t(f'{ST} gold stars, {SH} shows' in x and 'With '+rec['grown'] in x and rec['name'] in x,'code: home shows '+x[:110].replace('\n',' '));t('#' not in p.url,'code: gone from the address');await p.screenshot(path=str(R/'work/home.png'))
            s=await p.evaluate(SAVE);same=all(s['games'][g]['level']==rec['games'][g]['level'] and s['games'][g]['sid']==rec['games'][g]['sid'] for g in rec['games'])
            t(same and s['stickers']==rec['stickers'] and s['starsBy']==rec['starsBy'] and s['settings']['look']==rec['settings']['look'] and s['settings']['theme']==rec['settings']['theme'],f"code: all {len(rec['games'])} levels, stickers, bow and Night stage match")
            t(set(rec['more']['words'])<=set(s['more']['words']),'code: her sight words came too')
            # 3 she plays a whole show
            await p.evaluate('__starshow.speed(12)');n0=await p.evaluate('__starshow.state.stars');await p.evaluate("__starshow.startShow('solo')")
            for i in range(3200):
                await p.wait_for_timeout(80)
                if await p.evaluate(f"__starshow.state.shows.length>{SH}"): break
                await p.evaluate("""()=>{const a=[...document.querySelectorAll('#app button')].filter(e=>!e.disabled&&!/ibtn|helpread|ghost|hold/.test(e.className));
                  const nx=a.find(e=>/pepgo|mint/.test(e.className)&&/next|star|show|on|bow|see|i |done|go/i.test(e.textContent))||a.find(e=>/pepgo/.test(e.className));(nx||a[Math.floor(Math.random()*a.length)]||{click(){}}).click();}""")
            s=await p.evaluate(SAVE);t(len(s['shows'])==SH+1 and s['stars']>=n0,f"play: a full show finished, {len(s['shows'])} shows, {s['stars']} stars");kept=s['stars']
            t(not c.errs,'play: no errors '+str(c.errs[:3]));t(not c.out,'play: nothing loads from another site '+str(c.out[:2]))
            await p.evaluate("__starshow.Home();__starshow.speed(12);__starshow.freeRound('trace')");n1=await p.evaluate("(__starshow.state.games.trace.hist.slice(-1)[0]||{t:0}).t");drawn=False
            for i in range(60):
                await p.wait_for_timeout(300);bx=await p.evaluate("(()=>{const c=document.querySelector('#app canvas');if(!c)return null;const r=c.getBoundingClientRect();return [r.left,r.top,r.width,r.height]})()")
                if bx and bx[2]>60:
                    for k in range(3):
                        await p.mouse.move(bx[0]+bx[2]*(.25+.2*k),bx[1]+bx[3]*.2);await p.mouse.down()
                        for j in range(9): await p.mouse.move(bx[0]+bx[2]*(.25+.2*k+.02*j),bx[1]+bx[3]*(.2+.07*j))
                        await p.mouse.up()
                await p.evaluate("()=>{const a=[...document.querySelectorAll('#app button')].filter(e=>!e.disabled&&/^(Done|Next)$/i.test(e.textContent.trim()));if(a[0])a[0].click();}")
                if await p.evaluate("(__starshow.state.games.trace.hist.slice(-1)[0]||{t:0}).t")!=n1: drawn=True;break
            t(drawn,'play: the drawing game works with a finger');await p.evaluate('__starshow.Home()');kept=await p.evaluate('__starshow.state.stars')
            # 4 close, reopen, no internet
            await p.wait_for_timeout(500);await p.goto('about:blank');await p.goto(U);await p.wait_for_timeout(1200);t(f'{kept} gold stars, {SH+1} shows' in await txt(p),'reopen: stars kept')
            t(await until(p,'navigator.serviceWorker.controller!==null'),'no internet: the tablet has its own copy')
            await c.set_offline(True);c.errs.clear();await p.reload();await p.wait_for_timeout(1500);x=await txt(p);t(f'{kept} gold stars, {SH+1} shows' in x,'no internet: opens with her stars')
            t(await p.evaluate("document.fonts.load('400 20px \"Bagel Fat One\"').then(f=>f.length>0)"),'no internet: fonts still load');t(not [e for e in c.errs if 'version.json' not in e and 'ERR_INTERNET' not in e],'no internet: no errors '+str(c.errs[:2]));await c.set_offline(False)
            # 5 a new build arrives
            ptr.write_text(B);await p.goto('about:blank');await p.goto(U);await p.wait_for_timeout(1500);x=await txt(p);t('Pick a new game' in x and f'{kept} gold stars, {SH+1} shows' in x,'update: the next open has the new build and her stars')
            ptr.write_text(A);await p.goto('about:blank');await p.goto(U);await p.wait_for_timeout(1500);t('Pick a new game' not in await txt(p),'update: works both ways');ptr.write_text(B)
            await p.evaluate("__starshow.FreePlay()");await p.evaluate('__home.newer()');await p.wait_for_timeout(1200);t(await p.evaluate("__starshow.where")!='home' ,'update: left open mid-game, it waits')
            await p.evaluate("__starshow.Home()");await p.evaluate('__home.newer()');await p.wait_for_timeout(2500);t('Pick a new game' in await txt(p),'update: left open on the home screen, it switches by itself');ptr.write_text(A)
            # 6 the code again after more play, then a wrong code
            await p.goto('about:blank');await p.evaluate("1");await p.goto(U);await p.evaluate("localStorage.removeItem('starshow.brought')");await p.goto('about:blank');await p.goto(U+'#bring='+code);await p.wait_for_selector('.hm-go',timeout=20000);await p.click('.hm-go');await p.wait_for_timeout(2500);x=await txt(p)
            t(f'{kept} gold stars, {SH+1} shows' in x,'code twice: nothing lost');t(await p.evaluate("localStorage.getItem('starshow.incoming')")is None,'code twice: joined and cleaned up')
            await p.goto('about:blank');await p.goto(U+'#bring=AAAA-BBBB-CCCC');await p.wait_for_selector('.hm-go',timeout=20000);x=await txt(p,'.hm-card');t('match' in x,'wrong code: '+x.replace('\n',' ')[:110]);await p.click('.hm-go');await p.wait_for_timeout(300);t(f'{kept} gold stars, {SH+1} shows' in await txt(p),'wrong code: her game is untouched')
            # 7 the backup link opens on a second device
            await p.evaluate("Object.defineProperty(navigator,'share',{value:async d=>{window.__shared=d.url},configurable:true});__starshow.Grownups()");await p.wait_for_selector('.hm-extra');await p.click('.hm-extra button >> nth=0');await until(p,'!!window.__shared');link=await p.evaluate('window.__shared');t(link.startswith(U+'#stars=z'),f'backup link made, {len(link)} letters');await p.locator('.hm-extra').scroll_into_view_if_needed();await p.screenshot(path=str(R/'work/grown.png'))
            c2,p2=await ctx(b,1024,600);await p2.goto(link);await p2.wait_for_selector('.hm-go',timeout=15000);await p2.click('.hm-go');await p2.wait_for_timeout(1500);t(f'{kept} gold stars, {SH+1} shows' in await txt(p2),'backup link: second device has everything')
            await p2.evaluate("__starshow.Grownups()");await p2.fill('#hm-code','abc');await p2.click('.hm-extra button >> nth=1');t('whole code' in await p2.inner_text('#hm-err'),'typed code: a short one is caught');await p2.evaluate("localStorage.removeItem('starshow.brought')");await p2.fill('#hm-code',code.lower().replace('-',' '));await p2.click('.hm-extra button >> nth=1');await p2.wait_for_selector('.hm-go',timeout=20000);t(f'{ST} gold stars' in await txt(p2,'.hm-card'),'typed code: works in small letters');await c2.close();await c.close()
            # 8 tablet sizes
            for w,h in ((1024,600),(600,1024),(800,1280),(1280,800),(820,1180),(1180,820)):
                c,p=await ctx(b,w,h);await p.goto(U+'#bring='+code);await p.wait_for_selector('.hm-go',timeout=20000);f=await p.evaluate("(()=>{const r=document.querySelector('.hm-card').getBoundingClientRect(),c=document.querySelector('.hm-cover');return r.left>=0&&r.right<=innerWidth&&c.scrollWidth<=c.clientWidth})()")
                await p.click('.hm-go');await p.wait_for_timeout(900);o=await p.evaluate('document.documentElement.scrollWidth-innerWidth');await p.evaluate("__starshow.Grownups()");await p.wait_for_timeout(200);g=await p.evaluate('document.documentElement.scrollWidth-innerWidth');t(f and o<=0 and g<=0 and not c.errs and not c.out,f'{w}x{h}: card, home and grown-ups fit');await c.close()
            m=json.loads((R/'site/manifest.webmanifest').read_text());t(m['display']=='fullscreen' and len(m['icons'])==3,'home screen app file is right')
            await b.close()
    finally: srv.kill()
    print(f'{ok} passed, {bad} failed');sys.exit(1 if bad else 0)
asyncio.run(main())
