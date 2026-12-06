import { Easing } from "remotion";

// Canvas defaults. An episode brief may override these.
export const VIDEO = {
  width: 1920,
  height: 1080,
  fps: 30,
} as const;

export const COLORS = {
  background: "#080A0F",
  charcoal: "#171D27",
  text: "#F3F4F6",
  muted: "#A1AAB8",
  accent: "#38BDF8",
  // Only for conflict, danger or negative change, and never as the sole signal.
  conflict: "#D65A56",
} as const;

// Title-safe margins, in pixels.
export const SAFE_AREA = {
  x: 96,
  y: 54,
} as const;

// Keep important elements out of this band at the bottom when subtitles
// will be added in editing (15% of the frame height).
export const SUBTITLE_ZONE_HEIGHT = 162;

export const FONT_FAMILY = {
  sans: '"Inter", "DejaVu Sans", "Helvetica Neue", Arial, sans-serif',
  mono: '"JetBrains Mono", "DejaVu Sans Mono", Menlo, monospace',
} as const;

// Font sizes in pixels at 1920x1080. `caption` is the smallest size that
// stays readable on a phone; do not go below it for captions or map labels.
export const TYPE_SIZE = {
  display: 120,
  headline: 88,
  title: 64,
  body: 44,
  label: 36,
  caption: 32,
} as const;

export const FONT_WEIGHT = {
  regular: 400,
  medium: 500,
  semibold: 600,
  bold: 700,
  heavy: 800,
} as const;

export const EASING = {
  // Elements arriving on screen.
  enter: Easing.bezier(0.16, 1, 0.3, 1),
  // Elements leaving.
  exit: Easing.bezier(0.7, 0, 0.84, 0),
  // Camera pushes, pans and other continuous moves.
  camera: Easing.bezier(0.65, 0, 0.35, 1),
} as const;

export const seconds = (s: number, fps: number = VIDEO.fps) =>
  Math.round(s * fps);
