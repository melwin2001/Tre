import * as THREE from 'three';
import {M, person, object, graft, blockage} from './assets.js';
import {surface, glow, sky as dome, composer} from './fx.js';

const SLOT={center:[0,0],left:[-1.7,0],right:[1.7,0],back:[0,-2.6],back_left:[-2.4,-2.4],back_right:[2.4,-2.4],front:[0,1.7]};
// ground, wall, sky, hemisphere-ground
const ENV={prison_cell:['#6a6a70','#8a8880','#101014'],corridor:['#3c3f44','#59605f','#0c0e10'],prison_yard:['#6a6458','#55524c','#24304a'],
 operating_room:['#6f8f8c','#a8c4c0','#203034'],body_interior:[null,null,'#3a0810'],space:[null,null,'#04040c'],ocean:['#10304a',null,'#0a1428'],
 city_street:['#3a3a40',null,'#28324a'],room:['#6a4a32','#a08868','#181210'],lab:['#8a929a','#b8c0c8','#20242a'],forest:['#35502c',null,'#6a8aa0'],
 desert:['#c49a58',null,'#e0a870'],battlefield:['#5a4a34',null,'#6a5a50'],mountains:['#6a7a50',null,'#7aa0c8']};
const SKY={space:['#010108','#0a0620',1],body_interior:['#1a0306','#5a1018',.0],day:['#2a68c0','#b8d8f0',0],night:['#030620','#1c2a50',.5],sunset:['#2a2060','#ff8040',0],warm:['#3a5a90','#f0b070',0],cold:['#28486a','#a8c0d8',0],clinical:['#3a70a8','#c8e0f0',0],alarm:['#100206','#601008',0]};
const LIGHT={day:['#ffffff',2.2,1.4],night:['#8aa0ff',1.2,.8],warm:['#ffc890',2.0,1.0],cold:['#b8d0ff',1.8,1.0],alarm:['#ff5040',2.0,.7],clinical:['#f4fbff',1.9,1.4],sunset:['#ff9050',2.2,.9]};
let seed=7; const rnd=()=>(seed=(seed*16807)%2147483647)/2147483647;

