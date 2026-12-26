import React from "react";
import {
  AbsoluteFill,
  Easing,
  Img,
  Loop,
  OffthreadVideo,
  Sequence,
  interpolate,
  spring,
  staticFile,
  useCurrentFrame,
  useVideoConfig,
} from "remotion";

/**
 * STRICT 4-COLOR CINEMA THEME ENGINE (V2.0)
 * Unifies Gen 1-4 aesthetics: Dark Editorial, High-Key Daylight Glacier,
 * Sunlit Kinfolk Daylight, and Notebook Ink-Teal Teaching.
 */
export interface CinemaPalette {
  name: string;
  mode: "dark" | "light";
  blk: string;
  blkSoft: string;
  wht: string;
  pearl: string;
  whtSoft: string;
  whtMute: string;
  blkMute: string;
  accent1Deep: string;
  accent1: string;
  accent1Hi: string;
  accent2Deep: string;
  accent2: string;
  accent2Hi: string;
  surfaceCard: string;
  surfaceBorder: string;
}

export const THEMES: Record<string, CinemaPalette> = {
  "phoenix-emerald-gold": {
    name: "phoenix-emerald-gold",
    mode: "dark",
    blk: "#050807",
    blkSoft: "#0B1210",
    wht: "#FFFFFF",
    pearl: "#F6F4EE",
    whtSoft: "rgba(255, 255, 255, 0.86)",
    whtMute: "rgba(255, 255, 255, 0.56)",
    blkMute: "rgba(5, 8, 7, 0.58)",
    accent1Deep: "#042E26",
    accent1: "#065F4C",
    accent1Hi: "#149E7C",
    accent2Deep: "#9E7C3C",
    accent2: "#D9B66B",
    accent2Hi: "#F0D79A",
    surfaceCard: "rgba(11, 18, 16, 0.86)",
    surfaceBorder: "rgba(217, 182, 107, 0.32)",
  },
  "daylight-glacier-amber": {
    name: "daylight-glacier-amber",
    mode: "light",
    blk: "#141C1E",
    blkSoft: "#1E282B",
    wht: "#FFFFFF",
    pearl: "#FAF9F5",
    whtSoft: "rgba(250, 249, 245, 0.90)",
    whtMute: "rgba(250, 249, 245, 0.68)",
    blkMute: "#5A6B70",
    accent1Deep: "#0B646E",
    accent1: "#0F7E8A",
    accent1Hi: "#199BA8",
    accent2Deep: "#A86A20",
    accent2: "#CC8229",
    accent2Hi: "#E59E3E",
    surfaceCard: "rgba(250, 249, 245, 0.90)",
    surfaceBorder: "rgba(15, 126, 138, 0.24)",
  },
  "sunlit-kinfolk": {
    name: "sunlit-kinfolk",
    mode: "light",
    blk: "#1D1C1A",
    blkSoft: "#46433E",
    wht: "#FFFFFF",
    pearl: "#FAF7F2",
    whtSoft: "rgba(250, 247, 242, 0.92)",
    whtMute: "rgba(250, 247, 242, 0.72)",
    blkMute: "#7A756C",
    accent1Deep: "#165147",
    accent1: "#1F6E61",
    accent1Hi: "#BDDCD4",
    accent2Deep: "#A63D1C",
    accent2: "#C8502A",
    accent2Hi: "#F0C6B4",
    surfaceCard: "rgba(250, 247, 242, 0.90)",
    surfaceBorder: "rgba(29, 28, 26, 0.12)",
  },
  "notebook-ink-teal": {
    name: "notebook-ink-teal",
    mode: "light",
    blk: "#1C1B19",
    blkSoft: "#3A3733",
    wht: "#FFFFFF",
    pearl: "#F5F0E6",
    whtSoft: "rgba(251, 248, 242, 0.92)",
    whtMute: "rgba(251, 248, 242, 0.72)",
    blkMute: "#6B665E",
    accent1Deep: "#155A54",
    accent1: "#1E7B72",
    accent1Hi: "#A9D3CC",
    accent2Deep: "#B8401F",
    accent2: "#D9502B",
    accent2Hi: "#F2B8A2",
    surfaceCard: "rgba(251, 248, 242, 0.94)",
    surfaceBorder: "rgba(28, 27, 25, 0.14)",
  },
};

