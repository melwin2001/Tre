
export type Vec3 = [number, number, number];

export interface MaterialSpec {
  roughness?: number;
  metalness?: number;
  emissive?: string;
  emissiveIntensity?: number;
  opacity?: number;
  transparent?: boolean;
  wireframe?: boolean;
}

export interface AnimationSpec {
  kind?: 'spin' | 'float' | 'pulse' | 'sway' | 'flicker' | string;
  speed?: number;
  amplitude?: number;
}

export interface PartSpec {
  name?: string;
  shape: 'box' | 'sphere' | 'cylinder' | 'cone' | 'torus' | 'capsule' | 'plane' | 'octahedron' | 'icosahedron' | string;
  position: Vec3;
  rotation?: Vec3;
  scale?: Vec3;
  color?: string;
  material?: MaterialSpec;
  animation?: AnimationSpec;
}

export interface SceneObjectSpec {
  name?: string;
  type: string;
  position: Vec3;
  rotation?: Vec3;
  scale?: Vec3;
  color?: string;
  material?: MaterialSpec;
  animation?: AnimationSpec;
  parts?: PartSpec[];
  count?: number;
  spread?: Vec3;
}

export interface CharacterDesign {
  id: string;
  name: string;
  speciesOrType?: string;
  appearance?: string;
  hairColor?: string;
  skinTone?: string;
  clothing?: string;
  palette?: {
    primary?: string;
    secondary?: string;
    accent?: string;
  };
  proportions?: {
    height?: number;
    build?: number;
  };
  personality?: string;
  abilities?: string[];
  parts?: PartSpec[];
}

export interface CharacterPlacement {
  id: string;
  position: Vec3;
  rotationY?: number;
  action?: string;
  emotion?: string;
  targetPosition?: Vec3;
}

export interface EnvironmentSpec {
  skyTop?: string;
  skyBottom?: string;
  groundColor?: string;
  groundType?: string;
  terrainHeight?: number;
  fogColor?: string;
  fogNear?: number;
  fogFar?: number;
  effects?: string[];
}

export interface LightingSpec {
  preset?: string;
  ambientColor?: string;
  ambientIntensity?: number;
  sunColor?: string;
  sunIntensity?: number;
  sunPosition?: Vec3;
  accentColor?: string;
  accentPosition?: Vec3;
  accentIntensity?: number;
}

export interface CameraSpec {
  shot?: string;
  movement?: string;
  startPosition?: Vec3;
  endPosition?: Vec3;
  lookAt?: Vec3;
  fov?: number;
}

export interface DataVizSpec {
  title?: string;
  unit?: string;
  items?: Array<{
    label: string;
    value: number;
    color?: string;
  }>;
}

export interface TimelineItem {
  year: string;
  label: string;
  description?: string;
}

export interface MapMarker {
  label: string;
  x: number;
  z: number;
  highlight?: boolean;
}

export interface SceneSpec {
  id: string;
  purpose?: string;
  narration?: string;
  caption?: string;
  visualDescription?: string;
  visualStyle?: string;
  renderer?: string;
  durationSeconds: number;
  transition?: string;
  soundEffects?: string[];
  environment?: EnvironmentSpec;
  lighting?: LightingSpec;
  camera?: CameraSpec;
  objects?: SceneObjectSpec[];
  characters?: CharacterPlacement[];
  dataViz?: DataVizSpec;
  timeline?: TimelineItem[];
  mapMarkers?: MapMarker[];
}

export interface StoryPlan {
  title: string;
  genre?: string;
  style?: string;
  hook?: string;
  colorPalette?: string[];
  characters?: CharacterDesign[];
  scenes: SceneSpec[];
}
