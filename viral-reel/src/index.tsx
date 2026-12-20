import {Composition, registerRoot} from 'remotion';
import {Short, story} from './Short';
import {totalFrames} from './timeline';

const Root = () => (
  <Composition id="Viral" component={Short} durationInFrames={Math.max(30, totalFrames(story))} fps={story.video.fps} width={story.video.width} height={story.video.height} />
);
registerRoot(Root);
