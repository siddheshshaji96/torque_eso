import React from "react";

export default function BMWStripBar({ height = 12, className = "", ariaLabel = "" }) {
  // BMW brand stripe colors
  const colors = ["#FFFFFF", "#2E9AFE", "#1B1464", "#FE2E2E"];
  // Width ratios (adjust to taste)
  const widths = ["0%", "10%", "6%", "4%"];

  const accessibility = ariaLabel
    ? { role: "img", "aria-label": ariaLabel }
    : { "aria-hidden": true };

  return (
    <div
      className={`bmw-strip-bar flex w-full overflow-hidden ${className}`}
      style={{ height: typeof height === "number" ? `${height}px` : height }}
      {...accessibility}
    >
      {colors.map((c, i) => (
        <div
          key={i}
          style={{ backgroundColor: c, width: widths[i], height: "100%" }}
        />
      ))}
    </div>
  );
}
