import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from _env import APP,SHOTS,launch
import asyncio, math, json
from playwright.async_api import async_playwright
def ring(cx,cy,r,n=40): return [[cx+r*math.cos(i/n*2*math.pi), cy+r*math.sin(i/n*2*math.pi)] for i in range(n+1)]
def star(cx,cy,R,r,k=5):
    P=[]
    for i in range(2*k+1):
        a=-math.pi/2+i*math.pi/k; rr=R if i%2==0 else r; P.append([cx+rr*math.cos(a),cy+rr*math.sin(a)])
    return P
D={
 'round':[{'w':.03,'p':ring(0,0,.5)},{'w':.06,'p':[[-.15,-.05]]},{'w':.06,'p':[[.15,-.05]]}],
 'spiky':[{'w':.03,'p':star(0,0,.6,.25)},{'w':.03,'p':[[-.5,.7],[-.4,.5],[-.3,.7],[-.2,.5],[-.1,.7],[0,.5]]}],
 'red_round':[{'w':.03,'c':'#e0574b','p':ring(0,0,.5)},{'w':.03,'c':'#e0574b','p':ring(.2,-.1,.1)}],
 'cat':[{'w':.03,'p':ring(0,.12,.5)},{'w':.03,'p':[[-.42,-.12],[-.36,-.62],[-.1,-.34]]},{'w':.03,'p':[[.42,-.12],[.36,-.62],[.1,-.34]]}],
}
async def main():
    async with async_playwright() as p:
        b = await launch(p)
        pg = await b.new_page(viewport={'width':1280,'height':800}); errs=[]
        pg.on('pageerror', lambda e: errs.append(str(e)))
        await pg.goto(APP+'#selftest'); await pg.wait_for_timeout(400)
        await pg.evaluate("localStorage.clear()")
        for name,stk in D.items():
            await pg.evaluate('(s)=>__t.strokes(s)', stk)
            sh = await pg.evaluate('__t.shape()')
            print(f'== {name}: round={sh["round"]:.2f} color={sh["color"]}')
            for lg in ['zh-TW','en','ja','ko','es']:
                await pg.evaluate(f'__t.lang("{lg}")')
                for sp in (['blob','elephant'] if name=='round' else ['rabbit']):
                    ns = await pg.evaluate(f'__t.names("{sp}")')
                    print(f'  {lg:5} {sp:8}', ' · '.join(ns[:7]))
        for lg in ['vi','id','th']:
            await pg.evaluate(f'__t.lang("{lg}")'); ns = await pg.evaluate('__t.names("bear")'); print(f'  {lg:5} bear    ', ' · '.join(ns[:7]))
        # full flow in zh-TW: demo -> magic -> name, then dice x3, then swap keeps auto naming
        await pg.evaluate('__t.lang("zh-TW")'); await pg.evaluate('__t.strokes([])')
        await pg.click('#demoD'); await pg.wait_for_timeout(2600); await pg.click('#magicBtn'); await pg.wait_for_timeout(4300)
        print('flow', await pg.evaluate('__t.sp()'), await pg.evaluate('__t.name()'), [await pg.evaluate('__t.dice()') for _ in range(3)], await pg.inner_text('#say'))
        await pg.fill('#nameIn','小明的兔'); await pg.evaluate('__t.lang("es")'); print('typed name kept after language switch:', await pg.evaluate('__t.name()'))
        print('errors',errs)
        await b.close()
asyncio.run(main())
