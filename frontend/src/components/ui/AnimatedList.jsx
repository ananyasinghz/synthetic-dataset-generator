import React from "react";

export default function AnimatedList({
  items,
  onItemSelect,
  showGradients,
  enableArrowNavigation,
  displayScrollbar,
}) {
  return (
    <div
      className={`space-y-2 ${
        displayScrollbar ? "max-h-96 overflow-y-auto" : ""
      }`}
    >
      {items.map((item, i) => (
        <div
          key={i}
          onClick={() => onItemSelect && onItemSelect(item, i)}
          className={`p-4 rounded-lg transition-all duration-200 hover:scale-105 cursor-pointer animate-fade-in ${
            showGradients
              ? "bg-gradient-to-r from-blue-500 to-purple-500 text-white"
              : "bg-gray-100 hover:bg-gray-200"
          }`}
          style={{
            animationDelay: `${i * 0.1}s`,
          }}
        >
          {typeof item === "string" ? item : JSON.stringify(item)}
        </div>
      ))}
    </div>
  );
}
