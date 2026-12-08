import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from _env import APP,SHOTS,launch
import asyncio, base64, sys
from playwright.async_api import async_playwright
O=str(SHOTS)+'/'
def save(u,n): open(O+n,'wb').write(base64.b64decode(u.split(',')[1]))
async def main():
    async with async_playwright() as p:
        b = await launch(p,args=['--autoplay-policy=no-user-gesture-required'])
        pg = await b.new_page(viewport={'width':1280,'height':800})
        errs=[]
        pg.on('pageerror', lambda e: errs.append('PAGEERROR '+str(e)))
        pg.on('console', lambda m: errs.append(m.text) if m.type=='error' and 'ERR_TUNNEL' not in m.text and 'fonts.g' not in m.text else None)
        await pg.goto(APP+'#selftest'); await pg.wait_for_timeout(500)
        print('lang', await pg.evaluate('document.documentElement.lang'), await pg.inner_text('#say'))
        # free drawing: red circle, then bucket-fill inside with yellow
        r = await pg.evaluate("(()=>{const r=document.querySelector('#cv').getBoundingClientRect();return [r.left,r.top,r.width,r.height]})()")
        cx,cy=r[0]+r[2]/2,r[1]+r[3]/2
        await pg.click('.pc[data-c="#e0574b"]'); await pg.click('#penL')
        import math
        await pg.mouse.move(cx+120,cy); await pg.mouse.down()
        for i in range(1,41):
            a=i/40*2*math.pi; await pg.mouse.move(cx+120*math.cos(a),cy+110*math.sin(a))
        await pg.mouse.up()
        await pg.click('.pc[data-c="#f3cf4b"]'); await pg.click('#bucketD'); await pg.mouse.click(cx,cy)
        await pg.click('.pc[data-c="#4c8fd0"]'); await pg.mouse.click(cx+300,cy-150)
        await pg.wait_for_timeout(300); print('fills',await pg.evaluate('__t.fills()'))
        await pg.screenshot(path=O+'f1_free.png')
        save(await pg.evaluate('__t.png()'),'f2_png.png')
        await pg.click('#savePicD'); await pg.wait_for_timeout(400)
        await pg.screenshot(path=O+'f3_savedlg.png'); await pg.keyboard.press('Escape')
        # play the drawing as it is
        await pg.click('#directBtn'); await pg.wait_for_timeout(3000)
        print('direct', await pg.evaluate('__t.state()'), await pg.evaluate('__t.sp()'), await pg.inner_text('#backT'), await pg.inner_text('#dlVidT'))
        await pg.screenshot(path=O+'f4_direct.png')
        await pg.click('#backBtn'); await pg.wait_for_timeout(300); print('back to', await pg.evaluate('__t.state()'))
        # transform the demo bunny
        await pg.click('#clearD'); await pg.click('#clearD')
        await pg.click('#demoD'); await pg.wait_for_timeout(2600); await pg.click('#magicBtn'); await pg.wait_for_timeout(4300)
        print('magic ->', await pg.evaluate('__t.sp()'), await pg.inner_text('#prog'))
        await pg.evaluate('__t.fillAll()'); await pg.wait_for_timeout(300)
        await pg.screenshot(path=O+'f5_color.png')
        save(await pg.evaluate('__t.cpng()'),'f6_cpng.png')
        for lg,tid,t in [('ja','wash',9),('th','eye',9),('vi','net',13),('ko','body',17.5),('en','traffic',8.5),('id','water',14)]:
            await pg.evaluate(f'__t.lang("{lg}")'); await pg.wait_for_timeout(250)
            save(await pg.evaluate(f'__t.frame("{tid}",{t})'),f'f7_{lg}.jpg')
        await pg.screenshot(path=O+'f8_en_color.png')
        await pg.evaluate("(()=>{const s=document.querySelector('#eyeSel');s.value='night';s.dispatchEvent(new Event('change'))})()"); await pg.wait_for_timeout(1700)
        await pg.evaluate('__t.lang("zh-TW")'); await pg.wait_for_timeout(300)
        await pg.screenshot(path=O+'f9_night.png')
        await pg.evaluate('__t.rest()'); await pg.wait_for_timeout(300); await pg.screenshot(path=O+'f10_rest.png')
        await pg.click('#restGo'); await pg.wait_for_timeout(1200); print('rest clock', await pg.inner_text('#restClock'))
        await pg.keyboard.press('Escape'); await pg.click('#setBtn'); await pg.click('#licBtn'); await pg.wait_for_timeout(300)
        await pg.screenshot(path=O+'f11_lic.png')
        print('errors', errs)
        await b.close()
asyncio.run(main())
