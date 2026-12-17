import {Composition, registerRoot} from 'remotion';
import {Short} from './Short';

const Root = () => (
  <Composition id="Viral" component={Short} durationInFrames={540} fps={30} width={1080} height={1920} />
);
registerRoot(Root);
