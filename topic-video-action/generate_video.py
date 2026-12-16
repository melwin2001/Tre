import json, os, re, shutil, subprocess, sys, time, threading
from pathlib import Path
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler

from huggingface_hub import hf_hub_download
from llama_cpp import Llama
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent
OUT = ROOT / 'output'
FRAMES = OUT / 'frames'
OUT.mkdir(exist_ok=True)
FRAMES.mkdir(exist_ok=True)
TOPIC = os.getenv('TOPIC', 'A mysterious discovery')
DURATION = int(os.getenv('DURATION', '30'))
STYLE = os.getenv('VISUAL_STYLE', 'PS1 low-poly cinematic')
VOICE = os.getenv('VOICE', 'deep male')
FPS = 24
WIDTH, HEIGHT = 720, 1280


def run(cmd):
    print('+', ' '.join(map(str, cmd)), flush=True)
    subprocess.run(list(map(str, cmd)), check=True)


def clean_json(text):
    text = re.sub(r'<think>.*?</think>', '', text, flags=re.S)
    match = re.search(r'\{.*\}', text, flags=re.S)
    if not match:
        raise ValueError('Model did not return JSON')
    return json.loads(match.group(0))


def generate_story():
    print('Downloading Qwen2.5-3B-Instruct Q4_K_M (first run can take several minutes)...', flush=True)
    model_path = hf_hub_download(
        repo_id='Qwen/Qwen2.5-3B-Instruct-GGUF',
        filename='qwen2.5-3b-instruct-q4_k_m.gguf'
    )
    llm = Llama(model_path=model_path, n_ctx=4096, n_threads=max(2, os.cpu_count() or 2), verbose=False)
    count = max(4, round(DURATION / 5))
    prompt = f'''Create an original, visually filmable {DURATION}-second vertical short about this topic: {TOPIC!r}.
Style: {STYLE}. Make a clear hook, escalating middle, and satisfying twist/payoff. Do not use generic unrelated scenes.
Return ONLY valid JSON with this exact structure:
{{"title":"short title","narration":"80-115 spoken words for {DURATION} seconds, dramatic but factual if topic is factual","shots":[{{"duration":5,"location":"short setting","action":"what happens visually","objects":["person","door","car"],"mood":"tense","camera":"close-up"}}]}}
Make exactly {count} shots, durations adding to {DURATION}. Objects must be concrete nouns from this topic. Keep each action simple and animatable. Use only these object categories when possible: person, woman, man, child, guard, prisoner, doctor, scientist, animal, dog, cat, bird, car, truck, train, airplane, boat, ship, building, house, hospital, prison, lab, tree, rock, table, chair, door, machine, phone, book, key, box, planet, heart, flame, light. You may include other concrete nouns; the renderer will approximate them with low-poly props. No markdown.'''
    response = llm.create_chat_completion(
        messages=[{'role':'system','content':'You are a professional short-film writer and visual storyboard artist. Output valid JSON only.'},
                 {'role':'user','content':prompt}],
        temperature=0.85, top_p=0.9, max_tokens=2200
    )
    raw = response['choices'][0]['message']['content']
    try:
        data = clean_json(raw)
    except Exception:
        print('JSON parse retry...', flush=True)
        response = llm.create_chat_completion(messages=[{'role':'user','content':'Return valid JSON only. No markdown. Use keys title,narration,shots. Topic: '+TOPIC+'. Make '+str(count)+' shots.'}], temperature=0.5, max_tokens=2200)
        data = clean_json(response['choices'][0]['message']['content'])
    shots = data.get('shots', [])[:count]
    if not shots:
        raise ValueError('The model returned no storyboard shots')
    # Normalize shot count and durations so the renderer always gets the requested runtime.
    while len(shots) < count:
        shots.append(dict(shots[-1]))
    base = DURATION // len(shots)
    for i, shot in enumerate(shots):
        shot['duration'] = base + (1 if i < DURATION % len(shots) else 0)
        shot.setdefault('location', 'cinematic environment')
        shot.setdefault('action', 'The scene builds suspense.')
        shot.setdefault('objects', ['person'])
        shot.setdefault('mood', 'dramatic')
        shot.setdefault('camera', 'medium shot')
    data['shots'] = shots
    data['narration'] = str(data.get('narration') or f'A strange event begins. {TOPIC}. What happens next changes everything.')
    (OUT / 'storyboard.json').write_text(json.dumps(data, indent=2), encoding='utf-8')
    (OUT / 'script.txt').write_text(data['narration'], encoding='utf-8')
    return data


