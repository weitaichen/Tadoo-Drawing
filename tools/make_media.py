"""Generate the README / project media into media/.

    python3 tools/make_media.py

Needs: pip install playwright pillow && playwright install chromium, plus ffmpeg on PATH.
Optional: put the app's open-licensed fonts in tools/fonts/ (Huninn-Regular.ttf, Nunito[wght].ttf,
KosugiMaru-Regular.ttf, Jua-Regular.ttf, Mali-Regular.ttf from github.com/google/fonts) so the images use
the same fonts as the live app; without them the browser falls back to system fonts.
Set CHROME_PATH to use an installed Chrome instead of Playwright's Chromium.
"""
import asyncio, base64, io, os, pathlib, subprocess, tempfile, urllib.parse
from playwright.async_api import async_playwright
from PIL import Image, ImageDraw, ImageFont

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parent
OUT = ROOT / 'media'
OUT.mkdir(exist_ok=True)
FONTDIR = HERE / 'fonts'
TMP = tempfile.TemporaryDirectory()
APP = None   # set in main(): a temporary copy of index.html with the helpers below placed inside the app's scope
CHROME = os.environ.get('CHROME_PATH')
FONTS = {'Huninn': 'Huninn-Regular.ttf', 'Nunito': 'Nunito[wght].ttf', 'Kosugi Maru': 'KosugiMaru-Regular.ttf',
         'Jua': 'Jua-Regular.ttf', 'Mali': 'Mali-Regular.ttf'}
LANGS = [('zh-TW', 'Traditional Chinese'), ('en', 'English'), ('ja', 'Japanese'), ('ko', 'Korean'),
         ('vi', 'Vietnamese'), ('id', 'Indonesian'), ('th', 'Thai'), ('es', 'Spanish')]
BG = (232, 238, 226)

