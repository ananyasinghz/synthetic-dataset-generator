import React, { useState } from "react";
import { useLocation, useNavigate } from "react-router-dom";
import { cn } from "../../lib/utils";

export default function CardNav({
  logo,
  logoAlt,
  items,
  baseColor = "#fff",
  menuColor = "#000",
  buttonBgColor = "#111",
  buttonTextColor = "#fff",
  ease = "power3.out",
}) {
  const location = useLocation();
  const navigate = useNavigate();
  const [activeDropdown, setActiveDropdown] = useState(null);

  const handleMouseEnter = (index) => {
    setActiveDropdown(index);
  };

  const handleMouseLeave = () => {
    setActiveDropdown(null);
  };

  return (
    <nav
      className="fixed top-0 left-0 right-0 z-50"
      style={{ backgroundColor: baseColor }}
    >
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div className="flex items-center justify-between h-16">
          {/* Logo */}
          {logo && (
            <div className="flex-shrink-0">
              <img className="h-8 w-auto" src={logo} alt={logoAlt || "Logo"} />
            </div>
          )}

          {/* Navigation Items */}
          <div className="flex items-center space-x-1">
            {items.map((item, index) => (
              <div
                key={index}
                className="relative"
                onMouseEnter={() => handleMouseEnter(index)}
                onMouseLeave={handleMouseLeave}
              >
                <button
                  onClick={() => {
                    if (item.href) {
                      navigate(item.href);
                    }
                  }}
                  className={cn(
                    "px-6 py-2 rounded-full text-sm font-medium transition-all duration-300 transform hover:scale-105",
                    location.pathname === item.href
                      ? "shadow-lg"
                      : "hover:shadow-md"
                  )}
                  style={{
                    backgroundColor: buttonBgColor,
                    color: buttonTextColor,
                  }}
                >
                  {item.label}
                </button>

                {/* Dropdown Menu */}
                {activeDropdown === index && item.links && (
                  <div
                    className="absolute top-full left-0 mt-2 w-48 rounded-lg shadow-xl overflow-hidden"
                    style={{
                      backgroundColor: item.bgColor,
                      color: item.textColor,
                    }}
                  >
                    {item.links.map((link, linkIndex) => (
                      <button
                        key={linkIndex}
                        className="block w-full text-left px-4 py-3 text-sm hover:bg-white/10 transition-colors duration-200"
                        aria-label={link.ariaLabel}
                      >
                        {link.label}
                      </button>
                    ))}
                  </div>
                )}
              </div>
            ))}
          </div>

          {/* Right side spacer for balance */}
          <div className="flex-shrink-0 w-8"></div>
        </div>
      </div>
    </nav>
  );
}
