import React, { useState } from "react";
import { resolveSuspectPortrait } from "../utils/visualAssets";

export function CharacterPortrait({
  suspectId = "daniel",
  portraitSvg,
  imageUrl = null,
  imageStatus = null,
  name = "Suspect",
  size = "md",
  stressLevel = null,
  className = "",
}) {
  const [imgFailed, setImgFailed] = useState(false);

  const key = (portraitSvg || suspectId || "").toLowerCase();
  const imgSrc = resolveSuspectPortrait(suspectId, portraitSvg, name, imageUrl);
  const isGenerating = !imgSrc && (imageStatus === "generating" || imageStatus === "pending");

  const sizeClasses = {
    xs: "w-9 h-11",
    sm: "w-12 h-14",
    md: "w-16 h-20",
    lg: "w-24 h-28",
    xl: "w-32 h-40",
    dossier: "w-full aspect-[3/4]",
  };

  const borderClass =
    typeof stressLevel === "number" && stressLevel >= 75
      ? "border-[#9f2b2b] shadow-[0_0_18px_rgba(159,43,43,0.45)]"
      : typeof stressLevel === "number" && stressLevel >= 50
      ? "border-[#d4a853]/75 shadow-[0_0_12px_rgba(212,168,83,0.2)]"
      : "border-[#2a2c34]";

  const renderFallbackSvg = () => {
    if (key === "victim" || key === "arthur") {
      return (
        <svg viewBox="0 0 160 200" className="w-full h-full bg-[#121317]">
          <path
            d="M80 42 C94 42, 106 54, 106 70 C106 84, 96 96, 80 96 C64 96, 54 84, 54 70 C54 54, 66 42, 80 42 Z"
            stroke="#a19e96"
            strokeWidth="2"
            strokeDasharray="5,4"
            fill="rgba(243,239,230,0.03)"
          />
          <path
            d="M44 172 L58 112 L102 112 L116 172"
            stroke="#a19e96"
            strokeWidth="2"
            strokeDasharray="5,4"
            fill="rgba(243,239,230,0.03)"
          />
        </svg>
      );
    }
    const initials = name
      .split(" ")
      .slice(0, 2)
      .map((w) => w[0] || "")
      .join("")
      .toUpperCase();
    return (
      <div className="w-full h-full bg-gradient-to-b from-[#1e2026] to-[#111216] flex items-center justify-center">
        <span className="font-display text-lg font-bold text-[#d4a853] tracking-wider">
          {initials || "?"}
        </span>
      </div>
    );
  };

  return (
    <div
      className={`relative rounded-lg overflow-hidden border bg-[#111216] shrink-0 transition-colors ${borderClass} ${
        sizeClasses[size] || sizeClasses.md
      } ${className}`}
    >
      {imgSrc && !imgFailed ? (
        <img
          src={imgSrc}
          alt={`Portrait of ${name}`}
          referrerPolicy="no-referrer"
          onError={() => setImgFailed(true)}
          className="w-full h-full object-cover object-top"
        />
      ) : (
        renderFallbackSvg()
      )}

      {isGenerating && (
        <div className="absolute inset-0 bg-[#14151a]/40 animate-pulse pointer-events-none" />
      )}

      <div className="absolute inset-0 bg-gradient-to-t from-black/55 via-transparent to-transparent pointer-events-none" />
    </div>
  );
}

export default CharacterPortrait;
