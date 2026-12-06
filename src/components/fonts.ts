import { loadFont } from "@remotion/fonts";
import { staticFile } from "remotion";

// Bundled, SIL OFL 1.1 fonts (see public/fonts/fonts.csv). loadFont delays
// rendering until each face has loaded, so no frame renders with a fallback.
export const fontsLoaded = Promise.all([
  loadFont({
    family: "Inter",
    url: staticFile("fonts/inter/InterVariable.woff2"),
    weight: "100 900",
    style: "normal",
  }),
  loadFont({
    family: "Inter",
    url: staticFile("fonts/inter/InterVariable-Italic.woff2"),
    weight: "100 900",
    style: "italic",
  }),
  loadFont({
    family: "JetBrains Mono",
    url: staticFile("fonts/jetbrains-mono/JetBrainsMono-Variable.ttf"),
    weight: "100 800",
    style: "normal",
  }),
]);
