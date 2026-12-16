import * as THREE from 'three';
import {RoundedBoxGeometry} from 'three/addons/geometries/RoundedBoxGeometry.js';
import {glow, surface} from './fx.js';
export const M = (color, extra={}) => new THREE.MeshStandardMaterial({color, flatShading:true, roughness:.72, metalness:.04, ...extra});
const add = (g, geo, mat, p=[0,0,0], r=[0,0,0]) => { const m = new THREE.Mesh(geo, mat.isMaterial?mat:M(mat)); m.position.set(...p); m.rotation.set(...r); m.castShadow = m.receiveShadow = true; g.add(m); return m; };
const box = (g,s,c,p,r) => add(g,new RoundedBoxGeometry(...s,2,Math.min(.06,Math.min(...s)*.3)),c,p,r);
const soft = c => M(c,{flatShading:false});
const rbox = (g,s,rad,c,p) => add(g,new RoundedBoxGeometry(...s,4,rad),soft(c),p);
const capsule = (g,rad,len,c,p) => add(g,new THREE.CapsuleGeometry(rad,len,6,12),soft(c),p);
const cyl = (g,rt,rb,h,c,p,r,n=8) => add(g,new THREE.CylinderGeometry(rt,rb,h,n),c,p,r);
const ball = (g,rad,c,p,d=1) => add(g,new THREE.IcosahedronGeometry(rad,d),c,p);
const cone = (g,rad,h,c,p,r,n=7) => add(g,new THREE.ConeGeometry(rad,h,n),c,p,r);
const tube = (g,pts,rad,c) => add(g,new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts.map(p=>new THREE.Vector3(...p))),32,rad,6),c);
const G = () => new THREE.Group();

// animal / monster / any non-human shape: designed from parts for this video
function creature(c, assets){
  const g=new THREE.Group(), body=object(c.model, assets); g.add(body);
  const size=new THREE.Box3().setFromObject(body).getSize(new THREE.Vector3());
  body.scale.setScalar(1.6*(c.height||1)/Math.max(size.y,size.x*.7,size.z*.7,.01));
  g.userData.anim=(action,t,u)=>{ const fast=action==='run', move=fast||action==='walk';
    body.position.set(0,move?Math.abs(Math.sin(t*(fast?11:6)))*.18:Math.sin(t*2)*.03,0); body.rotation.set(0,0,move?Math.sin(t*(fast?11:6))*.05:0);
    if(action==='talk') body.rotation.x=Math.sin(t*9)*.05;
    if(action==='raise_arms') body.position.y=Math.abs(Math.sin(t*5))*.35;
    if(action==='look_around') body.rotation.y=Math.sin(t*2)*.6;
    if(action==='lie'||action==='fall') body.rotation.z=Math.min(1,u*2.5)*1.45; };
  return g;
}

