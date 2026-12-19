import React, { useState } from "react";
import { motion } from "motion/react";
import { NoirAtmosphere } from "./NoirAtmosphere";
import { NOIR_BACKDROPS } from "../utils/visualAssets";
import {
  Play,
  SlidersHorizontal,
  BookOpen,
  Award,
  Dices,
  X,
  Volume2,
  VolumeX,
  Check,
  Loader2,
  Compass,
  Sparkles,
} from "lucide-react";

const DIFFICULTIES = [
  {
    id: "easy",
    label: "Easy",
    summary: "Clearer forensic leads, 4 AI hints, and an inspection warning before a premature warrant.",
  },
  {
    id: "medium",
    label: "Medium",
    summary: "Balanced 1938 investigation. Cross-reference initials, timelines, and footwear treads. 2 hints.",
  },
  {
    id: "hard",
    label: "Hard",
    summary: "Subtle forensic trails, tougher suspect composure, overlapping red herrings, and 1 hint.",
  },
];

const SETTINGS_OPTIONS = [
  { id: "random", name: "Random Mystery Setting" },
  { id: "mansion", name: "Mansion" },
  { id: "hotel", name: "Hotel" },
  { id: "university", name: "University" },
  { id: "museum", name: "Museum" },
  { id: "cruise_ship", name: "Cruise Ship" },
  { id: "private_estate", name: "Private Estate" },
  { id: "office_building", name: "Office Building" },
  { id: "remote_village", name: "Remote Village" },
  { id: "historical_property", name: "Historical Property" },
  { id: "vance_manor", name: "Vance Manor Estate" },
  { id: "orient_express", name: "The Midnight Express" },
  { id: "biltmore_penthouse", name: "Grand Biltmore Penthouse" },
  { id: "blackwood_island", name: "Blackwood Island Lighthouse" },
];

const THEME_OPTIONS = [
  { id: "random", label: "Random Mystery Structure" },
  { id: "locked_room_mystery", label: "Locked-Room Mystery" },
  { id: "conflicting_alibis", label: "Conflicting Alibis" },
  { id: "missing_evidence", label: "Missing Evidence" },
  { id: "false_identity", label: "False Identity" },
  { id: "hidden_relationships", label: "Hidden Relationships" },
  { id: "contradictory_timelines", label: "Contradictory Timelines" },
  { id: "multiple_misleading_suspects", label: "Multiple Misleading Suspects" },
];

