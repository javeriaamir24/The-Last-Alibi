import React from "react";

export function NoirAtmosphere({
  rain = true,
  fog = true,
  grain = true,
  spotlight = "center", // "left" | "center" | "top"
  intensity = "medium", // "subtle" | "medium" | "intense"
}) {
  const opacityClass =
    intensity === "intense"
      ? "opacity-90"
      : intensity === "subtle"
      ? "opacity-40"
      : "opacity-65";

  const spotlightGradient =
    spotlight === "left"
      ? "radial-gradient(circle at 24% 42%, rgba(212,168,83,0.14), rgba(159,43,43,0.06) 38%, rgba(8,9,11,0.88) 78%)"
      : spotlight === "top"
      ? "radial-gradient(ellipse at 50% 10%, rgba(212,168,83,0.16), rgba(159,43,43,0.06) 40%, rgba(8,9,11,0.88) 78%)"
      : "radial-gradient(circle at 50% 45%, rgba(212,168,83,0.12), rgba(159,43,43,0.05) 38%, rgba(8,9,11,0.86) 80%)";

  return (
    <div className={`absolute inset-0 pointer-events-none overflow-hidden ${opacityClass}`} aria-hidden="true">
      {fog && <div className="absolute -inset-6 noir-fog-layer" />}
      {rain && <div className="absolute -inset-8 noir-rain-layer opacity-65" />}
      {grain && <div className="absolute inset-0 noir-film-grain opacity-50" />}
      <div
        className="absolute inset-0 noir-lamp-pulse"
        style={{ background: spotlightGradient }}
      />
    </div>
  );
}

export default NoirAtmosphere;
