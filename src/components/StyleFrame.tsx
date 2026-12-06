import { AbsoluteFill } from "remotion";
import {
  COLORS,
  FONT_FAMILY,
  FONT_WEIGHT,
  SAFE_AREA,
  SUBTITLE_ZONE_HEIGHT,
  TYPE_SIZE,
} from "./theme";

// Reference frame for checking the theme: palette, type scale and safe areas.
// Not part of any episode.
export const StyleFrame: React.FC = () => {
  const swatches = Object.entries(COLORS);

  return (
    <AbsoluteFill
      style={{ backgroundColor: COLORS.background, fontFamily: FONT_FAMILY.sans }}
    >
      <AbsoluteFill
        style={{
          left: SAFE_AREA.x,
          right: SAFE_AREA.x,
          top: SAFE_AREA.y,
          bottom: SAFE_AREA.y,
          width: "auto",
          height: "auto",
          border: `2px dashed ${COLORS.muted}55`,
        }}
      />
      <div
        style={{
          position: "absolute",
          left: 0,
          right: 0,
          bottom: 0,
          height: SUBTITLE_ZONE_HEIGHT,
          backgroundColor: `${COLORS.conflict}1A`,
          borderTop: `2px dashed ${COLORS.conflict}88`,
          display: "flex",
          alignItems: "center",
          justifyContent: "center",
          color: COLORS.muted,
          fontSize: TYPE_SIZE.caption,
        }}
      >
        Subtitle zone: keep important elements out
      </div>

      <div
        style={{
          position: "absolute",
          left: SAFE_AREA.x + 48,
          top: SAFE_AREA.y + 48,
          right: SAFE_AREA.x + 48,
          color: COLORS.text,
        }}
      >
        <div
          style={{
            fontFamily: FONT_FAMILY.mono,
            fontSize: TYPE_SIZE.label,
            color: COLORS.accent,
            letterSpacing: "0.08em",
          }}
        >
          CHAPTER 01 · 1914-06-28 · 43.8563° N, 18.4131° E
        </div>
        <div
          style={{
            fontSize: TYPE_SIZE.display,
            fontWeight: FONT_WEIGHT.heavy,
            lineHeight: 1.05,
            letterSpacing: "-0.02em",
            marginTop: 16,
          }}
        >
          SILOTT WORLD style frame
        </div>
        <div
          style={{
            fontSize: TYPE_SIZE.title,
            fontWeight: FONT_WEIGHT.semibold,
            marginTop: 20,
          }}
        >
          Headline 88 · Title 64 · Body 44
        </div>
        <div
          style={{
            fontSize: TYPE_SIZE.body,
            color: COLORS.muted,
            marginTop: 12,
          }}
        >
          Label 36 and caption 32 are the smallest sizes for mobile.
        </div>
        <div
          style={{
            fontSize: TYPE_SIZE.caption,
            color: COLORS.muted,
            fontStyle: "italic",
            marginTop: 8,
          }}
        >
          Illustration · reconstruction labels use the caption size.
        </div>

        <div style={{ display: "flex", gap: 24, marginTop: 56 }}>
          {swatches.map(([name, value]) => (
            <div key={name} style={{ width: 230 }}>
              <div
                style={{
                  height: 120,
                  borderRadius: 8,
                  backgroundColor: value,
                  border: `2px solid ${COLORS.muted}55`,
                }}
              />
              <div style={{ fontSize: TYPE_SIZE.caption, marginTop: 12 }}>
                {name}
              </div>
              <div
                style={{
                  fontFamily: FONT_FAMILY.mono,
                  fontSize: TYPE_SIZE.caption,
                  color: COLORS.muted,
                }}
              >
                {value}
              </div>
            </div>
          ))}
        </div>
      </div>
    </AbsoluteFill>
  );
};
