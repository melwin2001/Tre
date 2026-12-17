import {ThreeCanvas} from '@remotion/three';
import {AbsoluteFill, useCurrentFrame, useVideoConfig} from 'remotion';
import story from '../story.json';

type V = [number, number, number];
const Box = ({p, s, c}: {p: V; s: V; c: string}) => (
  <mesh position={p}><boxGeometry args={s} /><meshStandardMaterial color={c} /></mesh>
);
const Ball = ({p, r, c}: {p: V; r: number; c: string}) => (
  <mesh position={p}><sphereGeometry args={[r, 24, 24]} /><meshStandardMaterial color={c} /></mesh>
);

// sky, ground, decoration color
const places: Record<string, [string, string, string]> = {
  city: ['#9fd3ff', '#555a66', '#35415e'], space: ['#0b0b2a', '#8d8d99', '#ffffff'],
  ocean: ['#bfe9ff', '#1f6fb2', '#ffffff'], desert: ['#ffd9a0', '#d9a55b', '#4f8a3c'],
  forest: ['#cdeccf', '#4c7a3a', '#2f5d34'], room: ['#f3d9c4', '#8a5a3b', '#c46d5e'],
};

const Decor = ({place, c}: {place: string; c: string}) => (
  <>
    {[-3, -1.8, 1.8, 3].map((x, i) =>
      place === 'space' ? <Ball key={x} p={[x, 1 + i, -3]} r={0.08} c={c} />
      : place === 'ocean' ? <Box key={x} p={[x, -2.4, -1 - i]} s={[1, 0.15, 0.2]} c={c} />
      : <Box key={x} p={[x, -2.5 + (1 + i % 3) / 2, -3]} s={[0.8, 1 + i % 3, 0.8]} c={c} />)}
  </>
);

const Extras = ({place, frame}: {place: string; frame: number}) => (
  <>
    {place === 'space' && Array.from({length: 60}, (_, i) =>
      <Ball key={i} p={[((i * 37) % 80) / 10 - 4, ((i * 53) % 100) / 10 - 3, -4]} r={0.02 + (i % 3) * 0.01} c="#ffffff" />)}
    {['city', 'desert', 'forest', 'ocean'].includes(place) && [0, 1, 2].map((i) => (
      <group key={i} position={[((frame * 0.008 + i * 3) % 9) - 4.5, 2 + i * 0.7, -4]}>
        {[-0.4, 0, 0.4].map((x) => <Ball key={x} p={[x, x === 0 ? 0.15 : 0, 0]} r={0.35} c="#ffffff" />)}
      </group>))}
    {place === 'city' && [-3, -1.8, 1.8, 3].flatMap((x, i) => Array.from({length: 1 + i % 3}, (_, row) =>
      [-0.18, 0.18].map((dx) => <Box key={`${i}-${row}-${dx}`} p={[x + dx, -2 + row * 0.5, -2.58]} s={[0.18, 0.22, 0.04]} c="#ffe27a" />)))}
    {place === 'forest' && [-3, -1.8, 1.8, 3].map((x, i) => <Ball key={x} p={[x, -1.3 + (i % 3) / 2, -3]} r={0.7} c="#3f8f45" />)}
    {place === 'room' && <><Box p={[0, 0.8, -3.5]} s={[2.2, 1.6, 0.1]} c="#6e4a2a" /><Box p={[0, 0.8, -3.4]} s={[1.9, 1.3, 0.05]} c="#9fd3ff" /></>}
    <mesh position={[-1.2, -2.48, 1]} rotation={[-Math.PI / 2, 0, 0]}><circleGeometry args={[0.6, 32]} /><meshBasicMaterial color="#000000" transparent opacity={0.25} /></mesh>
  </>
);

const Prop = ({name, f}: {name: string; f: number}) => {
  if (name === 'rocket') return <group position={[0, Math.max(0, f - 30) * 0.08, 0]}>
    <Box p={[0, 1, 0]} s={[0.7, 1.8, 0.7]} c="#eeeeee" /><Ball p={[0, 2, 0]} r={0.36} c="#d23b2b" />
    <Ball p={[0, -0.1, 0]} r={0.25} c="#ffa126" /></group>;
  if (name === 'phone') return <><Box p={[0, 1.2, 0]} s={[1, 1.9, 0.12]} c="#111111" /><Box p={[0, 1.2, 0.08]} s={[0.85, 1.65, 0.02]} c="#59d0ff" /></>;
  if (name === 'money') return <>{Array.from({length: 8}, (_, i) =>
    <Box key={i} p={[(i % 3 - 1) * 0.4, 3 - ((f + i * 14) % 90) / 30, 0]} s={[0.5, 0.25, 0.04]} c="#3aa655" />)}</>;
  if (name === 'car') return <><Box p={[0, 0.5, 0]} s={[1.8, 0.5, 0.8]} c="#e0453a" /><Box p={[0, 0.95, 0]} s={[1, 0.45, 0.75]} c="#bfe4ff" />
    <Ball p={[-0.6, 0.25, 0.35]} r={0.25} c="#111111" /><Ball p={[0.6, 0.25, 0.35]} r={0.25} c="#111111" /></>;
  if (name === 'tree') return <><Box p={[0, 0.6, 0]} s={[0.3, 1.2, 0.3]} c="#6e4a2a" /><Ball p={[0, 1.7, 0]} r={0.8} c="#3f8f45" /></>;
  if (name === 'trophy') return <><Box p={[0, 0.2, 0]} s={[0.8, 0.4, 0.5]} c="#5b4032" /><Box p={[0, 0.7, 0]} s={[0.15, 0.6, 0.15]} c="#f2c230" /><Ball p={[0, 1.3, 0]} r={0.45} c="#f2c230" /></>;
  if (name === 'building') return <Box p={[0, 1.6, -0.5]} s={[1.3, 3.2, 0.8]} c="#7687b0" />;
  return null;
};