export function person(c, assets=[]){
  if(c.kind==='creature' && assets.some(a=>a.id===c.model)) return creature(c,assets);
  const robot=c.kind==='robot', alien=c.kind==='alien', child=c.kind==='child';
  const g=G(), body=G(); g.add(body);
  const limb=(x,y,len,rad,col,end)=>{ const j=G(); j.position.set(x,y,0); const half=len/2;
    capsule(j,rad,half-rad,col,[0,-half/2,0]); const k=G(); k.position.y=-half; j.add(k);
    capsule(k,rad*.88,half-rad,col,[0,-half/2,0]); end(k,-half); j.userData.k=k; body.add(j); return j; };
  const shoe=(k,y)=>rbox(k,[.21,.13,.32],.06,'#1b1b20',[0,y+.02,.06]);
  const hand=(k,y)=>{ add(k,new THREE.SphereGeometry(.09,12,10),soft(c.skin),[0,y-.03,0]); };
  const legL=limb(-.16,.88,.86,.11,c.pants,shoe), legR=limb(.16,.88,.86,.11,c.pants,shoe);
  rbox(body,[.62,.76,.36],.16,c.shirt,[0,1.24,0]); rbox(body,[.56,.22,.34],.09,c.pants,[0,.9,0]);
  rbox(body,[.58,.07,.37],.03,'#26262b',[0,1.0,0]);
  if(c.outfit==='dress') add(body,new THREE.CylinderGeometry(.3,.55,.62,16),soft(c.shirt),[0,.72,0]);
  if(c.outfit==='coat') rbox(body,[.68,1.0,.34],.1,c.shirt,[0,1.08,-.05]);
  if(c.outfit==='suit'){ box(body,[.16,.4,.02],'#f2f2f2',[0,1.42,.185]); box(body,[.06,.36,.02],'#a02828',[0,1.4,.2]); }
  if(c.outfit==='apron') rbox(body,[.46,.8,.03],.012,'#e8e4da',[0,1.02,.2]);
  if(c.outfit==='armor'){ rbox(body,[.68,.56,.42],.1,'#8d939c',[0,1.34,0]); for(const x of [-.38,.38]) add(body,new THREE.SphereGeometry(.15,12,8),M('#8d939c'),[x,1.55,0]); }
  if(c.stripes) for(let y=1.12;y<1.58;y+=.16) rbox(body,[.635,.06,.375],.03,'#222228',[0,y,0]);
  const armL=limb(-.4,1.52,.72,.09,c.shirt,hand), armR=limb(.4,1.52,.72,.09,c.shirt,hand);
  capsule(body,.09,.06,c.skin,[0,1.65,0]);
  const head=G(); head.position.y=1.94; body.add(head);
  rbox(head,[.46,.5,.44],.19,c.skin,[0,0,0]); const hs=robot||alien?'bald':c.hair_style||'short';
  if(hs!=='bald'){ rbox(head,[.5,.2,.48],.1,c.hair,[0,.21,-.02]); rbox(head,[.48,.34,.16],.08,c.hair,[0,.05,-.18]); }
  if(hs==='long') rbox(head,[.56,.62,.16],.08,c.hair,[0,-.17,-.2]);
  if(hs==='bun') add(head,new THREE.SphereGeometry(.14,12,10),soft(c.hair),[0,.34,-.14]);
  if(hs==='spiky') for(let i=0;i<5;i++) cone(head,.08,.22,c.hair,[-.18+i*.09,.38,0],[0,0,(2-i)*.2]);
  if(hs==='curly') for(let i=0;i<14;i++) add(head,new THREE.SphereGeometry(.11,8,6),soft(c.hair),[Math.cos(i*.9)*.2,.24+(i%3)*.05,Math.sin(i*.9)*.19-.03]);
  if(robot){ cyl(head,.02,.02,.22,'#777d86',[0,.34,0]); ball(head,.06,M('#ff5030',{emissive:'#c02000'}),[0,.48,0]); box(head,[.4,.14,.03],M('#20e0ff',{emissive:'#1080a0',transparent:true,opacity:.45}),[0,.02,.25]); }
  if(alien){ for(const x of [-.14,.14]){ cyl(head,.018,.018,.25,c.skin,[x,.35,0],[0,0,-x]); ball(head,.06,c.skin,[x*1.2,.48,0]); } }
  const eyes=[];
  for(const x of [-.1,.1]){ const e=G(); e.position.set(x,.02,.215); head.add(e); eyes.push(e);
    add(e,new THREE.SphereGeometry(.058,12,10),soft('#f6f3ee'),[0,0,0]).scale.z=.5;
    add(e,new THREE.SphereGeometry(.03,10,8),soft('#1a1410'),[0,0,.028]);
    rbox(head,[.13,.035,.04],.015,c.hair,[x,.11,.22]); }
  for(const x of [-.235,.235]) add(head,new THREE.SphereGeometry(.06,10,8),soft(c.skin),[x,0,0]);
  rbox(head,[.07,.11,.08],.03,c.skin,[0,-.05,.23]);
  const mouth=rbox(head,[.15,.035,.03],.012,'#6a2a26',[0,-.14,.212]);
  if(c.hat==='cap'){ box(head,[.5,.14,.46],c.pants,[0,.32,0]); box(head,[.4,.04,.2],'#15151a',[0,.26,.3]); }
  if(c.hat==='surgical'){ ball(head,.29,'#4a9d94',[0,.2,-.02]); box(head,[.36,.18,.06],'#9fd4d0',[0,-.12,.22]); }
  if(c.hat==='helmet') ball(head,.3,'#5b6440',[0,.18,0]);
  if(c.hat==='astronaut') add(head,new THREE.IcosahedronGeometry(.42,1),M('#bfe6ff',{transparent:true,opacity:.35}));
  if(c.hat==='hood') cone(head,.38,.55,c.shirt,[0,.3,-.06]);
  if(c.hat==='crown') cyl(head,.27,.23,.18,'#e8c23a',[0,.36,0]);
  if(c.hat==='tophat'){ cyl(head,.36,.36,.04,'#15151a',[0,.28,0]); cyl(head,.23,.23,.4,'#15151a',[0,.5,0]); }
  const spots={head:[head,[0,.38,0],.4],face:[head,[0,0,.27],.3],torso:[body,[0,1.3,.24],.35],back:[body,[0,1.25,-.34],.75],hand:[armR.userData.k,[0,-.42,.1],.6]};
  for(const a of c.accessories||[]){ if(!assets.some(x=>x.id===a.name)) continue; const [parent,pos,size]=spots[a.attach]||spots.hand;
    const o=object(a.name,assets), v=new THREE.Box3().setFromObject(o).getSize(new THREE.Vector3()), k=size/Math.max(v.x,v.y,v.z,.01);
    o.scale.setScalar(k); o.position.set(pos[0],pos[1]-(a.attach==='head'?0:v.y*k/2),pos[2]); parent.add(o); }
  const w={slim:.85,average:1,broad:1.22}[c.build]||1, h=(c.height||1)*(child?.72:1);
  body.scale.x=w; if(child) head.scale.setScalar(1.2); g.scale.setScalar(h);
  g.userData.anim=(action,t,u)=>{
    const s=Math.sin(t*(action==='run'?11:6));
    body.position.set(0,0,0); body.rotation.set(0,0,0); head.rotation.set(0,0,0);
    for(const l of [legL,legR,armL,armR]){ l.rotation.set(0,0,0); l.userData.k.rotation.set(0,0,0); }
    armL.userData.k.rotation.x=armR.userData.k.rotation.x=-.18;
    eyes.forEach(e=>e.scale.y=(t+c.id.length)%3.4<.12?.12:1);
    armL.rotation.z=-.06; armR.rotation.z=.06; body.position.y=Math.sin(t*2)*.012;
    if(action==='walk'||action==='run'){ const a=action==='run'?1.1:.6; legL.rotation.x=s*a; legR.rotation.x=-s*a; armL.rotation.x=-s*a; armR.rotation.x=s*a; body.position.y=Math.abs(s)*.06; body.rotation.x=action==='run'?.22:0; }
    if(action==='talk'){ armR.rotation.x=-.6+Math.sin(t*3)*.35; head.rotation.y=Math.sin(t*1.7)*.15; }
    if(action==='point'){ armR.rotation.x=-1.55; head.rotation.y=-.15; }
    if(action==='raise_arms'){ armL.rotation.z=-2.7+Math.sin(t*5)*.15; armR.rotation.z=2.7-Math.sin(t*5)*.15; }
    if(action==='work'){ armL.rotation.x=-1.1+Math.sin(t*7)*.25; armR.rotation.x=-1.1-Math.sin(t*7)*.25; head.rotation.x=.35; body.rotation.x=.12; }
    if(action==='sit'){ legL.rotation.x=legR.rotation.x=-1.5; body.position.y=-.3; armL.rotation.x=armR.rotation.x=-.5; }
    if(action==='crouch'){ legL.rotation.x=-1.0; legR.rotation.x=.5; body.position.y=-.4; body.rotation.x=.4; }
    if(action==='climb'){ body.position.y=u*1.4; armL.rotation.x=-2.6+s*.4; armR.rotation.x=-2.6-s*.4; legL.rotation.x=-.5-s*.5; legR.rotation.x=-.5+s*.5; }
    if(action==='fall'){ const k=Math.min(1,u*2.5); body.rotation.x=-1.5*k; body.position.y=.2*k; armL.rotation.z=-1.5*k; armR.rotation.z=1.5*k; }
    if(action==='lie'){ body.rotation.x=-Math.PI/2; body.position.set(0,1.0,1); }
    if(action==='walk'||action==='run'){ legL.userData.k.rotation.x=Math.max(0,-Math.cos(t*(action==='run'?11:6)))*1.2; legR.userData.k.rotation.x=Math.max(0,Math.cos(t*(action==='run'?11:6)))*1.2; armL.userData.k.rotation.x=armR.userData.k.rotation.x=action==='run'?-1.4:-.4; }
    if(action==='talk') armR.userData.k.rotation.x=-.9+Math.sin(t*3.7)*.3;
    if(action==='work') armL.userData.k.rotation.x=armR.userData.k.rotation.x=-.6;
    if(action==='sit') legL.userData.k.rotation.x=legR.userData.k.rotation.x=1.5;
    if(action==='crouch'){ legL.userData.k.rotation.x=1.5; legR.userData.k.rotation.x=1.1; }
    if(action==='look_around') head.rotation.y=Math.sin(t*2.2)*.9;
    mouth.scale.y=action==='talk'?1+Math.abs(Math.sin(t*13))*2.5:1;
  };
  return g;
}

