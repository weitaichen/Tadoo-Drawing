// Build the Reddit (Devvit Web) version of Doodle Magic Show into dist/.
//
//   node scripts/build.mjs          build once (run by `devvit upload`)
//   node scripts/build.mjs --watch  rebuild on changes (run by `devvit playtest`)
//
// dist/client/game.html is the app's own ../index.html with these changes:
//   - <html data-host="reddit">: the app turns AI off and stops loading web fonts
//   - the Google Fonts links are replaced by fonts.css, with the font files bundled here,
//     because pages on Reddit may not load anything from other sites
//   - the app script moves to game.js, so the page has no inline script
import {build, context} from 'esbuild'
import {copyFileSync, existsSync, mkdirSync, readFileSync, rmSync, watch, writeFileSync} from 'node:fs'
import path from 'node:path'
import {fileURLToPath} from 'node:url'

const ROOT = path.dirname(path.dirname(fileURLToPath(import.meta.url)))
const APP_HTML = path.join(ROOT, '..', 'index.html')
const CLIENT = path.join(ROOT, 'dist', 'client')
const FONTS = ['huninn', 'nunito', 'kosugi-maru', 'jua', 'mali']   // the faces the app's languages use (weight 400)
const WATCH = process.argv.includes('--watch')

function replaceOnce(s, from, to) {
  const n = s.split(from).length - 1
  if (n !== 1) throw new Error(`expected 1 match, found ${n}: ${from.slice(0, 60)}`)
  return s.replace(from, () => to)
}

function buildGame() {
  let html = readFileSync(APP_HTML, 'utf8')
  html = replaceOnce(html, '<html lang="en">', '<html lang="en" data-host="reddit">')
  html = replaceOnce(html, '<link rel="preconnect" href="https://fonts.googleapis.com">\n', '')
  html = replaceOnce(html, '<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>\n', '')
  html = replaceOnce(html, '<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Huninn&display=swap" id="gf0">',
    '<link rel="stylesheet" href="fonts.css">')
  const a = html.indexOf('<script>'), b = html.indexOf('</script>', a)
  if (a < 0 || b < 0 || html.indexOf('<script>', b) >= 0) throw new Error('expected exactly one inline <script> in index.html')
  writeFileSync(path.join(CLIENT, 'game.js'), html.slice(a + '<script>'.length, b))
  html = html.slice(0, a) + '<script src="game.js"></script>' + html.slice(b + '</script>'.length)
  if (/https?:\/\/fonts\./.test(html)) throw new Error('game.html still links to an outside font host')
  writeFileSync(path.join(CLIENT, 'game.html'), html)
}

function buildFonts() {
  const dir = path.join(CLIENT, 'fonts')
  mkdirSync(dir, {recursive: true})
  let css = ''
  for (const name of FONTS) {
    const pkg = path.join(ROOT, 'node_modules', '@fontsource', name)
    if (!existsSync(pkg)) throw new Error(`missing @fontsource/${name}: run npm install in reddit/`)
    // keep only the woff2 files (every browser Reddit supports reads woff2)
    let face = readFileSync(path.join(pkg, 'index.css'), 'utf8')
      .replace(/,\s*url\(\.\/files\/[^)]+\.woff\) format\('woff'\)/g, '')
    face = face.replace(/url\(\.\/files\/([^)]+\.woff2)\)/g, (_, file) => {
      copyFileSync(path.join(pkg, 'files', file), path.join(dir, file))
      return `url(fonts/${file})`
    })
    copyFileSync(path.join(pkg, 'LICENSE'), path.join(dir, `${name}-LICENSE.txt`))
    css += `/* @fontsource/${name} */\n${face}\n`
  }
  writeFileSync(path.join(CLIENT, 'fonts.css'), css)
}

function buildPages() {
  mkdirSync(CLIENT, {recursive: true})
  copyFileSync(path.join(ROOT, 'src', 'client', 'splash.html'), path.join(CLIENT, 'splash.html'))
  buildGame()
}

const esbuildJobs = [
  {entryPoints: [path.join(ROOT, 'src', 'client', 'splash.ts')], outdir: CLIENT, bundle: true, format: 'esm',
   platform: 'browser', target: 'es2023', minify: true, logLevel: 'warning'},
  {entryPoints: [path.join(ROOT, 'src', 'server', 'index.ts')], outdir: path.join(ROOT, 'dist', 'server'), bundle: true,
   format: 'cjs', platform: 'node', target: 'node22', minify: true, logLevel: 'warning'},
]

rmSync(path.join(ROOT, 'dist'), {recursive: true, force: true})
buildPages()
buildFonts()
if (!WATCH) {
  for (const job of esbuildJobs) await build(job)
  console.log('built dist/client (splash, game, fonts) and dist/server')
} else {
  for (const job of esbuildJobs) await (await context(job)).watch()
  let timer = 0
  const again = () => { clearTimeout(timer); timer = setTimeout(() => {
    try { buildPages(); console.log('rebuilt pages') } catch (e) { console.error(e.message) } }, 150) }
  watch(APP_HTML, again)
  watch(path.join(ROOT, 'src', 'client', 'splash.html'), again)
  console.log('watching index.html, splash and TypeScript for changes')
}
