import React, { useState } from "react";
import { motion, AnimatePresence } from "motion/react";
import { CharacterPortrait } from "./CharacterPortrait";
import { NoirAtmosphere } from "./NoirAtmosphere";
import { resolveLocationBackdrop } from "../utils/visualAssets";
import {
  CheckCircle2,
  Search,
  MessageSquare,
  Flame,
  Clock,
  BookOpen,
  Trash2,
  Footprints,
  ShieldAlert,
  Bell,
  DoorClosed,
  Droplets,
  Columns,
  Eye,
  Sparkles,
} from "lucide-react";

export function LocationScene({
  location,
  suspectsInLocation = [],
  discoveredClueIds = [],
  inspectedHotspotIds = [],
  recentClueBanner = null,
  onInspectHotspot,
  onInterrogateSuspect,
}) {
  const [hoveredHotspotId, setHoveredHotspotId] = useState(null);
  const [bgFailed, setBgFailed] = useState(false);

  if (!location) return null;

  const backdropUrl = resolveLocationBackdrop(location);
  const isOutdoor = (location.theme || location.id || "").includes("garden");

  const getHotspotIcon = (icon) => {
    switch (icon) {
      case "watch": return <Clock className="w-4 h-4" />;
      case "book": return <BookOpen className="w-4 h-4" />;
      case "trash": return <Trash2 className="w-4 h-4" />;
      case "footprint": return <Footprints className="w-4 h-4" />;
      case "safe": return <ShieldAlert className="w-4 h-4" />;
      case "notebook": return <BookOpen className="w-4 h-4" />;
      case "flame": return <Flame className="w-4 h-4" />;
      case "bell": return <Bell className="w-4 h-4" />;
      case "door": return <DoorClosed className="w-4 h-4" />;
      case "droplet": return <Droplets className="w-4 h-4" />;
      case "columns": return <Columns className="w-4 h-4" />;
      default: return <Search className="w-4 h-4" />;
    }
  };

  const renderFallbackSvg = () => (
    <svg viewBox="0 0 800 450" preserveAspectRatio="xMidYMid slice" className="w-full h-full select-none bg-[#101216]">
      <defs>
        <radialGradient id="fallback_lamp" cx="50%" cy="40%" r="55%">
          <stop offset="0%" stopColor="#d4a853" stopOpacity="0.18" />
          <stop offset="100%" stopColor="#08090b" stopOpacity="1" />
        </radialGradient>
      </defs>
      <rect width="800" height="450" fill="url(#fallback_lamp)" />
    </svg>
  );

  return (
    <div className="h-full min-h-0 flex flex-col gap-2 overflow-y-auto">
      {/* Room Banner & Description */}
      <div className="shrink-0 flex flex-col sm:flex-row sm:items-center justify-between gap-1">
        <div>
          <h2 className="font-display text-lg sm:text-xl font-bold text-[#f3efe6]">
            {location.name}
          </h2>
          <p className="text-xs text-[#a19e96] line-clamp-1">{location.description}</p>
        </div>
        <div className="text-xs text-[#d4a853]/90 font-mono shrink-0">
          {location.ambientTone}
        </div>
      </div>

      {/* Interactive Crime Scene Stage */}
      <div className="flex-1 min-h-[260px] sm:min-h-[320px] relative w-full bg-[#08090b] rounded-xl overflow-hidden border border-[#2a2c34] cursor-investigate shadow-2xl">
        <AnimatePresence mode="wait">
          <motion.div
            key={location.id}
            initial={{ opacity: 0.35, scale: 1.02 }}
            animate={{ opacity: 1, scale: 1 }}
            exit={{ opacity: 0.4 }}
            transition={{ duration: 0.32, ease: [0.16, 1, 0.3, 1] }}
            className="absolute inset-0"
          >
            {!bgFailed && backdropUrl ? (
              <img
                src={backdropUrl}
                alt={location.name}
                referrerPolicy="no-referrer"
                onError={() => setBgFailed(true)}
                className="w-full h-full object-cover"
              />
            ) : (
              renderFallbackSvg()
            )}
          </motion.div>
        </AnimatePresence>

        {/* Noir Depth Scrim & Atmosphere */}
        <div className="absolute inset-0 pointer-events-none bg-gradient-to-t from-[#08090b]/85 via-[#08090b]/15 to-[#08090b]/45" />
        <NoirAtmosphere
          rain={isOutdoor}
          fog
          grain
          spotlight="center"
          intensity={isOutdoor ? "medium" : "subtle"}
        />

        {/* Evidence Discovery Celebration Flash */}
        <AnimatePresence>
          {recentClueBanner && (
            <motion.div
              initial={{ opacity: 0, y: -12 }}
              animate={{ opacity: 1, y: 0 }}
              exit={{ opacity: 0, y: -10 }}
              className="absolute top-3 left-1/2 -translate-x-1/2 z-30 px-4 py-2 rounded-lg bg-[#14151a]/95 border border-[#d4a853] shadow-2xl flex items-center gap-2 text-xs text-[#f3efe6] pointer-events-none"
            >
              <Sparkles className="w-4 h-4 text-[#d4a853]" />
              <span>
                Evidence Logged: <strong className="text-[#d4a853]">{recentClueBanner}</strong>
              </span>
            </motion.div>
          )}
        </AnimatePresence>

        {/* Interactive Suspect(s) in Room */}
        {suspectsInLocation.map((suspect) => (
          <motion.button
            key={suspect.id}
            type="button"
            whileHover={{ y: -2, scale: 1.02 }}
            whileTap={{ scale: 0.98 }}
            onClick={() => onInterrogateSuspect(suspect)}
            className="absolute bottom-3 right-3 sm:bottom-4 sm:right-6 z-20 p-2 sm:p-2.5 rounded-xl bg-[#111216]/95 hover:bg-[#1b1d24] border border-[#d4a853]/75 shadow-xl flex items-center gap-2.5 sm:gap-3 cursor-pointer text-left max-w-[235px] sm:max-w-[270px]"
          >
            <CharacterPortrait
              suspectId={suspect.id}
              portraitSvg={suspect.portraitSvg}
              imageUrl={suspect.imageUrl}
              imageStatus={suspect.imageStatus}
              name={suspect.name}
              size="xs"
            />
            <div className="min-w-0">
              <div className="text-xs font-semibold text-[#f3efe6] truncate">
                {suspect.name}
              </div>
              <div className="text-[11px] text-[#d4a853] flex items-center gap-1">
                <MessageSquare className="w-3 h-3" />
                <span>Question Suspect</span>
              </div>
            </div>
          </motion.button>
        ))}

        {/* Interactive Forensic Hotspots */}
        {location.hotspots?.map((hotspot) => {
          const isDiscovered = hotspot.clueId && discoveredClueIds.includes(hotspot.clueId);
          const isInspected = inspectedHotspotIds.includes(hotspot.id);
          const isHovered = hoveredHotspotId === hotspot.id;

          return (
            <div
              key={hotspot.id}
              style={{ left: `${hotspot.x}%`, top: `${hotspot.y}%` }}
              className="absolute z-20 -translate-x-1/2 -translate-y-1/2"
              onMouseEnter={() => setHoveredHotspotId(hotspot.id)}
              onMouseLeave={() => setHoveredHotspotId(null)}
            >
              {/* Beacon ring for undiscovered forensic clues */}
              {hotspot.type === "clue" && !isDiscovered && (
                <span
                  aria-hidden="true"
                  className="absolute inset-0 rounded-lg border-2 border-[#d4a853]/80 noir-hotspot-ring pointer-events-none"
                />
              )}

              <button
                type="button"
                onClick={() => onInspectHotspot(hotspot)}
                className={`relative min-w-[40px] min-h-[40px] px-2.5 py-2 rounded-lg flex items-center gap-1.5 text-xs font-medium border transition-all duration-150 hover:scale-105 hover:shadow-[0_0_20px_rgba(212,168,83,0.45)] focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-[#d4a853] cursor-investigate ${
                  isDiscovered
                    ? "bg-[#10261e]/95 text-[#6ee7b7] border-[#2d6a4f] shadow-lg"
                    : hotspot.type === "clue"
                    ? "bg-[#d4a853] text-[#0b0c0e] border-[#f3efe6]/80 shadow-xl"
                    : isInspected
                    ? "bg-[#14151a]/90 text-[#a19e96] border-[#2a2c34]"
                    : "bg-[#14151a]/95 text-[#f3efe6] border-[#4b4f5c] hover:border-[#d4a853]"
                }`}
                aria-label={`Inspect ${hotspot.label}`}
              >
                {isDiscovered ? <CheckCircle2 className="w-4 h-4 shrink-0" /> : getHotspotIcon(hotspot.icon)}
                <span className="hidden md:inline whitespace-nowrap">{hotspot.label}</span>
              </button>

              {isHovered && (
                <div className="md:hidden absolute bottom-full left-1/2 -translate-x-1/2 mb-2 px-2.5 py-1 rounded bg-[#08090b] border border-[#d4a853]/60 text-[11px] text-[#f3efe6] whitespace-nowrap pointer-events-none z-30 shadow-lg">
                  {hotspot.label}
                </div>
              )}
            </div>
          );
        })}

        <div className="absolute bottom-3 left-4 z-10 text-xs text-[#c7c2b6] hidden sm:flex items-center gap-1.5 pointer-events-none bg-[#08090b]/70 px-2.5 py-1 rounded-md border border-[#2a2c34]/80">
          <Eye className="w-3.5 h-3.5 text-[#d4a853]" />
          <span>Gold markers hold forensic evidence · Hover to inspect room details</span>
        </div>
      </div>
    </div>
  );
}

export default LocationScene;
