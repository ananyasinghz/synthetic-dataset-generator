import React from "react";

export default function Prism({
  children,
  animationType = "rotate",
  timeScale = 1,
  height = 3.5,
  baseWidth = 5.5,
  scale = 3.6,
  hueShift = 0,
  colorFrequency = 1,
  noise = 0.5,
  glow = 1,
}) {
  return (
    <div className="relative w-full h-full overflow-hidden">
      <div
        className="absolute inset-0 bg-gradient-to-br from-blue-600 via-purple-600 to-pink-600 animate-spin"
        style={{
          animationDuration: `${20 / timeScale}s`,
          filter: `blur(${glow}px)`,
          transform: `scale(${scale})`,
        }}
      />
      <div className="absolute inset-0 bg-black opacity-20" />
      <div className="relative z-10">{children}</div>
    </div>
  );
}
