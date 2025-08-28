import React, { useRef } from "react";

export default function TiltedCard({
  children,
  className,
  imageSrc,
  altText,
  captionText,
  containerHeight,
  containerWidth,
  imageHeight,
  imageWidth,
  rotateAmplitude = 12,
  scaleOnHover = 1.2,
  showMobileWarning = false,
  showTooltip = true,
  displayOverlayContent = false,
  overlayContent,
}) {
  const ref = useRef(null);

  const handleMove = (e) => {
    if (!ref.current) return;
    const { left, top, width, height } = ref.current.getBoundingClientRect();
    const x = (e.clientX - (left + width / 2)) / width;
    const y = (e.clientY - (top + height / 2)) / height;
    const rotateX = y * -rotateAmplitude;
    const rotateY = x * rotateAmplitude;
    ref.current.style.transform = `rotateX(${rotateX}deg) rotateY(${rotateY}deg) scale(${scaleOnHover})`;
  };

  const reset = () => {
    if (ref.current) {
      ref.current.style.transform = "rotateX(0) rotateY(0) scale(1)";
    }
  };

  return (
    <div
      ref={ref}
      className={`relative overflow-hidden rounded-2xl transition-all duration-300 ${
        className || ""
      }`}
      style={{
        height: containerHeight,
        width: containerWidth,
      }}
      onMouseMove={handleMove}
      onMouseLeave={reset}
    >
      {imageSrc && (
        <img
          src={imageSrc}
          alt={altText || captionText}
          style={{
            height: imageHeight,
            width: imageWidth,
            objectFit: "cover",
          }}
          className="w-full h-full"
        />
      )}

      {displayOverlayContent && overlayContent && (
        <div className="absolute inset-0 bg-black/50 flex items-center justify-center">
          {overlayContent}
        </div>
      )}

      {!displayOverlayContent && children}
    </div>
  );
}