export const PHOENIX_C4: CinemaPalette = THEMES["phoenix-emerald-gold"];
export const DAYLIGHT_C4: CinemaPalette = THEMES["daylight-glacier-amber"];
export const SUNLIT_C4: CinemaPalette = THEMES["sunlit-kinfolk"];
export const NOTEBOOK_C4: CinemaPalette = THEMES["notebook-ink-teal"];

export const FONT_SANS = '"Noto Sans CJK SC", -apple-system, BlinkMacSystemFont, sans-serif';
export const FONT_SERIF = '"Noto Serif", "Noto Sans CJK SC", Georgia, serif';
export const FONT_SONG = '"Songti SC", "STSong", "Noto Serif", "Noto Sans CJK SC", serif';
export const FONT_DISPLAY = '"Noto Serif Display", "Noto Serif", Georgia, serif';
export const FONT_MONO = '"SF Mono", ui-monospace, Menlo, monospace';

export function useCinSpring(delay = 0, damping = 22, stiffness = 110) {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  return spring({
    frame: Math.max(0, frame - delay),
    fps,
    config: { damping, stiffness, mass: 0.9 },
  });
}

/**
 * Word-Driven Motion hook: returns a 0..1 spring anchored to an exact spoken word
 * timestamp (seconds from segment start, from `align.json` / `vo-manifest.json`).
 */
export function useWordTrigger(
  wordTimeSec: number,
  leadFrames = 2,
  damping = 20,
  stiffness = 120,
): number {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const triggerFrame = Math.max(0, Math.round(wordTimeSec * fps) - leadFrames);
  if (frame < triggerFrame) return 0;
  return spring({
    frame: frame - triggerFrame,
    fps,
    config: { damping, stiffness, mass: 0.85 },
  });
}

/** Visual CJK-equivalent width calculator so mixed Chinese + English subtitles size cleanly. */
export function cjkVisualWidth(str: string): number {
  let w = 0;
  for (const ch of str) {
    w += /[\u4e00-\u9fff\u3000-\u303f\uff00-\uffef]/.test(ch) ? 1.0 : 0.54;
  }
  return w;
}

/** Merge consecutive VO tracks separated by <= mergeGapFrames into continuous speech spans. */
export function buildMergedSpeechSpans(
  tracks: Array<{ start: number; end: number }>,
  mergeGapFrames = 28,
): Array<{ start: number; end: number }> {
  const spans: Array<{ start: number; end: number }> = [];
  for (const vo of tracks) {
    const prev = spans[spans.length - 1];
    if (prev && vo.start - prev.end <= mergeGapFrames) {
      prev.end = Math.max(prev.end, vo.end);
    } else {
      spans.push({ start: vo.start, end: vo.end });
    }
  }
  return spans;
}

/** C1-continuous sinusoidal BGM ducking multiplier across merged speech spans. */
export function computeContinuousDuck(
  globalFrame: number,
  mergedSpans: Array<{ start: number; end: number }>,
  duckFloor = 0.72,
  attackFrames = 20,
  releaseFrames = 26,
): number {
  let mult = 1.0;
  for (const span of mergedSpans) {
    const pre = span.start - attackFrames;
    const post = span.end + releaseFrames;
    if (globalFrame < pre || globalFrame > post) continue;
    let m = duckFloor;
    if (globalFrame < span.start) {
      m = interpolate(globalFrame, [pre, span.start], [1.0, duckFloor], {
        easing: Easing.inOut(Easing.sin),
        extrapolateLeft: "clamp",
        extrapolateRight: "clamp",
      });
    } else if (globalFrame > span.end) {
      m = interpolate(globalFrame, [span.end, post], [duckFloor, 1.0], {
        easing: Easing.inOut(Easing.sin),
        extrapolateLeft: "clamp",
        extrapolateRight: "clamp",
      });
    }
    if (m < mult) mult = m;
  }
  return mult;
}

/** Smooth BGM silence cliff multiplier for dramatic THE STOP beats (zero 1-frame pop). */
export function computeAudioDrop(
  globalFrame: number,
  dropStart: number,
  dropEnd: number,
  fadeFrames = 8,
  floor = 0.0,
): number {
  if (globalFrame < dropStart - fadeFrames || globalFrame > dropEnd + fadeFrames) return 1.0;
  if (globalFrame < dropStart) {
    return interpolate(globalFrame, [dropStart - fadeFrames, dropStart], [1.0, floor], {
      easing: Easing.inOut(Easing.sin),
      extrapolateLeft: "clamp",
      extrapolateRight: "clamp",
    });
  }
  if (globalFrame > dropEnd) {
    return interpolate(globalFrame, [dropEnd, dropEnd + fadeFrames], [floor, 1.0], {
      easing: Easing.inOut(Easing.sin),
      extrapolateLeft: "clamp",
      extrapolateRight: "clamp",
    });
  }
  return floor;
}