function buildScene(s, sb, aspect){
  seed=7+s.narration.length+(sb.seed||0)%9973+(s.variant||0)*131;
  const custom=s.environment==='custom';
  const GC={grass:'#3f6a34',pitch:'#2f7a34',court:'#b5703c',wood:'#7a5232',tile:'#8a929a',carpet:'#6a2a32',road:'#3a3a40',sand:'#c49a58',snow:'#e4ecf4',rock:'#6a6660',water:'#1c4a6a',none:null};
  const scene=new THREE.Scene(), [ground,wall,sky]=custom?[GC[s.ground],s.indoor?s.wall_color:null,'#181418']:ENV[s.environment], [lc,li0,amb0]=LIGHT[s.lighting], boost=s.boost||1, li=li0*boost, amb=amb0*boost, updates=[];
  const skyKey=['space','body_interior'].includes(s.environment)?s.environment:s.lighting, [t0,h0,neb]=SKY[skyKey], top=(custom&&s.sky_top)||t0, hor=(custom&&s.sky_horizon)||h0;
  scene.background=new THREE.Color(hor); scene.add(dome(top,hor,neb));
  scene.fog=new THREE.Fog(wall?(s.sky_horizon||sky):hor,wall?16:13,wall?40:44);
  scene.add(new THREE.HemisphereLight(lc,'#3a2c30',amb*.9));
  const sun=new THREE.DirectionalLight(lc,li*1.15); sun.position.set(4,8,6); sun.castShadow=true; sun.shadow.mapSize.set(2048,2048); sun.shadow.bias=-.0004; sun.shadow.normalBias=.02; sun.shadow.radius=4;
  Object.assign(sun.shadow.camera,{left:-10,right:10,top:10,bottom:-10}); scene.add(sun);
  const rim=new THREE.DirectionalLight(['warm','sunset','alarm'].includes(s.lighting)?'#50a0ff':'#ffa050',1.8); rim.position.set(-5,4,-3); scene.add(rim);
  const fill=new THREE.DirectionalLight('#c8d8ff',.45); fill.position.set(-3,2,7); scene.add(fill);
  const mesh=(geo,c,p,r=[0,0,0])=>{ const m=new THREE.Mesh(geo,c.isMaterial?c:M(c)); m.position.set(...p); m.rotation.set(...r); m.receiveShadow=true; scene.add(m); return m; };
  const tex=custom?({wood:'wood',court:'wood',tile:'tile'}[s.ground]||'noise'):{prison_cell:'tile',corridor:'tile',operating_room:'tile',lab:'tile',room:'wood',city_street:'noise'}[s.environment]||'noise';

  const std=(c,map,rough=.85)=>new THREE.MeshStandardMaterial({color:c,map,roughness:rough});
  if(ground) mesh(new THREE.PlaneGeometry(80,80),std((custom&&s.ground_color)||ground,surface(tex,tex==='tile'?[40,40]:[16,16]),tex==='tile'?.45:.9),[0,0,0],[-Math.PI/2,0,0]);
  if(wall){ const kind=custom?'noise':['operating_room','lab'].includes(s.environment)?'tile':s.environment==='room'?'wood':'brick';
    mesh(new THREE.BoxGeometry(14,7,.3),std(wall,surface(kind,[5,2.5])),[0,3.5,-4.6]); for(const x of [-5,5]) mesh(new THREE.BoxGeometry(.3,7,12),std(wall,surface(kind,[4.3,2.5])),[x,3.5,1]);
    mesh(new THREE.BoxGeometry(14,.22,.1),'#26262a',[0,.11,-4.42]);
    const lamp=['alarm'].includes(s.lighting)?'#ff4030':s.lighting==='warm'?'#ffc880':'#cfe4ff';
    for(const x of [-2.6,2.6]){ mesh(new THREE.BoxGeometry(.9,.12,.12),M(lamp,{emissive:lamp,emissiveIntensity:2}),[x,4.3,-4.4]); const h=glow(lamp,2.6,.35); h.position.set(x,4.3,-4.2); scene.add(h); } }
  const prop=(type,x,z,sc=1,ry=0)=>{ const o=object(type,sb.assets); o.position.set(x,0,z); o.scale.setScalar(sc); o.rotation.y=ry; scene.add(o); return o; };
  const many=(n,f)=>{ for(let i=0;i<n;i++) f(i); };
  switch(s.environment){
    case 'prison_cell': mesh(new THREE.BoxGeometry(1.2,1,.1),M('#7088b0',{emissive:'#304870'}),[2,4,-4.4]); many(5,i=>mesh(new THREE.BoxGeometry(.07,1,.07),'#222222',[1.55+i*.22,4,-4.3])); break;
    case 'corridor': many(4,i=>{ for(const x of [-4.6,4.6]) prop('door',x,-3+i*2.6,1,x<0?1.57:-1.57); }); break;
    case 'prison_yard': prop('fence',-3,-6); prop('fence',3,-6); prop('watchtower',5,-8); break;
    case 'city_street': many(16,i=>prop('building',(i%2?1:-1)*(3.6+rnd()*3),2-i*1.5,.8+rnd()*.9)); many(12,i=>mesh(new THREE.BoxGeometry(.15,.02,1),'#d8c860',[0,.01,6-i*2])); for(const x of [-2.8,2.8]) prop('lamp',x,-4,1.4); break;
    case 'forest': many(60,i=>prop('tree',(i%2?1:-1)*(3+rnd()*7),2-rnd()*16,.8+rnd()*.9)); break;
    case 'desert': many(28,()=>prop('rock',rnd()*18-9,-3-rnd()*14,.5+rnd())); break;
    case 'battlefield': many(10,i=>prop(i%3?'rock':'crate',rnd()*16-8,-3-rnd()*10,.5+rnd()*.6,rnd()*3)); break;
    case 'room': prop('bookshelf',-3.2,-4.1); prop('lamp',3.4,-3.4); mesh(new THREE.BoxGeometry(2,1.5,.08),'#2a2018',[1.4,3.2,-4.4]); mesh(new THREE.BoxGeometry(1.75,1.25,.1),M('#5a80a8',{emissive:'#182838'}),[1.4,3.2,-4.38]); break;
    case 'operating_room': prop('monitor',-3.6,-3.6); prop('instruments',3.2,-3); break;
    case 'mountains': many(6,i=>prop('mountain',-15+i*6+rnd()*2,-15-rnd()*8,1+rnd())); break;
    case 'lab': prop('computer',-3.4,-3.6); prop('bookshelf',3.4,-4); break;
    case 'ocean': { const g=new THREE.PlaneGeometry(80,80,50,50); g.rotateX(-Math.PI/2); const m=mesh(g,M('#1c4a6a'),[0,.3,0]); const p=g.attributes.position;
      updates.push((u,t)=>{ for(let i=0;i<p.count;i++) p.setY(i,Math.sin(p.getX(i)*1.3+t*1.8)*.1+Math.cos(p.getZ(i)+t)*.1); p.needsUpdate=true; }); break; }
    case 'body_interior': { const cells=[]; many(70,()=>{ const c=mesh(new THREE.TorusGeometry(.2+rnd()*.18,.14,12,24),M('#c02430',{flatShading:false,roughness:.4,emissive:'#300408'}),[rnd()*14-7,rnd()*9-1,-3-rnd()*9],[rnd()*3,rnd()*3,0]); cells.push(c); });
      updates.push((u,t)=>cells.forEach((c,i)=>{ c.rotation.x=t*.4+i; c.position.x=((i*1.7+t*.5)%14)-7; })); break; }
  }
  if(['space','ocean','prison_yard'].includes(s.environment) && s.lighting!=='day'){ const p=[]; many(500,()=>p.push(rnd()*70-35,rnd()*(s.environment==='space'?60:25)-(s.environment==='space'?25:-3),-18-rnd()*15));
    const g=new THREE.BufferGeometry(); g.setAttribute('position',new THREE.Float32BufferAttribute(p,3)); scene.add(new THREE.Points(g,new THREE.PointsMaterial({color:'#ffffff',size:2,sizeAttenuation:false,fog:false}))); }

  const sized=(name,h)=>{ const o=object(name,sb.assets), size=new THREE.Box3().setFromObject(o).getSize(new THREE.Vector3());
    o.scale.setScalar(h/Math.max(size.y,Math.max(size.x,size.z)*.6,.01)); return o; };
  // landmarks and scattered detail designed for this topic
  (s.landmarks||[]).forEach((l,i)=>{ const o=sized(l.name,wall?Math.min(l.height,3.2):l.height), n=s.landmarks.length;
    const x=wall?(i-(n-1)/2)*2.4:(i-(n-1)/2)*4.6+(rnd()-.5)*1.5, z=wall?-3.7:-8.5-rnd()*3-(n===1?0:i%2*2); o.position.set(x,0,z); o.rotation.y=(rnd()-.5)*.5; scene.add(o); });
  if(s.clutter) many(wall?8:34,()=>{ const o=sized(s.clutter,.25+rnd()*.45), x=wall?rnd()*8-4:rnd()*22-11, z=wall?-3.8+rnd()*1.5:-3-rnd()*13; o.position.set(x,0,z); o.rotation.y=rnd()*6.28; scene.add(o); });

  const focus={};
  const used={}, place=slot=>{ const n=used[slot]=(used[slot]||0)+1, [x,z]=SLOT[slot]; return [x+(n-1)*1.0*(x>0?-1:1), z-(n-1)*.5]; };
  const pitch=custom&&s.ground==='pitch';
  if(pitch){ const line=(w,d,x,z)=>mesh(new THREE.BoxGeometry(w,.02,d),'#f4f4f4',[x,.015,z]);
    for(const x of [-4.6,4.6]) line(.08,16,x,-2); for(const z of [-10,-2,6]) line(9.2,.08,0,z);
    mesh(new THREE.TorusGeometry(1.5,.04,4,64),'#f4f4f4',[0,.02,-2],[Math.PI/2,0,0]);
    for(const [z,d] of [[-10,1],[6,-1]]){ line(4.6,.08,0,z+d*2.2); for(const x of [-2.3,2.3]) line(.08,2.2,x,z+d*1.1);
      for(const x of [-1.4,1.4]) mesh(new THREE.BoxGeometry(.12,1.6,.12),'#ffffff',[x,.8,z]); mesh(new THREE.BoxGeometry(2.92,.12,.12),'#ffffff',[0,1.6,z]); } }
  // positions for n things arranged around a slot; kept inside the walls indoors
  const spread=(layout,n,slot,gap)=>{ const [sx,sz]=SLOT[slot], out=[], per=Math.ceil(Math.sqrt(n));
    for(let i=0;i<n;i++){ let x=sx,z=sz;
      if(layout==='row'||layout==='line') x+=(i-(n-1)/2)*gap;
      else if(layout==='rows'){ x=(i%2?1:-1)*(1.3+gap*.35); z=-.6-Math.floor(i/2)*1.3; }
      else if(layout==='grid'||layout==='group'){ x+=(i%per-(per-1)/2)*gap; z-=Math.floor(i/per)*gap; }
      else if(layout==='circle'){ const a=i/n*Math.PI*2, R=Math.max(1.8,n*gap/6); x=Math.cos(a)*R; z=-1.5+Math.sin(a)*R; }
      else if(layout==='scatter'){ x=rnd()*8-4; z=1.5-rnd()*6; }
      else x+=i*gap;
      if(wall){ x=Math.max(-4.1,Math.min(4.1,x)); z=Math.max(-3.9,z); } out.push([x,z]); }
    return out; };
  for(const pr of s.props||[]){ const proto=sized(pr.name,pr.height), w=new THREE.Box3().setFromObject(proto).getSize(new THREE.Vector3());
    spread(pr.layout,pr.count,pr.slot,Math.max(w.x,w.z,.3)*1.15).forEach(([x,z],i)=>{ const o=i?sized(pr.name,pr.height):proto; o.position.set(x,0,z);
      if(pr.layout==='rows') o.rotation.y=x<0?.45:-.45; scene.add(o); (focus[pr.slot]??=[]).push(o); }); }
  const FORM=[[0,6.8],[-3.3,5],[-1.1,5.2],[1.1,5.2],[3.3,5],[-3.3,2.8],[-1.1,3],[1.1,3],[3.3,2.8],[-1,.9],[1,.9]];
  let team=0;
  for(const cr of s.crowds||[]){ const side=cr.layout==='formation'?(team++%2?-1:1):0;
    const spots=side?FORM.slice(0,Math.min(11,cr.count)).map(([x,z])=>[x*side,-2+z*side]):spread(cr.layout,cr.count,cr.slot,1.05);
    spots.forEach(([x,z],i)=>{ const m=person({id:cr.role+i,height:.9+rnd()*.2,build:['slim','average','broad'][rnd()*3|0],hair_style:['short','long','bun','curly','spiky'][rnd()*5|0],shirt:cr.shirt,pants:cr.pants,skin:['#e0b08a','#c68a62','#8a5a3c','#d9a47c'][i%4],hair:['#2a1a10','#101010','#6a4a20'][i%3],hat:'none'});
      m.position.set(x,0,z); m.rotation.y=side>0?Math.PI:0; scene.add(m);
      updates.push((u,t)=>m.userData.anim(cr.action,t+i*.37,u)); }); }

  const lying=s.actors.some(a=>a.action==='lie');
  for(const o of s.objects||[]){ const [x,z]=place(o.type==='bars'&&o.slot==='front'?'back':o.slot); const m=prop(o.type,x,z,o.scale); (focus[o.slot]??=[]).push(m);
    if(o.type==='spacecraft') updates.push((u,t)=>{ m.position.x=x+(u-.5)*1.5; m.position.y=Math.sin(t*1.5)*.15; });
    if(o.type==='ship') updates.push((u,t)=>{ m.position.x=x+(u-.5)*1.2; m.rotation.z=Math.sin(t)*.02; });
    if(o.type==='car') updates.push(u=>m.position.x=x+(u-.5)*3);
    if(o.type==='planet'||o.type==='ringed_planet'||o.type==='star') updates.push((u,t)=>m.rotation.y=t*.25);
    if(m.userData.spin) updates.push((u,t)=>m.userData.spin.rotation.y=t*1.2);
    if(m.userData.flames) updates.push((u,t)=>m.userData.flames.forEach((f,i)=>f.scale.y=1+.3*Math.sin(t*14+i*2)));
    if(m.userData.flag) updates.push((u,t)=>m.userData.flag.rotation.y=Math.sin(t*4)*.25);
    if(m.userData.heart) updates.push((u,t)=>m.userData.heart.scale.setScalar(1+.07*Math.pow(Math.max(0,Math.sin(t*7.4)),6))); }
  for(const a of s.actors){ const c=sb.characters.find(c=>c.id===a.id); const barrier=a.action==='climb'&&(s.objects||[]).find(o=>o.type==='fence'||o.type==='wall'); const [x,z]=a.action==='lie'?[0,0]:barrier?[SLOT[barrier.slot][0],SLOT[barrier.slot][1]+.45]:place(a.slot); const m=person(c,sb.assets); m.userData.actor=true;
    m.position.set(x,a.action==='lie'?.05:0,z); scene.add(m); (focus[a.slot]??=[]).push(m);
    if(barrier) m.userData.back=true; const moving=a.action==='walk'||a.action==='run', dir=x>0?-1:1, speed=a.action==='run'?3.2:1.6;
    updates.push((u,t)=>{ m.userData.anim(a.action,t,u); if(moving){ m.position.x=x+dir*(u-.5)*speed; m.rotation.y=dir*1.25; } else if(a.action!=='lie') m.rotation.y=m.userData.back?Math.PI:-x*.15; }); }

  const heart=(()=>{ let h; scene.traverse(o=>h??=o.userData.heart); return h; })();
  if(heart && s.effect==='bypass_graft') updates.push(graft(heart));
  if(heart && (s.effect==='blockage'||s.effect==='bypass_graft')) updates.push(blockage(heart));
  if(s.effect==='alarm'){ const l=new THREE.PointLight('#ff2010',0,30,1); l.position.set(0,4,1); scene.add(l); updates.push((u,t)=>l.intensity=30*Math.max(0,Math.sin(t*9))); }
  if(s.effect==='searchlight'){ const c=mesh(new THREE.ConeGeometry(1.4,10,12,1,true),new THREE.MeshBasicMaterial({color:'#fff2b0',transparent:true,opacity:.2,depthWrite:false}),[0,5,-2]);
    const l=new THREE.PointLight('#fff2b0',25,12,1); scene.add(l); updates.push((u,t)=>{ const x=Math.sin(t*1.4)*3; c.position.x=x/2; c.rotation.z=Math.atan(x/10); l.position.set(x,1.5,-1); }); }
  if(['rain','snow','dust'].includes(s.effect)){ const col={rain:'#90b0ff',snow:'#ffffff',dust:'#c8a878'}[s.effect], v={rain:9,snow:1.2,dust:.4}[s.effect];
    const drops=[]; many(220,()=>drops.push(mesh(new THREE.BoxGeometry(.025,s.effect==='rain'?.3:.04,.025),new THREE.MeshBasicMaterial({color:col}),[rnd()*12-6,rnd()*7,rnd()*9-5])));
    updates.push((u,t)=>drops.forEach((d,i)=>d.position.y=7-((i*.37+t*v)%7))); }
  if(s.effect==='explosion'){ const origin=new THREE.Vector3(0,1.8,-2), bits=[];
    for(let i=0;i<200;i++){ const g=glow(['#fff0a0','#ff9020','#ff3808','#ffffff'][i%4],.06+rnd()*rnd()*.45,.9); scene.add(g);
      bits.push({g,d:new THREE.Vector3(rnd()-.5,rnd()-.5,rnd()-.5).normalize().multiplyScalar(1+rnd()*7)}); }
    const flash=glow('#ffd080',1,1); flash.position.copy(origin); scene.add(flash);
    const wave=mesh(new THREE.TorusGeometry(1,.03,6,96),new THREE.MeshBasicMaterial({color:'#ffc060',transparent:true,blending:THREE.AdditiveBlending,depthWrite:false}),[0,1.8,-2],[1.3,0,0]);
    updates.push(u=>{ const k=1-Math.pow(1-u,2.5); bits.forEach(b=>{ b.g.position.copy(origin).addScaledVector(b.d,k); b.g.material.opacity=1-u*.8; });
      flash.scale.setScalar(2+9*k); flash.material.opacity=Math.max(0,1-u*1.6); wave.scale.setScalar(.5+7*k); wave.material.opacity=1-u; }); }

  // camera: frame the focus subjects, then cut to a second, tighter shot
  const people=scene.children.filter(o=>o.userData.anim);
  const tall=new Set(['surgical_lamp','iv_stand','fence','watchtower','wall','bars']);
  (s.objects||[]).forEach(o=>{ if(tall.has(o.type)) focus[o.slot]=(focus[o.slot]||[]).filter(m=>people.includes(m)); });
  let subjects=focus[s.focus]?.length?focus[s.focus]:people.length?people:Object.values(focus).flat();
  const cast=people.filter(p=>p.userData.actor); if(cast.length>1) subjects=[...new Set([...subjects,...cast])];
  if(!cast.length && people.length>3) subjects=people;
  if(lying) subjects=[...new Set([...people,...subjects])];
  updates.forEach(f=>f(.5,1)); scene.updateMatrixWorld(true);
  const measure=list=>{ const box=new THREE.Box3(); list.forEach(o=>o.traverse(c=>{ if(c.isMesh) box.expandByObject(c,false); })); if(box.isEmpty()) box.set(new THREE.Vector3(-1,0,-1),new THREE.Vector3(1,2,1)); return box; };
  const FOV=40, tan=Math.tan(THREE.MathUtils.degToRad(FOV/2)), cam=new THREE.PerspectiveCamera(FOV,aspect,.1,140);
  const frameOf=box=>{ const C=box.getCenter(new THREE.Vector3()), S=box.getSize(new THREE.Vector3());
    return {C,fit:Math.min(15,Math.max(S.y/2/tan/.6, Math.min(S.x,7)/2/(tan*aspect)/.9, 2.6)+S.z/2)}; };
  const crowd=(s.crowds||[]).reduce((n,c)=>n+c.count,0);
  if(custom&&!s.actors.length&&!focus[s.focus]?.length) subjects=scene.children.filter(o=>o.userData.anim||(o.type==='Group'&&o.position.z>-7));
  const set=custom&&(s.props||[]).length>1;
  const main=frameOf(measure(subjects)); if(set){ main.fit=Math.max(main.fit,9.5); main.C.set(0,1.3,-1.2); }
  const hero=people.find(p=>subjects.includes(p))||people[0];
  const second=hero&&!lying&&!pitch?{C:hero.getWorldPosition(new THREE.Vector3()).add(new THREE.Vector3(0,1.75,0)),fit:2.7}:{C:main.C,fit:main.fit*.68};
  const side=rnd()>.5?1:-1;
  const update=(u,t,shot,v)=>{ updates.forEach(f=>f(u,t));
    const {C,fit}=shot?second:main; const k=v*v*(3-2*v);
    let d=fit, yaw=0, h=C.y+d*.14, lx=C.x, kind=shot?'detail':s.camera;
    switch(kind){
      case 'detail': yaw=side*(.45-.25*k); d=fit*(1.05-.12*k); h=C.y+.15; break;
      case 'wide': d=fit*1.4-k*fit*.15; h=C.y+d*.22; yaw=side*.15*(1-k); break;
      case 'close': d=fit*(.86-.1*k); h=C.y+.25; break;
      case 'low': h=Math.max(.35,C.y-1); yaw=side*.3*(1-k); break;
      case 'overhead': h=C.y+d*.95; d*=.75; yaw=k*.4*side; break;
      case 'orbit': yaw=side*(-.6+k*1.1); break;
      case 'push_in': d=fit*(1.45-.55*k); break;
      case 'pull_out': d=fit*(.8+.6*k); break;
      case 'pan': lx=C.x+side*(-.8+1.6*k); break;
      default: d=fit*(1.12-.14*k); yaw=side*.12*(1-k); }
    let px=lx+Math.sin(yaw)*d, pz=C.z+Math.cos(yaw)*d; if(wall){ px=Math.max(-4.5,Math.min(4.5,px)); h=Math.min(h,6); }
    if(pitch&&crowd>10){ const wide=!shot; px=side*(wide?1.5-k:3-k); h=wide?15-2*k:6; pz=wide?13-k*2:5-k; cam.position.set(px,h,pz); cam.lookAt(0,.5,wide?-2.5:-2); return; }
    if(lying){ const a=1.05+(shot?-.25:.2)*k; px=C.x+Math.sin(a)*d*1.05; pz=C.z+Math.cos(a)*d*1.05; h=C.y+d*.55; if(wall){ px=Math.min(4.5,px); h=Math.min(h,6); } }
    if(set&&!shot&&!pitch){ h=Math.max(h,C.y+d*.3); }
    cam.position.set(px+Math.sin(t*1.3)*.025,Math.max(.3,h)+Math.sin(t*1.9)*.018,pz); cam.lookAt(lx,C.y,C.z); };
  return {scene,cam,update,box:measure(subjects),cast};
}

