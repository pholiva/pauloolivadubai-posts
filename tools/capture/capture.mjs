// Grava o voo do mapa (mapa/index.html) em 1080x1920 e baixa as imagens do projeto.
// Uso: node tools/capture/capture.mjs reels-src/<projeto>
import puppeteer from 'puppeteer';
import fs from 'node:fs';
import path from 'node:path';
import { execFileSync } from 'node:child_process';

const dir = process.argv[2];
const job = JSON.parse(fs.readFileSync(path.join(dir, 'job.json'), 'utf8'));
const out = path.join(dir, 'out');
const framesDir = path.join(out, 'frames');
fs.rmSync(out, { recursive: true, force: true });
fs.mkdirSync(framesDir, { recursive: true });
fs.mkdirSync(path.join(out, 'img'), { recursive: true });
const RATE = job.rate ?? 0.25;
const DSF = 1080 / 405;
const sleep = ms => new Promise(r => setTimeout(r, ms));

for (const [i, u] of job.images.entries()) {
  const r = await fetch(u);
  if (!r.ok) throw new Error(`imagem ${u}: ${r.status}`);
  const ext = u.toLowerCase().endsWith('.png') ? 'png' : 'jpg';
  fs.writeFileSync(path.join(out, 'img', `${String(i).padStart(2, '0')}.${ext}`), Buffer.from(await r.arrayBuffer()));
}

const browser = await puppeteer.launch({
  headless: process.env.HEADFUL ? false : true,
  protocolTimeout: 900000,
  defaultViewport: null,
  args: ['--no-sandbox', '--disable-dev-shm-usage', '--hide-scrollbars', '--autoplay-policy=no-user-gesture-required',
    '--disable-background-timer-throttling', '--disable-renderer-backgrounding', '--disable-backgrounding-occluded-windows',
    '--window-size=500,900', '--force-device-scale-factor=2.6666667'],
});
const page = await browser.newPage();
await page.setViewport({ width: 405, height: 720, deviceScaleFactor: DSF, isMobile: true, hasTouch: true });
await page.emulateMediaFeatures([{ name: 'prefers-reduced-motion', value: 'no-preference' }]);
await page.goto(job.url, { waitUntil: 'networkidle2', timeout: 120000 });
await page.evaluate(() => document.fonts.ready);
await sleep(job.settle ?? 9000);
await page.screenshot({ path: path.join(out, 'intro.png') });

const pin = await page.$eval(`.pin[data-i="${job.index}"] .dot`, el => {
  const r = el.getBoundingClientRect();
  return { x: r.x + r.width / 2, y: r.y + r.height / 2 };
});

const client = await page.createCDPSession();
await client.send('Animation.enable');
const ts = [];
const sizes = new Set();
client.on('Page.screencastFrame', async ({ data, metadata, sessionId }) => {
  const n = ts.length;
  ts.push(metadata.timestamp);
  sizes.add(`${metadata.deviceWidth}x${metadata.deviceHeight}`);
  fs.writeFileSync(path.join(framesDir, `${String(n).padStart(5, '0')}.jpg`), Buffer.from(data, 'base64'));
  try { await client.send('Page.screencastFrameAck', { sessionId }); } catch {}
});
await client.send('Page.startScreencast', { format: 'jpeg', quality: 93, maxWidth: 1080, maxHeight: 1920, everyNthFrame: 1 });
await sleep(1200);
await client.send('Animation.setPlaybackRate', { playbackRate: RATE });
const tClick = Date.now() / 1000;
await page.click(`.pin[data-i="${job.index}"]`);
for (let k = 0; k < 2400 && !(await page.$('.marker.on')); k++) await sleep(250);
const tLand = Date.now() / 1000;
await sleep(job.tail ?? 8000);
await client.send('Page.stopScreencast');
await sleep(300);
await client.send('Animation.setPlaybackRate', { playbackRate: 1 });
await sleep(1500);
await page.screenshot({ path: path.join(out, 'landing.png') });
await browser.close();
console.log('tamanhos', [...sizes].join(','));

if (ts.length < 10) throw new Error(`poucos quadros: ${ts.length}`);
const t0 = ts[0];
const lines = [];
for (let i = 0; i < ts.length; i++) {
  const d = i + 1 < ts.length ? (ts[i + 1] - ts[i]) * RATE : 0.3;
  lines.push(`file 'frames/${String(i).padStart(5, '0')}.jpg'`, `duration ${Math.max(d, 0.001).toFixed(4)}`);
}
lines.push(`file 'frames/${String(ts.length - 1).padStart(5, '0')}.jpg'`);
fs.writeFileSync(path.join(out, 'list.txt'), lines.join('\n'));
execFileSync('ffmpeg', ['-y', '-loglevel', 'error', '-f', 'concat', '-safe', '0', '-i', 'list.txt',
  '-vf', 'scale=1080:1920:flags=lanczos,fps=30,format=yuv420p', '-c:v', 'libx264', '-crf', '14', '-preset', 'slow', 'flight.mp4'], { cwd: out });

const probe = execFileSync('ffprobe', ['-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=width,height', '-of', 'csv=p=0', path.join(framesDir, '00000.jpg')]).toString().trim();
fs.writeFileSync(path.join(out, 'events.json'), JSON.stringify({
  rate: RATE, frames: ts.length, frameSize: probe,
  clickT: (tClick - t0) * RATE, landT: (tLand - t0) * RATE,
  pin: { x: Math.round(pin.x * DSF), y: Math.round(pin.y * DSF) },
}, null, 1));
fs.rmSync(framesDir, { recursive: true, force: true });
fs.rmSync(path.join(out, 'list.txt'));
fs.writeFileSync(path.join(out, 'done.txt'), new Date().toISOString());
console.log('ok', ts.length, 'quadros', ((tLand - tClick)).toFixed(1), 's ate pousar');