/**
 * Aligns an SFX file so its acoustic peak lands exactly on `targetPeakFrame`.
 * Compensates both source peak lag (`peakOffsetFrames`) and optional measured AAC
 * encoder priming offset (`outputAudioOffsetFrames`, aligned with `rk-video` sound-design §4.6).
 */
export function sfxFrom(
  targetPeakFrame: number,
  peakOffsetFrames: number,
  outputAudioOffsetFrames = 0,
): number {
  return Math.max(0, Math.round(targetPeakFrame - peakOffsetFrames - outputAudioOffsetFrames));
}

/** Animated editorial brush-stroke underline / highlight (synced via delay or wordTimeSec). */
export const Swash: React.FC<{
  color: string;
  delay?: number;
  wordTimeSec?: number;
  height?: number;
  width?: string | number;
}> = ({ color, delay = 8, wordTimeSec, height = 10, width = "100%" }) => {
  const spDelay = useCinSpring(delay, 22, 115);
  const spWord = useWordTrigger(wordTimeSec ?? 0, 2, 22, 115);
  const p = wordTimeSec !== undefined ? spWord : spDelay;
  return (
    <span
      style={{
        display: "block",
        width,
        height,
        marginTop: -Math.round(height * 0.45),
        backgroundColor: color,
        opacity: 0.42,
        borderRadius: 4,
        transform: `scaleX(${Math.max(0, Math.min(1, p))})`,
        transformOrigin: "left center",
      }}
    />
  );
};

/**
 * Borderless theatrical movie subtitle.
 * Mobile-first default: hides tiny italic English sub on 3:4 / 9:16 unless `showEnglishSub={true}`.
 */
export const TheatricalSubtitle: React.FC<{
  zh: string;
  en?: string;
  light?: boolean;
  palette?: CinemaPalette;
  showEnglishSub?: boolean;
}> = ({ zh, en, light, palette = PHOENIX_C4, showEnglishSub }) => {
  const { width, height } = useVideoConfig();
  const isVertical = height > width;
  const isLight = light ?? palette.mode === "light";
  const renderEn = Boolean(en) && (showEnglishSub ?? !isVertical);
  const bottomPad = isVertical ? 46 : 34;
  const bandH = isVertical ? 208 : 185;
  const vw = cjkVisualWidth(zh);
  const zhSize = isVertical ? (vw > 24 ? 36 : vw > 20 ? 39 : 42) : vw > 30 ? 38 : 44;

  return (
    <div
      style={{
        position: "absolute",
        left: 0,
        right: 0,
        bottom: 0,
        height: bandH,
        display: "flex",
        flexDirection: "column",
        alignItems: "center",
        justifyContent: "flex-end",
        paddingBottom: bottomPad,
        background: isLight
          ? `linear-gradient(to top, ${palette.pearl}F2 0%, ${palette.pearl}A8 54%, transparent 100%)`
          : "linear-gradient(to top, rgba(5,8,7,0.88) 0%, rgba(5,8,7,0.40) 54%, transparent 100%)",
        pointerEvents: "none",
        zIndex: 80,
      }}
    >
      <div
        style={{
          maxWidth: isVertical ? width - 92 : 1680,
          padding: "0 44px",
          fontFamily: FONT_SANS,
          fontSize: zhSize,
          fontWeight: 700,
          letterSpacing: 1.0,
          color: isLight ? palette.blk : palette.wht,
          textShadow: isLight
            ? `0 1px 12px ${palette.pearl}`
            : "0 2px 14px rgba(0,0,0,0.95), 0 0 4px rgba(0,0,0,0.85)",
          textAlign: "center",
          lineHeight: 1.32,
          whiteSpace: isVertical ? "normal" : "nowrap",
        }}
      >
        {zh}
      </div>
      {renderEn ? (
        <div
          style={{
            marginTop: 5,
            maxWidth: isVertical ? width - 110 : 1600,
            padding: "0 44px",
            fontFamily: FONT_SERIF,
            fontStyle: "italic",
            fontSize: isVertical ? 18 : 20,
            letterSpacing: 0.4,
            color: isLight ? palette.accent1 : palette.accent2Hi,
            opacity: 0.88,
            textShadow: isLight ? "none" : "0 1px 10px rgba(0,0,0,0.95)",
            textAlign: "center",
            lineHeight: 1.24,
            whiteSpace: isVertical ? "normal" : "nowrap",
          }}
        >
          {en}
        </div>
      ) : null}
    </div>
  );
};

