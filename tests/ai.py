"""OpenAI key feature (web version), with OpenAI faked: no real requests are sent.

Checks that the key is saved only in this browser, that the request uses the Responses API with
structured output and the doodle as an image, that the AI's pick and name are used, and that a
rejected key falls back to the built-in shape matcher with a clear message.
"""
import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from _env import APP,SHOTS,launch
import asyncio, json
from playwright.async_api import async_playwright

URL = 'https://api.openai.com/v1/responses'
CORS = {'Access-Control-Allow-Origin': '*', 'Access-Control-Allow-Headers': 'authorization, content-type',
        'Access-Control-Allow-Methods': 'POST, OPTIONS'}
REPLY = {'pick': 'panda', 'what': 'a panda', 'line': 'What a fluffy panda!', 'name': 'Mimi'}

async def again(pg):
    """finish this character, then start a new drawing with the demo"""
    await pg.click('#doneBtn'); await pg.click('#goNow'); await pg.wait_for_timeout(600)
    await pg.click('#newBtn'); await pg.wait_for_timeout(300)
    await pg.click('#demoD'); await pg.wait_for_timeout(2600)

async def main():
    async with async_playwright() as p:
        b = await launch(p)
        pg = await b.new_page(viewport={'width': 1280, 'height': 800})
        errs, sent, mode = [], [], {'status': 200}
        pg.on('pageerror', lambda e: errs.append('PAGEERROR ' + str(e)))
        pg.on('console', lambda m: errs.append(m.text) if m.type == 'error' and 'fonts.g' not in m.text and '401' not in m.text and 'ERR_FAILED' not in m.text else None)

        async def fake_openai(route):
            req = route.request
            if req.method == 'OPTIONS':
                return await route.fulfill(status=204, headers=CORS)
            sent.append({'auth': req.headers.get('authorization'), 'body': json.loads(req.post_data)})
            if mode['status'] == 'fail':   # what the browser sees for a bad key: OpenAI's 401 has no CORS header
                return await route.abort('failed')
            if mode['status'] != 200:
                return await route.fulfill(status=mode['status'], headers=CORS, content_type='application/json',
                                           body=json.dumps({'error': {'message': 'Incorrect API key provided'}}))
            out = {'output': [{'type': 'message', 'role': 'assistant',
                               'content': [{'type': 'output_text', 'text': json.dumps(REPLY)}]}]}
            await route.fulfill(status=200, headers=CORS, content_type='application/json', body=json.dumps(out))
        await pg.route(URL, fake_openai)

        await pg.goto(APP + '#selftest'); await pg.evaluate('localStorage.clear()')
        await pg.reload(); await pg.wait_for_timeout(500)

        # settings: the AI switch and key field are shown on the web version
        await pg.click('#setBtn'); await pg.wait_for_timeout(300)
        print('ai rows shown', await pg.is_visible('#aiRow'), await pg.is_visible('#aiKeyRow'))
        print('note without key:', await pg.inner_text('#aiKeyNote'))
        await pg.fill('#aiKey', '  sk-test-123  '); await pg.press('#aiKey', 'Tab')
        print('saved key', await pg.evaluate("localStorage.getItem('dbs.okey')"), '| note:', await pg.inner_text('#aiKeyNote'))
        await pg.screenshot(path=str(SHOTS / 'ai_1settings.png'))
        await pg.keyboard.press('Escape')

        # magic with the AI
        await pg.click('#demoD'); await pg.wait_for_timeout(2600)
        await pg.click('#magicBtn'); await pg.wait_for_timeout(4300)
        body = sent[-1]['body']
        parts = body['input'][0]['content']
        print('request', sent[-1]['auth'], body['model'], 'store', body['store'], 'reasoning', body['reasoning'],
              'format', body['text']['format']['type'], body['text']['format']['strict'],
              'parts', [x['type'] for x in parts], 'image', parts[1]['image_url'][:22], parts[1]['detail'])
        print('picked', await pg.evaluate('__t.sp()'), '| name', await pg.evaluate('__t.name()'), '| say', await pg.inner_text('#say'))
        await pg.screenshot(path=str(SHOTS / 'ai_2picked.png'))

        # a rejected key: built-in matcher, message, no more requests until the key changes
        await again(pg)
        mode['status'] = 401; n = len(sent)
        await pg.click('#magicBtn'); await pg.wait_for_timeout(1200)
        print('401 toast:', await pg.inner_text('#toast'))
        await pg.wait_for_timeout(3200)
        print('after 401 picked', await pg.evaluate('__t.sp()'), '| requests', len(sent) - n)
        await again(pg)
        await pg.click('#magicBtn'); await pg.wait_for_timeout(4300)
        print('next magic requests', len(sent) - n, '(expect 1: a rejected key is not retried)')
        await pg.click('#setBtn'); await pg.wait_for_timeout(300)
        print('note after 401:', await pg.inner_text('#aiKeyNote'))

        # a new key clears the rejection; a request that fails in the browser falls back with a message
        await pg.fill('#aiKey', 'sk-test-456'); await pg.press('#aiKey', 'Tab'); await pg.keyboard.press('Escape')
        mode['status'] = 'fail'; n = len(sent)
        await again(pg)
        await pg.click('#magicBtn'); await pg.wait_for_timeout(1200)
        print('failed-request toast:', await pg.inner_text('#toast'), '| requests', len(sent) - n)
        await pg.wait_for_timeout(3200)
        print('after failed request picked', await pg.evaluate('__t.sp()'))
        await pg.click('#setBtn'); await pg.wait_for_timeout(300)
        await pg.fill('#aiKey', ''); await pg.press('#aiKey', 'Tab')
        print('cleared key', await pg.evaluate("localStorage.getItem('dbs.okey')"))
        print('errors', errs)
        await b.close()
asyncio.run(main())
