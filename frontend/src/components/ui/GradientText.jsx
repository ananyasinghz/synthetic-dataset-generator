import React from "react";
import { cn } from "../../lib/utils";

export default function GradientText({ 
  children, 
  className, 
  colors, 
  animationSpeed, 
  showBorder 
}) {
  // Use custom colors if provided, otherwise use default
  const gradientColors = colors 
    ? `linear-gradient(to right, ${colors.join(', ')})`
    : 'linear-gradient(to right, #3b82f6, #8b5cf6, #ec4899)';

  return (
    <span
      className={cn(
        "bg-clip-text text-transparent font-bold",
        showBorder && "border-2 border-current",
        className
      )}
      style={{
        background: gradientColors,
        WebkitBackgroundClip: 'text',
        WebkitTextFillColor: 'transparent',
        animation: animationSpeed ? `gradient-shift ${animationSpeed}s ease-in-out infinite` : 'none',
      }}
    >
      {children}
    </span>
  );
}
