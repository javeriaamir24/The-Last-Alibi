import React, { useState } from "react";

/**
 * Renders domain-authentic 1938 forensic visual artifacts (dynamic story-specific
 * crime-scene evidence photography when available, or stamped ledger documents,
 * vintage newspaper clippings, and forensic SVG plates as fallback).
 */
export function EvidenceArtifactVisual({ clue, compact = false }) {
  const [imgFailed, setImgFailed] = useState(false);
  if (!clue) return null;

  if (clue.imageUrl && !imgFailed) {
    return (
      <div className="relative rounded-lg border border-[#2a2c34] bg-[#0b0c0e] overflow-hidden shadow-inner">
        <div className={`${compact ? "h-24" : "h-36"} w-full relative`}>
          <img
            src={clue.imageUrl}
            alt={clue.name}
            onError={() => setImgFailed(true)}
            className="w-full h-full object-cover"
          />
          <div className="absolute inset-0 bg-gradient-to-t from-black/75 via-transparent to-transparent pointer-events-none" />
          <div className="absolute bottom-1.5 left-2 right-2 flex items-center justify-between text-[9px] font-mono text-[#d4a853]">
            <span className="truncate">{clue.category || "Forensic"}</span>
            <span className="px-1 rounded bg-black/60 border border-[#d4a853]/40">EXHIBIT</span>
          </div>
        </div>
      </div>
    );
  }

  const id = (clue.id || "").toLowerCase();
  const cat = (clue.category || "").toLowerCase();
  const name = (clue.name || "").toLowerCase();

  // Mode 1: Newspaper Clipping / Printed Press Document
  if (cat.includes("press") || name.includes("clipping") || name.includes("newspaper") || name.includes("chronicle")) {
    return (
      <div className="relative rounded-lg border border-[#b7ae99] bg-[#efe7d3] text-[#171614] p-3.5 overflow-hidden shadow-inner noir-paper-texture">
        <div className="flex items-center justify-between text-[9px] font-mono uppercase tracking-wider border-b border-[#8c8370] pb-1 mb-2 text-[#4c4840]">
          <span>The Evening Gazette</span>
          <span>Archive Clipping</span>
        </div>
        <div className="font-display font-bold text-sm leading-tight text-[#171614] line-clamp-2">
          {clue.name}
        </div>
        <div className="mt-2 grid grid-cols-3 gap-2 text-[9px] leading-snug text-[#3d3932] font-serif">
          <p className="col-span-2 line-clamp-3">{clue.shortDesc}</p>
          <div className="border border-[#8c8370] bg-[#dfd4bc] flex items-center justify-center p-1 text-center font-mono text-[8px] uppercase text-[#7f1d1d]">
            Exhibit
          </div>
        </div>
      </div>
    );
  }

  // Mode 2: Official Document / Ledger / Will / Audit Sheet
  if (
    cat.includes("document") ||
    id.includes("register") ||
    id.includes("log") ||
    id.includes("safe") ||
    id.includes("receipt") ||
    name.includes("register") ||
    name.includes("ledger") ||
    name.includes("log") ||
    name.includes("audit") ||
    name.includes("will")
  ) {
    return (
      <div className="relative rounded-lg border border-[#9d927b] bg-[#f4efe2] text-[#171614] p-3.5 overflow-hidden shadow-inner noir-paper-texture">
        <div className="flex items-center justify-between text-[9px] font-mono text-[#5b554a] border-b border-[#c5baa3] pb-1 mb-2">
          <span>Exhibit · {clue.category || "Document"}</span>
          <span className="font-bold text-[#8b1e1e] border border-[#8b1e1e] px-1 rounded-sm rotate-[-4deg]">
            EVIDENCE
          </span>
        </div>
        <div className="font-display font-bold text-sm text-[#171614] truncate">{clue.name}</div>
        <div className="mt-2 space-y-1.5">
          <div className="h-[1px] bg-[#b7ae99]" />
          <p className="text-[10px] font-mono text-[#38342d] leading-snug line-clamp-2">
            {clue.shortDesc}
          </p>
          <div className="h-[1px] bg-[#b7ae99]" />
        </div>
      </div>
    );
  }

  // Mode 3: Vintage 1938 Forensic Crime-Scene Evidence Photograph
  const renderForensicIllustration = () => {
    if (id.includes("watch") || id.includes("timepiece") || name.includes("watch") || name.includes("clock")) {
      return (
        <svg viewBox="0 0 180 100" className="w-full h-full">
          <rect width="180" height="100" fill="#101216" />
          <circle cx="90" cy="50" r="34" fill="#1c1914" stroke="#d4a853" strokeWidth="3" />
          <circle cx="90" cy="50" r="27" fill="#ece4d0" stroke="#785e2b" strokeWidth="1.5" />
          <line x1="90" y1="50" x2="77" y2="38" stroke="#171614" strokeWidth="2.5" strokeLinecap="round" />
          <line x1="90" y1="50" x2="108" y2="43" stroke="#171614" strokeWidth="2" strokeLinecap="round" />
          <path d="M72 30 L92 50 L114 66 M88 26 L90 50 L68 62" stroke="#7f1d1d" strokeWidth="1.3" opacity="0.85" />
          <rect x="86" y="10" width="8" height="7" rx="1" fill="#d4a853" />
        </svg>
      );
    }
    if (id.includes("footprint") || name.includes("footprint") || name.includes("boot") || name.includes("shoe")) {
      return (
        <svg viewBox="0 0 180 100" className="w-full h-full">
          <rect width="180" height="100" fill="#111216" />
          <ellipse cx="92" cy="50" rx="52" ry="30" fill="#1b1411" opacity="0.9" />
          <g transform="rotate(-14 90 50)" fill="#5c3123" stroke="#d4a853" strokeWidth="1" strokeDasharray="3 2">
            <path d="M55 40 C55 24, 96 24, 98 42 C99 54, 88 58, 72 56 C58 55, 55 48, 55 40 Z" />
            <rect x="103" y="34" width="22" height="22" rx="4" />
          </g>
          <line x1="28" y1="84" x2="152" y2="84" stroke="#d4a853" strokeWidth="1.5" />
          <path d="M40 81v6M65 81v6M90 81v6M115 81v6M140 81v6" stroke="#d4a853" strokeWidth="1.2" />
        </svg>
      );
    }
    if (id.includes("cloth") || name.includes("handkerchief") || name.includes("scarf") || name.includes("fabric")) {
      return (
        <svg viewBox="0 0 180 100" className="w-full h-full">
          <rect width="180" height="100" fill="#111216" />
          <polygon points="48,22 130,18 142,78 44,82" fill="#e6dfd0" stroke="#9e9585" strokeWidth="1.5" />
          <circle cx="105" cy="52" r="14" fill="#7f1d1d" opacity="0.82" />
          <circle cx="96" cy="46" r="7" fill="#9f2b2b" opacity="0.9" />
          <path d="M58 64 Q64 56 70 64 T82 64" stroke="#3f3a34" strokeWidth="1.5" fill="none" />
        </svg>
      );
    }
    return (
      <svg viewBox="0 0 180 100" className="w-full h-full">
        <rect width="180" height="100" fill="#101216" />
        <circle cx="90" cy="48" r="28" fill="none" stroke="#d4a853" strokeWidth="1.6" strokeDasharray="4 3" />
        <circle cx="90" cy="48" r="16" fill="rgba(159,43,43,0.28)" stroke="#9f2b2b" strokeWidth="1.5" />
        <line x1="56" y1="48" x2="124" y2="48" stroke="#d4a853" strokeWidth="0.9" opacity="0.6" />
        <line x1="90" y1="16" x2="90" y2="80" stroke="#d4a853" strokeWidth="0.9" opacity="0.6" />
      </svg>
    );
  };

  return (
    <div className="rounded-lg border border-[#3a352c] bg-[#191816] p-2 shadow-lg">
      <div className={`relative w-full ${compact ? "h-20" : "h-28"} rounded overflow-hidden border border-[#2a2c34]`}>
        {renderForensicIllustration()}
        <div className="absolute inset-0 bg-gradient-to-t from-black/70 via-transparent to-transparent pointer-events-none" />
        <span className="absolute bottom-1.5 left-2 font-mono text-[9px] text-[#d4a853] tracking-wider uppercase">
          Evidence Photo · {clue.category || "Forensic"}
        </span>
      </div>
    </div>
  );
}

export default EvidenceArtifactVisual;