export function LandingScreen({
  story,
  coverImageUrl = null,
  hasAiKey,
  aiProvider,
  difficulty,
  onChangeDifficulty,
  preferredSetting,
  onChangePreferredSetting,
  mysteryType = "random",
  onChangeMysteryType,
  availableSettings = [],
  availableThemes = [],
  isAudioPlaying,
  onToggleAudio,
  isSfxEnabled = true,
  onToggleSfx,
  showSuggestions,
  onToggleSuggestions,
  isGeneratingCase,
  onStartInvestigation,
  onGenerateNewCase,
}) {
  const [modal, setModal] = useState(null); // "overview" | "howto" | "settings" | "credits" | "newcase" | null

  return (
    <div className="h-[100dvh] overflow-hidden bg-[#08090b] text-[#f3efe6] flex flex-col relative">
      {/* Cinematic Noir Hero Backdrop + Fog, Rain & Warm Lamp Lighting */}
      <div className="absolute inset-0 pointer-events-none">
        <img
          src={coverImageUrl || NOIR_BACKDROPS.landing}
          alt="Rain-lashed 1938 manor study during midnight storm"
          referrerPolicy="no-referrer"
          className="w-full h-full object-cover opacity-50 scale-[1.02]"
        />
        <div className="absolute inset-0 bg-gradient-to-r from-[#08090b] via-[#08090b]/82 to-[#08090b]/45" />
        <div className="absolute inset-0 bg-gradient-to-t from-[#08090b] via-transparent to-[#08090b]/75" />
        <NoirAtmosphere rain fog grain spotlight="left" intensity="medium" />
      </div>

      {/* Top Navigation Bar */}
      <header className="relative z-20 shrink-0 max-w-6xl w-full mx-auto px-4 sm:px-6 py-3.5 flex items-center justify-between gap-6 border-b border-[#2a2c34]/60">
        <span className="font-display text-lg sm:text-xl font-bold tracking-wide text-[#f3efe6] whitespace-nowrap shrink-0">
          The Last Alibi
        </span>

        <nav className="hidden md:flex items-center gap-6 text-sm text-[#a19e96]">
          <button
            onClick={() => setModal("overview")}
            className="hover:text-[#f3efe6] transition-colors whitespace-nowrap shrink-0 cursor-pointer"
          >
            Overview
          </button>
          <button
            onClick={() => setModal("howto")}
            className="hover:text-[#f3efe6] transition-colors whitespace-nowrap shrink-0 cursor-pointer"
          >
            How to Play
          </button>
          <button
            onClick={() => setModal("newcase")}
            className="hover:text-[#f3efe6] transition-colors whitespace-nowrap shrink-0 cursor-pointer"
          >
            New Case
          </button>
          <button
            onClick={() => setModal("settings")}
            className="hover:text-[#f3efe6] transition-colors whitespace-nowrap shrink-0 cursor-pointer"
          >
            Settings
          </button>
          <button
            onClick={() => setModal("credits")}
            className="hover:text-[#f3efe6] transition-colors whitespace-nowrap shrink-0 cursor-pointer"
          >
            Credits
          </button>
        </nav>

        <button
          onClick={onStartInvestigation}
          className="px-4 py-2 rounded-lg bg-[#d4a853] hover:bg-[#e0b866] text-[#0b0c0e] text-xs sm:text-sm font-semibold transition-all hover:-translate-y-0.5 whitespace-nowrap shrink-0 cursor-pointer shadow-lg shadow-black/40"
        >
          Start Investigation
        </button>
      </header>

      {/* Main Centered Hero Content */}
      <main className="relative z-10 flex-1 min-h-0 overflow-y-auto max-w-6xl w-full mx-auto px-4 sm:px-6 py-4 flex flex-col">
        <motion.div
          initial={{ opacity: 0, y: 14 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.45, ease: [0.16, 1, 0.3, 1] }}
          className="my-auto max-w-2xl space-y-4 sm:space-y-5 py-2"
        >
          <div className="flex flex-wrap items-center gap-2 text-xs text-[#d4a853] font-mono">
            <span>Autumn 1938</span>
            <span aria-hidden="true">·</span>
            <span>Interactive Murder Mystery</span>
            <span aria-hidden="true">·</span>
            <span>{hasAiKey ? `${aiProvider} Live Interrogation` : "Local Case Engine"}</span>
          </div>

          <div className="space-y-2">
            <motion.h1
              initial={{ opacity: 0, letterSpacing: "0.08em" }}
              animate={{ opacity: 1, letterSpacing: "0.02em" }}
              transition={{ duration: 0.65, ease: [0.16, 1, 0.3, 1] }}
              className="font-display text-4xl sm:text-6xl lg:text-7xl font-black tracking-tight text-[#f3efe6] leading-[0.98] drop-shadow-[0_6px_28px_rgba(0,0,0,0.85)]"
            >
              THE LAST ALIBI
            </motion.h1>
            <p
              className="font-display italic text-lg sm:text-2xl text-[#d4a853] leading-snug"
              style={{ textWrap: "balance" }}
            >
              One crime scene. Four alibis. Someone is lying before dawn.
            </p>
          </div>

          <p className="text-sm sm:text-base text-[#c7c2b6] leading-relaxed max-w-xl">
            Step inside a rain-lashed 1930s murder mystery. Inspect crime scene forensics, examine
            every suspect&apos;s demeanor under rising pressure, connect contradictions on your
            caseboard, and deliver an airtight indictment before morning breaks.
          </p>

          <div className="pt-1 flex flex-wrap items-center gap-2.5 sm:gap-3">
            <button
              onClick={onStartInvestigation}
              disabled={isGeneratingCase}
              className="px-5 py-2.5 sm:px-6 sm:py-3 rounded-lg bg-[#9f2b2b] hover:bg-[#b83333] text-[#f3efe6] font-semibold text-xs sm:text-sm flex items-center gap-2 transition-all hover:-translate-y-0.5 shadow-xl shadow-[#9f2b2b]/25 whitespace-nowrap shrink-0 cursor-pointer disabled:opacity-50"
            >
              <Play className="w-4 h-4 fill-current" />
              <span>Start Investigation</span>
            </button>

            <button
              onClick={() => setModal("newcase")}
              disabled={isGeneratingCase}
              className="px-4 py-2.5 sm:py-3 rounded-lg bg-[#14151a]/90 hover:bg-[#1e2026] text-[#f3efe6] border border-[#2a2c34] hover:border-[#d4a853]/60 font-medium text-xs sm:text-sm flex items-center gap-2 transition-colors whitespace-nowrap shrink-0 cursor-pointer disabled:opacity-50"
            >
              {isGeneratingCase ? <Loader2 className="w-4 h-4 animate-spin text-[#d4a853]" /> : <Dices className="w-4 h-4 text-[#d4a853]" />}
              <span>{isGeneratingCase ? "Drafting Case..." : "New Case"}</span>
            </button>

            <button
              onClick={() => setModal("overview")}
              className="px-4 py-2.5 sm:py-3 rounded-lg bg-[#14151a]/90 hover:bg-[#1e2026] text-[#c7c2b6] hover:text-[#f3efe6] border border-[#2a2c34] text-xs sm:text-sm font-medium flex items-center gap-2 transition-colors whitespace-nowrap shrink-0 cursor-pointer"
            >
              <Compass className="w-4 h-4 text-[#d4a853]" />
              <span>Case Overview</span>
            </button>

            <button
              onClick={onToggleAudio}
              className="px-3.5 py-2.5 sm:py-3 rounded-lg bg-[#14151a]/90 hover:bg-[#1e2026] text-[#c7c2b6] hover:text-[#f3efe6] border border-[#2a2c34] text-xs sm:text-sm font-medium flex items-center gap-2 transition-colors whitespace-nowrap shrink-0 cursor-pointer"
            >
              {isAudioPlaying ? <Volume2 className="w-4 h-4 text-[#d4a853]" /> : <VolumeX className="w-4 h-4" />}
              <span className="hidden sm:inline">{isAudioPlaying ? "Storm Audio On" : "Storm Audio"}</span>
            </button>

            <button
              onClick={() => setModal("howto")}
              className="px-3.5 py-2.5 rounded-lg bg-[#14151a]/90 hover:bg-[#1e2026] text-[#c7c2b6] hover:text-[#f3efe6] border border-[#2a2c34] text-xs font-medium flex items-center gap-1.5 transition-colors whitespace-nowrap shrink-0 cursor-pointer md:hidden"
            >
              <BookOpen className="w-4 h-4 text-[#d4a853]" />
              <span>How to Play</span>
            </button>

            <button
              onClick={() => setModal("settings")}
              className="px-3.5 py-2.5 rounded-lg bg-[#14151a]/90 hover:bg-[#1e2026] text-[#c7c2b6] hover:text-[#f3efe6] border border-[#2a2c34] text-xs font-medium flex items-center gap-1.5 transition-colors whitespace-nowrap shrink-0 cursor-pointer md:hidden"
            >
              <SlidersHorizontal className="w-4 h-4 text-[#d4a853]" />
              <span>Settings</span>
            </button>
          </div>
        </motion.div>
      </main>

      {/* Compact Active Case Status Footer */}
      {story?.caseName && (
        <footer className="relative z-10 shrink-0 max-w-6xl w-full mx-auto px-4 sm:px-6 py-3 border-t border-[#2a2c34]/70 flex flex-wrap items-center justify-between gap-3 text-xs text-[#a19e96]">
          <div className="truncate">
            Current Case on Desk: <span className="text-[#f3efe6] font-medium">{story.caseName}</span>
            <span aria-hidden="true"> · </span>
            <span>{story.locationName}</span>
          </div>
          <div className="flex items-center gap-4 font-mono tabular-nums shrink-0">
            <span>
              Difficulty: <strong className="text-[#d4a853] capitalize">{difficulty}</strong>
            </span>
            <button
              onClick={() => setModal("credits")}
              className="text-[#a19e96] hover:text-[#f3efe6] underline md:hidden cursor-pointer"
            >
              Credits
            </button>
          </div>
        </footer>
      )}

      {/* Case Overview Modal Window */}
      {modal === "overview" && (
        <div className="fixed inset-0 z-50 bg-black/80 backdrop-blur-sm flex items-center justify-center p-4">
          <div className="w-full max-w-3xl max-h-[90dvh] flex flex-col bg-[#14151a] border border-[#2a2c34] rounded-xl overflow-hidden animate-noir-enter">
            <div className="px-6 py-4 flex items-center justify-between border-b border-[#2a2c34]">
              <div className="flex items-center gap-2">
                <Compass className="w-5 h-5 text-[#d4a853]" />
                <h3 className="font-display text-xl font-bold text-[#f3efe6]">Investigation Overview</h3>
              </div>
              <button
                onClick={() => setModal(null)}
                className="p-2 rounded-lg text-[#a19e96] hover:text-[#f3efe6] hover:bg-[#1e2026] cursor-pointer"
                aria-label="Close modal"
              >
                <X className="w-4 h-4" />
              </button>
            </div>

            <div className="p-6 overflow-y-auto grid grid-cols-1 md:grid-cols-3 gap-4">
              <div className="p-4 rounded-lg bg-[#111216] border border-[#2a2c34] space-y-1.5">
                <div className="text-xs font-mono text-[#d4a853]">01. Explore & Collect</div>
                <h4 className="font-display text-base font-semibold text-[#f3efe6]">
                  Forensic Crime Scenes
                </h4>
                <p className="text-xs text-[#a19e96] leading-relaxed">
                  Search five distinct locations for shattered watches, footwear impressions, ledgers,
                  and monogrammed fabric.
                </p>
              </div>

              <div className="p-4 rounded-lg bg-[#111216] border border-[#2a2c34] space-y-1.5">
                <div className="text-xs font-mono text-[#d4a853]">02. Interrogate & Confront</div>
                <h4 className="font-display text-base font-semibold text-[#f3efe6]">
                  Dynamic Suspect Reactions
                </h4>
                <p className="text-xs text-[#a19e96] leading-relaxed">
                  Ask anything in plain English. Press suspects with proof until their voices tremble,
                  their stories slip, and they spill hidden truths.
                </p>
              </div>

              <div className="p-4 rounded-lg bg-[#111216] border border-[#2a2c34] space-y-1.5">
                <div className="text-xs font-mono text-[#d4a853]">03. Connect & Indict</div>
                <h4 className="font-display text-base font-semibold text-[#f3efe6]">
                  Evidence Board & Verdict
                </h4>
                <p className="text-xs text-[#a19e96] leading-relaxed">
                  Pin clues onto your interactive corkboard, analyze forensics with AI, and present your
                  reasoning for an ironclad conviction.
                </p>
              </div>
            </div>

            <div className="px-6 py-4 flex justify-end gap-3 border-t border-[#2a2c34]">
              <button
                onClick={() => setModal(null)}
                className="px-4 py-2 rounded-lg text-sm text-[#a19e96] hover:text-[#f3efe6] cursor-pointer"
              >
                Close
              </button>
              <button
                onClick={() => {
                  setModal(null);
                  onStartInvestigation();
                }}
                className="px-5 py-2 rounded-lg bg-[#d4a853] text-[#0b0c0e] text-sm font-semibold cursor-pointer"
              >
                Start Investigation
              </button>
            </div>
          </div>
        </div>
      )}

      {/* New Case Generator Modal */}
      {modal === "newcase" && (
        <div className="fixed inset-0 z-50 bg-black/80 backdrop-blur-sm flex items-center justify-center p-4">
          <div className="w-full max-w-lg max-h-[90dvh] flex flex-col bg-[#14151a] border border-[#2a2c34] rounded-xl p-6 space-y-5 overflow-y-auto animate-noir-enter">
            <div className="flex items-center justify-between">
              <h3 className="font-display text-xl font-bold text-[#f3efe6]">New Mystery Configuration</h3>
              <button
                onClick={() => setModal(null)}
                className="p-2 rounded-lg text-[#a19e96] hover:text-[#f3efe6] hover:bg-[#1e2026] cursor-pointer"
                aria-label="Close modal"
              >
                <X className="w-4 h-4" />
              </button>
            </div>

            <div className="space-y-2">
              <label className="text-xs font-mono text-[#a19e96] block">Case Setting</label>
              <select
                value={preferredSetting}
                onChange={(e) => onChangePreferredSetting(e.target.value)}
                className="w-full px-3 py-2.5 rounded-lg bg-[#0b0c0e] border border-[#2a2c34] text-sm text-[#f3efe6] focus:outline-none focus:border-[#d4a853]"
              >
                {(availableSettings.length ? [{ id: "random", name: "Random Mystery Setting" }, ...availableSettings] : SETTINGS_OPTIONS).map((opt) => (
                  <option key={opt.id} value={opt.id}>
                    {opt.name}
                  </option>
                ))}
              </select>
            </div>

            {onChangeMysteryType && (
              <div className="space-y-2">
                <label className="text-xs font-mono text-[#a19e96] block">Mystery Theme</label>
                <select
                  value={mysteryType}
                  onChange={(e) => onChangeMysteryType(e.target.value)}
                  className="w-full px-3 py-2.5 rounded-lg bg-[#0b0c0e] border border-[#2a2c34] text-sm text-[#f3efe6] focus:outline-none focus:border-[#d4a853]"
                >
                  {(availableThemes.length ? [{ id: "random", label: "Random Mystery Structure" }, ...availableThemes] : THEME_OPTIONS).map((opt) => (
                    <option key={opt.id} value={opt.id}>
                      {opt.label}
                    </option>
                  ))}
                </select>
              </div>
            )}

            <div className="space-y-2">
              <label className="text-xs font-mono text-[#a19e96] block">Investigation Difficulty</label>
              <div className="grid grid-cols-3 gap-2">
                {DIFFICULTIES.map((d) => (
                  <button
                    key={d.id}
                    type="button"
                    onClick={() => onChangeDifficulty(d.id)}
                    className={`px-3 py-2.5 rounded-lg border text-sm font-medium transition-colors cursor-pointer ${
                      difficulty === d.id
                        ? "bg-[#d4a853] text-[#0b0c0e] border-[#d4a853]"
                        : "bg-[#0b0c0e] text-[#c7c2b6] border-[#2a2c34] hover:border-[#4b4f5c]"
                    }`}
                  >
                    {d.label}
                  </button>
                ))}
              </div>
              <p className="text-xs text-[#a19e96] pt-1">
                {DIFFICULTIES.find((d) => d.id === difficulty)?.summary}
              </p>
            </div>

            <div className="pt-2 flex items-center justify-end gap-3 border-t border-[#2a2c34]">
              <button
                onClick={() => setModal(null)}
                className="px-4 py-2 rounded-lg text-sm text-[#a19e96] hover:text-[#f3efe6] cursor-pointer"
              >
                Cancel
              </button>
              <button
                onClick={async () => {
                  await onGenerateNewCase({
                    preferred_setting: preferredSetting,
                    mystery_type: mysteryType === "random" ? undefined : mysteryType,
                    difficulty,
                  });
                  setModal(null);
                  onStartInvestigation();
                }}
                disabled={isGeneratingCase}
                className="px-5 py-2.5 rounded-lg bg-[#9f2b2b] hover:bg-[#b83333] text-[#f3efe6] text-sm font-semibold flex items-center gap-2 cursor-pointer disabled:opacity-50"
              >
                {isGeneratingCase ? <Loader2 className="w-4 h-4 animate-spin" /> : <Dices className="w-4 h-4" />}
                <span>Create & Begin Case</span>
              </button>
            </div>
          </div>
        </div>
      )}

      {/* How to Play Modal */}
      {modal === "howto" && (
        <div className="fixed inset-0 z-50 bg-black/80 backdrop-blur-sm flex items-center justify-center p-4">
          <div className="w-full max-w-xl max-h-[90dvh] overflow-y-auto bg-[#14151a] border border-[#2a2c34] rounded-xl p-6 space-y-5 animate-noir-enter">
            <div className="flex items-center justify-between">
              <h3 className="font-display text-xl font-bold text-[#f3efe6]">How to Solve a Case</h3>
              <button
                onClick={() => setModal(null)}
                className="p-2 rounded-lg text-[#a19e96] hover:text-[#f3efe6] hover:bg-[#1e2026] cursor-pointer"
                aria-label="Close modal"
              >
                <X className="w-4 h-4" />
              </button>
            </div>
            <ol className="space-y-3 text-sm text-[#c7c2b6] list-decimal pl-5 leading-relaxed">
              <li>
                <strong className="text-[#f3efe6]">Search Every Room:</strong> Switch between the five locations and
                inspect highlighted objects to collect forensic evidence.
              </li>
              <li>
                <strong className="text-[#f3efe6]">Analyze & Connect:</strong> Open the Evidence Board to run AI forensic
                analysis, pin cards onto the visual corkboard, and write theories in your Detective Journal.
              </li>
              <li>
                <strong className="text-[#f3efe6]">Interrogate & Watch Reactions:</strong> Question suspects in natural
                language and present clues directly. Listen closely as suspects tremble, hesitate, and spill hidden truths under pressure.
              </li>
              <li>
                <strong className="text-[#f3efe6]">Make Your Accusation:</strong> Choose the murderer, motive, and smoking-gun
                evidence, explain your reasoning, and read the morning report.
              </li>
            </ol>
            <div className="flex justify-end pt-2 border-t border-[#2a2c34]">
              <button
                onClick={() => setModal(null)}
                className="px-4 py-2 rounded-lg bg-[#d4a853] text-[#0b0c0e] text-sm font-semibold cursor-pointer"
              >
                Got It
              </button>
            </div>
          </div>
        </div>
      )}

      {/* Settings Modal */}
      {modal === "settings" && (
        <div className="fixed inset-0 z-50 bg-black/80 backdrop-blur-sm flex items-center justify-center p-4">
          <div className="w-full max-w-md max-h-[90dvh] overflow-y-auto bg-[#14151a] border border-[#2a2c34] rounded-xl p-6 space-y-5 animate-noir-enter">
            <div className="flex items-center justify-between">
              <h3 className="font-display text-xl font-bold text-[#f3efe6]">Investigation Settings</h3>
              <button
                onClick={() => setModal(null)}
                className="p-2 rounded-lg text-[#a19e96] hover:text-[#f3efe6] hover:bg-[#1e2026] cursor-pointer"
                aria-label="Close modal"
              >
                <X className="w-4 h-4" />
              </button>
            </div>

            <div className="space-y-4">
              <div className="flex items-center justify-between gap-4 py-2 border-b border-[#2a2c34]">
                <div>
                  <div className="text-sm font-medium text-[#f3efe6]">Ambient Storm Audio</div>
                  <div className="text-xs text-[#a19e96]">Synthesized rain and distant thunder</div>
                </div>
                <button
                  onClick={onToggleAudio}
                  className={`px-3 py-2 rounded-lg border text-xs font-medium flex items-center gap-2 cursor-pointer ${
                    isAudioPlaying
                      ? "bg-[#d4a853] text-[#0b0c0e] border-[#d4a853]"
                      : "bg-[#0b0c0e] text-[#c7c2b6] border-[#2a2c34]"
                  }`}
                >
                  {isAudioPlaying ? <Volume2 className="w-4 h-4" /> : <VolumeX className="w-4 h-4" />}
                  <span>{isAudioPlaying ? "On" : "Off"}</span>
                </button>
              </div>

              <div className="flex items-center justify-between gap-4 py-2 border-b border-[#2a2c34]">
                <div>
                  <div className="text-sm font-medium text-[#f3efe6]">Sound Effects</div>
                  <div className="text-xs text-[#a19e96]">Chimes for discoveries, contradictions &amp; awards</div>
                </div>
                <button
                  onClick={onToggleSfx}
                  className={`px-3 py-2 rounded-lg border text-xs font-medium flex items-center gap-1.5 cursor-pointer ${
                    isSfxEnabled
                      ? "bg-[#d4a853] text-[#0b0c0e] border-[#d4a853]"
                      : "bg-[#0b0c0e] text-[#c7c2b6] border-[#2a2c34]"
                  }`}
                >
                  {isSfxEnabled ? <Sparkles className="w-3.5 h-3.5" /> : <VolumeX className="w-3.5 h-3.5" />}
                  <span>{isSfxEnabled ? "Enabled" : "Muted"}</span>
                </button>
              </div>

              <div className="flex items-center justify-between gap-4 py-2 border-b border-[#2a2c34]">
                <div>
                  <div className="text-sm font-medium text-[#f3efe6]">Suggested Beginner Questions</div>
                  <div className="text-xs text-[#a19e96]">Display quick inquiry prompts in interrogation</div>
                </div>
                <button
                  onClick={onToggleSuggestions}
                  className={`px-3 py-2 rounded-lg border text-xs font-medium flex items-center gap-1.5 cursor-pointer ${
                    showSuggestions
                      ? "bg-[#d4a853] text-[#0b0c0e] border-[#d4a853]"
                      : "bg-[#0b0c0e] text-[#c7c2b6] border-[#2a2c34]"
                  }`}
                >
                  {showSuggestions && <Check className="w-3.5 h-3.5" />}
                  <span>{showSuggestions ? "Enabled" : "Hidden"}</span>
                </button>
              </div>

              <div className="space-y-2">
                <div className="text-sm font-medium text-[#f3efe6]">Default Difficulty</div>
                <div className="grid grid-cols-3 gap-2">
                  {DIFFICULTIES.map((d) => (
                    <button
                      key={d.id}
                      onClick={() => onChangeDifficulty(d.id)}
                      className={`py-2 rounded-lg border text-xs font-medium cursor-pointer ${
                        difficulty === d.id
                          ? "bg-[#d4a853] text-[#0b0c0e] border-[#d4a853]"
                          : "bg-[#0b0c0e] text-[#c7c2b6] border-[#2a2c34]"
                      }`}
                    >
                      {d.label}
                    </button>
                  ))}
                </div>
              </div>
            </div>

            <div className="flex justify-end pt-2">
              <button
                onClick={() => setModal(null)}
                className="px-4 py-2 rounded-lg bg-[#1e2026] hover:bg-[#2a2c34] text-[#f3efe6] text-sm cursor-pointer"
              >
                Done
              </button>
            </div>
          </div>
        </div>
      )}

      {/* Credits Modal */}
      {modal === "credits" && (
        <div className="fixed inset-0 z-50 bg-black/80 backdrop-blur-sm flex items-center justify-center p-4">
          <div className="w-full max-w-md bg-[#14151a] border border-[#2a2c34] rounded-xl p-6 space-y-4 animate-noir-enter">
            <div className="flex items-center justify-between">
              <div className="flex items-center gap-2">
                <Award className="w-5 h-5 text-[#d4a853]" />
                <h3 className="font-display text-xl font-bold text-[#f3efe6]">Credits</h3>
              </div>
              <button
                onClick={() => setModal(null)}
                className="p-2 rounded-lg text-[#a19e96] hover:text-[#f3efe6] hover:bg-[#1e2026] cursor-pointer"
                aria-label="Close modal"
              >
                <X className="w-4 h-4" />
              </button>
            </div>
            <div className="text-sm text-[#c7c2b6] space-y-2.5 leading-relaxed">
              <p>
                <strong className="text-[#f3efe6]">The Last Alibi</strong> is an interactive AI-powered
                1930s detective mystery featuring deterministic case architecture, adaptive suspect
                memory, and natural-language forensic interrogation.
              </p>
              <p className="text-xs text-[#a19e96]">
                Stack: React 19 · Tailwind CSS · Python Flask REST API · Free-Tier AI Engine · Web Audio Synthesizer.
              </p>
            </div>
            <div className="flex justify-end pt-2 border-t border-[#2a2c34]">
              <button
                onClick={() => setModal(null)}
                className="px-4 py-2 rounded-lg bg-[#d4a853] text-[#0b0c0e] text-sm font-semibold cursor-pointer"
              >
                Close
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}

export default LandingScreen;