# helpers that run inside the page (the app's script defines CH, F, setChar, fk, shade, drawChar ...)
PAGE_JS = r"""
window.__set = (k, v) => { SET[k] = v }; window.__eye = (m) => { SET.eye = m; applyEye() }; window.__ids = () => Object.keys(KN); window.__last = () => LAST;
window.__paintOriginal = () => {
  const area = {}; let main = null, best = 0;
  for (const p of CH.parts) { if (p.fix || !p.oc) continue; const k = fk(p); area[k] = (area[k] || 0) + p.bb.w * p.bb.h; if (area[k] > best) { best = area[k]; main = p.oc } }
  main = main || '#f6d3b3';
  for (const p of CH.parts) { if (p.fix) continue; const k = fk(p);
    F.fills[k] = {k: 's', c: p.oc || (k === 'belly' ? shade(main, .12) : k === 'body' ? main : shade(main, -.06))} }
  dirty = true; updateProg();
};
window.__cast = (id) => { setChar(id, false); __paintOriginal(); };
window.__tapAll = async (gap) => {            // colour every region with real taps, like a child would
  const V = view(), done = new Set(), pal = ['#62b6e2', '#fbefa8', '#3f72c4', '#ef8bb4', '#a6d45c', '#f2943a'];
  let i = 0;
  for (const p of CH.parts) { if (p.fix) continue; const k = fk(p); if (done.has(k)) continue;
    let hit = null;
    for (let n = 0; n < 400 && !hit; n++) {
      const lx = p.bb.x + p.bb.w * (n ? Math.random() : .5), ly = p.bb.y + p.bb.h * (n ? Math.random() : .5), x = V.ox + lx * V.k, y = V.oy + ly * V.k, h = partAt(x, y);
      if (h && fk(h.p) === k) hit = [x, y] }
    if (!hit) continue; done.add(k);
    PAINT = {k: 's', c: p.oc || pal[i++ % pal.length]}; colorDown(hit[0], hit[1]);
    await new Promise(r => setTimeout(r, gap)) }
};
window.__cards = (ids, cols, title) => {          // character sheet in original Kenney colours
  const en = Object.fromEntries(I18N.split('\n').map(r => r.split('|')).map(f => [f[0], f[1]]));
  const W = 1800, cw = W / cols, chH = 300, rows = Math.ceil(ids.length / cols), c = document.createElement('canvas');
  c.width = W; c.height = rows * chH + 130; const g = c.getContext('2d');
  g.fillStyle = '#fffdf8'; g.fillRect(0, 0, c.width, c.height);
  g.fillStyle = '#2f2b27'; g.textAlign = 'center'; g.font = `52px ${FONT}`; g.fillText(title, W / 2, 74);
  ids.forEach((id, i) => { const save = CH; __cast(id); const sp = CH, fs = {fills: F.fills, decos: {}};
    const b = sp.bb, k = Math.min((cw - 40) / b.w, (chH - 96) / b.h), x = (i % cols) * cw + cw / 2, y = 120 + Math.floor(i / cols) * chH;
    drawChar(g, sp, fs, {x: x - k * (b.x + b.w / 2), y: y + 8 - k * b.y, s: k, blink: 0, mouth: 'smile'});
    g.fillStyle = '#2f2b27'; g.font = `26px ${FONT}`; g.fillText(sp.zh, x, y + chH - 52);
    g.fillStyle = '#7a7166'; g.font = `19px Nunito, ${FONT}`; g.fillText(en[KN[id][0]] || '', x, y + chH - 24) });
  return c.toDataURL('image/png');
};
window.__banner = (ids) => {                      // 1280x640 social preview
  const c = document.createElement('canvas'); c.width = 1280; c.height = 640; const g = c.getContext('2d');
  const gr = g.createLinearGradient(0, 0, 1280, 640); gr.addColorStop(0, '#eef3e6'); gr.addColorStop(1, '#f7efdf'); g.fillStyle = gr; g.fillRect(0, 0, 1280, 640);
  g.globalAlpha = .5; [[1120, 90, 120, '#fbe3b0'], [140, 560, 160, '#dcebd6'], [690, 40, 70, '#f7d9e2'], [1210, 560, 90, '#d6e6f2']].forEach(([x, y, r, col]) => { g.fillStyle = col; g.beginPath(); g.arc(x, y, r, 0, 6.3); g.fill() }); g.globalAlpha = 1;
  g.fillStyle = '#2f2b27'; g.font = `112px Huninn, ${FONT}`; g.fillText('塗鴉變身秀', 70, 200);
  g.font = `600 54px Nunito, sans-serif`; g.fillStyle = '#4d7c68'; g.fillText('Tadoo Drawing', 74, 272);
  g.font = `30px Huninn, ${FONT}`; g.fillStyle = '#57514a'; g.fillText('畫一畫 → 變身 → 填色 → 20 秒安全宣導動畫', 74, 350);
  g.font = `600 27px Nunito, sans-serif`; g.fillText('Draw · Transform · Colour · Watch', 74, 400);
  g.font = `600 22px Nunito, sans-serif`;
  [['8 languages', 'CC0 characters'], ['Eye-friendly palette', 'Runs in the browser']].forEach((row, r) => { let tx = 74;
    row.forEach(t => { const w = g.measureText(t).width + 36; g.fillStyle = '#fffdf8'; g.beginPath(); g.roundRect(tx, 440 + r * 62, w, 48, 24); g.fill(); g.fillStyle = '#2f2b27'; g.fillText(t, tx + 18, 472 + r * 62); tx += w + 14 }) });
  const spots = [[790, 606, .92], [930, 606, 1.0], [1072, 606, .92], [1205, 606, .86]];
  ids.forEach((id, i) => { __cast(id); const sp = CH, b = sp.bb, [x, y, s] = spots[i], k = 250 * s / b.h;
    g.fillStyle = 'rgba(60,50,30,.12)'; g.beginPath(); g.ellipse(x, y + 4, b.w * k * .38, 14 * s, 0, 0, 6.3); g.fill();
    drawChar(g, sp, {fills: F.fills, decos: {}}, {x: x - k * (b.x + b.w / 2), y, s: k, blink: 0, mouth: 'smile'}) });
  return c.toDataURL('image/png');
};
"""


async def route_fonts(ctx):
    async def css(route):
        q = urllib.parse.parse_qs(urllib.parse.urlparse(route.request.url).query)
        fam = q.get('family', [''])[0].split(':')[0].replace('+', ' ')
        f = FONTS.get(fam)
        body = ''
        if f and (FONTDIR / f).exists():
            body = (f"@font-face{{font-family:'{fam}';src:url('https://fonts.gstatic.com/local/{urllib.parse.quote(f)}')"
                    f" format('truetype');font-weight:100 900;font-display:block}}")
        await route.fulfill(status=200, content_type='text/css', body=body, headers={'Access-Control-Allow-Origin': '*'})

    async def font(route):
        name = urllib.parse.unquote(route.request.url.rsplit('/', 1)[1])
        await route.fulfill(status=200, content_type='font/ttf', body=(FONTDIR / name).read_bytes(),
                            headers={'Access-Control-Allow-Origin': '*'})
    await ctx.route('https://fonts.googleapis.com/**', css)
    await ctx.route('https://fonts.gstatic.com/local/**', font)


