import type {Story} from '../scene_engine/types';
export const sceneFrames = (story: Story) => {
  let start = 0;
  return story.scenes.map((s) => { const frames = Math.max(1, Math.round(s.duration * story.video.fps)); const r = {start, frames}; start += frames; return r; });
};
export const totalFrames = (story: Story) => sceneFrames(story).reduce((a, b) => a + b.frames, 0);