HTML = r'''<!doctype html><html><head><meta charset="utf-8"><style>
html,body{margin:0;background:#080b16;overflow:hidden;width:100%;height:100%}canvas{display:block}
#caption{position:absolute;left:5%;right:5%;bottom:6%;color:white;text-align:center;font:700 27px Arial,sans-serif;text-shadow:0 3px 8px #000,0 0 12px #000;letter-spacing:.4px}
#tag{position:absolute;top:4%;left:5%;color:#d7e4ff;font:600 14px Arial;letter-spacing:2px;text-transform:uppercase;text-shadow:0 2px 5px #000}
</style></head><body><div id="tag"></div><div id="caption"></div>
<script src="https://cdnjs.cloudflare.com/ajax/libs/three.js/r128/three.min.js"></script><script>
const DATA = __DATA__;
const W=720,H=1280, scene=new THREE.Scene();
scene.background=new THREE.Color(0x11182b); scene.fog=new THREE.Fog(0x11182b,18,48);
const camera=new THREE.PerspectiveCamera(42,W/H,0.1,100); camera.position.set(0,5,17);
const renderer=new THREE.WebGLRenderer({antialias:false,preserveDrawingBuffer:true}); renderer.setSize(W,H); renderer.setPixelRatio(1); renderer.shadowMap.enabled=true; renderer.shadowMap.type=THREE.PCFSoftShadowMap; document.body.appendChild(renderer.domElement);
scene.add(new THREE.HemisphereLight(0x9bb8e8,0x24202c,1.4));
const key=new THREE.DirectionalLight(0xffd4a0,2.2); key.position.set(-7,12,8); key.castShadow=true; scene.add(key);
const rim=new THREE.DirectionalLight(0x416bff,1.7); rim.position.set(7,5,-8); scene.add(rim);
const mat=(c,rough=1)=>new THREE.MeshStandardMaterial({color:c,roughness:rough,flatShading:true});
const mats=[mat(0x52627c),mat(0x8c5360),mat(0xc28b52),mat(0x3f786e),mat(0x6b6599),mat(0xb4a27a)];
let group=new THREE.Group();scene.add(group);let moving=[];
const floor=new THREE.Mesh(new THREE.PlaneGeometry(200,200),mat(0x171d2c));floor.rotation.x=-Math.PI/2;floor.position.y=-1.3;floor.receiveShadow=true;scene.add(floor);
function mesh(g,m,x,y,z,sx=1,sy=1,sz=1){let o=new THREE.Mesh(g,m);o.position.set(x,y,z);o.scale.set(sx,sy,sz);o.castShadow=true;o.receiveShadow=true;group.add(o);return o;}
function box(x,y,z,sx,sy,sz,m){return mesh(new THREE.BoxGeometry(sx,sy,sz),m,x,y,z)}
function cone(x,y,z,r,h,m){return mesh(new THREE.ConeGeometry(r,h,5),m,x,y,z)}
function sphere(x,y,z,r,m){return mesh(new THREE.IcosahedronGeometry(r,1),m,x,y,z)}
function makePerson(x,z,idx){let c=mats[idx%mats.length];let body=box(x,0.0,z,.72,1.25,.42,c);let head=sphere(x,.91,z,.34,mat(0xb88768));let legs=box(x-.2,-.85,z,.22,.65,.25,mat(0x202a3b));box(x+.2,-.85,z,.22,.65,.25,mat(0x202a3b));let arm=box(x-.48,.15,z,.2,.85,.22,c);arm.rotation.z=-.15;box(x+.48,.15,z,.2,.85,.22,c);return {body,head};}
function addObject(name,idx){let n=String(name).toLowerCase(), x=((idx%3)-1)*2.6, z=-1-(idx%2)*1.5, m=mats[idx%mats.length];
 if(/person|man|woman|child|guard|prisoner|doctor|scientist|character|soldier|detective/.test(n))return makePerson(x,z,idx);
 if(/car|truck|vehicle/.test(n)){box(x,-.35,z,2.2,.65,.9,m);box(x,.15,z,1.1,.55,.75,mat(0x35445a));for(let q of [-.7,.7]){sphere(x+q,-.72,z+.48,.25,mat(0x111111));sphere(x+q,-.72,z-.48,.25,mat(0x111111));}return;}
 if(/train/.test(n)){box(x,0,z,2.8,1.5,1.2,m);for(let q of [-.8,0,.8])box(x+q,.25,z+.62,.38,.4,.08,mat(0x9cc7d9));return;}
 if(/tree/.test(n)){box(x,-.25,z,.35,1.6,.35,mat(0x59432f));cone(x,.9,z,1.05,2.3,mat(0x315c4b));return;}
 if(/house|building|hospital|prison|lab/.test(n)){box(x,.4,z,2.5,3,1.6,m);for(let q of [-.7,0,.7])box(x+q,.6,z+.83,.35,.5,.06,mat(0x9ab4c9));cone(x,2.25,z,1.9,.9,mat(0x343c55));return;}
 if(/door|gate/.test(n)){box(x,.2,z,.9,2.4,.25,mat(0x4b342b));sphere(x+.28,.2,z+.17,.08,mat(0xe0b65b));return;}
 if(/animal|dog|cat|wolf|lion/.test(n)){sphere(x,.05,z,.62,m);sphere(x+.38,.45,z,.32,m);cone(x+.2,.75,z,.17,.4,m);cone(x+.55,.75,z,.17,.4,m);return;}
 if(/boat|ship/.test(n)){cone(x,-.1,z,1.3,1.8,m).rotation.x=Math.PI;box(x,.5,z,.12,1.6,.12,mat(0xddd2b2));return;}
 if(/planet|moon|earth/.test(n)){sphere(x,.1,z,.9,mat(0x497ca5));return;}
 if(/heart/.test(n)){sphere(x-.22,.1,z,.45,mat(0xb7354e));sphere(x+.22,.1,z,.45,mat(0xb7354e));cone(x,.0,z,.65,.85,mat(0xb7354e)).rotation.z=Math.PI;return;}
 if(/flame|fire/.test(n)){cone(x,.15,z,.55,1.6,mat(0xff7438));return;}
 if(/phone|machine|computer/.test(n)){box(x,0,z,.8,1.2,.18,mat(0x303d50));box(x,.05,z+.11,.65,.8,.04,mat(0x68a5bd));return;}
 if(/key/.test(n)){box(x,0,z,.85,.12,.12,mat(0xe1bd61));sphere(x-.48,0,z,.22,mat(0xe1bd61));return;}
 if(/table|chair/.test(n)){box(x,0,z,1.3,.18,.8,m);for(let a of [-.5,.5])for(let b of [-.28,.28])box(x+a,-.5,z+b,.12,.9,.12,m);return;}
 if(/rock|stone|mountain/.test(n)){mesh(new THREE.DodecahedronGeometry(.9,0),m,x,-.1,z,1.4,.8,1);return;}
 // Topic-specific nouns still become distinct, labelled low-poly props rather than disappearing.
 mesh(new THREE.DodecahedronGeometry(.65,0),m,x,0,z,1.2,1.4,1);
}
function stars(){for(let i=0;i<80;i++){let s=sphere((Math.random()-.5)*35,Math.random()*25+2,-12-Math.random()*18,.025,mat(0xa9c8ff));s.castShadow=false;}}
stars();
let active=0, start=performance.now(), shotStart=0, current=DATA.shots[0];
function loadShot(i){while(group.children.length)group.remove(group.children[0]);current=DATA.shots[i];active=i;document.getElementById('tag').textContent=DATA.title||'A SHORT FILM';document.getElementById('caption').textContent=current.caption||current.action||'';
 let loc=String(current.location||'').toLowerCase();let bg=0x18233a;if(/night|dark|prison|basement/.test(loc))bg=0x101522;else if(/forest|jungle/.test(loc))bg=0x18332b;else if(/space|planet/.test(loc))bg=0x10172f;else if(/hospital|lab/.test(loc))bg=0x263344;scene.background=new THREE.Color(bg);scene.fog.color.setHex(bg);
 // Build a contextual environment from the shot location.
 for(let i=0;i<6;i++){let b=box((i-2.5)*3,1.1,-8,2.8,4.8,.45,mat(i%2?0x27364b:0x202d40));b.castShadow=false;}
 const objs=(current.objects||[]).slice(0,6); if(!objs.length)objs.push('person');objs.forEach((o,j)=>addObject(o,j));
 // Add low-poly ground details and cinematic set dressing.
 for(let j=0;j<12;j++){let r=mesh(new THREE.DodecahedronGeometry(.13,0),mats[j%mats.length],(Math.random()-.5)*10,-1.15,-Math.random()*9);r.scale.set(1,.5,1);}
 camera.position.set((i%2?1.2:-1.2),4.4,16);camera.lookAt(0,.1,-1.8);shotStart=performance.now();}
loadShot(0);
window.renderFrame=(seconds)=>{let elapsed=seconds, acc=0, idx=0;for(;idx<DATA.shots.length-1;idx++){if(elapsed<acc+DATA.shots[idx].duration)break;acc+=DATA.shots[idx].duration;}if(idx!==active)loadShot(idx);let t=elapsed-acc;camera.position.x=(idx%2?1.2:-1.2)+Math.sin(t*.65)*.45;camera.position.y=4.4+Math.sin(t*.8)*.12;camera.lookAt(Math.sin(t*.3)*.3,.1,-1.8);group.rotation.y=Math.sin(t*.45)*.055;group.children.forEach((o,j)=>{if(o.geometry&&o.geometry.type==='IcosahedronGeometry'&&o.position.y>0.4)o.rotation.y=t*.4+j*.1;});renderer.render(scene,camera);};
window.renderFrame(0);
</script></body></html>'''


