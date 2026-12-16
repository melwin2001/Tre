// Stage 3: storyboard + timeline + audio -> MP4 (headless Chromium, software WebGL).
import {chromium} from 'playwright';
import {spawn} from 'node:child_process';
import {createServer} from 'node:http';
import {appendFileSync} from 'node:fs';
import {readFile,writeFile} from 'node:fs/promises';
import {once} from 'node:events';
import path from 'node:path';
const [dir='out', style='cinematic', flag] = process.argv.slice(2);
const log=(...a)=>{ const line=a.join(' '); console.log(line); appendFileSync(`${dir}/log.txt`,line+'\n'); };
const root = path.resolve(import.meta.dirname, '..');
const FILES = {'/three.module.js':'node_modules/three/build/three.module.js','/assets.js':'web/assets.js','/main.js':'web/main.js','/fx.js':'web/fx.js'};
const server = createServer(async (req,res)=>{
  if(req.url==='/'){ res.setHeader('content-type','text/html'); return res.end('<script type="importmap">{"imports":{"three":"/three.module.js","three/addons/":"/addons/"}}</script><body></body>'); }
  if(req.url.startsWith('/addons/') && !req.url.includes('..')){ res.setHeader('content-type','text/javascript'); return res.end(await readFile(path.join(root,'node_modules/three/examples/jsm',req.url.slice(8)))); }
  if(!FILES[req.url]){ res.statusCode=404; return res.end(); }
  res.setHeader('content-type','text/javascript'); res.end(await readFile(path.join(root,FILES[req.url])));
}).listen(0);
const sb = JSON.parse(await readFile(`${dir}/storyboard.json`)), tl = JSON.parse(await readFile(`${dir}/timeline.json`));
const browser = await chromium.launch({executablePath: process.env.CHROME || undefined,
  args:['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist','--no-sandbox']});
const page = await browser.newPage();
const errors=[]; page.on('pageerror',e=>errors.push(e.message)); page.on('console',m=>m.type()==='error'&&console.log('page:',m.text()));
await page.goto(`http://localhost:${server.address().port}/`);
await page.evaluate(async ([sb,tl,style])=>{ (await import('/main.js')).init(sb,tl,style); }, [sb,tl,style]);
const shot = async t => Buffer.from((await page.evaluate(t=>window.frame(t), t)).split(',')[1],'base64');
// check every scene; re-shoot failures with another camera, layout or more light, keep the best
const CAMS=['medium','push_in','wide','orbit','close'], TRIES=+(process.env.QA_TRIES||10);
for(let i=0;i<sb.scenes.length;i++){
  let s=sb.scenes[i], best=null, boost=1;
  for(let n=0;n<TRIES;n++){
    const res=await page.evaluate(([i,s])=>window.setScene(i,s),[i,s]);
    log(`QA scene ${i+1} try ${n+1}: ${res.issues.length?'FAIL '+res.issues.join(','):'PASS'} ${JSON.stringify(res.metrics)} camera=${s.camera}`);
    if(!best||res.issues.length<best.n) best={n:res.issues.length,s};
    if(!res.issues.length) break;
    if(res.issues.includes('dark')) boost*=1.45; if(res.issues.includes('bright')) boost*=.7;
    s={...s,boost,camera:CAMS[n%CAMS.length],variant:n+1};
    if(n>3 && res.issues.includes('dark')) Object.assign(s,{lighting:'day',sky_horizon:null,sky_top:null});
  }
  sb.scenes[i]=best.s; await page.evaluate(([i,s])=>window.setScene(i,s),[i,best.s]);
  if(best.n) log(`QA scene ${i+1}: still imperfect after ${TRIES} tries, using the best one`);
}
await writeFile(`${dir}/storyboard.json`,JSON.stringify(sb,null,2));
if(flag==='--stills'){   // one frame per scene, for review
  for(const [i,s] of tl.scenes.entries()) await writeFile(`${dir}/still${String(i).padStart(2,'0')}.jpg`, await shot((s.start+s.end)/2));
} else {
  const ff = spawn('ffmpeg',['-v','error','-y','-f','image2pipe','-framerate',String(tl.fps),'-i','-','-i',`${dir}/audio.wav`,
    '-vf',`scale=1080:1920:flags=${style==='ps1'?'neighbor':'lanczos'}`,'-c:v','libx264','-preset','medium','-crf','18','-pix_fmt','yuv420p','-c:a','aac','-b:a','160k','-movflags','+faststart','-shortest',`${dir}/video.mp4`],
    {stdio:['pipe','inherit','inherit']});
  const total = Math.round(sb.duration*tl.fps);
  for(let f=0;f<total;f++){ if(!ff.stdin.write(await shot(f/tl.fps))) await once(ff.stdin,'drain'); if(f%120===0) log(`frame ${f}/${total}`); }
  ff.stdin.end(); const [code]=await once(ff,'close'); if(code) process.exit(code);
}
await browser.close(); server.close();
if(errors.length){ console.error(errors); process.exit(1); }