async def open_app(browser, **ctx_kw):
    ctx = await browser.new_context(**ctx_kw)
    await route_fonts(ctx)
    pg = await ctx.new_page()
    await pg.goto(APP)
    await pg.evaluate('localStorage.clear()')
    await pg.evaluate('__eye("day")')
    await pg.evaluate('document.fonts.ready')
    await pg.wait_for_timeout(700)
    return ctx, pg


async def lang(pg, code):
    await pg.evaluate(f'__t.lang("{code}")')
    await pg.evaluate('document.fonts.ready')
    await pg.wait_for_timeout(900)


def img(u):
    return Image.open(io.BytesIO(base64.b64decode(u.split(',', 1)[1]))).convert('RGB')


def font(size, f='Nunito[wght].ttf'):
    p = FONTDIR / f
    return ImageFont.truetype(str(p), size) if p.exists() else ImageFont.load_default()


def grid(images, cols, w, labels=None, pad=24, label_h=0):
    h = int(images[0].height * w / images[0].width)
    rows = (len(images) + cols - 1) // cols
    sheet = Image.new('RGB', (pad + cols * (w + pad), pad + rows * (h + label_h + pad)), BG)
    d = ImageDraw.Draw(sheet)
    for i, im in enumerate(images):
        x, y = pad + (i % cols) * (w + pad), pad + (i // cols) * (h + label_h + pad)
        sheet.paste(im.resize((w, h), Image.LANCZOS), (x, y))
        if labels:
            d.text((x + 4, y + h + 8), labels[i], fill=(47, 43, 39), font=font(26))
    return sheet


async def demo_flow(pg, fill_gap=260):
    await pg.click('#demoD'); await pg.wait_for_timeout(2900)
    await pg.click('#magicBtn'); await pg.wait_for_timeout(4500)
    await pg.evaluate(f'__tapAll({fill_gap})'); await pg.wait_for_timeout(1200)


async def main():
    global APP
    html = (ROOT / 'index.html').read_text(encoding='utf-8')
    end = html.rindex('\n}\n</script>')
    copy = pathlib.Path(TMP.name) / 'index.html'
    copy.write_text(html[:end] + '\n' + PAGE_JS + html[end:], encoding='utf-8')
    APP = copy.as_uri() + '#selftest'
    async with async_playwright() as p:
        kw = {'executable_path': CHROME} if CHROME else {}
        b = await p.chromium.launch(args=['--autoplay-policy=no-user-gesture-required'], **kw)

        # 1. desktop screens of the four steps
        ctx, pg = await open_app(b, viewport={'width': 1280, 'height': 800})
        await pg.evaluate('__set("auto",false)')
        await pg.click('#demoD'); await pg.wait_for_timeout(2900)
        await pg.screenshot(path=str(OUT / 'step1-draw.png'))
        await pg.click('#magicBtn'); await pg.wait_for_timeout(1500)
        await pg.screenshot(path=str(OUT / 'step2-magic.png'))
        await pg.wait_for_timeout(3000)
        await pg.evaluate('__tapAll(60)'); await pg.wait_for_timeout(1400)
        await pg.screenshot(path=str(OUT / 'step3-color.png'))
        await pg.evaluate('__eye("night")'); await pg.wait_for_timeout(1800)
        await pg.screenshot(path=str(OUT / 'night-mode.png'))
        await pg.evaluate('__eye("day")'); await pg.wait_for_timeout(1800)
        await pg.click('#doneBtn'); await pg.click('#goNow'); await pg.wait_for_timeout(9800)
        await pg.screenshot(path=str(OUT / 'step4-show.png'))
        await ctx.close()
        steps = [Image.open(OUT / f) for f in ('step1-draw.png', 'step2-magic.png', 'step3-color.png', 'step4-show.png')]
        grid(steps, 2, 760, ['1  Draw', '2  Transform', '3  Colour', '4  Watch the 20-second show'], label_h=44).save(OUT / 'flow.png', optimize=True)

        # 2. phone screens
        ctx, pg = await open_app(b, viewport={'width': 390, 'height': 844}, device_scale_factor=2, is_mobile=True, has_touch=True)
        await pg.click('#demoD'); await pg.wait_for_timeout(2900); a = await pg.screenshot()
        await pg.click('#magicBtn'); await pg.wait_for_timeout(4500); await pg.evaluate('__tapAll(40)'); await pg.wait_for_timeout(1200); c2 = await pg.screenshot()
        await pg.click('#doneBtn'); await pg.click('#goNow'); await pg.wait_for_timeout(5200); c3 = await pg.screenshot()
        await ctx.close()
        phones = [Image.open(io.BytesIO(x)).convert('RGB') for x in (a, c2, c3)]
        grid(phones, 3, 390, pad=30).save(OUT / 'phone.png', optimize=True)

        # 3. character sheet, scenes and languages
        ctx, pg = await open_app(b, viewport={'width': 1280, 'height': 800})
        ids = await pg.evaluate('__ids()')
        img(await pg.evaluate('([ids,t])=>__cards(ids,9,t)', [ids, '35 個免授權角色 · 35 CC0 characters'])).save(OUT / 'characters.png', optimize=True)
        img(await pg.evaluate('(ids)=>__banner(ids)', ['rabbit', 'panda', 'girl', 'robot'])).save(OUT / 'social-preview.png', optimize=True)
        cast = [('traffic', 'girl', 8.5), ('wash', 'rabbit', 9), ('teeth', 'kid', 9), ('stranger', 'panda', 9.9),
                ('net', 'robot', 9.5), ('eye', 'owl', 9), ('body', 'bear', 14.1), ('water', 'penguin', 13)]
        frames = []
        for tid, cid, t in cast:
            await pg.evaluate(f'__cast("{cid}")')
            frames.append(img(await pg.evaluate(f'__t.frame("{tid}",{t})')))
        grid(frames, 4, 480).save(OUT / 'scenes.png', optimize=True)
        await pg.evaluate('__cast("chick")')
        shots = []
        for code, _ in LANGS:
            await lang(pg, code)
            shots.append(img(await pg.evaluate('__t.frame("wash",2.6)')))
        grid(shots, 4, 480, [n for _, n in LANGS], label_h=40).save(OUT / 'languages.png', optimize=True)
        await ctx.close()

        # 4. the app's own 20-second export, re-encoded small
        ctx, pg = await open_app(b, viewport={'width': 1280, 'height': 800})
        await demo_flow(pg, 80)
        await pg.click('#doneBtn'); await pg.click('#goNow')
        await pg.wait_for_function('!document.querySelector("#dlVid").disabled', timeout=60000)
        data = await pg.evaluate('''async()=>{const L=__last();return await new Promise(r=>{const f=new FileReader();f.onload=()=>r([f.result,L.ext]);f.readAsDataURL(L.blob)})}''')
        await ctx.close()
        with tempfile.TemporaryDirectory() as tmp:
            raw = pathlib.Path(tmp) / ('raw.' + data[1])
            raw.write_bytes(base64.b64decode(data[0].split(';base64,', 1)[1]))
            subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', str(raw), '-map_metadata', '-1', '-vf', 'scale=960:-2',
                            '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '26', '-pix_fmt', 'yuv420p',
                            '-c:a', 'aac', '-b:a', '96k', '-movflags', '+faststart', str(OUT / 'sample-show.mp4')], check=True)

        # 5. demo GIF of the whole flow
        with tempfile.TemporaryDirectory() as tmp:
            ctx = await b.new_context(viewport={'width': 960, 'height': 600}, record_video_dir=tmp, record_video_size={'width': 960, 'height': 600})
            await route_fonts(ctx)
            pg = await ctx.new_page(); await pg.goto(APP); await pg.evaluate('localStorage.clear()'); await pg.evaluate('__eye("day")')
            await pg.evaluate('document.fonts.ready'); await pg.wait_for_timeout(900)
            await demo_flow(pg, 300)
            await pg.click('#doneBtn'); await pg.click('#goNow'); await pg.wait_for_timeout(7000)
            vid = await pg.video.path(); await ctx.close()
            pal = pathlib.Path(tmp) / 'pal.png'
            vf = 'fps=8,scale=640:-1:flags=lanczos'
            subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-ss', '1.6', '-i', vid, '-vf', vf + ',palettegen=max_colors=128:stats_mode=diff', str(pal)], check=True)
            subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-ss', '1.6', '-i', vid, '-i', str(pal), '-lavfi', vf + '[x];[x][1:v]paletteuse=dither=bayer:bayer_scale=4:diff_mode=rectangle',
                            '-map_metadata', '-1', str(OUT / 'demo.gif')], check=True)
        await b.close()
    for f in sorted(OUT.iterdir()):
        print(f'{f.name:24} {f.stat().st_size / 1024:8.0f} KB')


if __name__ == '__main__':
    asyncio.run(main())
