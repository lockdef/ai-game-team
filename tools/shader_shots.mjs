// Fixed-seed, fixed-camera shader screenshots + perf for the shader self-loop. Zero deps (Node >= 22, system Chrome).
// usage: node shader_shots.mjs <outDir> <siteRoot> <gamePath>
// Shots: desktop 1280x720 q=high {dusk, night, fight, title}; mobile 390x844 q=low {dusk, night}.
// Each shot: seed=7, __qa.setState(state), freeze (setPausedForScreenshot) after 30 warm frames -> same camera every round.
// Perf: renderer metrics() after 120 frames per mode (calls, triangles, frameMs). 'night' falls back to 'dusk' if the game lacks it.
import { spawn } from 'node:child_process'; import http from 'node:http'; import { readFile, writeFile, mkdtemp, mkdir } from 'node:fs/promises'; import path from 'node:path'; import os from 'node:os';
const [outDir, root, gamePath] = process.argv.slice(2);
const CHROME = process.env.CHROME_BIN || '/opt/google/chrome/chrome';
const MIME = { '.html': 'text/html', '.js': 'text/javascript', '.mjs': 'text/javascript', '.css': 'text/css', '.wasm': 'application/wasm', '.woff2': 'font/woff2', '.ttf': 'font/ttf', '.ogg': 'audio/ogg', '.m4a': 'audio/mp4', '.json': 'application/json', '.ktx2': 'image/ktx2', '.png': 'image/png', '.jpg': 'image/jpeg' };
await mkdir(outDir, { recursive: true });
const server = http.createServer(async (q, r) => { try { const f = path.join(root, decodeURIComponent(new URL(q.url, 'http://x').pathname)); const d = await readFile(f); r.writeHead(200, { 'content-type': MIME[path.extname(f)] || 'application/octet-stream' }); r.end(d); } catch { r.writeHead(404); r.end(); } });
await new Promise(r => server.listen(0, '127.0.0.1', r)); const port = server.address().port; const dp = 30000 + Math.floor(Math.random() * 9000);
const ud = await mkdtemp(path.join(os.tmpdir(), 'shots-'));
const ch = spawn(CHROME, ['--headless=new', '--no-sandbox', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--use-gl=angle', '--hide-scrollbars', '--mute-audio', `--remote-debugging-port=${dp}`, `--user-data-dir=${ud}`, 'about:blank'], { stdio: 'ignore' });
let v; for (let i = 0; i < 60 && !v; i++) { try { v = await (await fetch(`http://127.0.0.1:${dp}/json/version`)).json(); } catch { await new Promise(r => setTimeout(r, 250)); } }
const ws = new WebSocket(v.webSocketDebuggerUrl); await new Promise(r => ws.onopen = r); let id = 0; const pend = new Map(); const errors = [];
ws.onmessage = e => { const m = JSON.parse(e.data); if (m.id && pend.has(m.id)) { pend.get(m.id)(m.result ?? { error: m.error }); pend.delete(m.id); } if (m.method === 'Runtime.exceptionThrown') errors.push(m.params.exceptionDetails?.exception?.description || 'exception'); if (m.method === 'Runtime.consoleAPICalled' && m.params.type === 'error') errors.push(m.params.args.map(a => a.value ?? a.description).join(' ')); };
const send = (method, params = {}, sessionId) => new Promise(r => { const i = ++id; pend.set(i, r); ws.send(JSON.stringify({ id: i, method, params, sessionId })); });
const sleep = ms => new Promise(r => setTimeout(r, ms));
const report = { shots: [], perf: {}, errors };
async function mode(name, w, h, mobile, q, states) {
  const { targetId } = await send('Target.createTarget', { url: 'about:blank' }); const { sessionId } = await send('Target.attachToTarget', { targetId, flatten: true });
  await send('Runtime.enable', {}, sessionId);
  await send('Emulation.setDeviceMetricsOverride', { width: w, height: h, deviceScaleFactor: 1, mobile }, sessionId);
  const ev = async ex => { const r = await send('Runtime.evaluate', { expression: ex, returnByValue: true, awaitPromise: true }, sessionId); return r?.result?.value; };
  await send('Page.navigate', { url: `http://127.0.0.1:${port}/${gamePath.replace(/^\//, '')}?seed=7&q=${q}` }, sessionId);
  for (let i = 0; i < 240; i++) { if (await ev('!!(window.__game && window.__game.ready && window.__qa)')) break; await sleep(250); }
  await ev('document.fonts && document.fonts.ready.then(()=>1)');
  for (const st of states) {
    let used = st; const ok = await ev(`__qa.setState(${JSON.stringify(st)}).then(()=>true).catch(()=>false)`);
    if (!ok) { used = 'dusk'; await ev(`__qa.setState('dusk')`); }
    await ev('window.__qa.setPausedForScreenshot(false)'); await ev('new Promise(r=>{let n=0;const f=()=>++n>=30?r(1):requestAnimationFrame(f);requestAnimationFrame(f)})');
    await ev('window.__qa.setPausedForScreenshot(true)'); await sleep(150);
    const s = await send('Page.captureScreenshot', { format: 'jpeg', quality: 88 }, sessionId);
    const file = `${name}-${st}.jpg`; await writeFile(path.join(outDir, file), Buffer.from(s.data, 'base64'));
    report.shots.push({ file, state: used, requested: st });
    await ev('window.__qa.setPausedForScreenshot(false)');
  }
  await ev(`__qa.setState('fight')`);
  const t0 = Date.now(); await ev('new Promise(r=>{let n=0;const f=()=>++n>=120?r(1):requestAnimationFrame(f);requestAnimationFrame(f)})');
  const m = await ev('__qa.metrics()'); report.perf[name] = { ...m, wall120ms: Date.now() - t0, note: 'swiftshader CPU raster: frameMs is relative only' };
}
try {
  await mode('desktop', 1280, 720, false, 'high', ['title', 'dusk', 'night', 'fight']);
  await mode('mobile', 390, 844, true, 'low', ['dusk', 'night']);
} finally { await writeFile(path.join(outDir, 'shots.json'), JSON.stringify(report, null, 1)); ch.kill(); server.close(); }
console.log(JSON.stringify(report.perf), 'errors', errors.length);
process.exit(0);