export type ShotOverlayMode =
  | "pure"
  | "upper-left"
  | "lower-left"
  | "center"
  | "stat"
  | "metric-anchor"
  | "split-pair"
  | "pain-to-cure";

export type DollyMode = "in" | "out" | "pan-r" | "pan-l" | "dive" | "rewind";

export interface CinemaShotSpec {
  at: number;
  video?: string;
  brandImage?: string;
  kinetic?: "black" | "white" | "brand" | "daylight";
  videoStart?: number;
  veil?: number;
  mode?: ShotOverlayMode;
  title?: string;
  sub?: string;
  tag?: string;
  keywords?: string[];
  accent?: "accent1" | "accent2";
  dolly?: DollyMode;
  forceLoop?: boolean;
  customOverlay?: React.ReactNode;
}

export const SafeCinemaVideo: React.FC<{
  video: string;
  clipFramesMap: Record<string, number>;
  shotDuration: number;
  startFrom?: number;
  forceLoop?: boolean;
  opacity?: number;
}> = ({ video, clipFramesMap, shotDuration, startFrom = 0, forceLoop = false, opacity = 1 }) => {
  const maxSrc = clipFramesMap[video] ?? 240;
  const vStart = Math.min(startFrom, Math.max(0, maxSrc - 72));
  const avail = Math.max(72, maxSrc - vStart - 16);
  const needsLoop = forceLoop || shotDuration > avail * 1.25;

  if (needsLoop) {
    return (
      <Loop durationInFrames={avail}>
        <OffthreadVideo
          src={staticFile(`videos/${video}`)}
          muted
          startFrom={vStart}
          playbackRate={1}
          style={{ width: "100%", height: "100%", objectFit: "cover", opacity }}
        />
      </Loop>
    );
  }

  const effectiveRate =
    shotDuration > avail ? Math.max(0.75, Math.round((avail / Math.max(1, shotDuration)) * 1000) / 1000) : 1;

  return (
    <OffthreadVideo
      src={staticFile(`videos/${video}`)}
      muted
      startFrom={vStart}
      playbackRate={effectiveRate}
      style={{ width: "100%", height: "100%", objectFit: "cover", opacity }}
    />
  );
};

