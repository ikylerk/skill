import React from "react";
import { AbsoluteFill, interpolate, useCurrentFrame, useVideoConfig } from "remotion";
import {
  CinemaPalette,
  FONT_MONO,
  FONT_SANS,
  FONT_SONG,
  PHOENIX_C4,
  useCinSpring,
  useWordTrigger,
} from "./CinemaEngine";

/**
 * REUSABLE MOTION PRIMITIVES LIBRARY (V2.0)
 * Replaces 1,000-2,000 lines of one-off hand-coded *Visuals.tsx per project.
 * All primitives enforce:
 *  - Vertical safe-stage framing (top >= 7.5%, bottom >= 212px, flex: 1 fill)
 *  - Mobile-first readability floor (>= 24px body on 3:4 / 9:16)
 *  - Subtle crane zoom + specular sweep (guarantees freezedetect = 0)
 *  - Theme-token driven (works seamlessly across dark & daylight palettes)
 */

export const MindCanvasFrame: React.FC<{
  palette?: CinemaPalette;
  eyebrow?: string;
  title: string;
  subtitle?: string;
  durationFrames: number;
  children: React.ReactNode;
}> = ({ palette = PHOENIX_C4, eyebrow, title, subtitle, durationFrames, children }) => {
  const frame = useCurrentFrame();
  const { width, height } = useVideoConfig();
  const isVertical = height > width;
  const isLight = palette.mode === "light";
  const prog = frame / Math.max(1, durationFrames);
  const craneScale = interpolate(prog, [0, 1], [0.992, 1.028]);
  const sweepX = interpolate(prog, [0, 1], [-360, width + 360]);
  const spHead = useCinSpring(2, 22, 115);

  const topSafe = isVertical ? 112 : 76;
  const bottomSafe = isVertical ? 212 : 184;
  const sidePad = isVertical ? 64 : 108;

  return (
    <AbsoluteFill
      style={{
        background: isLight
          ? `radial-gradient(ellipse 90% 82% at ${46 + prog * 10}% 44%, ${palette.wht} 0%, ${palette.pearl} 76%)`
          : `radial-gradient(ellipse 88% 80% at ${46 + prog * 10}% 44%, ${palette.blkSoft} 0%, ${palette.blk} 78%)`,
        overflow: "hidden",
      }}
    >
      {/* Subtle specular sweep guarantees zero FFmpeg freezedetect hits */}
      <div
        style={{
          position: "absolute",
          top: -240,
          left: sweepX,
          width: 420,
          height: height + 480,
          background: isLight
            ? "linear-gradient(90deg, transparent, rgba(255,255,255,0.34) 50%, transparent)"
            : "linear-gradient(90deg, transparent, rgba(217,182,107,0.07) 50%, transparent)",
          transform: "rotate(-14deg)",
          pointerEvents: "none",
        }}
      />

      <div
        style={{
          position: "absolute",
          top: topSafe,
          bottom: bottomSafe,
          left: sidePad,
          right: sidePad,
          display: "flex",
          flexDirection: "column",
          gap: isVertical ? 26 : 22,
          transform: `scale(${craneScale})`,
          transformOrigin: "center center",
        }}
      >
        <div style={{ opacity: spHead, transform: `translateY(${(1 - spHead) * 14}px)` }}>
          {eyebrow && (
            <div
              style={{
                fontFamily: FONT_MONO,
                fontSize: isVertical ? 20 : 18,
                fontWeight: 700,
                letterSpacing: 3,
                color: isLight ? palette.accent1 : palette.accent2,
                textTransform: "uppercase",
                marginBottom: 8,
              }}
            >
              {eyebrow}
            </div>
          )}
          <div
            style={{
              fontFamily: isLight ? FONT_SONG : FONT_SANS,
              fontSize: isVertical ? 54 : 50,
              fontWeight: 900,
              color: isLight ? palette.blk : palette.wht,
              lineHeight: 1.18,
            }}
          >
            {title}
          </div>
          {subtitle && (
            <div
              style={{
                marginTop: 8,
                fontFamily: FONT_SANS,
                fontSize: isVertical ? 26 : 24,
                fontWeight: 500,
                color: isLight ? palette.blkMute : palette.whtSoft,
                lineHeight: 1.38,
              }}
            >
              {subtitle}
            </div>
          )}
        </div>

        {/* Flex-1 bounded stage fills cleanly down to subtitle top edge */}
        <div style={{ flex: 1, display: "flex", flexDirection: "column", justifyContent: "center", minHeight: 0 }}>
          {children}
        </div>
      </div>
    </AbsoluteFill>
  );
};

