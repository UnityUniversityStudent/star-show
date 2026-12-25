"""Draws the home screen icons from the game's own star."""
import asyncio,sys,pathlib
from playwright.async_api import async_playwright
live,out=pathlib.Path(sys.argv[1]).resolve(),pathlib.Path(sys.argv[2]).resolve()/'icons'
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch();c=await b.new_context(viewport={'width':1024,'height':700},reduced_motion='reduce');pg=await c.new_page()
        await pg.route('**/*',lambda r:r.continue_() if r.request.url.startswith('file:') else r.abort())
        await pg.goto(live.as_uri());await pg.wait_for_timeout(500)
        star=await pg.evaluate("(()=>{const x=document.querySelector('.mascot').cloneNode(true);x.removeAttribute('class');x.querySelectorAll('[class]').forEach(e=>{});x.setAttribute('width','100%');x.setAttribute('height','100%');return x.outerHTML;})()")
        css=await pg.evaluate("[...document.querySelectorAll('style')].map(e=>e.sheet).map(s=>[...s.cssRules].filter(r=>/mascot|sbody|face|eye|mouth|cheek/.test(r.cssText)).map(r=>r.cssText).join('')).join('')")
        for name,size,scale,rad in (('icon-512',512,.80,.22),('icon-192',192,.80,.22),('maskable-512',512,.62,0),('apple-180',180,.78,0)):
            q=await b.new_page(viewport={'width':size,'height':size})
            s=int(size*scale)
            await q.set_content(f"<style>html,body{{margin:0;background:transparent}}.i{{width:{size}px;height:{size}px;border-radius:{int(size*rad)}px;background:#2a1a6e;display:grid;place-items:center;overflow:hidden}}.i>div{{width:{s}px;height:{s}px}}{css}</style><div class=i><div class='mascot'>{star}</div></div>")
            await q.wait_for_timeout(150);await q.locator('.i').screenshot(path=str(out/(name+'.png')),omit_background=True);await q.close()
        await b.close()
asyncio.run(main())
