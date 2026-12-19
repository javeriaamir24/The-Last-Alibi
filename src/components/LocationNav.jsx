import React from "react";
import { MapPin, Check, User } from "lucide-react";

export function LocationNav({
  locations = [],
  currentLocationId,
  onSelectLocation,
  suspects = [],
  discoveredClueIds = [],
}) {
  return (
    <div className="w-full shrink-0 bg-[#111216] border-b border-[#2a2c34]">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 py-2 flex items-center gap-2 overflow-x-auto no-scrollbar">
        <span className="text-xs font-mono text-[#a19e96] shrink-0 mr-1 flex items-center gap-1.5">
          <MapPin className="w-3.5 h-3.5 text-[#d4a853]" />
          <span>Rooms:</span>
        </span>

        {locations.map((loc) => {
          const isCurrent = loc.id === currentLocationId;
          const roomClues = (loc.hotspots || []).filter((h) => h.clueId).map((h) => h.clueId);
          const foundCount = roomClues.filter((id) => discoveredClueIds.includes(id)).length;
          const roomCleared = roomClues.length > 0 && foundCount === roomClues.length;
          const hasSuspect = suspects.some((s) => s.locationId === loc.id);

          return (
            <button
              key={loc.id}
              onClick={() => onSelectLocation(loc.id)}
              className={`px-3 py-1.5 rounded-lg text-xs font-medium flex items-center gap-2 transition-colors whitespace-nowrap shrink-0 cursor-pointer border ${
                isCurrent
                  ? "bg-[#1e2026] text-[#f3efe6] border-[#d4a853]"
                  : "bg-[#14151a] text-[#a19e96] border-[#2a2c34] hover:text-[#f3efe6] hover:border-[#444854]"
              }`}
            >
              <span>{loc.name.replace(" (Crime Scene)", "")}</span>
              {hasSuspect && <User className="w-3 h-3 text-[#d4a853]" aria-label="Suspect present" />}
              {roomClues.length > 0 && (
                <span
                  className={`font-mono text-[11px] tabular-nums flex items-center gap-0.5 ${
                    roomCleared ? "text-[#6ee7b7]" : "text-[#a19e96]"
                  }`}
                >
                  {roomCleared && <Check className="w-3 h-3" />}
                  {foundCount}/{roomClues.length}
                </span>
              )}
            </button>
          );
        })}
      </div>
    </div>
  );
}

export default LocationNav;
