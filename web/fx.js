// Look-development helpers: procedural textures, sky, glow sprites, post-processing.
import * as THREE from 'three';
import {EffectComposer} from 'three/addons/postprocessing/EffectComposer.js';
import {RenderPass} from 'three/addons/postprocessing/RenderPass.js';
import {UnrealBloomPass} from 'three/addons/postprocessing/UnrealBloomPass.js';
import {OutputPass} from 'three/addons/postprocessing/OutputPass.js';
import {ShaderPass} from 'three/addons/postprocessing/ShaderPass.js';

const cache={};
function canvasTex(key,size,draw,repeat){
  if(!cache[key]){ const c=document.createElement('canvas'); c.width=c.height=size; let s=11; const r=()=>(s=(s*16807)%2147483647)/2147483647; draw(c.getContext('2d'),size,r); cache[key]=c; }
  const t=new THREE.CanvasTexture(cache[key]); t.colorSpace=THREE.SRGBColorSpace; t.wrapS=t.wrapT=THREE.RepeatWrapping; t.repeat.set(...repeat); t.anisotropy=4; return t;
}
const shade=(x,r,l,a)=>{ x.fillStyle=`rgba(${l?255:0},${l?255:0},${l?255:0},${a*r()})`; };
// kind: brick | tile | wood | plank | noise. Textures are near-white so material color tints them.
export function surface(kind,repeat){
  return canvasTex(kind,512,(x,n,r)=>{
    x.fillStyle='#d8d8d8'; x.fillRect(0,0,n,n);
    if(kind==='brick'){ for(let j=0;j<8;j++) for(let i=-1;i<4;i++){ const X=i*128+(j%2)*64, v=185+r()*60|0; x.fillStyle=`rgb(${v},${v},${v})`; x.fillRect(X+3,j*64+3,122,58); } }
    if(kind==='tile'){ for(let j=0;j<4;j++) for(let i=0;i<4;i++){ const v=200+r()*45|0; x.fillStyle=`rgb(${v},${v},${v})`; x.fillRect(i*128+2,j*128+2,124,124); } }
    if(kind==='wood'){ for(let i=0;i<8;i++){ const v=170+r()*70|0; x.fillStyle=`rgb(${v},${v},${v})`; x.fillRect(i*64+1,0,62,n); for(let k=0;k<25;k++){ shade(x,r,false,.25); x.fillRect(i*64+r()*60,r()*n,2,30+r()*90); } } }
    for(let k=0;k<9000;k++){ shade(x,r,r()>.5,kind==='noise'?.22:.12); const s=1+r()*(kind==='noise'?7:3); x.fillRect(r()*n,r()*n,s,s); }
    if(kind==='noise') for(let k=0;k<60;k++){ const g=x.createRadialGradient(0,0,0,0,0,30+r()*60), v=r()>.5?255:0; g.addColorStop(0,`rgba(${v},${v},${v},.18)`); g.addColorStop(1,`rgba(${v},${v},${v},0)`); x.save(); x.translate(r()*n,r()*n); x.fillStyle=g; x.fillRect(-90,-90,180,180); x.restore(); }
  },repeat);
}
let glowTex;
export function glow(color,size,opacity=1){
  if(!glowTex){ const c=document.createElement('canvas'); c.width=c.height=128; const x=c.getContext('2d'), g=x.createRadialGradient(64,64,0,64,64,64);
    g.addColorStop(0,'rgba(255,255,255,1)'); g.addColorStop(.25,'rgba(255,255,255,.55)'); g.addColorStop(1,'rgba(255,255,255,0)'); x.fillStyle=g; x.fillRect(0,0,128,128); glowTex=new THREE.CanvasTexture(c); }
  const s=new THREE.Sprite(new THREE.SpriteMaterial({map:glowTex,color,opacity,transparent:true,depthWrite:false,blending:THREE.AdditiveBlending,fog:false})); s.scale.setScalar(size); return s;
}
// Gradient sky dome; nebula>0 adds coloured clouds for space and night skies.
export function sky(top,horizon,nebula=0){
  return new THREE.Mesh(new THREE.SphereGeometry(60,32,20),new THREE.ShaderMaterial({side:THREE.BackSide,depthWrite:false,fog:false,
    uniforms:{a:{value:new THREE.Color(top)},b:{value:new THREE.Color(horizon)},n:{value:nebula}},
    vertexShader:'varying vec3 p; void main(){p=normalize(position); gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',
    fragmentShader:`uniform vec3 a,b; uniform float n; varying vec3 p;
      float h(vec3 q){return fract(sin(dot(q,vec3(127.1,311.7,74.7)))*43758.5453);}
      float v(vec3 q){vec3 i=floor(q),f=fract(q); f=f*f*(3.-2.*f); return mix(mix(mix(h(i),h(i+vec3(1,0,0)),f.x),mix(h(i+vec3(0,1,0)),h(i+vec3(1,1,0)),f.x),f.y),mix(mix(h(i+vec3(0,0,1)),h(i+vec3(1,0,1)),f.x),mix(h(i+vec3(0,1,1)),h(i+vec3(1,1,1)),f.x),f.y),f.z);}
      float fbm(vec3 q){return .5*v(q)+.25*v(q*2.)+.125*v(q*4.)+.0625*v(q*8.);}
      void main(){ vec3 c=mix(b,a,smoothstep(-.05,.55,p.y));
        if(n>0.){ float k=smoothstep(.42,.8,fbm(p*3.)); c+=n*k*mix(vec3(.10,.03,.22),vec3(.02,.14,.22),fbm(p*5.+7.)); }
        gl_FragColor=vec4(c,1.); }`}));
}
export function composer(renderer,W,H){
  const rt=new THREE.WebGLRenderTarget(W,H,{type:THREE.HalfFloatType,samples:4});
  const c=new EffectComposer(renderer,rt); c.setSize(W,H);
  const scene=new RenderPass(new THREE.Scene(),new THREE.PerspectiveCamera()); c.addPass(scene);
  c.addPass(new UnrealBloomPass(new THREE.Vector2(W/2,H/2),.55,.5,.82));
  c.addPass(new OutputPass());
  const grade=new ShaderPass({uniforms:{tDiffuse:{value:null},time:{value:0},flash:{value:0}},
    vertexShader:'varying vec2 u; void main(){u=uv; gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',
    fragmentShader:`uniform sampler2D tDiffuse; uniform float time,flash; varying vec2 u;
      void main(){ vec2 d=u-.5; vec2 o=d*dot(d,d)*.008;
        vec3 c=vec3(texture2D(tDiffuse,u+o).r,texture2D(tDiffuse,u).g,texture2D(tDiffuse,u-o).b);
        float l=dot(c,vec3(.299,.587,.114)); c=mix(vec3(l),c,1.12);
        c=mix(c,c*c*(3.-2.*c),.35); c+=vec3(-.012,0.,.022)*(1.-l)+vec3(.02,.008,-.012)*l;
        c*=1.-.55*smoothstep(.28,.85,length(d*vec2(1.05,.95)));
        c+=(fract(sin(dot(u*(time+1.),vec2(12.9898,78.233)))*43758.5453)-.5)*.022;
        gl_FragColor=vec4(mix(c,vec3(1.),flash),1.); }`});
  c.addPass(grade);
  return (s,cam,time,flash)=>{ scene.scene=s; scene.camera=cam; grade.uniforms.time.value=time%10; grade.uniforms.flash.value=flash; c.render(); };
}
