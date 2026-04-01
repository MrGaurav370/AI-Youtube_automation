import React from "react";
import {
  Composition,
  AbsoluteFill,
  useCurrentFrame,
  useVideoConfig,
  interpolate,
  Sequence,
  Audio,
  Img,
  spring,
  staticFile,
} from "remotion";

/* ═══ Scene Components ═══ */

const IntroScene: React.FC<{ title: string }> = ({ title }) => {
  const frame = useCurrentFrame();
  const { fps, durationInFrames } = useVideoConfig();

  // In at 0-30, out at last 20 frames
  const opacity = interpolate(
    frame, 
    [0, 30, durationInFrames - 20, durationInFrames], 
    [0, 1, 1, 0]
  );
  const scale = spring({ frame, fps, config: { damping: 12, stiffness: 100 } });

  return (
    <AbsoluteFill
      style={{
        background: "linear-gradient(135deg, #0a0a0f 0%, #1a0a2e 50%, #0a0a0f 100%)",
        justifyContent: "center",
        alignItems: "center",
        opacity,
      }}
    >
      <div
        style={{
          transform: `scale(${scale})`,
          textAlign: "center",
          color: "white",
          fontFamily: "Inter, sans-serif",
          padding: '0 40px',
        }}
      >
        <h1
          style={{
            fontSize: 72,
            fontWeight: 900,
            background: "linear-gradient(135deg, #FF0844, #FFB199)",
            WebkitBackgroundClip: "text",
            WebkitTextFillColor: "transparent",
            margin: 0,
            lineHeight: 1.1,
          }}
        >
          {title}
        </h1>
        <div style={{ 
          height: 4, 
          width: 100, 
          background: "#FF0844", 
          margin: "24px auto",
          borderRadius: 2 
        }} />
        <p style={{ fontSize: 24, color: "#8a8a9a", marginTop: 0, letterSpacing: 2, textTransform: 'uppercase' }}>
          AI-Powered Content
        </p>
      </div>
    </AbsoluteFill>
  );
};

const ContentScene: React.FC<{ text: string; index: number }> = ({ text, index }) => {
  const frame = useCurrentFrame();
  const { fps, durationInFrames } = useVideoConfig();
  
  const slideIn = interpolate(frame, [0, 20], [50, 0], { extrapolateRight: "clamp" });
  // Fade in at start, fade out at end
  const opacity = interpolate(
    frame, 
    [0, 15, durationInFrames - 15, durationInFrames], 
    [0, 1, 1, 0]
  );

  return (
    <AbsoluteFill
      style={{
        background: "transparent", // Background component handles the main bg
        justifyContent: "center",
        alignItems: "center",
        padding: 100,
        opacity,
      }}
    >
      <div
        style={{
          transform: `translateY(${slideIn}px)`,
          color: "white",
          fontFamily: "Inter, sans-serif",
          maxWidth: 1400,
          textAlign: "center"
        }}
      >
        <span
          style={{
            fontSize: 20,
            color: "#FF0844",
            fontWeight: 700,
            letterSpacing: 4,
            textTransform: "uppercase",
            display: "block",
            marginBottom: 24
          }}
        >
          Segment {index + 1}
        </span>
        <p style={{ 
          fontSize: 42, 
          fontWeight: 600, 
          lineHeight: 1.4,
          margin: 0,
          color: "#f0f0f0"
        }}>
          {text}
        </p>
      </div>
    </AbsoluteFill>
  );
};

const OutroScene: React.FC = () => {
  const frame = useCurrentFrame();
  const { fps, durationInFrames } = useVideoConfig();
  const pulse = interpolate(frame % 60, [0, 30, 60], [1, 1.05, 1]);
  const opacity = interpolate(frame, [0, 30], [0, 1], { extrapolateRight: "clamp" });

  return (
    <AbsoluteFill
      style={{
        background: "linear-gradient(135deg, #1a0a2e 0%, #0a0a0f 100%)",
        justifyContent: "center",
        alignItems: "center",
        opacity,
      }}
    >
      <div style={{ textAlign: "center", fontFamily: "Inter, sans-serif" }}>
        <div
          style={{
            transform: `scale(${pulse})`,
            fontSize: 84,
            fontWeight: 900,
            color: "white",
          }}
        >
          Subscribe 🔔
        </div>
        <p style={{ fontSize: 28, color: "#FF0844", marginTop: 24, fontWeight: 700 }}>
          THANKS FOR WATCHING!
        </p>
      </div>
    </AbsoluteFill>
  );
};

