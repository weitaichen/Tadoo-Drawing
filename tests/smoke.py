import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from _env import APP,SHOTS,launch
import asyncio, base64, sys
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b = await launch(p)
        pg = await b.new_page(viewport={'width':1280,'height':800})
        errs=[]
        pg.on('console', lambda m: errs.append(m.type+': '+m.text) if m.type in ('error','warning') and 'ERR_TUNNEL' not in m.text and 'fonts.g' not in m.text else None)
        pg.on('pageerror', lambda e: errs.append('PAGEERROR: '+str(e)))
        await pg.goto(APP+'#selftest'); await pg.wait_for_timeout(600)
        await pg.screenshot(path=str(SHOTS/'s_draw.png'))
        for fill in (0,1):
            u = await pg.evaluate(f'__t.gallery({fill})')
            open(str(SHOTS)+f'/gallery{fill}.png','wb').write(base64.b64decode(u.split(',')[1]))
        print('\n'.join(errs) or 'no errors')
        await b.close()
asyncio.run(main())
