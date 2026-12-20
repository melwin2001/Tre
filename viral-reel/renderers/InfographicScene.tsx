import React from 'react';
import {AbsoluteFill, useCurrentFrame, useVideoConfig} from 'remotion';
import type {SceneDef, Story} from '../scene_engine/types';
import {Backdrop, FONT, Panel, fmt, clampN} from './common';

const PAL = ['#ffe135', '#59d0ff', '#ff6b6b', '#7bed9f', '#c792ea', '#ffa94d'];
const ease = (t: number) => 1 - Math.pow(1 - clampN(t, 0, 1), 3);

export const InfographicScene: React.FC<{scene: SceneDef; story: Story}> = ({scene, story}) => {
  const frame = useCurrentFrame(); const {fps} = useVideoConfig(); const t = frame / fps;
  const o = scene.overlay || {}; const items = (o.items || []).slice(0, 8); const kind = o.kind || 'bars';
  const max = Math.max(1, ...items.map((i) => i.value)); const grow = ease(t / Math.min(2.2, scene.duration * 0.6));
  const col = (i: number) => items[i]?.color || o.colors?.[i] || PAL[i % PAL.length];
  const total = items.reduce((a, b) => a + b.value, 0) || 1;
  let body: React.ReactNode = null;
  if (kind === 'counter') {
    const it = items[0] || {label: '', value: 0};
    body = (<div style={{textAlign: 'center'}}>
      <div style={{fontSize: 150, fontWeight: 900, color: '#ffe135', lineHeight: 1}}>{fmt(it.value * grow, o.format, it.unit)}</div>
      <div style={{fontSize: 54, fontWeight: 700, marginTop: 24, opacity: 0.95}}>{it.label}</div>
      {it.note && <div style={{fontSize: 36, marginTop: 20, opacity: 0.7}}>{it.note}</div>}</div>);
  } else if (kind === 'pie') {
    const R = 230, C = 2 * Math.PI * R; let acc = 0;
    body = (<div style={{display: 'flex', flexDirection: 'column', alignItems: 'center', gap: 40}}>
      <svg width={560} height={560} viewBox="-300 -300 600 600"><g transform="rotate(-90)">
        {items.map((it, i) => { const len = (it.value / total) * C * grow; const el = <circle key={i} r={R} fill="none" stroke={col(i)} strokeWidth={90} strokeDasharray={`${len} ${C}`} strokeDashoffset={-acc * grow} />; acc += (it.value / total) * C; return el; })}
      </g></svg>
      <div style={{display: 'flex', flexDirection: 'column', gap: 14, fontSize: 38, fontWeight: 700}}>{items.map((it, i) => (<div key={i}><span style={{display: 'inline-block', width: 28, height: 28, background: col(i), borderRadius: 8, marginRight: 16}} />{it.label}: {fmt(it.value, o.format, it.unit)}</div>))}</div></div>);
  } else if (kind === 'bars3d') {
    body = (<div style={{display: 'flex', alignItems: 'flex-end', justifyContent: 'center', gap: 26, height: 560, perspective: 1400}}>
      {items.map((it, i) => { const h = Math.max(30, (it.value / max) * 470 * ease(t / 1.6 - i * 0.12)); const w = Math.min(150, 760 / Math.max(1, items.length) - 20);
        return (<div key={i} style={{display: 'flex', flexDirection: 'column', alignItems: 'center', transform: 'rotateX(-14deg) rotateY(-22deg)', transformStyle: 'preserve-3d'}}>
          <div style={{fontSize: 30, fontWeight: 800, marginBottom: 36}}>{fmt(it.value * ease(t / 1.6 - i * 0.12), o.format, it.unit)}</div>
          <div style={{position: 'relative', width: w, height: h, background: `linear-gradient(90deg, ${col(i)}, ${col(i)}cc)`, borderRadius: 6, boxShadow: `${w * 0.28}px 0 0 ${col(i)}77, 0 -${w * 0.2}px 0 ${col(i)}ee`}} />
          <div style={{fontSize: 28, marginTop: 18, maxWidth: w + 40, textAlign: 'center', fontWeight: 600}}>{it.label}</div></div>); })}</div>);
  } else {
    const list = kind === 'ranking' ? [...items].sort((a, b) => b.value - a.value) : items;
    body = (<div style={{display: 'flex', flexDirection: 'column', gap: 34}}>
      {list.map((it, i) => { const k = items.indexOf(it); const a = ease(t / 1.4 - i * 0.15); return (<div key={i} style={{opacity: clampN(a * 2, 0, 1)}}>
        <div style={{display: 'flex', justifyContent: 'space-between', fontSize: 40, fontWeight: 800, marginBottom: 10}}><span>{kind === 'ranking' ? `${i + 1}. ` : ''}{it.label}</span><span>{fmt(it.value * a, o.format, it.unit)}</span></div>
        <div style={{height: 54, borderRadius: 14, background: 'rgba(255,255,255,0.12)'}}><div style={{height: '100%', width: `${(it.value / max) * 100 * a}%`, borderRadius: 14, background: col(k)}} /></div></div>); })}</div>);
  }
  return (
    <AbsoluteFill>
      <Backdrop scene={scene} story={story} />
      <AbsoluteFill style={{justifyContent: 'flex-start', padding: '0 60px', paddingTop: 360}}>
        <Panel>
          {o.title && <div style={{fontSize: 52, fontWeight: 900, marginBottom: 40, textAlign: 'center', fontFamily: FONT}}>{o.title}</div>}
          {body}
          {o.subtitle && <div style={{fontSize: 32, marginTop: 36, opacity: 0.7, textAlign: 'center'}}>{o.subtitle}</div>}
        </Panel>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};