/* ═══ Shared Components ═══ */

const Background: React.FC<{ src?: string }> = ({ src }) => {
  if (!src) return null;
  
  // If it's a URL, use it directly, otherwise use staticFile
  const imageSrc = src.startsWith("http") ? src : staticFile(src);

  return (
    <AbsoluteFill>
      <Img 
        src={imageSrc} 
        style={{ 
          width: "100%", 
          height: "100%", 
          objectFit: "cover",
          filter: "blur(4px) brightness(0.4)"
        }} 
      />
      {/* Dark overlay for readability */}
      <AbsoluteFill 
        style={{ 
          background: "radial-gradient(circle, rgba(10,10,15,0.7) 0%, rgba(10,10,15,0.9) 100%)" 
        }} 
      />
    </AbsoluteFill>
  );
};

/* ═══ Main Video ═══ */

interface VideoProps {
  title?: string;
  sections?: string[];
  audio_filename?: string;
  background_image?: string;
  durationInFrames?: number;
}

const MainVideo: React.FC<VideoProps> = ({
  title = "YouTube Automation",
  sections = ["Starting your AI journey...", "Crafting the perfect script...", "Generating lifelike voices...", "Rendering professional video."],
  audio_filename,
  background_image,
  durationInFrames = 600,
}) => {
  const introDuration = 90;
  const outroDuration = 90;
  const contentDuration = durationInFrames - introDuration - outroDuration;
  const sectionDuration = Math.max(30, Math.floor(contentDuration / sections.length));

  return (
    <AbsoluteFill style={{ background: "#0a0a0f" }}>
      {background_image && <Background src={background_image} />}
      {audio_filename && <Audio src={staticFile(audio_filename)} />}
      
      {/* Intro: First 3s */}
      <Sequence from={0} durationInFrames={introDuration}>
        <IntroScene title={title} />
      </Sequence>

      {/* Content Sections: Proportional to total duration */}
      {sections.map((section, i) => (
        <Sequence 
          key={i} 
          from={introDuration + i * sectionDuration} 
          durationInFrames={i === sections.length - 1 ? (contentDuration - (i * sectionDuration)) : sectionDuration}
        >
          <ContentScene text={section} index={i} />
        </Sequence>
      ))}

      {/* Outro: Last 3s */}
      <Sequence from={durationInFrames - outroDuration} durationInFrames={outroDuration}>
        <OutroScene />
      </Sequence>
    </AbsoluteFill>
  );
};

/* ═══ Root Registration ═══ */

export const RemotionRoot: React.FC = () => {
  return (
    <>
      <Composition
        id="MainVideo"
        component={MainVideo}
        durationInFrames={1800} // This is just a placeholder default (1 min)
        fps={30}
        width={1920}
        height={1080}
        schema={null} // Disable schema for flexibility in props
        calculateMetadata={({ props }) => {
          return {
            durationInFrames: (props as any).durationInFrames || 600,
          };
        }}
        defaultProps={{
          title: "YouTube Automation",
          sections: ["Research & Topics", "Script Generation", "AI Voiceover", "Remotion Render"],
          durationInFrames: 600
        }}
      />
      <Composition
        id="ShortClip"
        component={MainVideo}
        durationInFrames={1800}
        fps={30}
        width={1080}
        height={1920}
        calculateMetadata={({ props }) => {
          return {
            durationInFrames: (props as any).durationInFrames || 300,
          };
        }}
        defaultProps={{
          title: "Quick Tip",
          sections: ["One Key Insight"],
          durationInFrames: 300
        }}
      />
    </>
  );
};
