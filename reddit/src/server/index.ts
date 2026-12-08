// Server for the Reddit version. It only creates posts: the app itself runs in the browser,
// keeps drawings on the device and stores nothing on the server.
import {once} from 'node:events'
import type {IncomingMessage, ServerResponse} from 'node:http'
import {createServer, getServerPort, reddit} from '@devvit/web/server'

const POST_TITLE = 'Doodle Magic Show: draw a friend and watch the show'

async function onReq(req: IncomingMessage, rsp: ServerResponse): Promise<void> {
  try {
    req.resume()
    await once(req, 'end')
    if (req.method === 'POST' && req.url === '/internal/menu/new-post') {
      const post = await reddit.submitCustomPost({title: POST_TITLE})
      return writeJson(rsp, 200, {
        showToast: {text: 'Doodle Magic Show post created.', appearance: 'success'},
        navigateTo: post.url,
      })
    }
    if (req.method === 'POST' && req.url === '/internal/on/app-install') {
      await reddit.submitCustomPost({title: POST_TITLE})
      return writeJson(rsp, 200, {})
    }
    writeJson(rsp, 404, {error: 'not found', status: 404})
  } catch (err) {
    const msg = `server error; ${err instanceof Error ? err.stack : err}`
    console.error(msg)
    writeJson(rsp, 500, {error: msg, status: 500})
  }
}

function writeJson(rsp: ServerResponse, status: number, json: unknown): void {
  const body = JSON.stringify(json)
  rsp.writeHead(status, {'Content-Length': Buffer.byteLength(body), 'Content-Type': 'application/json'})
  rsp.end(body)
}

const server = createServer(onReq)
server.on('error', err => console.error(`server error; ${err.stack}`))
server.listen(getServerPort())