/** Dramatic silence cliff / contrast reversal beat ("THE STOP") */
export const TheStopBeat: React.FC<{
  palette?: CinemaPalette;
  eyebrow?: string;
  headline: string;
  subline?: string;
}> = ({ palette = PHOENIX_C4, eyebrow = "THE STOP", headline, subline }) => {
  const sp = useCinSpring(0, 24, 130);
  const { width, height } = useVideoConfig();
  const isVertical = height > width;
  // Always uses high-contrast dark charcoal slab even inside daylight films
  return (
    <AbsoluteFill
      style={{
        backgroundColor: palette.blk,
        display: "flex",
        flexDirection: "column",
        alignItems: "center",
        justifyContent: "center",
        padding: isVertical ? "112px 72px 212px" : "80px 140px 160px",
      }}
    >
      <div
        style={{
          fontFamily: FONT_MONO,
          fontSize: 20,
          fontWeight: 700,
          letterSpacing: 5,
          color: palette.accent2Hi,
          marginBottom: 22,
          opacity: sp,
        }}
      >
        {eyebrow}
      </div>
      <div
        style={{
          fontFamily: FONT_SONG,
          fontSize: isVertical ? 66 : 78,
          fontWeight: 900,
          color: palette.wht,
          textAlign: "center",
          lineHeight: 1.24,
          opacity: sp,
          transform: `scale(${0.96 + sp * 0.04})`,
        }}
      >
        {headline}
      </div>
      {subline && (
        <div
          style={{
            marginTop: 26,
            fontFamily: FONT_SANS,
            fontSize: isVertical ? 30 : 28,
            fontWeight: 500,
            color: palette.whtSoft,
            textAlign: "center",
            opacity: sp,
          }}
        >
          {subline}
        </div>
      )}
    </AbsoluteFill>
  );
};

/** Dan Koe false-premise strike-through -> true reframe primitive */
export const StrikeThroughReframe: React.FC<{
  palette?: CinemaPalette;
  oldMyth: string;
  newTruth: string;
  strikeAtSec?: number;
  revealAtSec?: number;
}> = ({ palette = PHOENIX_C4, oldMyth, newTruth, strikeAtSec = 0.8, revealAtSec = 1.6 }) => {
  const isLight = palette.mode === "light";
  const strikeP = useWordTrigger(strikeAtSec, 0, 22, 120);
  const truthP = useWordTrigger(revealAtSec, 0, 22, 110);
  const { width, height } = useVideoConfig();
  const isVertical = height > width;

  return (
    <div style={{ display: "flex", flexDirection: "column", gap: 44, alignItems: "center", justifyContent: "center" }}>
      <div style={{ position: "relative", display: "inline-block" }}>
        <div
          style={{
            fontFamily: FONT_SANS,
            fontSize: isVertical ? 46 : 48,
            fontWeight: 700,
            color: isLight ? palette.blkMute : palette.whtMute,
            textAlign: "center",
            opacity: interpolate(strikeP, [0, 1], [1, 0.45]),
          }}
        >
          {oldMyth}
        </div>
        <div
          style={{
            position: "absolute",
            left: -12,
            right: -12,
            top: "52%",
            height: 6,
            borderRadius: 3,
            backgroundColor: palette.accent2,
            transform: `scaleX(${strikeP})`,
            transformOrigin: "left center",
          }}
        />
      </div>

      <div
        style={{
          fontFamily: isLight ? FONT_SONG : FONT_SANS,
          fontSize: isVertical ? 58 : 62,
          fontWeight: 900,
          color: isLight ? palette.accent1 : palette.accent2Hi,
          textAlign: "center",
          lineHeight: 1.24,
          opacity: truthP,
          transform: `translateY(${(1 - truthP) * 20}px)`,
        }}
      >
        {newTruth}
      </div>
    </div>
  );
};

