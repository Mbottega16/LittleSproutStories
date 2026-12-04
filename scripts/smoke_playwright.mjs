// Headless smoke test: every storybook and mini-game renders with 0 console errors.
// Needs Playwright available to node (not a repo dependency).
//
//   node scripts/smoke_playwright.mjs            # serves this folder on a local port and tests it
//   node scripts/smoke_playwright.mjs <url>      # tests a copy that is already served (e.g. the live site)
//
// Pages are served over http by default, not opened as files: file:// pages count as
// cross-origin to themselves, so canvas games (Garden Harvest) fail there but not online.
//
// Coverage check: every spec in build_pipeline/specs/ must have its book in books/, and
// every game listed in sw.js GAME_PAGES must exist in games/, so a missing page fails too.
import { chromium } from 'playwright';
import { createServer } from 'node:http';
import { existsSync, readdirSync, readFileSync } from 'node:fs';
import { readFile } from 'node:fs/promises';
import { dirname, extname, join, normalize } from 'node:path';
import { fileURLToPath } from 'node:url';

const root = join(dirname(fileURLToPath(import.meta.url)), '..');

const TYPES = {
  '.html': 'text/html', '.js': 'text/javascript', '.mjs': 'text/javascript', '.json': 'application/json',
  '.css': 'text/css', '.png': 'image/png', '.jpg': 'image/jpeg', '.jpeg': 'image/jpeg', '.webp': 'image/webp',
  '.svg': 'image/svg+xml', '.ico': 'image/x-icon', '.mp3': 'audio/mpeg', '.wav': 'audio/wav', '.pdf': 'application/pdf',
};

function serveRoot() {
  const server = createServer(async (req, res) => {
    let path = decodeURIComponent(new URL(req.url, 'http://localhost').pathname);
    if (path.endsWith('/')) path += 'index.html';
    const file = normalize(join(root, path));
    if (!file.startsWith(root)) { res.writeHead(403); res.end(); return; }
    try {
      const body = await readFile(file);
      res.writeHead(200, { 'content-type': TYPES[extname(file).toLowerCase()] || 'application/octet-stream' });
      res.end(body);
    } catch {
      res.writeHead(404); res.end('not found');
    }
  });
  return new Promise(resolve => server.listen(0, '127.0.0.1', () => resolve(server)));
}

// ---- coverage: the pages that should exist ----
const problems = [];
const listHtml = dir => readdirSync(join(root, dir)).filter(f => f.endsWith('.html')).sort();
const books = listHtml('books');
const games = listHtml('games');
for (const spec of readdirSync(join(root, 'build_pipeline/specs')).filter(f => f.endsWith('.json'))) {
  const book = spec.replace(/\.json$/, '.html');
  if (!books.includes(book)) problems.push(`missing book: books/${book} (spec ${spec} exists)`);
}
const sw = readFileSync(join(root, 'sw.js'), 'utf8');
const gameList = (sw.match(/const GAME_PAGES = \[([\s\S]*?)\]/) || [, ''])[1];
const listedGames = [...gameList.matchAll(/'\.\/games\/([^']+\.html)'/g)].map(m => m[1]);
if (!listedGames.length) problems.push('could not read GAME_PAGES from sw.js');
for (const g of listedGames) {
  if (!existsSync(join(root, 'games', g))) problems.push(`missing game: games/${g} (listed in sw.js)`);
}
for (const p of problems) console.log(`FAIL ${p}`);

const pages = [...books.map(f => `books/${f}`), ...games.map(f => `games/${f}`)];

// ---- render each page ----
let server = null;
let base = process.argv[2];
if (!base) {
  server = await serveRoot();
  base = `http://127.0.0.1:${server.address().port}/`;
}
console.log(`Testing ${books.length} books + ${games.length} games at ${base}\n`);

const browser = await chromium.launch();
let failed = 0;
for (const path of pages) {
  const context = await browser.newContext();
  // Keep the run silent: games speak their prompts, and headless Chrome would use the computer's voice.
  await context.addInitScript(() => { if ('speechSynthesis' in window) speechSynthesis.speak = () => {}; });
  const page = await context.newPage();
  const errors = [];
  page.on('console', msg => { if (msg.type() === 'error') errors.push(msg.text()); });
  page.on('pageerror', err => errors.push(`pageerror: ${err.message}`));
  page.on('requestfailed', req => errors.push(`requestfailed: ${req.url()}`));
  let status = 'ERR';
  let rendered = false;
  try {
    const response = await page.goto(new URL(path, base).href, { waitUntil: 'load', timeout: 30000 });
    status = response ? response.status() : 'no-response';
    await page.waitForTimeout(1000);
    // A blank page has no visible text and no drawn media; treat that as a missing render.
    rendered = await page.evaluate(() =>
      document.body.innerText.trim().length > 0 || document.querySelectorAll('img, canvas, svg').length > 0
    );
  } catch (err) {
    errors.push(`navigation: ${err.message.split('\n')[0]}`);
  }
  if (!rendered) errors.push('render: page has no text or media');
  const ok = status === 200 && errors.length === 0;
  if (!ok) failed++;
  console.log(`${ok ? 'PASS' : 'FAIL'} ${path} status=${status} errors=${errors.length}`);
  for (const e of errors) console.log(`     - ${e}`);
  await context.close();
}
await browser.close();
if (server) server.close();
console.log(`\n${pages.length - failed}/${pages.length} pages passed (${books.length} books, ${games.length} games)` +
  (problems.length ? `; ${problems.length} coverage problem(s)` : ''));
process.exitCode = failed || problems.length ? 1 : 0;