export function object(type, assets){
  const g=G(); const A=assets.find(a=>a.id===type);
  if(A){ for(const p of A.parts){ const [x,y,z]=p.size;
      const geo={box:()=>new THREE.BoxGeometry(x,y,z),sphere:()=>new THREE.IcosahedronGeometry(x/2,1),cylinder:()=>new THREE.CylinderGeometry(x/2,x/2,y,8),cone:()=>new THREE.ConeGeometry(x/2,y,8),torus:()=>new THREE.TorusGeometry(x/2,Math.max(.03,y/4),6,12)}[p.shape]();
      add(g,geo,p.color,p.pos,p.rot); }
    const b=new THREE.Box3().setFromObject(g); g.children.forEach(c=>c.position.y-=b.min.y); return g; }
  const steel='#777d86', wood='#8a5a32', white='#dfe4e8';
  const B={
    bars(){ for(let x=-1.5;x<=1.5;x+=.3) cyl(g,.04,.04,3,steel,[x,1.5,0]); for(const y of [.1,1.5,2.9]) box(g,[3.1,.1,.1],steel,[0,y,0]); },
    bunk(){ for(const y of [.45,1.5]){ box(g,[1,.12,2],steel,[0,y,0]); box(g,[.9,.15,1.9],'#8b8f7a',[0,y+.13,0]); box(g,[.6,.12,.35],white,[0,y+.26,-.7]); } for(const x of [-.5,.5]) for(const z of [-1,1]) box(g,[.08,2,.08],steel,[x,1,z]); },
    toilet(){ cyl(g,.3,.2,.5,white,[0,.25,0]); box(g,[.6,.6,.2],white,[0,.6,-.3]); },
    fence(){ for(let x=-3;x<=3;x+=1.5) cyl(g,.07,.07,2.8,steel,[x,1.4,0]); for(let y=.3;y<2.6;y+=.35) box(g,[6,.03,.03],steel,[0,y,0]); for(let x=-3;x<3;x+=.35) box(g,[.025,2.4,.025],steel,[x,1.4,0]); for(let x=-3;x<3;x+=.5) add(g,new THREE.TorusGeometry(.2,.025,4,8),M(steel),[x,2.9,0],[0,1.2,0]); },
    watchtower(){ for(const x of [-.6,.6]) for(const z of [-.6,.6]) box(g,[.15,3.6,.15],wood,[x,1.8,z]); box(g,[1.8,1,1.8],'#59544a',[0,4,0]); box(g,[1.2,.4,.1],'#ffe9a0',[0,4.1,.92]); cone(g,1.6,.8,'#3a2f2a',[0,4.95,0],[0,.78,0],4); },
    door(){ box(g,[1.4,2.7,.15],'#4a5058',[0,1.35,0]); box(g,[.5,.35,.05],'#15171a',[0,2,.09]); ball(g,.08,'#d0b050',[.45,1.2,.12]); },
    heart(){ const red='#b23038'; const h=G(); h.position.y=1.5; g.add(h);
      const a=ball(h,.62,red,[-.18,0,0],2); a.scale.set(1,1.2,.85); ball(h,.5,'#a3262f',[.28,.12,0],2); cone(h,.55,.85,red,[0,-.62,0],[Math.PI,0,.25],9); ball(h,.3,'#c4525a',[-.45,.55,0]); ball(h,.27,'#8f2a44',[.45,.55,0]);
      tube(h,[[0,.5,0],[0,1.1,0],[.3,1.35,0],[.65,1.1,-.1],[.7,.3,-.4]],.17,'#c8404a'); tube(h,[[.35,.5,.1],[.45,1.2,.15],[.75,1.5,.1]],.13,'#4a5fa8'); cyl(h,.11,.11,.8,'#4a5fa8',[-.5,1,-.1]);
      tube(h,[[-.05,.6,.5],[-.1,.25,.56],[0,-.15,.56],[.1,-.6,.42]],.04,'#f0b040'); tube(h,[[-.05,.6,.5],[-.35,.35,.54],[-.55,0,.45]],.035,'#f0b040'); tube(h,[[.1,.55,.45],[.45,.3,.48],[.55,-.15,.35]],.035,'#f0b040');
      g.userData.heart=h; },
    or_table(){ box(g,[1,.15,2.4],'#5f8f9a',[0,.9,0]); cyl(g,.2,.35,.85,steel,[0,.45,0]); },
    monitor(){ cyl(g,.05,.05,1.2,steel,[0,.6,0]); box(g,[1,.7,.12],'#22262c',[0,1.5,0]); const pts=[[-.4,1.5,.08],[-.2,1.5,.08],[-.12,1.72,.08],[-.02,1.3,.08],[.08,1.5,.08],[.4,1.5,.08]]; tube(g,pts,.018,M('#40ff70',{emissive:'#20c050'})); },
    iv_stand(){ cyl(g,.03,.03,2.2,steel,[0,1.1,0]); box(g,[.5,.04,.04],steel,[0,2.2,0]); box(g,[.22,.38,.1],'#9fd0ff',[.2,1.95,0]); },
    surgical_lamp(){ cyl(g,.04,.04,1.2,steel,[0,3.7,0]); cyl(g,.5,.75,.25,white,[0,3.1,0]); cyl(g,.6,.6,.04,M('#fff8d0',{emissive:'#fff0b0'}),[0,2.97,0]); },
    instruments(){ box(g,[1.2,.08,.7],steel,[0,1,0]); cyl(g,.05,.05,1,steel,[0,.5,0]); for(let i=0;i<5;i++){ box(g,[.05,.04,.5],white,[-.45+i*.22,1.07,0]); add(g,new THREE.TorusGeometry(.06,.015,4,8),M(white),[-.45+i*.22,1.07,.28],[1.57,0,0]); } },
    planet(){ add(g,new THREE.SphereGeometry(1.1,48,32),M('#4a90e0',{map:surface('noise',[2,1]),flatShading:false}),[0,1.8,0]); const h=glow('#4aa0ff',3.6,.45); h.position.set(0,1.8,-.6); g.add(h); },
    ringed_planet(){ add(g,new THREE.SphereGeometry(1,48,32),M('#e0b070',{map:surface('wood',[1,1]),flatShading:false}),[0,1.8,0],[0,0,1.5708]);
      for(let i=0;i<4;i++) add(g,new THREE.TorusGeometry(1.4+i*.17,.05,2,96),M(['#d8c498','#a89470','#e8dcc0','#8a7860'][i],{emissive:'#201808'}),[0,1.8,0],[1.3,.2,0]); },
    black_hole(){ add(g,new THREE.IcosahedronGeometry(.8,2),new THREE.MeshBasicMaterial({color:0,fog:false}),[0,1.8,0]); const d=G(); d.position.y=1.8; d.rotation.x=.25; g.add(d);
      ['#fff0c0','#ffc050','#ff7a20','#c03a18','#701c30'].forEach((c,i)=>add(d,new THREE.TorusGeometry(1.05+i*.25,.1,4,40),new THREE.MeshBasicMaterial({color:c}),[0,0,0],[1.5708,0,0]));
      add(g,new THREE.TorusGeometry(.93,.06,4,40),new THREE.MeshBasicMaterial({color:'#ffd080'}),[0,1.8,0]); const hg=glow('#ff8020',6,.22); hg.position.set(0,1.8,-1); g.add(hg); g.userData.spin=d; },
    star(){ add(g,new THREE.SphereGeometry(1,48,32),new THREE.MeshBasicMaterial({map:surface('noise',[3,2]),color:'#ffc040',fog:false}),[0,1.8,0]);
      for(const [c,sz,o] of [['#ffd070',3.4,.9],['#ff7010',6,.4]]){ const h=glow(c,sz,o); h.position.y=1.8; g.add(h); } },
    spacecraft(){ cyl(g,.45,.45,1.8,white,[0,1.6,0],[0,0,1.5708]); cone(g,.45,.7,'#c04030',[1.25,1.6,0],[0,0,-1.5708]); for(const z of [-1,1]) box(g,[1,.05,1.3],'#2850a0',[-.2,1.6,z*1.05]); cone(g,.3,.6,M('#ffb040',{emissive:'#ff7010'}),[-1.2,1.6,0],[0,0,1.5708]); },
    ship(){ box(g,[5,.9,1.3],'#1c1c22',[0,.45,0]); cone(g,.65,1.3,'#1c1c22',[3.1,.45,0],[0,0,-1.5708],4); box(g,[5,.2,1.32],'#8a2a22',[0,.1,0]); box(g,[3.6,.5,1],white,[-.3,1.15,0]); for(let i=0;i<4;i++){ cyl(g,.2,.2,1,'#d8901c',[-1.6+i*.95,1.85,0],[0,0,.12]); cyl(g,.21,.21,.2,'#111111',[-1.66+i*.95,2.4,0],[0,0,.12]); } for(let x=-2;x<2;x+=.3) box(g,[.1,.1,.02],M('#ffe080',{emissive:'#e0a020'}),[x,.65,.66]); },
    iceberg(){ cone(g,1.6,2.8,'#d8f0fa',[0,1.2,0],[0,.4,.08],5); cone(g,1,1.7,'#b8dcee',[1.1,.7,.3],[0,1,-.15],5); },
    building(){ box(g,[2,4.5,1.5],'#7a6a62',[0,2.25,0]); for(let y=.7;y<4.2;y+=.8) for(let x=-.6;x<=.6;x+=.6) box(g,[.3,.4,.05],M('#ffdc80',{emissive:(x+y)%1.4>.5?'#b08020':'#000000'}),[x,y,.77]); },
    house(){ box(g,[2.4,1.7,1.8],'#b89a72',[0,.85,0]); cone(g,2,1.2,'#8a3a30',[0,2.3,0],[0,.785,0],4); box(g,[.5,.9,.05],wood,[0,.45,.92]); },
    tree(){ cyl(g,.15,.22,1.2,wood,[0,.6,0]); for(let i=0;i<3;i++) cone(g,.95-i*.2,1.1,'#2f6a3a',[0,1.5+i*.6,0]); },
    rock(){ ball(g,.6,'#6d6a66',[0,.3,0],0).scale.set(1.2,.7,1); },
    car(){ box(g,[2.2,.55,1.1],'#b03028',[0,.6,0]); box(g,[1.2,.5,1],'#902820',[-.15,1.1,0]); box(g,[1,.32,1.02],'#9ac8e0',[-.15,1.13,0]); for(const x of [-.7,.7]) for(const z of [-.55,.55]) cyl(g,.3,.3,.2,'#151515',[x,.3,z],[1.5708,0,0],10); },
    desk(){ box(g,[1.8,.1,.9],wood,[0,.95,0]); for(const x of [-.8,.8]) box(g,[.1,.9,.8],wood,[x,.45,0]); },
    bookshelf(){ box(g,[1.6,2.6,.4],wood,[0,1.3,0]); for(let y=.4;y<2.4;y+=.6) for(let i=0;i<8;i++) box(g,[.13,.42,.1],['#8a2a2a','#2a4a8a','#2a7a4a','#b09040'][(i+Math.round(y*5))%4],[-.63+i*.18,y,.2]); },
    computer(){ B.desk(); box(g,[.8,.55,.08],'#202228',[0,1.4,-.2]); box(g,[.7,.45,.02],M('#60b0ff',{emissive:'#2060a0'}),[0,1.4,-.15]); box(g,[.7,.04,.25],'#303238',[0,1.02,.2]); },
    chair(){ box(g,[.7,.1,.7],wood,[0,.55,0]); box(g,[.7,.8,.1],wood,[0,1,-.3]); for(const x of [-.3,.3]) for(const z of [-.3,.3]) box(g,[.08,.55,.08],wood,[x,.27,z]); },
    fire(){ for(let i=0;i<3;i++) cyl(g,.08,.08,1,wood,[0,.1,0],[0,i*2,1.5708]); g.userData.flames=[0,1,2,3].map(i=>cone(g,.25-i*.03,.8,M('#ff9020',{emissive:['#ff4000','#ff7000','#ffb000','#ff5000'][i]}),[Math.cos(i*2)*.18,.5,Math.sin(i*2)*.18])); const h=glow('#ff7010',2.4,.6); h.position.y=.6; g.add(h); },
    tent(){ cone(g,1.3,1.6,'#7a7248',[0,.8,0],[0,.785,0],4); },
    cannon(){ cyl(g,.18,.25,1.6,'#25272b',[0,.75,0],[1.35,0,0]); for(const x of [-.45,.45]) cyl(g,.45,.45,.12,wood,[x,.45,-.2],[0,0,1.5708],10); },
    flag(){ cyl(g,.04,.04,3,steel,[0,1.5,0]); g.userData.flag=box(g,[1.1,.65,.04],'#a82828',[.58,2.65,0]); },
    wall(){ for(let y=0;y<6;y++) for(let x=-3;x<3;x++) box(g,[.96,.48,.6],(x+y)%2?'#7d766c':'#8b8478',[x+(y%2)*.5,y*.5+.25,0]); },
    chest(){ box(g,[1,.6,.7],wood,[0,.3,0]); cyl(g,.35,.35,1,'#6a4020',[0,.6,0],[0,0,1.5708]); box(g,[.15,.2,.05],'#e0b840',[0,.5,.37]); },
    book(){ ['#9a2a2a','#2a5a8a','#2a7a4a'].forEach((c,i)=>{ box(g,[.9-i*.08,.16,.66],c,[i*.04,.09+i*.18,0]); box(g,[.84-i*.08,.1,.62],'#eee6d0',[.05+i*.04,.09+i*.18,.04]); }); },
    lamp(){ cyl(g,.04,.04,2,steel,[0,1,0]); cone(g,.35,.4,M('#ffe0a0',{emissive:'#c08830'}),[0,2.1,0]); },
    crate(){ box(g,[.8,.8,.8],wood,[0,.4,0]); box(g,[.84,.1,.84],'#5a3a1c',[0,.4,0]); },
    mountain(){ cone(g,3,4,'#5f6672',[0,2,0],[0,.3,0],6); cone(g,1.05,1.4,'#eef2f6',[0,3.32,0],[0,.3,0],6); },
    cloud(){ for(const [x,y,r] of [[-.7,3,.5],[0,3.2,.75],[.8,3,.55]]) ball(g,r,'#e4e8ee',[x,y,0]); },
  };
  (B[type]||B.crate)(); return g;
}

// Effects that attach to the heart (coordinates are heart-local)
export function graft(h){ const curve=new THREE.CatmullRomCurve3([[.05,1.0,.2],[-.45,.9,.6],[-.5,.2,.75],[-.15,-.25,.68],[0,-.3,.57]].map(p=>new THREE.Vector3(...p)));
  const m=new THREE.Mesh(new THREE.TubeGeometry(curve,48,.065,6),M('#40d0ff',{emissive:'#106080'})); h.add(m); return u=>m.geometry.setDrawRange(0,Math.floor(Math.min(1,u*1.3)*48)*36); }
export function blockage(h){ const m=new THREE.Mesh(new THREE.IcosahedronGeometry(.11,0),M('#ffff60',{emissive:'#a09000'})); m.position.set(-.06,.12,.6); h.add(m); return (u,t)=>m.scale.setScalar(1+.3*Math.sin(t*6)); }
