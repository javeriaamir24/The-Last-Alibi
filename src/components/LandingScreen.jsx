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
  ChevronDown,
  Shield,
  MessageSquare,
  FolderArchive,
  Trophy,
  Brain,
  Image as ImageIcon,
} from "lucide-react";

const DIFFICULTIES = [
  {
    id: "easy",
    label: "Easy",
    summary: "Clearer forensic leads, 4 bureau hints, and an inspection warning before a premature warrant.",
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

const CASE_FILE_SHOWCASE = [
  { id: "vance_manor", title: "Vance Manor Estate", era: "October 1938", tag: "Classic Noir", desc: "A storm-bound manor where an industrialist falls behind a locked study door." },
  { id: "orient_express", title: "The Midnight Express", era: "November 1938", tag: "Locked Carriage", desc: "Snowbound in an Alpine pass with four passengers sharing a single corridor." },
  { id: "museum", title: "The Ashworth Museum", era: "November 1938", tag: "Antiquities", desc: "A curator found dead beside priceless archives during a midnight sleet storm." },
  { id: "cruise_ship", title: "SS Aurelia Liner", era: "September 1938", tag: "High Seas", desc: "No escape, no shore leave — a passenger disappears under a North Atlantic gale." },
  { id: "hotel", title: "The Grand Savoy Hotel", era: "November 1938", tag: "Alibi Web", desc: "Conflicting switchboard logs and lobby accounts tangle inside a foggy hotel." },
  { id: "blackwood_island", title: "Blackwood Lighthouse", era: "September 1938", tag: "Isolated", desc: "A remote coastal beacon cut off from the mainland before sunrise." },
];

export function LandingScreen({
  story,
  coverImageUrl = null,
  currentUser = null,
  hasActiveInvestigation = false,
  onContinueInvestigation,
  onOpenAuth,
  onOpenHub,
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
    <div className="min-h-[100dvh] bg-[#08090b] text-[#f3efe6] flex flex-col relative overflow-x-hidden scroll-smooth">
      {/* Sticky Top Navigation Bar */}
      <header className="sticky top-0 z-30 shrink-0 w-full bg-[#08090b]/85 backdrop-blur-md border-b border-[#2a2c34]/60">
        <div className="max-w-6xl w-full mx-auto px-4 sm:px-6 py-3 flex items-center justify-between gap-4">
          <span className="font-display text-lg sm:text-xl font-bold tracking-wide text-[#f3efe6] whitespace-nowrap shrink-0">
            The Last Alibi
          </span>

          <nav className="hidden md:flex items-center gap-6 text-sm text-[#a19e96]">
            <a href="#case-files" className="hover:text-[#f3efe6] transition-colors whitespace-nowrap shrink-0">
              Case Files
            </a>
            <a href="#how-to-play" className="hover:text-[#f3efe6] transition-colors whitespace-nowrap shrink-0">
              How to Play
            </a>
            <a href="#features" className="hover:text-[#f3efe6] transition-colors whitespace-nowrap shrink-0">
              Features
            </a>
            <button
              onClick={() => {
                if (!currentUser) {
                  onOpenAuth?.("login");
                  return;
                }
                setModal("newcase");
              }}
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
          </nav>

          <div className="flex items-center gap-2 shrink-0">
            {onOpenHub && (
              <button
                onClick={() => onOpenHub("leaderboard")}
                className="hidden sm:inline-flex px-3 py-2 rounded-lg bg-[#14151a]/90 border border-[#2a2c34] hover:border-[#d4a853]/60 text-xs text-[#d4a853] cursor-pointer whitespace-nowrap"
              >
                Leaderboard
              </button>
            )}
            {currentUser ? (
              <button
                onClick={() => onOpenHub?.("dashboard")}
                className="px-3 py-2 rounded-lg bg-[#14151a]/90 border border-[#d4a853]/60 text-xs text-[#f3efe6] cursor-pointer whitespace-nowrap"
              >
                {currentUser.username}
              </button>
            ) : (
              onOpenAuth && (
                <button
                  onClick={() => onOpenAuth("login")}
                  className="px-3 py-2 rounded-lg bg-[#14151a]/90 border border-[#2a2c34] hover:border-[#4b4f5c] text-xs text-[#c7c2b6] hover:text-[#f3efe6] cursor-pointer whitespace-nowrap"
                >
                  Sign In
                </button>
              )
            )}
            <button
              onClick={hasActiveInvestigation && onContinueInvestigation ? onContinueInvestigation : onStartInvestigation}
              className="px-4 py-2 rounded-lg bg-[#d4a853] hover:bg-[#e0b866] text-[#0b0c0e] text-xs sm:text-sm font-semibold transition-all hover:-translate-y-0.5 whitespace-nowrap shrink-0 cursor-pointer shadow-lg shadow-black/40"
            >
              {hasActiveInvestigation ? "Continue Case" : "Start Investigation"}
            </button>
          </div>
        </div>
      </header>

      {/* Full-Viewport Cinematic Hero */}
      <section className="relative min-h-[calc(100dvh-60px)] flex flex-col justify-between overflow-hidden">
        <div className="absolute inset-0 pointer-events-none">
          <motion.img
            initial={{ opacity: 0, scale: 1.06 }}
            animate={{ opacity: 0.52, scale: 1.02 }}
            transition={{ duration: 0.9, ease: [0.16, 1, 0.3, 1] }}
            src={coverImageUrl || NOIR_BACKDROPS.landing}
            alt="Rain-lashed 1938 manor study during midnight storm"
            referrerPolicy="no-referrer"
            className="w-full h-full object-cover"
          />
          <div className="absolute inset-0 bg-gradient-to-r from-[#08090b] via-[#08090b]/82 to-[#08090b]/45" />
          <div className="absolute inset-0 bg-gradient-to-t from-[#08090b] via-transparent to-[#08090b]/70" />
          <NoirAtmosphere rain fog grain spotlight="left" intensity="medium" />
        </div>

        <div className="relative z-10 flex-1 max-w-6xl w-full mx-auto px-4 sm:px-6 py-10 flex flex-col justify-center">
          <motion.div
            initial={{ opacity: 0, y: 16 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.5, ease: [0.16, 1, 0.3, 1] }}
            className="max-w-2xl space-y-5"
          >
            <motion.div
              initial={{ opacity: 0 }}
              animate={{ opacity: 1 }}
              transition={{ delay: 0.1, duration: 0.45 }}
              className="flex flex-wrap items-center gap-2 text-xs text-[#d4a853] font-mono"
            >
              <span>Autumn 1938</span>
              <span aria-hidden="true">·</span>
              <span>Classified Murder Mystery</span>
              <span aria-hidden="true">·</span>
              <span>Live Suspect Interrogation</span>
            </motion.div>

            <div className="space-y-2.5">
              <motion.h1
                initial={{ opacity: 0, letterSpacing: "0.09em" }}
                animate={{ opacity: 1, letterSpacing: "0.02em" }}
                transition={{ delay: 0.18, duration: 0.7, ease: [0.16, 1, 0.3, 1] }}
                className="font-display text-5xl sm:text-6xl lg:text-7xl font-black tracking-tight text-[#f3efe6] leading-[0.98] drop-shadow-[0_6px_28px_rgba(0,0,0,0.85)]"
              >
                THE LAST ALIBI
              </motion.h1>
              <motion.p
                initial={{ opacity: 0, y: 8 }}
                animate={{ opacity: 1, y: 0 }}
                transition={{ delay: 0.38, duration: 0.5 }}
                className="font-display italic text-lg sm:text-2xl text-[#d4a853] leading-snug"
                style={{ textWrap: "balance" }}
              >
                One crime scene. Conflicting alibis. Someone is lying before dawn.
              </motion.p>
            </div>

            <motion.p
              initial={{ opacity: 0 }}
              animate={{ opacity: 1 }}
              transition={{ delay: 0.48, duration: 0.5 }}
              className="text-sm sm:text-base text-[#c7c2b6] leading-relaxed max-w-xl"
            >
              Step inside a rain-lashed 1930s murder investigation. Search crime scenes, read each
              suspect&apos;s behavior beneath the surface, link contradictions on your corkboard, and
              deliver an airtight indictment before morning breaks.
            </motion.p>

            <motion.div
              initial={{ opacity: 0, y: 10 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ delay: 0.58, duration: 0.45 }}
              className="pt-1 flex flex-wrap items-center gap-2.5 sm:gap-3"
            >
              {hasActiveInvestigation && onContinueInvestigation && (
                <button
                  onClick={onContinueInvestigation}
                  className="px-5 py-2.5 sm:px-6 sm:py-3 rounded-lg bg-[#d4a853] hover:bg-[#e0b866] text-[#0b0c0e] font-semibold text-xs sm:text-sm flex items-center gap-2 transition-all hover:-translate-y-0.5 shadow-xl shadow-black/40 whitespace-nowrap shrink-0 cursor-pointer"
                >
                  <Play className="w-4 h-4 fill-current" />
                  <span>Continue Investigation</span>
                </button>
              )}

              <button
                onClick={onStartInvestigation}
                disabled={isGeneratingCase}
                className="px-5 py-2.5 sm:px-6 sm:py-3 rounded-lg bg-[#9f2b2b] hover:bg-[#b83333] text-[#f3efe6] font-semibold text-xs sm:text-sm flex items-center gap-2 transition-all hover:-translate-y-0.5 shadow-xl shadow-[#9f2b2b]/25 whitespace-nowrap shrink-0 cursor-pointer disabled:opacity-50"
              >
                <Play className="w-4 h-4 fill-current" />
                <span>{hasActiveInvestigation ? "Case Briefing" : "Start Investigation"}</span>
              </button>

              <button
                onClick={() => {
                  if (!currentUser) {
                    onOpenAuth?.("login");
                    return;
                  }
                  setModal("newcase");
                }}
                disabled={isGeneratingCase}
                className="px-4 py-2.5 sm:py-3 rounded-lg bg-[#14151a]/90 hover:bg-[#1e2026] text-[#f3efe6] border border-[#2a2c34] hover:border-[#d4a853]/60 font-medium text-xs sm:text-sm flex items-center gap-2 transition-colors whitespace-nowrap shrink-0 cursor-pointer disabled:opacity-50"
              >
                {isGeneratingCase ? <Loader2 className="w-4 h-4 animate-spin text-[#d4a853]" /> : <Dices className="w-4 h-4 text-[#d4a853]" />}
                <span>{isGeneratingCase ? "Drafting Case..." : "New Case"}</span>
              </button>

              <button
                onClick={onToggleAudio}
                className="px-3.5 py-2.5 sm:py-3 rounded-lg bg-[#14151a]/90 hover:bg-[#1e2026] text-[#c7c2b6] hover:text-[#f3efe6] border border-[#2a2c34] text-xs sm:text-sm font-medium flex items-center gap-2 transition-colors whitespace-nowrap shrink-0 cursor-pointer"
              >
                {isAudioPlaying ? <Volume2 className="w-4 h-4 text-[#d4a853]" /> : <VolumeX className="w-4 h-4" />}
                <span className="hidden sm:inline">{isAudioPlaying ? "Storm Audio On" : "Storm Audio"}</span>
              </button>
            </motion.div>
          </motion.div>
        </div>

        {/* Hero Bottom Desk Strip + Scroll Cue */}
        <div className="relative z-10 max-w-6xl w-full mx-auto px-4 sm:px-6 py-3 border-t border-[#2a2c34]/60 flex flex-wrap items-center justify-between gap-3 text-xs text-[#a19e96]">
          <div className="truncate">
            Active File:{" "}
            <span className="text-[#f3efe6] font-medium">{story?.caseName || "Vance Manor"}</span>
            {story?.locationName && (
              <>
                <span aria-hidden="true"> · </span>
                <span>{story.locationName}</span>
              </>
            )}
          </div>
          <a href="#case-files" className="inline-flex items-center gap-1 font-mono text-[#d4a853] hover:text-[#e0b866]">
            <span>Explore Dossiers</span>
            <ChevronDown className="w-3.5 h-3.5 animate-bounce" />
          </a>
        </div>
      </section>

      {/* Case Files Showcase Section */}
      <section id="case-files" className="relative z-10 max-w-6xl w-full mx-auto px-4 sm:px-6 py-16 space-y-8 border-t border-[#2a2c34]/60">
        <div className="space-y-2">
          <div className="text-xs font-mono text-[#d4a853] uppercase tracking-widest">Bureau Archives</div>
          <h2 className="font-display text-3xl sm:text-4xl font-bold text-[#f3efe6]">Select a Case Setting</h2>
          <p className="text-sm text-[#a19e96] max-w-2xl">
            Every mystery generates unique suspects, motives, timelines, clues, and a hidden solution.
          </p>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
          {CASE_FILE_SHOWCASE.map((cf, i) => (
            <motion.button
              key={cf.id}
              type="button"
              initial={{ opacity: 0, y: 14 }}
              whileInView={{ opacity: 1, y: 0 }}
              viewport={{ once: true, amount: 0.2 }}
              transition={{ delay: i * 0.05, duration: 0.35 }}
              onClick={() => {
                onChangePreferredSetting(cf.id);
                setModal("newcase");
              }}
              className="text-left p-5 rounded-xl bg-[#111216] border border-[#2a2c34] hover:border-[#d4a853]/60 transition-all hover:-translate-y-0.5 space-y-2.5 cursor-pointer group"
            >
              <div className="flex items-center justify-between text-[11px] font-mono">
                <span className="text-[#d4a853]">{cf.tag}</span>
                <span className="text-[#a19e96]">{cf.era}</span>
              </div>
              <h3 className="font-display text-xl font-bold text-[#f3efe6] group-hover:text-[#d4a853] transition-colors">
                {cf.title}
              </h3>
              <p className="text-xs text-[#a19e96] leading-relaxed">{cf.desc}</p>
              <div className="pt-1 text-xs font-mono text-[#d4a853]">Configure Case →</div>
            </motion.button>
          ))}
        </div>
      </section>

      {/* How to Play Section */}
      <section id="how-to-play" className="relative z-10 max-w-6xl w-full mx-auto px-4 sm:px-6 py-16 space-y-8 border-t border-[#2a2c34]/60">
        <div className="space-y-2">
          <div className="text-xs font-mono text-[#d4a853] uppercase tracking-widest">Field Manual</div>
          <h2 className="font-display text-3xl sm:text-4xl font-bold text-[#f3efe6]">How to Solve a Case</h2>
        </div>

        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
          {[
            { num: "01", title: "Inspect Crime Scenes", desc: "Explore five rooms to uncover watches, ledgers, footwear traces, and hidden documents." },
            { num: "02", title: "Interrogate & Observe", desc: "Question suspects in plain English and watch their behavior shift when you press contradictions." },
            { num: "03", title: "Build Your Board", desc: "Pin clues and suspects onto the corkboard, run forensic analysis, and note timeline gaps." },
            { num: "04", title: "Deliver the Verdict", desc: "Submit an evidence-backed accusation for a server-verified score and leaderboard ranking." },
          ].map((step) => (
            <motion.div
              key={step.num}
              initial={{ opacity: 0, y: 12 }}
              whileInView={{ opacity: 1, y: 0 }}
              viewport={{ once: true, amount: 0.2 }}
              transition={{ duration: 0.35 }}
              className="p-5 rounded-xl bg-[#111216] border border-[#2a2c34] space-y-2"
            >
              <div className="text-xs font-mono text-[#d4a853]">Step {step.num}</div>
              <h3 className="font-display text-lg font-bold text-[#f3efe6]">{step.title}</h3>
              <p className="text-xs text-[#a19e96] leading-relaxed">{step.desc}</p>
            </motion.div>
          ))}
        </div>
      </section>

      {/* Authentic Implemented Features Section */}
      <section id="features" className="relative z-10 max-w-6xl w-full mx-auto px-4 sm:px-6 py-16 space-y-8 border-t border-[#2a2c34]/60">
        <div className="space-y-2">
          <div className="text-xs font-mono text-[#d4a853] uppercase tracking-widest">Case Craft</div>
          <h2 className="font-display text-3xl sm:text-4xl font-bold text-[#f3efe6]">Built for Real Deduction</h2>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
          {[
            { Icon: Brain, title: "Original Case Files", desc: "Every investigation draws from classic detective mystery structures with fresh suspects, motives, timelines, and hidden solutions." },
            { Icon: MessageSquare, title: "Behavioral Interrogation", desc: "Watch how suspects react under questioning — you read hesitation, defensiveness, and contradictions yourself." },
            { Icon: FolderArchive, title: "Evidence Board & Corkboard", desc: "Collect physical exhibits, link suspects and clues visually, inspect timelines, and keep private detective notes." },
            { Icon: ImageIcon, title: "1938 Noir Atmosphere", desc: "Period-authentic case files, suspect portraits, crime scenes, and physical exhibits tailored to each mystery." },
            { Icon: Shield, title: "Sealed Case Solutions", desc: "Every suspect's secrets remain locked in the Bureau archives until you deliver your final indictment." },
            { Icon: Trophy, title: "Detective Rankings", desc: "Track solved cases, protect your best record on replays, and climb the Detective Bureau rankings." },
          ].map(({ Icon, title, desc }) => (
            <div key={title} className="p-5 rounded-xl bg-[#111216] border border-[#2a2c34] space-y-2">
              <Icon className="w-5 h-5 text-[#d4a853]" />
              <h3 className="font-display text-lg font-bold text-[#f3efe6]">{title}</h3>
              <p className="text-xs text-[#a19e96] leading-relaxed">{desc}</p>
            </div>
          ))}
        </div>
      </section>

      {/* Footer */}
      <footer className="relative z-10 border-t border-[#2a2c34] bg-[#0b0c0e]">
        <div className="max-w-6xl mx-auto px-4 sm:px-6 py-8 flex flex-col sm:flex-row items-center justify-between gap-4 text-xs text-[#a19e96]">
          <div>
            <span className="font-display font-bold text-[#f3efe6]">The Last Alibi</span>
            <span className="mx-2">·</span>
            <span>Interactive fictional murder mystery inspired by documented investigative patterns.</span>
          </div>
          <div className="flex items-center gap-4">
            <button onClick={() => setModal("credits")} className="hover:text-[#f3efe6] cursor-pointer">
              Credits
            </button>
            {onOpenHub && (
              <button onClick={() => onOpenHub("leaderboard")} className="hover:text-[#d4a853] cursor-pointer">
                Leaderboard
              </button>
            )}
            {onOpenAuth && !currentUser && (
              <button onClick={() => onOpenAuth("login")} className="hover:text-[#f3efe6] cursor-pointer">
                Sign In
              </button>
            )}
          </div>
        </div>
      </footer>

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
                  Pin clues onto your interactive corkboard, run forensic lab examinations, and present your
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
                <strong className="text-[#f3efe6]">Analyze & Connect:</strong> Open the Evidence Board to run forensic
                laboratory analysis, pin cards onto the visual corkboard, and write theories in your Detective Journal.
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
                <strong className="text-[#f3efe6]">The Last Alibi</strong> is an interactive 1930s detective
                mystery featuring original case files, adaptive suspect memory, and natural-language
                forensic interrogation.
              </p>
              <p className="text-xs text-[#a19e96]">
                Set in Autumn 1938 · Detective Bureau Case Archives.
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
