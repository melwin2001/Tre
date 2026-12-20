// Scene Description Language (SDL). The LLM invents scenes in this format; the engine builds them.
export type V3 = [number, number, number];

export interface MaterialDef {
  color?: string; roughness?: number; metalness?: number; opacity?: number;
  emissive?: string; emissive_intensity?: number; flat?: boolean; wireframe?: boolean; double_sided?: boolean;
}

export interface RepeatDef {
  count: number; layout?: 'scatter' | 'line' | 'grid' | 'ring';
  area?: [number, number]; spacing?: V3; radius?: number; seed?: number;
  scale_jitter?: [number, number]; rot_jitter_y?: boolean; color_jitter?: number; on_terrain?: boolean;
  avoid?: {center: [number, number]; radius: number};
}

export type Shape = 'group' | 'box' | 'sphere' | 'cylinder' | 'cone' | 'torus' | 'plane' | 'capsule' | 'ring' | 'lathe' | 'extrude' | 'tube' | 'ref';

export interface NodeDef {
  id?: string; shape: Shape; size?: number[]; segments?: number;
  profile?: number[][]; path?: number[][]; ref?: string;
  position?: V3; rotation?: V3; scale?: number | V3;
  material?: MaterialDef; children?: NodeDef[]; repeat?: RepeatDef;
  anim?: Record<string, string>; cast_shadow?: boolean; receive_shadow?: boolean; on_terrain?: boolean;
}

export interface TerrainDef {
  size: [number, number]; resolution?: number; seed?: number; height?: number; frequency?: number; octaves?: number;
  ridged?: boolean; island?: boolean;
  base_color?: string; low_color?: string; high_color?: string; rock_color?: string; snow_line?: number;
  flatten?: {center: [number, number]; radius: number; height: number}[];
  river?: {path: [number, number][]; width: number; depth: number};
  water_level?: number; water_color?: string; water_opacity?: number; position?: V3;
}

export interface SkyDef {
  top?: string; bottom?: string; sun?: {azimuth: number; elevation: number; color?: string; intensity?: number; size?: number};
  moon?: boolean; stars?: number; clouds?: {count: number; height: number; color?: string; opacity?: number; area?: number; speed?: number};
}
export interface FogDef {color: string; near?: number; far?: number; density?: number}

export interface LightDef {
  type: 'directional' | 'point' | 'spot' | 'ambient' | 'hemisphere';
  color?: string; ground_color?: string; intensity?: number; position?: V3; target?: V3; angle?: number; distance?: number;
  cast_shadow?: boolean; intensity_expr?: string;
}

export type EffectType = 'rain' | 'snow' | 'dust' | 'embers' | 'fire' | 'smoke' | 'fireflies' | 'leaves' | 'sparks' | 'lightning' | 'bubbles' | 'confetti';
export interface EffectDef {
  type: EffectType; position?: V3; area?: V3; count?: number; color?: string; size?: number; speed?: number;
  wind?: [number, number]; times?: number[]; light?: boolean;
}

export interface ShotDef {
  type?: string; start: number; end: number;
  from: V3; to?: V3; look_at?: V3; look_at_to?: V3; follow?: string;
  orbit?: {center: V3; radius: number; height: number; start_deg: number; end_deg: number};
  fov?: number; fov_to?: number; ease?: 'linear' | 'in' | 'out' | 'inout'; shake?: number;
}

export interface CharacterRef {
  ref: string; variant?: string; position: V3; rotation_y?: number; scale?: number;
  action?: string; actions?: {from: number; action: string}[]; emotion?: string;
  path?: number[][]; speed?: number; holding?: NodeDef; on_terrain?: boolean; speaking?: boolean;
}

export interface OverlayDef {
  kind?: string; title?: string; subtitle?: string; items?: {label: string; value: number; unit?: string; color?: string; note?: string}[];
  format?: string; events?: {when: string; title: string; detail?: string}[];
  projection?: 'globe' | 'flat'; highlight?: string[]; focus?: {lat: number; lon: number; zoom?: number}; from_focus?: {lat: number; lon: number; zoom?: number};
  markers?: {lat: number; lon: number; label?: string}[]; colors?: string[];
}

export interface SceneDef {
  id: string; purpose?: string; narration: string; caption: string; visual_description?: string;
  renderer: 'cinematic3d' | 'infographic' | 'map' | 'timeline';
  duration: number; style?: string; palette?: string[]; background?: string;
  sky?: SkyDef; fog?: FogDef; terrain?: TerrainDef; objects?: NodeDef[]; characters?: CharacterRef[];
  lights?: LightDef[]; effects?: EffectDef[]; exposure?: number;
  camera: {fov?: number; shots: ShotDef[]};
  overlay?: OverlayDef; focus?: string;
  transition?: {type: 'cut' | 'fade' | 'flash' | 'wipe' | 'zoom' | 'dip'; duration?: number};
  sfx?: {type: string; at: number; gain?: number}[]; ambience?: string;
}

export interface CharacterDef {
  id: string; name: string; role?: string; personality?: string; description?: string;
  body: {height: number; build: number; head: number; gender_expression?: 'masculine' | 'feminine' | 'neutral'};
  skin: string; eyes?: string;
  hair: {style: string; color: string};
  outfit: {top: string; bottom: string; shoes: string; style?: string; accent?: string};
  accessories?: string[];
  variants?: Record<string, Partial<CharacterDef['outfit']> & {accessories?: string[]}>;
  model_url?: string; // reserved: rigged GLB models can plug in later (see CharacterRig in CharacterBuilder.ts)
}

export interface Story {
  title: string; genre?: string; style?: string; tone?: string; logline?: string;
  video: {fps: number; width: number; height: number};
  characters: CharacterDef[]; prefabs: Record<string, NodeDef>;
  scenes: SceneDef[];
  audio?: {soundtrack?: string; narration_lengths?: Record<string, number>};
  compare?: unknown;
}
