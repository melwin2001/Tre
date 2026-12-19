import React, {useMemo} from 'react';
import {AbsoluteFill, useCurrentFrame, useVideoConfig} from 'remotion';
import {geoGraticule10, geoMercator, geoOrthographic, geoPath, geoDistance} from 'd3-geo';
import {feature} from 'topojson-client';
import world from 'world-atlas/countries-110m.json';
import type {SceneDef, Story} from '../scene_engine/types';
import {FONT, clampN} from './common';

const ALIAS: Record<string, string> = {usa: 'united states of america', us: 'united states of america', 'united states': 'united states of america', uk: 'united kingdom', russia: 'russia',
  'south korea': 'south korea', 'czech republic': 'czechia', uae: 'united arab emirates', drc: 'dem. rep. congo', 'democratic republic of the congo': 'dem. rep. congo'};
const norm = (s: string) => { const k = s.trim().toLowerCase(); return ALIAS[k] || k; };
const ease = (t: number) => { t = clampN(t, 0, 1); return t * t * (3 - 2 * t); };
let countries: any[] | null = null;
const getCountries = () => countries || (countries = (feature(world as any, (world as any).objects.countries) as any).features);

export const MapScene: React.FC<{scene: SceneDef; story: Story}> = ({scene}) => {
  const frame = useCurrentFrame(); const {fps, width, height} = useVideoConfig();
  const o = scene.overlay || {}; const t = frame / fps; const u = ease(t / Math.max(1, scene.duration * 0.85));
  const f1 = o.focus || {lat: 20, lon: 0, zoom: 1}; const f0 = o.from_focus || {lat: f1.lat, lon: f1.lon, zoom: Math.max(0.6, (f1.zoom ?? 1) * 0.45)};
  const lat = f0.lat + (f1.lat - f0.lat) * u, lon = f0.lon + (f1.lon - f0.lon) * u, zoom = (f0.zoom ?? 1) + ((f1.zoom ?? 1) - (f0.zoom ?? 1)) * u;
  const pal = scene.palette?.length ? scene.palette : ['#0b1d3a', '#1e3a5f'];
  const hl = useMemo(() => new Set((o.highlight || []).map(norm)), [o.highlight]);
  const globe = o.projection !== 'flat'; const cx = width / 2, cy = height * 0.46;
  const proj = globe ? geoOrthographic().rotate([-lon, -lat]).translate([cx, cy]).scale(width * 0.46 * zoom).clipAngle(90)
    : geoMercator().center([lon, lat]).translate([cx, cy]).scale(width * 0.16 * zoom * 2);
  const path = geoPath(proj); const pulse = 0.65 + 0.35 * Math.sin(t * 4);
  const land = pal[2] || '#2f4f6f';
  return (
    <AbsoluteFill style={{background: `radial-gradient(circle at 50% 40%, ${pal[1] || '#1e3a5f'}, ${pal[0]})`}}>
      <svg width={width} height={height} style={{position: 'absolute'}}>
        {globe && <circle cx={cx} cy={cy} r={width * 0.46 * zoom} fill={pal[0]} stroke="rgba(255,255,255,0.35)" strokeWidth={3} />}
        <path d={path(geoGraticule10()) || ''} fill="none" stroke="rgba(255,255,255,0.12)" strokeWidth={1.5} />
        {getCountries().map((c: any, i: number) => { const on = hl.has(norm(String(c.properties?.name || '')));
          return <path key={i} d={path(c) || ''} fill={on ? `rgba(255,225,53,${pulse})` : land} stroke={on ? '#ffffff' : 'rgba(255,255,255,0.25)'} strokeWidth={on ? 4 : 1} />; })}
        {(o.markers || []).map((m, i) => { const p = proj([m.lon, m.lat]); if (!p || (globe && geoDistance([m.lon, m.lat], [lon, lat]) > Math.PI / 2 - 0.05)) return null; const r = 14 + 10 * pulse;
          return <g key={i}><circle cx={p[0]} cy={p[1]} r={r + 10} fill="rgba(255,80,80,0.3)" /><circle cx={p[0]} cy={p[1]} r={r * 0.6} fill="#ff4d4d" stroke="#fff" strokeWidth={4} />
            {m.label && <text x={p[0]} y={p[1] - 46} textAnchor="middle" fontFamily={FONT} fontWeight={800} fontSize={44} fill="#fff" stroke="#000" strokeWidth={10} paintOrder="stroke">{m.label}</text>}</g>; })}
      </svg>
      {o.title && <div style={{position: 'absolute', top: 400, left: 60, right: 60, textAlign: 'center', fontFamily: FONT, fontWeight: 900, fontSize: 44, color: '#ffe135', textShadow: '0 4px 20px #000'}}>{o.title}</div>}
    </AbsoluteFill>
  );
};