export function init(sb, timeline, style){
  const ps1=style==='ps1', [W,H]=ps1?[360,640]:[720,1280];
  const r=new THREE.WebGLRenderer({antialias:false,preserveDrawingBuffer:true}); r.setSize(W,H,false); r.shadowMap.enabled=!ps1; r.shadowMap.type=THREE.PCFSoftShadowMap;
  if(!ps1){ r.toneMapping=THREE.ACESFilmicToneMapping; r.toneMappingExposure=1.05; }
  const post=ps1?null:composer(r,W,H);
  const out=document.createElement('canvas'); out.width=W; out.height=H; const x=out.getContext('2d'); document.body.append(out);
  const scenes={}; const FONT=px=>`900 ${px}px Montserrat, "DejaVu Sans", sans-serif`;
  const fit=(text,px,max)=>{ x.font=FONT(px); const w=x.measureText(text).width; return w>max?px*max/w:px; };
  const word=(text,px,cx,cy,color)=>{ x.font=FONT(px); x.lineJoin='round'; x.lineWidth=px*.2; x.strokeStyle='#08080c';
    x.shadowColor='rgba(0,0,0,.6)'; x.shadowBlur=px*.25; x.shadowOffsetY=px*.08; x.strokeText(text,cx,cy); x.shadowColor='transparent'; x.fillStyle=color; x.fillText(text,cx,cy); };
  // word timings: longer words and punctuation take longer to say
  const captions=sb.scenes.map((sc,i)=>{ const T=timeline.scenes[i], words=sc.narration.split(/\s+/).filter(Boolean);
    const weight=words.map(w=>w.replace(/\W/g,'').length+2+(/[.!?]$/.test(w)?5:/[,;:]$/.test(w)?3:0)), sum=weight.reduce((a,b)=>a+b,0);
    let t=T.speech_start; const groups=[[]];
    words.forEach((w,n)=>{ const d=(T.speech_end-T.speech_start)*weight[n]/sum, g=groups.at(-1);
      if(g.length===3 || g.length>0 && (/[.!?,]$/.test(g.at(-1).w) || g.reduce((a,b)=>a+b.w.length,0)+w.length>16)) groups.push([]);
      groups.at(-1).push({w,a:t,b:t+d}); t+=d; });
    return groups; });
  // automatic shot check: brightness, contrast, subject size and framing
  const probe=document.createElement('canvas'); probe.width=72; probe.height=128; const px=probe.getContext('2d',{willReadFrequently:true});
  window.qa=i=>{ delete scenes[i]; const S=scenes[i]=buildScene(sb.scenes[i],sb,W/H), issues=[], m=[];
    for(const [shot,u,v] of [[0,.3,.5],[1,.8,.5]]){ S.update(u,timeline.scenes[i].start+1,shot,v); S.cam.clearViewOffset(); S.cam.updateMatrixWorld(true);
      if(post) post(S.scene,S.cam,0,0); else r.render(S.scene,S.cam); px.drawImage(r.domElement,0,0,72,128);
      const d=px.getImageData(0,0,72,128).data; let a=0,b=0,n=d.length/4;
      for(let j=0;j<d.length;j+=4){ const l=.299*d[j]+.587*d[j+1]+.114*d[j+2]; a+=l; b+=l*l; } a/=n;
      const sd=Math.sqrt(Math.max(0,b/n-a*a)), lo=[1e9,1e9], hi=[-1e9,-1e9];
      for(let c=0;c<8;c++){ const p=new THREE.Vector3(c&1?S.box.max.x:S.box.min.x,c&2?S.box.max.y:S.box.min.y,c&4?S.box.max.z:S.box.min.z).project(S.cam);
        [p.x,p.y].forEach((q,k)=>{ lo[k]=Math.min(lo[k],q); hi[k]=Math.max(hi[k],q); }); }
      const clip=k=>Math.max(0,Math.min(1,hi[k])-Math.max(-1,lo[k])), cover=clip(0)*clip(1)/4, seen=clip(0)*clip(1)/Math.max(1e-6,(hi[0]-lo[0])*(hi[1]-lo[1]));
      m.push({light:Math.round(a),contrast:Math.round(sd),cover:+cover.toFixed(2),seen:+seen.toFixed(2)});
      if(a<38) issues.push('dark'); if(a>215) issues.push('bright'); if(sd<16) issues.push('flat'); if(cover<.06) issues.push('tiny'); if(!shot&&seen<.45) issues.push('cropped');
      if(!shot) for(const a of S.cast){ const p=a.getWorldPosition(new THREE.Vector3()); p.y+=1; p.project(S.cam); if(Math.abs(p.x)>.88||Math.abs(p.y)>.92) issues.push('character off screen'); } }
    return {issues:[...new Set(issues)],metrics:m}; };
  window.setScene=(i,s)=>{ sb.scenes[i]=s; return window.qa(i); };
  window.frame=t=>{
    let i=timeline.scenes.findIndex(s=>t<s.end); if(i<0) i=timeline.scenes.length-1;
    const T=timeline.scenes[i], S=scenes[i]??=buildScene(sb.scenes[i],sb,W/H);
    const len=T.end-T.start, u=Math.min(1,(t-T.start)/len), shot=len>3.6&&u>.56?1:0, v=len>3.6?(shot?(u-.56)/.44:u/.56):u;
    S.update(u,t,shot,v);
    const since=t-(shot?T.start+len*.56:T.start);
    const punch=Math.max(0,1-since/.25), zoom=1+.07*punch*punch;
    S.cam.setViewOffset(W,H,(W-W/zoom)/2,(H-H/zoom)/2+H*.055,W/zoom,H/zoom);
    const flash=i>0&&!shot?Math.max(0,.45*(1-(t-T.start)/.18)):0;
    if(post) post(S.scene,S.cam,t,flash); else r.render(S.scene,S.cam);
    x.drawImage(r.domElement,0,0);
    if(ps1){ const d=x.getImageData(0,0,W,H), p=d.data, B=[0,8,2,10,12,4,14,6,3,11,1,9,15,7,13,5];
      for(let j=0;j<p.length;j+=4){ const n=j/4, b=B[(n%W)%4+4*((n/W|0)%4)]-8; for(let c=0;c<3;c++) p[j+c]=Math.round((p[j+c]+b)/16)*16; } x.putImageData(d,0,0); }
    x.textAlign='center'; x.textBaseline='middle';
    if(t<2.6 && sb.title){ const lines=['']; for(const w of sb.title.toUpperCase().split(/\s+/)){ const l=lines.at(-1); if(l && (l+' '+w).length>16) lines.push(w); else lines[lines.length-1]=l?l+' '+w:w; }
      x.globalAlpha=Math.min(1,(2.6-t)/.3); const px=Math.min(...lines.map(l=>fit(l,W*.085,W*.86)));
      lines.forEach((l,n)=>word(l,px,W/2,H*.13+n*px*1.15,'#ffffff')); x.globalAlpha=1; }
    const g=captions[i].findLast(g=>t>=g[0].a);
    if(g && t<T.speech_end+.35){ const texts=g.map(o=>o.w.toUpperCase().replace(/[.,;:]$/,''));
      const pop=1+.12*Math.max(0,1-(t-g[0].a)/.12), px=fit(texts.join(' '),W*.082,W*.86)*pop;
      x.font=FONT(px); const space=x.measureText(' ').width*1.15, widths=texts.map(s=>x.measureText(s).width);
      let cx=W/2-(widths.reduce((a,b)=>a+b,0)+space*(g.length-1))/2;
      texts.forEach((s,n)=>{ word(s,px,cx+widths[n]/2,H*.73,t>=g[n].a&&(t<g[n].b||n===g.length-1)?'#ffd81a':'#ffffff'); cx+=widths[n]+space; }); }
    x.fillStyle='#ffd81a'; x.fillRect(0,0,W*t/sb.duration,H*.005);
    return out.toDataURL('image/jpeg',.94);
  };
}
