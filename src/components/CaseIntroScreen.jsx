import React, { useState } from "react";
import { motion } from "motion/react";
import { CharacterPortrait } from "./CharacterPortrait";
import { NoirAtmosphere } from "./NoirAtmosphere";
import { NOIR_BACKDROPS } from "../utils/visualAssets";
import {
  ArrowLeft,
  ChevronRight,
  Dices,
  Loader2,
  MapPin,
  Clock,
  Users,
  Target,
  FileText,
  X,
} from "lucide-react";

export function CaseIntroScreen({
  story = {},
  suspects = [],
  victimImageUrl = null,
  coverImageUrl = null,
  difficulty = "medium",
  isGeneratingCase = false,
  onBackToLanding,
  onGenerateNewCase,
  onEnterCrimeScene,
}) {
  const [activeWindow, setActiveWindow] = useState("victim"); // "victim" | "objectives" | "suspects"
  const [selectedSuspectModal, setSelectedSuspectModal] = useState(null);

  const victim = story?.victim || {
    name: "Arthur Vance",
    age: 62,
    occupation: "Industrialist",
    timeOfDeath: "10:22 PM",
    discoveredAt: "10:48 PM",
    cause: "Blunt force trauma",
    scene: "The Study",
  };

  return (
    <div className="h-[100dvh] overflow-hidden bg-[#08090b] text-[#f3efe6] flex flex-col relative">
      {/* Atmospheric Backdrop */}
      <div className="absolute inset-0 pointer-events-none">
        <img
          src={coverImageUrl || NOIR_BACKDROPS.landing}
          alt="Case briefing ambient background"
          referrerPolicy="no-referrer"
          className="w-full h-full object-cover opacity-20"
        />
        <div className="absolute inset-0 bg-[#08090b]/82" />
        <NoirAtmosphere rain={false} fog grain spotlight="top" intensity="subtle" />
      </div>

      {/* Top Bar */}
      <header className="relative z-10 shrink-0 max-w-6xl w-full mx-auto px-4 sm:px-6 py-3 flex items-center justify-between gap-4 border-b border-[#2a2c34]">
        <button
          onClick={onBackToLanding}
          className="text-xs sm:text-sm text-[#a19e96] hover:text-[#f3efe6] flex items-center gap-1.5 cursor-pointer whitespace-nowrap shrink-0"
        >
          <ArrowLeft className="w-4 h-4" />
          <span>Title</span>
        </button>

        <span className="font-display text-base sm:text-lg font-bold text-[#f3efe6] truncate">
          Case Briefing
        </span>

        <button
          onClick={onGenerateNewCase}
          disabled={isGeneratingCase}
          className="px-3 py-1.5 rounded-lg bg-[#17181d] hover:bg-[#22242c] border border-[#2a2c34] text-xs font-medium text-[#d4a853] flex items-center gap-1.5 cursor-pointer whitespace-nowrap shrink-0 disabled:opacity-50"
        >
          {isGeneratingCase ? <Loader2 className="w-3.5 h-3.5 animate-spin" /> : <Dices className="w-3.5 h-3.5" />}
          <span>{isGeneratingCase ? "Drafting..." : "Reroll Case"}</span>
        </button>
      </header>

      {/* Main Responsive Container */}
      <motion.main
        initial={{ opacity: 0, y: 10 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ duration: 0.3, ease: [0.16, 1, 0.3, 1] }}
        className="relative z-10 flex-1 min-h-0 max-w-6xl w-full mx-auto px-4 sm:px-6 py-4 flex flex-col gap-3.5 overflow-hidden"
      >
        {/* Compact Case Headline */}
        <div className="shrink-0 space-y-1">
          <div className="flex flex-wrap items-center gap-2 text-xs font-mono text-[#d4a853]">
            <span>{story?.date || "October 14, 1938"}</span>
            <span aria-hidden="true">·</span>
            <span>{story?.locationName}</span>
            <span aria-hidden="true">·</span>
            <span className="capitalize">Difficulty: {difficulty}</span>
          </div>
          <h1 className="font-display text-2xl sm:text-3xl font-bold text-[#f3efe6] animate-noir-typewriter">
            {story?.title || "The Last Alibi"}
          </h1>
        </div>

        {/* Button Switcher Bar + Primary Enter Action */}
        <div className="shrink-0 flex flex-wrap items-center justify-between gap-2.5 border-y border-[#2a2c34] py-2.5">
          <div className="flex flex-wrap items-center gap-2">
            <button
              onClick={() => setActiveWindow("victim")}
              className={`px-3 py-1.5 rounded-lg text-xs font-medium flex items-center gap-1.5 border cursor-pointer transition-colors ${
                activeWindow === "victim"
                  ? "bg-[#d4a853] text-[#0b0c0e] border-[#d4a853] font-semibold"
                  : "bg-[#14151a] text-[#a19e96] border-[#2a2c34] hover:text-[#f3efe6]"
              }`}
            >
              <FileText className="w-3.5 h-3.5" />
              <span>Victim & Scene</span>
            </button>

            <button
              onClick={() => setActiveWindow("suspects")}
              className={`px-3 py-1.5 rounded-lg text-xs font-medium flex items-center gap-1.5 border cursor-pointer transition-colors ${
                activeWindow === "suspects"
                  ? "bg-[#d4a853] text-[#0b0c0e] border-[#d4a853] font-semibold"
                  : "bg-[#14151a] text-[#a19e96] border-[#2a2c34] hover:text-[#f3efe6]"
              }`}
            >
              <Users className="w-3.5 h-3.5" />
              <span>Suspects ({suspects.length})</span>
            </button>

            <button
              onClick={() => setActiveWindow("objectives")}
              className={`px-3 py-1.5 rounded-lg text-xs font-medium flex items-center gap-1.5 border cursor-pointer transition-colors ${
                activeWindow === "objectives"
                  ? "bg-[#d4a853] text-[#0b0c0e] border-[#d4a853] font-semibold"
                  : "bg-[#14151a] text-[#a19e96] border-[#2a2c34] hover:text-[#f3efe6]"
              }`}
            >
              <Target className="w-3.5 h-3.5" />
              <span>Objectives</span>
            </button>
          </div>

          <button
            onClick={onEnterCrimeScene}
            className="px-4 py-1.5 sm:px-5 sm:py-2 rounded-lg bg-[#9f2b2b] hover:bg-[#b83333] text-[#f3efe6] font-semibold text-xs sm:text-sm flex items-center gap-1.5 transition-colors cursor-pointer whitespace-nowrap shrink-0"
          >
            <span>Enter Crime Scene</span>
            <ChevronRight className="w-4 h-4" />
          </button>
        </div>

        {/* Active Window Content Area (Scroll-safe on tiny screens, never slices in half) */}
        <div className="flex-1 min-h-0 overflow-y-auto flex flex-col">
          <div className="my-auto py-1">
            {activeWindow === "victim" && (
              <div className="p-5 sm:p-6 rounded-xl bg-[#14151a] border border-[#2a2c34] space-y-4">
                <div className="flex items-start gap-4">
                  <CharacterPortrait
                    suspectId="victim"
                    portraitSvg="victim"
                    imageUrl={victimImageUrl}
                    name={victim.name}
                    size="md"
                  />
                  <div className="space-y-1 min-w-0">
                    <div className="text-xs font-mono text-[#f87171]">Deceased Victim</div>
                    <h2 className="font-display text-xl sm:text-2xl font-bold text-[#f3efe6]">
                      {victim.name}, Age {victim.age}
                    </h2>
                    <p className="text-xs sm:text-sm text-[#a19e96]">{victim.occupation}</p>
                  </div>
                </div>

                <div className="grid grid-cols-1 sm:grid-cols-3 gap-3 pt-3 border-t border-[#2a2c34] text-sm">
                  <div className="p-3 rounded-lg bg-[#111216] border border-[#2a2c34] space-y-1">
                    <div className="text-xs font-mono text-[#a19e96] flex items-center gap-1.5">
                      <MapPin className="w-3.5 h-3.5 text-[#d4a853]" />
                      <span>Crime Location</span>
                    </div>
                    <div className="text-[#f3efe6] font-medium">{victim.scene}</div>
                  </div>

                  <div className="p-3 rounded-lg bg-[#111216] border border-[#2a2c34] space-y-1">
                    <div className="text-xs font-mono text-[#a19e96] flex items-center gap-1.5">
                      <Clock className="w-3.5 h-3.5 text-[#d4a853]" />
                      <span>Estimated Window</span>
                    </div>
                    <div className="text-[#f3efe6] font-medium tabular-nums">
                      {victim.timeOfDeath} (Found {victim.discoveredAt})
                    </div>
                  </div>

                  <div className="p-3 rounded-lg bg-[#111216] border border-[#2a2c34] space-y-1">
                    <div className="text-xs font-mono text-[#a19e96]">Preliminary Cause of Death</div>
                    <div className="text-[#c7c2b6]">{victim.cause}</div>
                  </div>
                </div>

                <p className="text-xs sm:text-sm text-[#a19e96] leading-relaxed">
                  {story?.prologue}
                </p>
              </div>
            )}

            {activeWindow === "suspects" && (
              <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-3.5">
                {suspects.map((s) => (
                  <button
                    key={s.id}
                    type="button"
                    onClick={() => setSelectedSuspectModal(s)}
                    className="p-4 rounded-xl bg-[#14151a] hover:bg-[#191a21] border border-[#2a2c34] hover:border-[#d4a853] text-left space-y-3 transition-colors cursor-pointer flex flex-col justify-between"
                  >
                    <div className="space-y-2.5">
                      <div className="flex items-start gap-3">
                        <CharacterPortrait
                          suspectId={s.id}
                          portraitSvg={s.portraitSvg}
                          imageUrl={s.imageUrl}
                          imageStatus={s.imageStatus}
                          name={s.name}
                          size="sm"
                        />
                        <div className="min-w-0">
                          <h3 className="font-display font-bold text-base text-[#f3efe6] truncate">
                            {s.name}
                          </h3>
                          <div className="text-xs text-[#d4a853] truncate">{s.role}</div>
                          <div className="text-xs text-[#a19e96] font-mono tabular-nums mt-0.5">
                            Age {s.age}
                          </div>
                        </div>
                      </div>
                      <p className="text-xs text-[#a19e96] leading-relaxed line-clamp-3">
                        {s.personality}
                      </p>
                    </div>
                    <div className="text-[11px] font-mono text-[#d4a853] pt-2 border-t border-[#2a2c34]">
                      Click to inspect profile →
                    </div>
                  </button>
                ))}
              </div>
            )}

            {activeWindow === "objectives" && (
              <div className="p-5 sm:p-6 rounded-xl bg-[#14151a] border border-[#2a2c34] space-y-4">
                <div className="space-y-1">
                  <h2 className="font-display text-xl font-bold text-[#d4a853]">
                    Detective Investigation Objectives
                  </h2>
                  <p className="text-xs text-[#a19e96]">
                    Complete these steps before issuing your formal arrest warrant.
                  </p>
                </div>
                <div className="grid grid-cols-1 sm:grid-cols-2 gap-3.5 text-sm text-[#c7c2b6]">
                  <div className="p-4 rounded-lg bg-[#111216] border border-[#2a2c34]">
                    <div className="text-xs font-mono text-[#d4a853] mb-1">Step 01</div>
                    Inspect all five rooms to collect physical and documentary clues.
                  </div>
                  <div className="p-4 rounded-lg bg-[#111216] border border-[#2a2c34]">
                    <div className="text-xs font-mono text-[#d4a853] mb-1">Step 02</div>
                    Cross-examine all four suspects and watch for nervous tells or trembling under pressure.
                  </div>
                  <div className="p-4 rounded-lg bg-[#111216] border border-[#2a2c34]">
                    <div className="text-xs font-mono text-[#d4a853] mb-1">Step 03</div>
                    Present contradicting evidence to shatter fabricated alibis and make them spill the truth.
                  </div>
                  <div className="p-4 rounded-lg bg-[#111216] border border-[#2a2c34]">
                    <div className="text-xs font-mono text-[#d4a853] mb-1">Step 04</div>
                    File your final indictment naming killer, motive, and proof.
                  </div>
                </div>
              </div>
            )}
          </div>
        </div>
      </motion.main>

      {/* Suspect Profile Detail Modal */}
      {selectedSuspectModal && (
        <div className="fixed inset-0 z-50 bg-black/80 backdrop-blur-sm flex items-center justify-center p-4">
          <div className="w-full max-w-lg max-h-[90dvh] overflow-y-auto bg-[#14151a] border border-[#2a2c34] rounded-xl p-6 space-y-4 animate-noir-enter">
            <div className="flex items-start justify-between gap-4 border-b border-[#2a2c34] pb-4">
              <div className="flex items-center gap-3">
                <CharacterPortrait
                  suspectId={selectedSuspectModal.id}
                  portraitSvg={selectedSuspectModal.portraitSvg}
                  name={selectedSuspectModal.name}
                  size="md"
                />
                <div>
                  <h3 className="font-display text-xl font-bold text-[#f3efe6]">
                    {selectedSuspectModal.name}
                  </h3>
                  <div className="text-xs text-[#d4a853]">{selectedSuspectModal.role} · Age {selectedSuspectModal.age}</div>
                </div>
              </div>
              <button
                onClick={() => setSelectedSuspectModal(null)}
                className="p-1.5 rounded-lg text-[#a19e96] hover:text-[#f3efe6] cursor-pointer"
                aria-label="Close suspect detail"
              >
                <X className="w-4 h-4" />
              </button>
            </div>
            <p className="text-sm text-[#c7c2b6] leading-relaxed">{selectedSuspectModal.personality}</p>
            <div className="p-3.5 rounded-lg bg-[#111216] border border-[#2a2c34] space-y-1">
              <div className="text-xs font-mono text-[#a19e96]">Initial Statement</div>
              <p className="text-xs text-[#e5e0d5] italic">"{selectedSuspectModal.publicAlibi}"</p>
            </div>
            <div className="flex justify-end">
              <button
                onClick={() => setSelectedSuspectModal(null)}
                className="px-4 py-2 rounded-lg bg-[#d4a853] text-[#0b0c0e] text-xs font-semibold cursor-pointer"
              >
                Close Profile
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}

export default CaseIntroScreen;
