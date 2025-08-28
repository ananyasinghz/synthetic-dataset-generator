import React from "react";
import { useLocation, useNavigate } from "react-router-dom";
import { cn } from "../../lib/utils";

export default function PillNav({
  items,
  activeHref,
  className,
  ease,
  baseColor = "#000000",
  pillColor = "#ffffff",
  hoveredPillTextColor = "#ffffff",
  pillTextColor = "#000000",
  logo,
  logoAlt,
}) {
  const location = useLocation();
  const navigate = useNavigate();
  const active = location.pathname;

  return (
    <nav className="fixed top-0 left-0 right-0 z-50 bg-black/20 backdrop-blur-md border-b border-white/10">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div className="flex items-center justify-center h-16">
          {/* Logo */}
          {logo && (
            <div className="absolute left-4 flex-shrink-0">
              <img className="h-8 w-auto" src={logo} alt={logoAlt || "Logo"} />
            </div>
          )}

          {/* Navigation Pills - Centered */}
          <div className="flex items-center space-x-2">
            {items.map((item) => (
              <button
                key={item.href}
                onClick={() => navigate(item.href)}
                className={cn(
                  "px-6 py-2 rounded-full text-sm font-medium transition-all duration-300 transform hover:scale-105",
                  active === item.href
                    ? "bg-white text-black shadow-lg"
                    : "text-white hover:bg-white/10 hover:text-white"
                )}
                style={{
                  backgroundColor:
                    active === item.href ? pillColor : "transparent",
                  color:
                    active === item.href ? pillTextColor : hoveredPillTextColor,
                }}
              >
                {item.label}
              </button>
            ))}
          </div>
        </div>
      </div>
    </nav>
  );
}
