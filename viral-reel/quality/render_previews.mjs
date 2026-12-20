// Renders preview stills for the quality loop. Usage: node quality/render_previews.mjs <outDir> <frame[:name]>...
// Bundles once, then renders N stills. Uses BROWSER_EXECUTABLE if set, and swangle (software GL) by default.
import {bundle} from '@remotion/bundler';
import {renderStill, selectComposition} from '@remotion/renderer';
import path from 'node:path';
import fs from 'node:fs';

const [outDir, ...frames] = process.argv.slice(2);
fs.mkdirSync(outDir, {recursive: true});
const t0 = Date.now(); const log = (m) => console.log(`[previews +${((Date.now() - t0) / 1000).toFixed(1)}s] ${m}`);
const browserExecutable = process.env.BROWSER_EXECUTABLE || null;
const chromiumOptions = {gl: process.env.REMOTION_GL || 'swangle'};
log('bundling...');
const serveUrl = await bundle({entryPoint: path.resolve('src/index.tsx'), publicDir: path.resolve('public')});
const inputProps = {};
const comp = await selectComposition({serveUrl, id: 'Viral', inputProps, browserExecutable, chromiumOptions, onBrowserLog: (l) => log(`browser: ${l.text}`)});
log(`composition ${comp.width}x${comp.height} @${comp.fps}fps, ${comp.durationInFrames} frames`);
const scale = Number(process.env.PREVIEW_SCALE || 0.5);
for (const spec of frames) {
  const [fr, name] = spec.split(':'); const frame = Math.min(comp.durationInFrames - 1, Number(fr));
  const output = path.join(outDir, `${name || 'frame-' + frame}.png`);
  await renderStill({composition: comp, serveUrl, output, frame, inputProps, scale, browserExecutable, chromiumOptions, onBrowserLog: (l) => { if (l.type !== 'debug') log(`browser: ${l.text}`); }, timeoutInMilliseconds: 180000});
  log(`wrote ${output}`);
}
log('done');
