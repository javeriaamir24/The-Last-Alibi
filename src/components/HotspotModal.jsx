import React from "react";
import { motion } from "motion/react";
import { EvidenceArtifactVisual } from "./EvidenceArtifactVisual";
import { X, CheckCircle2, MessageSquare, Search, Sparkles } from "lucide-react";

export function HotspotModal({
  hotspot,
  clue,
  isNewClue,
  activeSuspectInRoom,
  onClose,
  onInterrogateWithClue,
  onAnalyzeClue,
}) {
  if (!hotspot) return null;

  return (
    <div className="fixed inset-0 z-50 bg-black/85 backdrop-blur-sm flex items-center justify-center p-4">
      <motion.div
        initial={{ opacity: 0, scale: 0.96, y: 10 }}
        animate={{ opacity: 1, scale: 1, y: 0 }}
        transition={{ duration: 0.22, ease: [0.16, 1, 0.3, 1] }}
        className="w-full max-w-lg max-h-[90dvh] flex flex-col bg-[#14151a] border border-[#2a2c34] rounded-xl overflow-hidden shadow-2xl"
      >
        <div className="shrink-0 px-5 sm:px-6 py-4 bg-[#111216] border-b border-[#2a2c34] flex items-center justify-between gap-4">
          <div className="flex items-center gap-2.5 min-w-0">
            <Search className="w-4 h-4 text-[#d4a853] shrink-0" />
            <h3 className="font-display text-lg font-bold text-[#f3efe6] truncate">
              {hotspot.label}
            </h3>
          </div>
          <button
            onClick={onClose}
            className="p-2 rounded-lg text-[#a19e96] hover:text-[#f3efe6] hover:bg-[#1e2026] cursor-pointer"
            aria-label="Close inspection"
          >
            <X className="w-4 h-4" />
          </button>
        </div>

        <div className="flex-1 min-h-0 overflow-y-auto p-5 sm:p-6 space-y-4">
          <p className="text-sm text-[#c7c2b6] leading-relaxed">{hotspot.description}</p>

          {clue ? (
            <div className="p-4 rounded-lg bg-[#111216] border border-[#d4a853]/60 space-y-3">
              <div className="flex items-center justify-between gap-2 text-xs font-mono">
                <span className="text-[#6ee7b7] flex items-center gap-1.5">
                  <CheckCircle2 className="w-3.5 h-3.5" />
                  <span>{isNewClue ? "Evidence Logged to Dossier" : "Evidence Already in Dossier"}</span>
                </span>
                <span className="text-[#d4a853]">{clue.category || "Forensic"}</span>
              </div>

              <EvidenceArtifactVisual clue={clue} />

              <div className="space-y-1">
                <div className="font-display text-base font-bold text-[#f3efe6]">{clue.name}</div>
                <p className="text-xs sm:text-sm text-[#c7c2b6] leading-relaxed">{clue.detailedDesc}</p>
              </div>
            </div>
          ) : (
            <div className="p-3.5 rounded-lg bg-[#111216] border border-[#2a2c34] text-xs text-[#a19e96]">
              Atmospheric observation recorded. No physical evidence recovered from this item.
            </div>
          )}
        </div>

        <div className="shrink-0 px-5 sm:px-6 py-4 bg-[#111216] border-t border-[#2a2c34] flex flex-wrap items-center justify-end gap-2.5">
          {clue && onAnalyzeClue && (
            <button
              onClick={() => onAnalyzeClue(clue)}
              className="px-3.5 py-2 rounded-lg bg-[#1e2026] hover:bg-[#2a2c34] border border-[#2a2c34] text-xs font-medium text-[#d4a853] flex items-center gap-1.5 cursor-pointer"
            >
              <Sparkles className="w-3.5 h-3.5" />
              <span>Analyze in Evidence Board</span>
            </button>
          )}

          {clue && activeSuspectInRoom && (
            <button
              onClick={() => onInterrogateWithClue(activeSuspectInRoom, clue)}
              className="px-3.5 py-2 rounded-lg bg-[#9f2b2b] hover:bg-[#b83333] text-xs font-semibold text-[#f3efe6] flex items-center gap-1.5 cursor-pointer"
            >
              <MessageSquare className="w-3.5 h-3.5" />
              <span>Confront {activeSuspectInRoom.name.split(" ")[0]}</span>
            </button>
          )}

          <button
            onClick={onClose}
            className="px-4 py-2 rounded-lg bg-[#d4a853] hover:bg-[#e0b866] text-[#0b0c0e] text-xs font-semibold cursor-pointer"
          >
            Continue
          </button>
        </div>
      </motion.div>
    </div>
  );
}

export default HotspotModal;