class QuietHandler(SimpleHTTPRequestHandler):
    def log_message(self, *args): pass


def make_voice(text):
    voice = 'en+m3' if VOICE == 'deep male' else 'en+f3'
    run(['espeak-ng', '-v', voice, '-s', '145', '-p', '28' if VOICE == 'deep male' else '48', '-a', '175', '-w', OUT/'narration.wav', text])


def render(data):
    payload = json.dumps(data).replace('</', '<\\/')
    html = HTML.replace('__DATA__', payload)
    (ROOT/'renderer.html').write_text(html, encoding='utf-8')
    server = ThreadingHTTPServer(('127.0.0.1', 8765), QuietHandler)
    os.chdir(ROOT)
    th = threading.Thread(target=server.serve_forever, daemon=True); th.start()
    total_frames = DURATION * FPS
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True, args=['--no-sandbox','--disable-dev-shm-usage','--enable-webgl','--ignore-gpu-blocklist'])
        page = browser.new_page(viewport={'width':WIDTH,'height':HEIGHT}, device_scale_factor=1)
        page.goto('http://127.0.0.1:8765/renderer.html', wait_until='networkidle', timeout=120000)
        page.wait_for_function('typeof window.renderFrame === "function"', timeout=60000)
        for frame in range(total_frames):
            sec = frame / FPS
            page.evaluate('(t)=>window.renderFrame(t)', sec)
            page.screenshot(path=str(FRAMES/f'{frame:06d}.png'))
            if frame % 120 == 0: print(f'Rendered {frame}/{total_frames} frames', flush=True)
        browser.close()
    server.shutdown()


