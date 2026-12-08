"""The Reddit build (reddit/dist/client), served locally under a strict content security policy like Reddit's:
only files from the app itself, no inline scripts, no requests to other sites.

Run `npm install` and `node scripts/build.mjs` in reddit/ first. This checks the page locally; it is not
a test on Reddit itself (use `npm run playtest` in reddit/ for that).
"""
import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from _env import ROOT,SHOTS,launch
import asyncio, functools, http.server, threading
from urllib.parse import urlparse
from playwright.async_api import async_playwright

DIST = ROOT / 'reddit' / 'dist' / 'client'
CSP = ("default-src 'self'; script-src 'self'; style-src 'self' 'unsafe-inline'; font-src 'self'; "
       "img-src 'self' data: blob:; media-src 'self' blob:; connect-src 'self'")

class Handler(http.server.SimpleHTTPRequestHandler):
    def end_headers(self):
        self.send_header('Content-Security-Policy', CSP)
        super().end_headers()
    def log_message(self, *a):
        pass

async def main():
    if not (DIST / 'game.html').exists():
        sys.exit('reddit/dist/client/game.html is missing: run npm install and node scripts/build.mjs in reddit/')
    srv = http.server.ThreadingHTTPServer(('127.0.0.1', 0), functools.partial(Handler, directory=str(DIST)))
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    base = f'http://127.0.0.1:{srv.server_port}/'
    async with async_playwright() as p:
        b = await launch(p)
        pg = await b.new_page(viewport={'width': 1280, 'height': 800})
        errs, outside = [], []
        pg.on('pageerror', lambda e: errs.append('PAGEERROR ' + str(e)))
        pg.on('console', lambda m: errs.append(m.text) if m.type == 'error' else None)
        pg.on('request', lambda r: outside.append(r.url) if urlparse(r.url).hostname not in ('127.0.0.1', None) and not r.url.startswith(('data:', 'blob:')) else None)

        await pg.goto(base + 'splash.html'); await pg.wait_for_timeout(500)
        print('splash', await pg.inner_text('h1'), '|', await pg.inner_text('#start-btn'))
        await pg.screenshot(path=str(SHOTS / 'reddit_0splash.png'))

        await pg.goto(base + 'game.html#selftest'); await pg.wait_for_timeout(800)
        print('host', await pg.evaluate('document.documentElement.dataset.host'), '| lang', await pg.evaluate('document.documentElement.lang'))
        await pg.click('#setBtn'); await pg.wait_for_timeout(300)
        print('AI rows hidden', await pg.is_hidden('#aiRow'), await pg.is_hidden('#aiKeyRow'))
        await pg.keyboard.press('Escape')
        await pg.click('#demoD'); await pg.wait_for_timeout(2600)
        await pg.click('#magicBtn'); await pg.wait_for_timeout(4300)
        print('magic ->', await pg.evaluate('__t.sp()'), '|', await pg.inner_text('#prog'))
        await pg.evaluate('__t.fillAll()'); await pg.wait_for_timeout(300)
        await pg.screenshot(path=str(SHOTS / 'reddit_1color.png'))
        for lg in ('zh-TW', 'ja', 'ko', 'th', 'en'):
            await pg.evaluate(f'__t.lang("{lg}")'); await pg.wait_for_timeout(500)
            await pg.evaluate('document.fonts.ready')
            fam = await pg.evaluate('getComputedStyle(document.body).fontFamily.split(",")[0]')
            print(f'  {lg:5} font {fam:14} loaded', await pg.evaluate(f'document.fonts.check("24px " + {fam!r})'))
        await pg.click('#doneBtn'); await pg.click('#goNow'); await pg.wait_for_timeout(6000)
        print('show playing', await pg.evaluate('__t.state()'), 't=%.1f' % await pg.evaluate('__t.t()'))
        await pg.screenshot(path=str(SHOTS / 'reddit_2show.png'))
        print('requests to other sites', outside)
        print('errors', errs)
        await b.close()
    srv.shutdown()
asyncio.run(main())