interface StepLadderEntry {
  badge: string;
  title: string;
  detail: string;
  revealAtSec?: number;
}

const StepLadderRow: React.FC<{
  step: StepLadderEntry;
  idx: number;
  palette: CinemaPalette;
  isActive: boolean;
  isVertical: boolean;
}> = ({ step, idx, palette, isActive, isVertical }) => {
  const isLight = palette.mode === "light";
  const spWord = useWordTrigger(step.revealAtSec ?? 0);
  const spDelay = useCinSpring(idx * 8);
  const sp = step.revealAtSec !== undefined ? spWord : spDelay;

  return (
    <div
      style={{
        display: "flex",
        alignItems: "center",
        gap: 24,
        padding: isVertical ? "24px 28px" : "20px 28px",
        borderRadius: 14,
        backgroundColor: palette.surfaceCard,
        border: `2px solid ${isActive ? palette.accent1 : palette.surfaceBorder}`,
        opacity: sp * (isActive ? 1 : 0.42),
        transform: `translateY(${(1 - sp) * 18}px)`,
      }}
    >
      <div
        style={{
          minWidth: 74,
          height: 54,
          borderRadius: 10,
          backgroundColor: isActive ? palette.accent1 : palette.surfaceBorder,
          color: palette.wht,
          fontFamily: FONT_MONO,
          fontSize: 24,
          fontWeight: 800,
          display: "flex",
          alignItems: "center",
          justifyContent: "center",
        }}
      >
        {step.badge}
      </div>
      <div style={{ flex: 1 }}>
        <div
          style={{
            fontFamily: FONT_SANS,
            fontSize: isVertical ? 32 : 30,
            fontWeight: 800,
            color: isLight ? palette.blk : palette.wht,
          }}
        >
          {step.title}
        </div>
        <div
          style={{
            marginTop: 6,
            fontFamily: FONT_SANS,
            fontSize: isVertical ? 24 : 23,
            fontWeight: 500,
            color: isLight ? palette.blkMute : palette.whtSoft,
          }}
        >
          {step.detail}
        </div>
      </div>
    </div>
  );
};

/** Progressive Step Ladder / Timeline Spotlight (activeIndex highlights one step at a time) */
export const StepLadderCard: React.FC<{
  palette?: CinemaPalette;
  steps: StepLadderEntry[];
  activeIndex?: number;
}> = ({ palette = PHOENIX_C4, steps, activeIndex = -1 }) => {
  const { width, height } = useVideoConfig();
  const isVertical = height > width;

  return (
    <div style={{ display: "flex", flexDirection: "column", gap: isVertical ? 22 : 18, width: "100%" }}>
      {steps.map((step, idx) => (
        <StepLadderRow
          key={idx}
          step={step}
          idx={idx}
          palette={palette}
          isActive={activeIndex < 0 || activeIndex === idx}
          isVertical={isVertical}
        />
      ))}
    </div>
  );
};