def main():
    if not TOPIC.strip(): raise ValueError('TOPIC is empty')
    print(f'Topic: {TOPIC}\nDuration: {DURATION}s | Style: {STYLE} | Voice: {VOICE}', flush=True)
    data = generate_story()
    make_voice(data['narration'])
    render(data)
    silent = OUT/'silent.mp4'
    run(['ffmpeg','-y','-framerate',FPS,'-i',FRAMES/'%06d.png','-c:v','libx264','-preset','veryfast','-crf','18','-pix_fmt','yuv420p','-an',silent])
    final = OUT/'final_video.mp4'
    run(['ffmpeg','-y','-i',silent,'-i',OUT/'narration.wav','-map','0:v:0','-map','1:a:0','-c:v','copy','-c:a','aac','-b:a','192k','-shortest','-movflags','+faststart',final])
    (OUT/'README.txt').write_text(f'Topic: {TOPIC}\nDuration: {DURATION}s\nStyle: {STYLE}\nVoice: {VOICE}\nOutput: final_video.mp4\nGenerated with local Qwen2.5-3B-Instruct GGUF, Three.js procedural low-poly scene renderer, espeak-ng and FFmpeg.\n', encoding='utf-8')
    print(f'COMPLETE: {final}', flush=True)

if __name__ == '__main__':
    main()
