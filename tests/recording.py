import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from _env import APP,SHOTS,launch
import asyncio
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b = await launch(p,args=['--autoplay-policy=no-user-gesture-required'])
        pg = await b.new_page(viewport={'width':1280,'height':800})
        errs=[]
        pg.on('pageerror', lambda e: errs.append(str(e)))
        await pg.goto(APP+'#selftest'); await pg.wait_for_timeout(400)
        await pg.click('#demoD'); await pg.wait_for_timeout(2600); await pg.click('#magicBtn'); await pg.wait_for_timeout(4300)
        await pg.evaluate('__t.fillAll()'); await pg.click('#doneBtn'); await pg.click('#goNow')
        await pg.wait_for_timeout(1500)
        print('during', await pg.inner_text('#dlVidT'), await pg.get_attribute('#dlVid','disabled'))
        await pg.wait_for_timeout(20500)
        print('after', await pg.inner_text('#dlVidT'), await pg.get_attribute('#dlVid','disabled'), await pg.evaluate('__t.last()'), await pg.is_visible('#dlBtn'))
        await pg.click('#dlVid'); await pg.wait_for_timeout(800)
        print('dialog open', await pg.evaluate("document.querySelector('#saveDlg').open"), await pg.inner_text('#prevNote'))
        await pg.screenshot(path=str(SHOTS/'r_video.png'))
        print('errors',errs)
        await b.close()
asyncio.run(main())
