import { Composition, Folder } from "remotion";
import "./components/fonts";
import { StyleFrame } from "./components/StyleFrame";
import { VIDEO } from "./components/theme";

// Register each scene as its own composition with a stable ID (e.g. C02-S03),
// grouped in a Folder per episode.
export const RemotionRoot: React.FC = () => {
  return (
    <>
      <Folder name="System">
        <Composition
          id="System-StyleFrame"
          component={StyleFrame}
          durationInFrames={VIDEO.fps}
          fps={VIDEO.fps}
          width={VIDEO.width}
          height={VIDEO.height}
        />
      </Folder>
    </>
  );
};
