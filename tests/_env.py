import os,pathlib
ROOT=pathlib.Path(__file__).resolve().parent.parent
APP=(ROOT/'index.html').as_uri()
SHOTS=ROOT/'tests'/'shots';SHOTS.mkdir(exist_ok=True)
CHROME=os.environ.get('CHROME_PATH')   # optional: use an installed Chrome instead of Playwright's Chromium
async def launch(p,**kw):
    if CHROME:kw['executable_path']=CHROME
    return await p.chromium.launch(**kw)