const SingleCinemaShot: React.FC<{
  spec: CinemaShotSpec;
  duration: number;
  clipFramesMap: Record<string, number>;
  palette: CinemaPalette;
  isFirst?: boolean;
  isLast?: boolean;
  fade?: number;
}> = ({ spec, duration, clipFramesMap, palette, isFirst = false, isLast = false, fade = 10 }) => {
  const frame = useCurrentFrame();
  const { width, height } = useVideoConfig();
  const isVertical = height > width;
  const topSafe = isVertical ? Math.round(height * 0.078) : 78;
  const bottomSafe = isVertical ? 212 : 186;
  const prog = frame / Math.max(1, duration);

  const fIn = isFirst
    ? 1
    : interpolate(frame, [0, fade], [0, 1], {
        easing: Easing.inOut(Easing.sin),
        extrapolateLeft: "clamp",
        extrapolateRight: "clamp",
      });
  const fOut = isLast
    ? interpolate(frame, [Math.max(fade, duration - fade), duration], [1, 0], {
        easing: Easing.inOut(Easing.sin),
        extrapolateLeft: "clamp",
        extrapolateRight: "clamp",
      })
    : 1;
  const opacity = Math.min(fIn, fOut);

  const dolly = spec.dolly ?? "in";
  const camScale =
    dolly === "in"
      ? interpolate(prog, [0, 1], [1.0, 1.065])
      : dolly === "dive"
        ? interpolate(prog, [0, 1], [1.0, 1.12])
        : dolly === "out" || dolly === "rewind"
          ? interpolate(prog, [0, 1], [1.08, 1.0])
          : 1.05;
  const camX =
    dolly === "pan-r"
      ? interpolate(prog, [0, 1], [-22, 22])
      : dolly === "pan-l"
        ? interpolate(prog, [0, 1], [22, -22])
        : 0;

  const spTitle = useCinSpring(4, 22, 108);
  const spSub = useCinSpring(12, 22, 100);
  const rTitle = isFirst ? 1 : spTitle;
  const rSub = isFirst ? 1 : spSub;

  const isLightTheme = palette.mode === "light";
  const isLightBg = spec.kinetic === "white" || spec.kinetic === "daylight" || (isLightTheme && spec.kinetic !== "black");
  const accentCol =
    spec.accent === "accent1"
      ? isLightBg
        ? palette.accent1
        : palette.accent1Hi
      : isLightBg
        ? palette.accent2
        : palette.accent2Hi;
  const fgCol = isLightBg ? palette.blk : palette.wht;
  const subCol = isLightBg ? palette.blkMute : palette.whtSoft;
  const mode = spec.mode ?? (spec.title ? "upper-left" : "pure");
  const veil = spec.veil ?? (mode === "pure" ? 0.14 : mode === "upper-left" ? 0.30 : 0.42);
  const lightSweepX = interpolate(prog, [0, 1], [-380, width + 360]);
  const kinScale = interpolate(prog, [0, 1], [0.99, 1.038]);

  const rotY = interpolate(prog, [0, 1], [-2.0, 2.0]);
  const rotX = interpolate(prog, [0, 1], [0.9, -0.7]);
  const zPush = interpolate(prog, [0, 1], [0, 52]);

  return (
    <AbsoluteFill style={{ opacity, backgroundColor: isLightBg ? palette.pearl : palette.blk, overflow: "hidden" }}>
      {spec.video ? (
        <AbsoluteFill style={{ transform: `translate3d(${camX}px, 0, 0) scale(${camScale})`, transformOrigin: "center center" }}>
          <SafeCinemaVideo
            video={spec.video}
            clipFramesMap={clipFramesMap}
            shotDuration={duration}
            startFrom={spec.videoStart ?? 0}
            forceLoop={spec.forceLoop}
          />
        </AbsoluteFill>
      ) : spec.brandImage ? (
        <AbsoluteFill style={{ perspective: 1300, overflow: "hidden" }}>
          <div
            style={{
              position: "absolute",
              inset: -52,
              transform: `translateZ(${zPush}px) rotateY(${rotY}deg) rotateX(${rotX}deg) scale(${camScale + 0.04})`,
              transformOrigin: "center center",
            }}
          >
            <Img src={staticFile(`images/${spec.brandImage}`)} style={{ width: "100%", height: "100%", objectFit: "cover" }} />
          </div>
          <div
            style={{
              position: "absolute",
              top: -260,
              left: lightSweepX,
              width: 420,
              height: height + 540,
              background: "linear-gradient(90deg, transparent, rgba(217,182,107,0.12) 50%, transparent)",
              transform: "rotate(-16deg)",
              pointerEvents: "none",
            }}
          />
        </AbsoluteFill>
      ) : (
        <AbsoluteFill
          style={{
            background: isLightBg
              ? `radial-gradient(ellipse 92% 82% at ${44 + prog * 14}% 46%, ${palette.wht} 0%, ${palette.pearl} 72%, ${palette.pearl} 100%)`
              : spec.kinetic === "brand"
                ? `radial-gradient(ellipse 85% 80% at ${52 - prog * 12}% 48%, ${palette.accent1} 0%, ${palette.accent1Deep} 58%, ${palette.blk} 100%)`
                : `radial-gradient(ellipse 82% 76% at ${48 + prog * 10}% 46%, ${palette.blkSoft} 0%, ${palette.blk} 76%)`,
          }}
        >
          <div
            style={{
              position: "absolute",
              top: -280,
              left: lightSweepX,
              width: 480,
              height: height + 560,
              background: isLightBg
                ? "linear-gradient(90deg, transparent, rgba(255,255,255,0.28) 50%, transparent)"
                : "linear-gradient(90deg, transparent, rgba(217,182,107,0.09) 50%, transparent)",
              transform: "rotate(-14deg)",
              pointerEvents: "none",
            }}
          />
        </AbsoluteFill>
      )}

      {/* Adaptive veil: daylight frosted alabaster scrim for light themes vs obsidian vignette for dark themes */}
      {(spec.video || spec.brandImage) && (
        <AbsoluteFill
          style={{
            background: isLightTheme
              ? mode === "upper-left"
                ? `linear-gradient(155deg, ${palette.pearl}D9 0%, ${palette.pearl}55 44%, transparent 78%)`
                : `linear-gradient(180deg, ${palette.pearl}78 0%, ${palette.pearl}28 50%, ${palette.pearl}A8 100%)`
              : mode === "upper-left"
                ? `linear-gradient(155deg, rgba(5,8,7,${Math.min(0.84, veil + 0.36)}) 0%, rgba(5,8,7,${veil}) 46%, rgba(5,8,7,0.12) 100%)`
                : `radial-gradient(ellipse 92% 88% at 50% 46%, rgba(5,8,7,${Math.max(0.1, veil - 0.14)}) 0%, rgba(5,8,7,${veil}) 65%, rgba(5,8,7,${Math.min(0.88, veil + 0.3)}) 100%)`,
            pointerEvents: "none",
          }}
        />
      )}

      {spec.customOverlay}

      {/* F-Pattern Upper-Left Default Title (releases visual subject + bottom subtitle zone) */}
      {mode === "upper-left" && spec.title && (
        <div
          style={{
            position: "absolute",
            left: isVertical ? 68 : 104,
            right: isVertical ? 68 : undefined,
            top: topSafe,
            maxWidth: isVertical ? undefined : 1080,
            opacity: rTitle,
            transform: `translateY(${(1 - rTitle) * 14}px)`,
          }}
        >
          {spec.tag && (
            <div style={{ display: "flex", alignItems: "center", gap: 12, marginBottom: 12 }}>
              <span style={{ width: 32, height: 2, backgroundColor: accentCol, display: "inline-block" }} />
              <span style={{ fontFamily: FONT_DISPLAY, fontSize: 18, fontWeight: 700, letterSpacing: 4, color: accentCol, textTransform: "uppercase" }}>
                {spec.tag}
              </span>
            </div>
          )}
          <div
            style={{
              fontFamily: isLightTheme ? FONT_SONG : FONT_SANS,
              fontSize: isVertical ? 62 : spec.title.length > 14 ? 58 : 72,
              fontWeight: 900,
              letterSpacing: 1.2,
              color: fgCol,
              lineHeight: 1.18,
              textShadow: isLightBg ? `0 2px 18px ${palette.pearl}` : "0 6px 34px rgba(0,0,0,0.88)",
            }}
          >
            {spec.title}
          </div>
          {spec.sub && (
            <div style={{ marginTop: 12, fontFamily: FONT_SANS, fontSize: isVertical ? 28 : 26, fontWeight: 500, color: subCol, opacity: rSub }}>
              {spec.sub}
            </div>
          )}
        </div>
      )}

      {/* Glassmorphic / Editorial Metric Anchor */}
      {mode === "metric-anchor" && spec.title && (
        <div
          style={{
            position: "absolute",
            left: isVertical ? 68 : 104,
            top: topSafe,
            padding: "26px 34px",
            borderRadius: 14,
            backgroundColor: palette.surfaceCard,
            border: `1.5px solid ${palette.surfaceBorder}`,
            backdropFilter: "blur(12px)",
            maxWidth: isVertical ? width - 136 : 760,
            opacity: rTitle,
            transform: `translateY(${(1 - rTitle) * 16}px)`,
          }}
        >
          {spec.tag && (
            <div style={{ fontFamily: FONT_MONO, fontSize: 16, fontWeight: 700, letterSpacing: 2.5, color: accentCol, marginBottom: 8 }}>
              {spec.tag}
            </div>
          )}
          <div style={{ fontFamily: FONT_DISPLAY, fontSize: isVertical ? 74 : 84, fontWeight: 900, color: fgCol, lineHeight: 1.05 }}>
            {spec.title}
          </div>
          {spec.sub && (
            <div style={{ marginTop: 10, fontFamily: FONT_SANS, fontSize: 24, fontWeight: 600, color: subCol, lineHeight: 1.4, opacity: rSub }}>
              {spec.sub}
            </div>
          )}
        </div>
      )}

      {/* Bounded optical-center safe stage */}
      {mode === "center" && spec.title && (
        <div
          style={{
            position: "absolute",
            top: topSafe,
            bottom: bottomSafe,
            left: isVertical ? 64 : 130,
            right: isVertical ? 64 : 130,
            display: "flex",
            flexDirection: "column",
            alignItems: "center",
            justifyContent: "center",
            transform: `scale(${spec.kinetic ? kinScale : 1})`,
          }}
        >
          {spec.tag && (
            <div style={{ fontFamily: FONT_DISPLAY, fontSize: 18, fontWeight: 700, letterSpacing: 5, color: accentCol, textTransform: "uppercase", marginBottom: 20, opacity: rTitle }}>
              {spec.tag}
            </div>
          )}
          <div
            style={{
              fontFamily: isLightTheme ? FONT_SONG : FONT_SANS,
              fontSize: isVertical ? 70 : spec.title.length > 15 ? 64 : 86,
              fontWeight: 900,
              letterSpacing: 2,
              color: fgCol,
              textAlign: "center",
              lineHeight: 1.18,
              textShadow: isLightBg ? "none" : "0 8px 42px rgba(0,0,0,0.78)",
              opacity: rTitle,
              transform: `translateY(${(1 - rTitle) * 18}px)`,
            }}
          >
            {spec.title}
          </div>
          <div style={{ width: interpolate(rTitle, [0, 1], [0, 116]), height: 2, backgroundColor: accentCol, marginTop: 24, marginBottom: spec.sub || spec.keywords ? 22 : 0 }} />
          {spec.sub && (
            <div style={{ fontFamily: FONT_SANS, fontSize: isVertical ? 32 : 30, fontWeight: 600, letterSpacing: 1.1, color: subCol, textAlign: "center", lineHeight: 1.42, opacity: rSub }}>
              {spec.sub}
            </div>
          )}
          {spec.keywords && spec.keywords.length > 0 && (
            <div style={{ display: "flex", flexWrap: "wrap", alignItems: "center", justifyContent: "center", gap: 28, marginTop: 26, opacity: rSub }}>
              {spec.keywords.map((kw, idx) => (
                <div key={idx} style={{ display: "flex", alignItems: "center", gap: 14, fontFamily: FONT_SANS, fontSize: 28, fontWeight: 700, color: idx % 2 === 0 ? fgCol : accentCol }}>
                  {idx > 0 && <span style={{ color: accentCol, opacity: 0.55, fontSize: 18 }}>·</span>}
                  <span>{kw}</span>
                </div>
              ))}
            </div>
          )}
        </div>
      )}

      {mode === "stat" && spec.title && (
        <div
          style={{
            position: "absolute",
            top: topSafe,
            bottom: bottomSafe,
            left: isVertical ? 64 : 120,
            right: isVertical ? 64 : 120,
            display: "flex",
            flexDirection: "column",
            alignItems: "center",
            justifyContent: "center",
            transform: `scale(${spec.kinetic ? kinScale : 1})`,
          }}
        >
          {spec.tag && (
            <div style={{ fontFamily: FONT_DISPLAY, fontSize: 18, fontWeight: 700, letterSpacing: 5, color: subCol, marginBottom: 14, opacity: rTitle }}>
              {spec.tag}
            </div>
          )}
          <div
            style={{
              fontFamily: FONT_DISPLAY,
              fontSize: isVertical ? 124 : spec.title.length > 8 ? 112 : 148,
              fontWeight: 900,
              color: accentCol,
              lineHeight: 1.0,
              textShadow: isLightBg ? "none" : "0 12px 54px rgba(0,0,0,0.82)",
              opacity: rTitle,
              transform: `scale(${0.92 + rTitle * 0.08})`,
            }}
          >
            {spec.title}
          </div>
          {spec.sub && (
            <div style={{ marginTop: 22, fontFamily: FONT_SANS, fontSize: 34, fontWeight: 700, color: fgCol, textAlign: "center", opacity: rSub }}>
              {spec.sub}
            </div>
          )}
        </div>
      )}

      {mode === "lower-left" && spec.title && (
        <div
          style={{
            position: "absolute",
            left: isVertical ? 72 : 112,
            right: isVertical ? 72 : undefined,
            bottom: bottomSafe + 22,
            maxWidth: isVertical ? undefined : 1180,
            opacity: rTitle,
            transform: `translateY(${(1 - rTitle) * 18}px)`,
          }}
        >
          {spec.tag && (
            <div style={{ display: "flex", alignItems: "center", gap: 14, marginBottom: 14 }}>
              <span style={{ width: 34, height: 2, backgroundColor: accentCol, display: "inline-block" }} />
              <span style={{ fontFamily: FONT_DISPLAY, fontSize: 18, fontWeight: 700, letterSpacing: 4, color: accentCol, textTransform: "uppercase" }}>
                {spec.tag}
              </span>
            </div>
          )}
          <div style={{ fontFamily: FONT_SANS, fontSize: isVertical ? 60 : 72, fontWeight: 900, color: fgCol, lineHeight: 1.15 }}>
            {spec.title}
          </div>
          {spec.sub && (
            <div style={{ marginTop: 14, fontFamily: FONT_SANS, fontSize: 27, fontWeight: 500, color: subCol, opacity: rSub }}>
              {spec.sub}
            </div>
          )}
        </div>
      )}

      {(mode === "split-pair" || mode === "pain-to-cure") && spec.title && (
        <div
          style={{
            position: "absolute",
            top: topSafe,
            bottom: bottomSafe,
            left: isVertical ? 72 : 136,
            right: isVertical ? 72 : 136,
            display: "flex",
            flexDirection: isVertical ? "column" : "row",
            alignItems: "center",
            justifyContent: isVertical ? "space-evenly" : "space-between",
          }}
        >
          <div style={{ flex: isVertical ? undefined : 1, textAlign: isVertical ? "center" : "right", opacity: rTitle }}>
            {spec.tag && (
              <div style={{ fontFamily: FONT_DISPLAY, fontSize: 18, letterSpacing: 4, color: subCol, marginBottom: 14 }}>
                {spec.tag}
              </div>
            )}
            <div style={{ fontFamily: FONT_SANS, fontSize: isVertical ? 58 : 64, fontWeight: 900, color: fgCol, lineHeight: 1.18 }}>
              {spec.title}
            </div>
          </div>
          <div style={{ margin: isVertical ? "24px 0" : "0 68px", flexShrink: 0, opacity: rSub }}>
            {mode === "pain-to-cure" ? (
              <div style={{ fontFamily: FONT_DISPLAY, fontSize: 44, fontWeight: 900, color: accentCol }}>
                {isVertical ? "↓" : "→"}
              </div>
            ) : (
              <div style={{ width: isVertical ? 140 : 2, height: isVertical ? 2 : 180, backgroundColor: accentCol, opacity: 0.78 }} />
            )}
          </div>
          <div style={{ flex: isVertical ? undefined : 1, textAlign: isVertical ? "center" : "left", opacity: rSub }}>
            {spec.sub && (
              <div style={{ fontFamily: FONT_SANS, fontSize: isVertical ? 56 : 60, fontWeight: 900, color: accentCol, lineHeight: 1.18 }}>
                {spec.sub}
              </div>
            )}
            {spec.keywords && spec.keywords.length > 0 && (
              <div style={{ marginTop: 18, fontFamily: FONT_SANS, fontSize: 24, fontWeight: 600, color: subCol }}>
                {spec.keywords.join("  ·  ")}
              </div>
            )}
          </div>
        </div>
      )}
    </AbsoluteFill>
  );
};