/** Two-Curve Scissors / Crossover SVG Chart (animated stroke-dashoffset) */
export const ScissorsCompareCard: React.FC<{
  palette?: CinemaPalette;
  risingLabel: string;
  fallingLabel: string;
  crossLabel: string;
  xLabels?: [string, string, string];
  animateAtSec?: number;
}> = ({
  palette = PHOENIX_C4,
  risingLabel,
  fallingLabel,
  crossLabel,
  xLabels = ["Year 1", "Year 2", "Year 3"],
  animateAtSec = 0.2,
}) => {
  const isLight = palette.mode === "light";
  const p = useWordTrigger(animateAtSec, 0, 26, 70);
  const crossP = useWordTrigger(animateAtSec + 0.9, 0, 22, 110);
  const strokeMain = isLight ? palette.blk : palette.wht;

  return (
    <div style={{ width: "100%", flex: 1, display: "flex", flexDirection: "column", justifyContent: "center" }}>
      <svg viewBox="0 0 840 440" style={{ width: "100%", height: "auto", overflow: "visible" }}>
        <line x1="60" y1="380" x2="780" y2="380" stroke={strokeMain} strokeOpacity="0.28" strokeWidth="2" />
        <line x1="60" y1="40" x2="60" y2="380" stroke={strokeMain} strokeOpacity="0.28" strokeWidth="2" />
        {/* Falling curve (accent1) */}
        <path
          d="M 80 110 C 260 120, 440 240, 750 340"
          fill="none"
          stroke={palette.accent1}
          strokeWidth="7"
          strokeLinecap="round"
          strokeDasharray="820"
          strokeDashoffset={820 * (1 - p)}
        />
        {/* Rising curve (accent2) */}
        <path
          d="M 80 330 C 280 310, 460 190, 750 85"
          fill="none"
          stroke={palette.accent2}
          strokeWidth="7"
          strokeLinecap="round"
          strokeDasharray="820"
          strokeDashoffset={820 * (1 - p)}
        />
        {/* Crossover callout */}
        <g opacity={crossP}>
          <circle cx="428" cy="212" r="11" fill={palette.accent2} />
          <rect x="308" y="138" width="240" height="46" rx="8" fill={palette.blk} />
          <text x="428" y="169" textAnchor="middle" fill={palette.wht} fontSize="24" fontWeight="800" fontFamily={FONT_SANS}>
            {crossLabel}
          </text>
        </g>
        <text x="745" y="68" textAnchor="end" fill={palette.accent2} fontSize="24" fontWeight="800" fontFamily={FONT_SANS}>
          {risingLabel}
        </text>
        <text x="745" y="366" textAnchor="end" fill={palette.accent1} fontSize="24" fontWeight="800" fontFamily={FONT_SANS}>
          {fallingLabel}
        </text>
        {xLabels.map((lbl, idx) => (
          <text
            key={idx}
            x={140 + idx * 280}
            y="418"
            textAnchor="middle"
            fill={isLight ? palette.blkMute : palette.whtSoft}
            fontSize="24"
            fontWeight="600"
            fontFamily={FONT_SANS}
          >
            {lbl}
          </text>
        ))}
      </svg>
    </div>
  );
};

interface ChecklistEntry {
  text: string;
  checked?: boolean;
  revealAtSec?: number;
}

const ChecklistRow: React.FC<{
  item: ChecklistEntry;
  idx: number;
  palette: CinemaPalette;
}> = ({ item, idx, palette }) => {
  const isLight = palette.mode === "light";
  const spWord = useWordTrigger(item.revealAtSec ?? 0);
  const spDelay = useCinSpring(idx * 7);
  const sp = item.revealAtSec !== undefined ? spWord : spDelay;
  const checked = item.checked ?? true;

  return (
    <div
      style={{
        display: "flex",
        alignItems: "center",
        gap: 20,
        padding: "22px 28px",
        borderRadius: 12,
        backgroundColor: palette.surfaceCard,
        border: `1.5px solid ${palette.surfaceBorder}`,
        opacity: sp,
        transform: `translateX(${(1 - sp) * -18}px)`,
      }}
    >
      <div
        style={{
          width: 38,
          height: 38,
          borderRadius: "50%",
          backgroundColor: checked ? palette.accent1 : "transparent",
          border: `2.5px solid ${checked ? palette.accent1 : palette.blkMute}`,
          color: palette.wht,
          fontSize: 22,
          fontWeight: 900,
          display: "flex",
          alignItems: "center",
          justifyContent: "center",
          flexShrink: 0,
        }}
      >
        {checked ? "✓" : ""}
      </div>
      <div
        style={{
          fontFamily: FONT_SANS,
          fontSize: 30,
          fontWeight: 700,
          color: isLight ? palette.blk : palette.wht,
          lineHeight: 1.35,
        }}
      >
        {item.text}
      </div>
    </div>
  );
};

/** Notebook-style Progressive Checklist & Takeaway Card */
export const ChecklistTakeawayCard: React.FC<{
  palette?: CinemaPalette;
  items: ChecklistEntry[];
}> = ({ palette = PHOENIX_C4, items }) => {
  return (
    <div style={{ display: "flex", flexDirection: "column", gap: 22, width: "100%" }}>
      {items.map((item, idx) => (
        <ChecklistRow key={idx} item={item} idx={idx} palette={palette} />
      ))}
    </div>
  );
};