const Man = ({action, f}: {action: string; f: number}) => {
  const x = action === 'walk' ? -2 + Math.min(f / 60, 1) : -1.2;
  const y = action === 'jump' ? Math.abs(Math.sin(f / 9)) * 0.8 : 0;
  const arms = action === 'cheer' ? 2.5 + Math.sin(f / 4) * 0.2 : action === 'shock' ? 1.6 : 0.3;
  const step = action === 'walk' && f < 60 ? Math.sin(f / 4) * 0.5 : 0;
  return (
    <group position={[x, y, 1]}>
      <Box p={[0, 0.95, 0]} s={[0.55, 0.8, 0.35]} c="#2f3e75" />
      <Ball p={[0, 1.65, 0]} r={0.3} c="#f1c29a" />
      {[-0.1, 0.1].map((dx) => <Ball key={dx} p={[dx, 1.7, 0.28]} r={action === 'shock' ? 0.07 : 0.045} c="#111111" />)}
      <Box p={[0, 1.5, 0.3]} s={action === 'shock' ? [0.12, 0.14, 0.04] : [0.2, 0.04, 0.04]} c="#7a2e2e" />
      <Ball p={[0, 1.8, -0.04]} r={0.29} c="#3b2417" />
      {[-1, 1].map((s) => (
        <group key={s}>
          <group position={[s * 0.35, 1.3, 0]} rotation={[0, 0, s * arms]}><Box p={[0, -0.3, 0]} s={[0.15, 0.65, 0.15]} c="#2f3e75" /></group>
          <group position={[s * 0.16, 0.55, 0]} rotation={[s * step, 0, 0]}><Box p={[0, -0.28, 0]} s={[0.18, 0.55, 0.2]} c="#222222" /></group>
        </group>
      ))}
    </group>
  );
};

export const Short = () => {
  const frame = useCurrentFrame();
  const {width, height} = useVideoConfig();
  const scene = story.scenes[Math.min(Math.floor(frame / 90), story.scenes.length - 1)];
  const f = frame % 90;
  const [sky, ground, deco] = places[scene.place];
  const punch = Math.max(0, 1 - f / 8) * 0.18;
  const words = scene.caption.split(' ');
  const shown = Math.min(words.length, 1 + Math.floor(f / 6));
  const zoom = punch + (scene.camera === 'closeup' ? 1.25 + f * 0.001 : 1 + f * 0.0008);
  const turn = scene.camera === 'orbit' ? (f - 45) * 0.006 : 0;

  return (
    <AbsoluteFill style={{background: sky}}>
      <ThreeCanvas width={width} height={height} camera={{position: [0, 0, 12], fov: 45}}>
        <ambientLight intensity={1.4} />
        <directionalLight position={[4, 6, 8]} intensity={2} />
        <group scale={zoom} rotation={[0.1, turn, 0]}>
          <Box p={[0, -2.8, -1]} s={[12, 0.6, 8]} c={ground} />
          <Decor place={scene.place} c={deco} />
          <Extras place={scene.place} frame={frame} />
          <group position={[0, -2.5, 0]}>
            <Man action={scene.action} f={f} />
            <group position={[1, 0, 0]}><Prop name={scene.prop} f={f} /></group>
          </group>
        </group>
      </ThreeCanvas>
      <div style={{position: 'absolute', top: 260, left: 90, right: 90, textAlign: 'center', fontFamily: 'sans-serif',
        fontWeight: 900, fontSize: frame < 90 ? 100 : 72, color: 'white', WebkitTextStroke: '14px black', paintOrder: 'stroke fill'}}>
        {(frame < 90 ? words : words.slice(0, shown)).map((w, i) => (
          <span key={i} style={{color: i === shown - 1 ? '#ffe135' : 'white'}}>{w} </span>
        ))}
      </div>
      {story.compare && (scene === story.scenes[3] || scene === story.scenes[4]) && (
        <div style={{position: 'absolute', left: 70, right: 70, top: 620, padding: 40, borderRadius: 30, background: 'rgba(0,0,0,0.8)', color: 'white', fontFamily: 'sans-serif', fontWeight: 800, fontSize: 40}}>
          {[[story.compare.aName, story.compare.a, '#ffe135'], [story.compare.bName, story.compare.b, '#59d0ff']].map(([n, v, c]) => (
            <div key={String(n)} style={{marginBottom: 36}}>
              <div>{n}: {Math.round(Number(v)).toLocaleString('en-US')} km</div>
              <div style={{height: 56, marginTop: 12, background: String(c), width: `${(Number(v) / Math.max(story.compare!.a, story.compare!.b)) * Math.min(1, f / 40) * 100}%`}} />
            </div>
          ))}
        </div>
      )}
      <div style={{position: 'absolute', top: 0, left: 0, height: 14, width: `${(frame / 539) * 100}%`, background: '#ffe135'}} />
      <AbsoluteFill style={{background: 'white', opacity: frame >= 90 ? Math.max(0, 1 - f / 5) * 0.6 : 0}} />
    </AbsoluteFill>
  );
};
