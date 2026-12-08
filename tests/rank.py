import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from _env import APP,SHOTS,launch
import asyncio, json, sys
sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from doodles import D
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b = await launch(p)
        pg = await b.new_page(viewport={'width':1280,'height':800})
        await pg.goto(APP+'#selftest'); await pg.wait_for_timeout(500)
        for k,v in D.items():
            r = await pg.evaluate('(s)=>__t.rankOf(s)', v)
            print(f"{k:9s} best={r['best']:.3f} top={r['list'][:4]}")
        await b.close()
asyncio.run(main())
