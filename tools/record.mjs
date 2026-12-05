// Deterministic frame capture of a three.js web game that implements window.__rec (see rec-mode-snippet.js).
// Generalised from ai-games-lab-build/007-record.mjs + 008-record.mjs. Zero deps: Node >= 22 (global WebSocket) + system Chrome.
// usage: node record.mjs <outDir> <siteRoot> <gamePath> "<query incl. record=FPS>" [maxFrames titleSec tailSec fromFrame toFrame dry]
//   e.g. node record.mjs frames /workspace/ai-games-lab games/008-aizuri-angler/index.html "record=30&q=high" 99999 3 5 0 999999 0
// Frame files are named by GLOBAL frame index (f00000.jpg ...) so several segment runs can fill one folder.
// dry=1: step everything without rendering/capturing -> fast run that writes audio-log.json and prints the total frame count.
import { spawn } from 'node:child_process'; import http from 'node:http'; import { readFile, writeFile, mkdtemp, mkdir } from 'node:fs/promises'; import path from 'node:path'; import os from 'node:os';
const [outDir, root, gamePath, query, maxFrames = '99999', titleSec = '3', tailSec = '5', fromFrame = '0', toFrame = '999999', dry = '0'] = process.argv.slice(2);
const FPS = Number(new URLSearchParams(query).get('record')); if (!FPS) throw new Error('query must contain record=<fps>');
const CHROME = process.env.CHROME_BIN || '/opt/google/chrome/chrome'; const W = +(process.env.W || 1280), H = +(process.env.H || 720);
const MIME = { '.html': 'text/html', '.js': 'text/javascript', '.mjs': 'text/javascript', '.css': 'text/css', '.wasm': 'application/wasm', '.ttf': 'font/ttf', '.woff2': 'font/woff2', '.ogg': 'audio/ogg', '.m4a': 'audio/mp4', '.json': 'application/json' };
await mkdir(outDir, { recursive: true });
const server = http.createServer(async (q, r) => { try { const f = path.join(root, decodeURIComponent(new URL(q.url, 'http://x').pathname)); const d = await readFile(f); r.writeHead(200, { 'content-type': MIME[path.extname(f)] || 'application/octet-stream', 'content-length': d.length }); r.end(d); } catch { r.writeHead(404); r.end(); } });
await new Promise(r => server.listen(0, '127.0.0.1', r)); const port = server.address().port; const dp = 30000 + Math.floor(Math.random() * 9000);
const ud = await mkdtemp(path.join(os.tmpdir(), 'rec-'));
// Linux box without GPU: swiftshader. On a Mac drop the swiftshader flags (ANGLE Metal) - much faster.
const gl = process.env.REC_GL === 'native' ? [] : ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--use-gl=angle'];
const ch = spawn(CHROME, ['--headless=new', '--no-sandbox', ...gl, `--window-size=${W},${H}`, '--hide-scrollbars', '--mute-audio', `--remote-debugging-port=${dp}`, `--user-data-dir=${ud}`, 'about:blank'], { stdio: 'ignore' });
let v; for (let i = 0; i < 50 && !v; i++) { try { v = await (await fetch(`http://127.0.0.1:${dp}/json/version`)).json(); } catch { await new Promise(r => setTimeout(r, 200)); } }
const ws = new WebSocket(v.webSocketDebuggerUrl); await new Promise(r => ws.onopen = r); let id = 0; const pend = new Map();
ws.onmessage = e => { const m = JSON.parse(e.data); if (m.id && pend.has(m.id)) { pend.get(m.id)(m.result); pend.delete(m.id); } };
const send = (method, params = {}, sessionId) => new Promise(r => { const i = ++id; pend.set(i, r); ws.send(JSON.stringify({ id: i, method, params, sessionId })); });
const { targetId } = await send('Target.createTarget', { url: 'about:blank' }); const { sessionId } = await send('Target.attachToTarget', { targetId, flatten: true });
await send('Emulation.setDeviceMetricsOverride', { width: W, height: H, deviceScaleFactor: 1, mobile: false }, sessionId);
await send('Page.navigate', { url: `http://127.0.0.1:${port}/${gamePath.replace(/^\//, '')}?${query}` }, sessionId);
const ev = async ex => (await send('Runtime.evaluate', { expression: ex, returnByValue: true, awaitPromise: true }, sessionId))?.result?.value;
for (let i = 0; i < 300; i++) { if (await ev('!!(window.__game && window.__game.ready)')) break; await new Promise(r => setTimeout(r, 500)); }
console.log('begin', JSON.stringify(await ev('__rec.begin()')));
const seams = []; let prevFilm = true;
const t0 = Date.now(); let n = 0, started = false, resultAt = -1;
const shot = async () => { const s = await send('Page.captureScreenshot', { format: 'jpeg', quality: 92 }, sessionId); await writeFile(path.join(outDir, 'f' + String(n).padStart(5, '0') + '.jpg'), Buffer.from(s.data, 'base64')); n++; };
while (n < +maxFrames) {
  if (!started && n >= +titleSec * FPS) { await ev('__rec.start()'); started = true; }
  const cap = dry !== '1' && n >= +fromFrame && n < +toFrame;
  const st = await ev(`__rec.step(${cap})`);
  if (st && st.film === false) { prevFilm = false; continue; }
  if (st && !prevFilm) { const fx = await ev(`(()=>{const s=window.__qa&&__qa.snapshot();return s?{ripples:(s.ripples||[]).length,stale:(s.ripples||[]).filter(r=>r.age>${1.5 / FPS}).length}:null})()`); seams.push({ frame: n, gameSeam: !!st.seam, gameStaleFx: st.staleFx ?? null, ...fx }); }
  prevFilm = true;            // highlight edit: stepped but not filmed (008)
  if (cap) await shot(); else n++;
  if (n >= +toFrame) break;
  if (started && st.state === 'result' && resultAt < 0) resultAt = n;
  if (resultAt >= 0 && n - resultAt >= +tailSec * FPS) break;
  if (n % 300 === 0) console.log(n, (n / FPS).toFixed(1) + 's', st.state, ((Date.now() - t0) / n).toFixed(0) + 'ms/frame');
}
if (dry === '1' || +fromFrame === 0) await writeFile(path.join(outDir, 'audio-log.json'), JSON.stringify({ fps: FPS, frames: n, log: await ev('__rec.audioLog') }));
await writeFile(path.join(outDir, 'seams.json'), JSON.stringify(seams));
console.log('seams', seams.length, 'stale', seams.reduce((a, b) => a + (b.stale || 0), 0));
console.log('done', n, 'frames', ((Date.now() - t0) / 1000).toFixed(0) + 's');
ws.close(); ch.kill(); server.close(); process.exit(0);
