import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from _env import APP,SHOTS,launch
import asyncio, json, sys
sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from playwright.async_api import async_playwright
OUT=str(SHOTS)+'/'
async def flow(b, vw, vh, tag, mobile=False):
    ctx = await b.new_context(viewport={'width':vw,'height':vh}, device_scale_factor=2 if mobile else 1, is_mobile=mobile, has_touch=mobile)
    pg = await ctx.new_page()
    errs=[]
    pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.on('console', lambda m: errs.append(m.text) if m.type=='error' and 'ERR_TUNNEL' not in m.text else None)
    await pg.goto(APP+'#selftest'); await pg.wait_for_timeout(600)
    await pg.screenshot(path=OUT+f'{tag}_1draw.png')
    await pg.click('#demoD'); await pg.wait_for_timeout(2600)
    await pg.click('#magicBtn'); await pg.wait_for_timeout(4200)
    await pg.screenshot(path=OUT+f'{tag}_2color.png')
    parts = await pg.evaluate('__t.parts()')
    cr = await pg.query_selector_all('.cr')
    n=0; missing=[]
    for q in parts:
        if not q['req']: continue
        if q['x'] is None: missing.append(q['id']); continue
        idx=[0,2,4,5,6,7,8,9,12,1][n%10]
        await cr[idx].scroll_into_view_if_needed(); await cr[idx].click()
        await pg.mouse.click(q['x'], q['y']); await pg.wait_for_timeout(100); n+=1
        if n==4:
            await pg.wait_for_timeout(4000)
            await pg.screenshot(path=OUT+f'{tag}_3partial.png')
    print(tag,'missing',missing,'prog',await pg.inner_text('#prog'))
    await pg.wait_for_timeout(1000)
    await pg.screenshot(path=OUT+f'{tag}_4done.png')
    await pg.wait_for_timeout(3500)
    print(tag,'state',await pg.evaluate('__t.state()'))
    await pg.wait_for_timeout(600)
    await pg.screenshot(path=OUT+f'{tag}_5play.png')
    await pg.wait_for_timeout(17500)
    print(tag,'t',await pg.evaluate('__t.t()'),'rec',await pg.evaluate('__t.last()'))
    await pg.screenshot(path=OUT+f'{tag}_6end.png')
    print(tag,'errors',errs)
    await ctx.close()
async def main():
    async with async_playwright() as p:
        b = await launch(p,args=['--autoplay-policy=no-user-gesture-required'])
        which=sys.argv[1]
        if which=='desk': await flow(b,1280,800,'desk')
        if which=='phone': await flow(b,390,844,'phone',True)
        if which=='tab': await flow(b,820,1180,'tab',True)
        await b.close()
asyncio.run(main())