export const CinemaMontage: React.FC<{
  voLead: number;
  voFrames: number;
  totalDuration: number;
  shots: CinemaShotSpec[];
  clipFramesMap: Record<string, number>;
  palette?: CinemaPalette;
  fade?: number;
}> = ({ voLead, voFrames, totalDuration, shots, clipFramesMap, palette = PHOENIX_C4, fade = 10 }) => {
  const cutFrames = shots.map((s, idx) => (idx === 0 ? 0 : voLead + Math.round(voFrames * s.at)));
  return (
    <AbsoluteFill style={{ backgroundColor: palette.mode === "light" ? palette.pearl : palette.blk }}>
      {shots.map((shot, idx) => {
        const isLast = idx === shots.length - 1;
        const start = cutFrames[idx];
        const nextStart = !isLast ? cutFrames[idx + 1] : totalDuration;
        const seqEnd = isLast ? totalDuration : Math.min(totalDuration, nextStart + fade);
        const dur = Math.max(12, seqEnd - start);
        return (
          <Sequence key={idx} from={start} durationInFrames={dur}>
            <SingleCinemaShot
              spec={shot}
              duration={dur}
              clipFramesMap={clipFramesMap}
              palette={palette}
              isFirst={idx === 0}
              isLast={isLast}
              fade={fade}
            />
          </Sequence>
        );
      })}
    </AbsoluteFill>
  );
};
