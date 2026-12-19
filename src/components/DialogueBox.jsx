import React, { useState, useRef, useEffect } from "react";
import { motion, AnimatePresence } from "motion/react";
import { CharacterPortrait } from "./CharacterPortrait";
import { NoirAtmosphere } from "./NoirAtmosphere";
import { NOIR_BACKDROPS } from "../utils/visualAssets";
import {
  Send,
  FileSearch,
  AlertTriangle,
  CheckCircle2,
  History,
  X,
  Users,
  ShieldAlert,
  FileText,
  Activity,
} from "lucide-react";

const STATE_META = {
  composed: { label: "Composed", bar: "bg-[#5f6473]", tone: "text-[#a19e96]" },
  guarded: { label: "Guarded", bar: "bg-[#8d7643]", tone: "text-[#d4a853]" },
  defensive: { label: "Defensive", bar: "bg-[#d4a853]", tone: "text-[#e0b866]" },
  agitated: { label: "Agitated", bar: "bg-[#b83333]", tone: "text-[#fca5a5]" },
  breaking_down: { label: "Breaking Down", bar: "bg-[#dc2626]", tone: "text-[#f87171]" },
};

export function DialogueBox({
  suspects = [],
  suspect,
  onSelectSuspect,
  stress = 30,
  psychologicalState = "composed",
  trackerState = {},
  dialogueHistory = [],
  discoveredClues = [],
  onSendMessage,
  isLoading = false,
  aiErrorNotice = null,
  showSuggestions = true,
  victimName = "the victim",
}) {
  const [questionInput, setQuestionInput] = useState("");
  const [selectedClueId, setSelectedClueId] = useState("");
  const [activeModal, setActiveModal] = useState(null); // "alibi" | "contradictions" | "transcript" | "evidence" | null
  const chatBottomRef = useRef(null);

  useEffect(() => {
    chatBottomRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [dialogueHistory, isLoading]);

  if (!suspect) return null;

  const contradictions = trackerState?.exposedContradictions || [];
  const lastDelta = trackerState?.lastStressDelta ?? 0;
  const stateMeta = STATE_META[psychologicalState] || STATE_META.composed;
  const cooperationLabel = trackerState?.cooperationLabel || "Willing";

  const suggestedQuestions = [
    `Where exactly were you when ${victimName} was killed?`,
    `What was your real relationship with ${victimName}?`,
    `Did you hear or see anyone near the crime scene tonight?`,
    `What were you wearing and carrying earlier this evening?`,
  ];

  const handleSubmit = (textOverride) => {
    const chosenClue = discoveredClues.find((c) => c.id === selectedClueId);
    const q = (
      textOverride ??
      (questionInput.trim() ||
        (chosenClue ? `Explain your connection to this evidence: ${chosenClue.name}` : ""))
    ).trim();
    if (!q || isLoading) return;

    onSendMessage(q, selectedClueId || null);
    if (!textOverride) setQuestionInput("");
    setSelectedClueId("");
    setActiveModal(null);
  };

  return (
    <div className="h-full min-h-0 flex flex-col gap-2.5 animate-noir-enter">
      {/* Suspect Switcher Strip */}
      <div className="shrink-0 flex items-center gap-2 overflow-x-auto no-scrollbar">
        <span className="text-xs font-mono text-[#a19e96] shrink-0 flex items-center gap-1.5 mr-1">
          <Users className="w-3.5 h-3.5 text-[#d4a853]" />
          <span className="hidden sm:inline">Suspects:</span>
        </span>
        {suspects.map((s) => {
          const isCurrent = s.id === suspect.id;
          const sStress = s.currentStress ?? s.stressBase ?? 30;
          return (
            <button
              key={s.id}
              onClick={() => onSelectSuspect(s)}
              className={`px-3 py-1.5 rounded-lg border text-xs font-medium flex items-center gap-2 transition-colors whitespace-nowrap shrink-0 cursor-pointer ${
                isCurrent
                  ? "bg-[#1e2026] text-[#f3efe6] border-[#d4a853]"
                  : "bg-[#14151a] text-[#a19e96] border-[#2a2c34] hover:text-[#f3efe6]"
              }`}
            >
              <span>{s.name}</span>
              <span className="font-mono text-[10px] text-[#d4a853] tabular-nums">{sStress}%</span>
            </button>
          );
        })}
      </div>

      {/* Main Split Cinematic Interrogation Room */}
      <div className="flex-1 min-h-0 relative flex flex-col lg:grid lg:grid-cols-12 bg-[#0c0d10] border border-[#2a2c34] rounded-xl overflow-hidden shadow-2xl">
        {/* Subtle Interrogation Room Atmosphere Backdrop */}
        <div className="absolute inset-0 pointer-events-none">
          <img
            src={NOIR_BACKDROPS.interrogationRoom}
            alt="1938 detective interrogation room"
            referrerPolicy="no-referrer"
            className="w-full h-full object-cover opacity-22"
          />
          <div className="absolute inset-0 bg-[#0c0d10]/78" />
          <NoirAtmosphere rain={false} fog grain spotlight="top" intensity="subtle" />
        </div>

        {/* Compact Suspect Strip for Mobile / Tablet (< lg) */}
        <div className="relative z-10 lg:hidden shrink-0 px-3.5 py-2.5 bg-[#111216]/90 border-b border-[#2a2c34] space-y-2">
          <div className="flex items-center justify-between gap-3">
            <div className="flex items-center gap-2.5 min-w-0">
              <CharacterPortrait
                suspectId={suspect.id}
                portraitSvg={suspect.portraitSvg}
                imageUrl={suspect.imageUrl}
                imageStatus={suspect.imageStatus}
                name={suspect.name}
                size="xs"
                stressLevel={stress}
              />
              <div className="min-w-0">
                <div className="font-display text-sm font-bold text-[#f3efe6] truncate">{suspect.name}</div>
                <div className="text-[11px] font-mono text-[#d4a853] truncate">
                  {stateMeta.label} ({stress}%) · {cooperationLabel}
                </div>
              </div>
            </div>
            <div className="flex items-center gap-1.5 shrink-0">
              <button
                type="button"
                onClick={() => setActiveModal("alibi")}
                className="px-2.5 py-1.5 rounded-lg bg-[#17181d] border border-[#2a2c34] text-[11px] text-[#f3efe6] cursor-pointer"
              >
                Alibi
              </button>
              <button
                type="button"
                onClick={() => setActiveModal("contradictions")}
                className="px-2.5 py-1.5 rounded-lg bg-[#17181d] border border-[#2a2c34] text-[11px] text-[#d4a853] cursor-pointer"
              >
                Lies ({contradictions.length})
              </button>
              <button
                type="button"
                onClick={() => setActiveModal("transcript")}
                className="px-2.5 py-1.5 rounded-lg bg-[#17181d] border border-[#2a2c34] text-[11px] text-[#c7c2b6] cursor-pointer"
              >
                Log
              </button>
            </div>
          </div>

          <div className="h-1.5 w-full rounded-full bg-[#08090b] border border-[#2a2c34] overflow-hidden">
            <motion.div
              initial={false}
              animate={{ scaleX: Math.max(0.04, Math.min(1, stress / 100)) }}
              transition={{ duration: 0.35, ease: [0.16, 1, 0.3, 1] }}
              style={{ originX: 0 }}
              className={`h-full w-full ${stateMeta.bar}`}
            />
          </div>
        </div>

        {/* Desktop Left Dossier & Psychological State Column */}
        <aside className="relative z-10 hidden lg:flex lg:col-span-4 p-4 bg-[#101116]/88 border-r border-[#2a2c34] flex-col justify-between gap-3 overflow-y-auto">
          <div className="space-y-3">
            <div className="flex items-start gap-3.5">
              <CharacterPortrait
                suspectId={suspect.id}
                portraitSvg={suspect.portraitSvg}
                imageUrl={suspect.imageUrl}
                imageStatus={suspect.imageStatus}
                name={suspect.name}
                size="lg"
                stressLevel={stress}
              />
              <div className="min-w-0 space-y-1">
                <h2 className="font-display text-lg font-bold text-[#f3efe6] leading-tight truncate">
                  {suspect.name}
                </h2>
                <div className="text-xs text-[#d4a853] font-medium truncate">{suspect.role}</div>
                <div className="text-[11px] text-[#a19e96] font-mono tabular-nums">
                  Age {suspect.age} · {(suspect.traits || []).slice(0, 2).join(" · ")}
                </div>
                <div className="text-[11px] font-mono text-[#c7c2b6]">
                  Demeanor: <span className={stateMeta.tone}>{stateMeta.label}</span>
                </div>
              </div>
            </div>

            {/* Animated Stress & Reaction Meter */}
            <div className="p-3 rounded-lg bg-[#14151a]/90 border border-[#2a2c34] space-y-2">
              <div className="flex items-center justify-between text-xs font-mono">
                <span className="text-[#a19e96] flex items-center gap-1.5">
                  <Activity className="w-3.5 h-3.5 text-[#d4a853]" />
                  <span>Suspect Stress</span>
                </span>
                <span className={`font-semibold tabular-nums ${stateMeta.tone}`}>
                  {stress}%
                  {lastDelta !== 0 && (
                    <span className="ml-1.5 text-[10px]">
                      ({lastDelta > 0 ? `+${lastDelta}` : lastDelta})
                    </span>
                  )}
                </span>
              </div>

              <div className="h-2 w-full rounded-full bg-[#08090b] border border-[#2a2c34] overflow-hidden">
                <motion.div
                  initial={false}
                  animate={{ scaleX: Math.max(0.04, Math.min(1, stress / 100)) }}
                  transition={{ duration: 0.4, ease: [0.16, 1, 0.3, 1] }}
                  style={{ originX: 0 }}
                  className={`h-full w-full ${stateMeta.bar}`}
                />
              </div>

              <div className="flex items-center justify-between text-[11px] font-mono text-[#a19e96]">
                <span>Cooperation: {cooperationLabel}</span>
                <span>State: {stateMeta.label}</span>
              </div>
            </div>

            <p className="text-xs text-[#a19e96] leading-relaxed">{suspect.personality}</p>

            {/* Brief Sworn Alibi Preview */}
            <div className="p-3 rounded-lg bg-[#14151a]/80 border border-[#2a2c34] space-y-1">
              <div className="text-[11px] font-mono text-[#a19e96]">Sworn Public Alibi</div>
              <p className="text-xs text-[#c7c2b6] italic leading-relaxed line-clamp-3">
                &ldquo;{suspect.publicAlibi}&rdquo;
              </p>
            </div>
          </div>

          {/* Window Opener Buttons */}
          <div className="grid grid-cols-1 gap-2 pt-2 border-t border-[#2a2c34]">
            <button
              type="button"
              onClick={() => setActiveModal("alibi")}
              className="px-3 py-2 rounded-lg bg-[#17181d] hover:bg-[#22242c] border border-[#2a2c34] text-xs text-[#f3efe6] flex items-center justify-between cursor-pointer"
            >
              <span className="flex items-center gap-2">
                <FileText className="w-3.5 h-3.5 text-[#d4a853]" />
                <span>Full Alibi &amp; Relationships</span>
              </span>
              <span className="text-[11px] font-mono text-[#a19e96]">Open</span>
            </button>

            <button
              type="button"
              onClick={() => setActiveModal("contradictions")}
              className="px-3 py-2 rounded-lg bg-[#17181d] hover:bg-[#22242c] border border-[#2a2c34] text-xs text-[#f3efe6] flex items-center justify-between cursor-pointer"
            >
              <span className="flex items-center gap-2">
                <ShieldAlert className="w-3.5 h-3.5 text-[#f87171]" />
                <span>Contradictions Caught ({contradictions.length})</span>
              </span>
              <span className="text-[11px] font-mono text-[#a19e96]">Open</span>
            </button>

            <button
              type="button"
              onClick={() => setActiveModal("transcript")}
              className="px-3 py-2 rounded-lg bg-[#17181d] hover:bg-[#22242c] border border-[#2a2c34] text-xs text-[#f3efe6] flex items-center justify-between cursor-pointer"
            >
              <span className="flex items-center gap-2">
                <History className="w-3.5 h-3.5 text-[#d4a853]" />
                <span>Transcript ({dialogueHistory.length} turns)</span>
              </span>
              <span className="text-[11px] font-mono text-[#a19e96]">Open</span>
            </button>
          </div>
        </aside>

        {/* Right Live Interrogation Console */}
        <section className="relative z-10 flex-1 min-h-0 lg:col-span-8 flex flex-col overflow-hidden">
          {aiErrorNotice && (
            <div className="shrink-0 px-4 py-2 bg-[#2a1215]/95 border-b border-[#7f1d1d] flex items-center gap-2.5 text-xs text-[#fca5a5]">
              <AlertTriangle className="w-4 h-4 shrink-0 text-[#f87171]" />
              <span>{aiErrorNotice}</span>
            </div>
          )}

          {/* Conversation Stream */}
          <div className="flex-1 min-h-0 overflow-y-auto p-3.5 sm:p-5 space-y-3">
            {dialogueHistory.length === 0 ? (
              <div className="h-full flex flex-col items-center justify-center text-center max-w-md mx-auto space-y-2.5 text-[#c7c2b6]">
                <p className="font-display text-xl text-[#f3efe6]">
                  Interrogation Room Seated
                </p>
                <p className="text-xs sm:text-sm leading-relaxed">
                  Question {suspect.name} in your own words, or present collected evidence directly.
                  Watch how their composure shifts under pressure as inconsistencies mount.
                </p>
              </div>
            ) : (
              <AnimatePresence initial={false}>
                {dialogueHistory.map((msg) => {
                  const isDetective = msg.sender === "detective";
                  return (
                    <motion.div
                      key={msg.id}
                      initial={{ opacity: 0, y: 8 }}
                      animate={{ opacity: 1, y: 0 }}
                      transition={{ duration: 0.2, ease: [0.16, 1, 0.3, 1] }}
                      className={`flex flex-col ${isDetective ? "items-end" : "items-start"}`}
                    >
                      <div
                        className={`max-w-[90%] sm:max-w-[84%] rounded-xl px-4 py-3 text-xs sm:text-sm leading-relaxed border shadow-lg ${
                          isDetective
                            ? "bg-[#1d1f26]/95 border-[#343746] text-[#f3efe6]"
                            : msg.contradictionExposed
                            ? "bg-[#2a1215]/95 border-[#9f2b2b] text-[#f3efe6]"
                            : "bg-[#111216]/95 border-[#2a2c34] text-[#e5e0d5]"
                        }`}
                      >
                        <div className="flex items-center justify-between gap-4 text-[11px] font-mono text-[#a19e96] mb-1">
                          <span>{isDetective ? "Detective" : suspect.name}</span>
                          <span className="tabular-nums">{msg.timestamp}</span>
                        </div>

                        {msg.presentedClueName && (
                          <div className="text-xs text-[#d4a853] font-mono mb-1.5 flex items-center gap-1.5">
                            <FileSearch className="w-3.5 h-3.5" />
                            <span>Presented: {msg.presentedClueName}</span>
                          </div>
                        )}

                        {msg.contradictionExposed && (
                          <div className="text-xs text-[#fca5a5] font-mono mb-1.5 flex items-center gap-1.5">
                            <AlertTriangle className="w-3.5 h-3.5 text-[#f87171]" />
                            <span>
                              Contradiction Exposed
                              {msg.contradictionDetail ? ` — ${msg.contradictionDetail}` : ""}
                            </span>
                          </div>
                        )}

                        <p>{msg.text}</p>
                      </div>
                    </motion.div>
                  );
                })}
              </AnimatePresence>
            )}

            {isLoading && (
              <motion.div
                initial={{ opacity: 0, y: 4 }}
                animate={{ opacity: 1, y: 0 }}
                className="flex items-center gap-2.5 px-3.5 py-2.5 rounded-xl bg-[#111216]/95 border border-[#2a2c34] w-fit text-xs font-mono text-[#d4a853]"
              >
                <span>{suspect.name} is weighing their response</span>
                <span className="inline-flex items-center gap-1" aria-hidden="true">
                  <span className="w-1.5 h-1.5 rounded-full bg-[#d4a853] animate-bounce" style={{ animationDelay: "0ms" }} />
                  <span className="w-1.5 h-1.5 rounded-full bg-[#d4a853] animate-bounce" style={{ animationDelay: "120ms" }} />
                  <span className="w-1.5 h-1.5 rounded-full bg-[#d4a853] animate-bounce" style={{ animationDelay: "240ms" }} />
                </span>
              </motion.div>
            )}
            <div ref={chatBottomRef} />
          </div>

          {/* Selected Evidence Banner */}
          {selectedClueId && (
            <div className="shrink-0 mx-3 sm:mx-4 mb-2 px-3 py-1.5 rounded-lg bg-[#1e1a12] border border-[#d4a853]/60 flex items-center justify-between text-xs">
              <div className="flex items-center gap-2 text-[#f3efe6] min-w-0">
                <FileSearch className="w-4 h-4 text-[#d4a853] shrink-0" />
                <span className="truncate">
                  Evidence ready:{" "}
                  <strong>{discoveredClues.find((c) => c.id === selectedClueId)?.name}</strong>
                </span>
              </div>
              <button
                onClick={() => setSelectedClueId("")}
                className="text-[#d4a853] hover:underline cursor-pointer shrink-0 ml-2"
              >
                Remove
              </button>
            </div>
          )}

          {/* Optional Beginner Suggestions */}
          {showSuggestions && (
            <div className="shrink-0 px-3 sm:px-4 py-1.5 border-t border-[#2a2c34] bg-[#111216]/90 flex items-center gap-2 overflow-x-auto no-scrollbar">
              <span className="text-[11px] font-mono text-[#a19e96] shrink-0">Prompts:</span>
              {suggestedQuestions.map((sq, idx) => (
                <button
                  key={idx}
                  type="button"
                  disabled={isLoading}
                  onClick={() => handleSubmit(sq)}
                  className="px-2.5 py-1 rounded-md bg-[#17181d] hover:bg-[#22242c] border border-[#2a2c34] text-xs text-[#c7c2b6] hover:text-[#f3efe6] whitespace-nowrap shrink-0 cursor-pointer disabled:opacity-50"
                >
                  {sq}
                </button>
              ))}
            </div>
          )}

          {/* Input Bar */}
          <div className="shrink-0 p-2.5 sm:p-3 border-t border-[#2a2c34] bg-[#111216]/95 flex flex-col sm:flex-row items-stretch sm:items-center gap-2">
            <button
              type="button"
              onClick={() => setActiveModal("evidence")}
              className={`w-full sm:w-auto px-3 py-2 rounded-lg border text-xs font-medium flex items-center justify-center gap-2 whitespace-nowrap shrink-0 cursor-pointer ${
                selectedClueId
                  ? "bg-[#d4a853] text-[#0b0c0e] border-[#d4a853]"
                  : "bg-[#17181d] hover:bg-[#22242c] text-[#f3efe6] border-[#2a2c34]"
              }`}
            >
              <FileSearch className="w-4 h-4" />
              <span>{selectedClueId ? "Change Evidence" : "Present Evidence"}</span>
            </button>

            <form
              onSubmit={(e) => {
                e.preventDefault();
                handleSubmit();
              }}
              className="flex-1 flex items-center gap-2"
            >
              <input
                type="text"
                value={questionInput}
                onChange={(e) => setQuestionInput(e.target.value)}
                disabled={isLoading}
                placeholder={`Ask ${suspect.name} anything...`}
                className="flex-1 min-w-0 px-3 py-2 rounded-lg bg-[#08090b] border border-[#2a2c34] text-sm text-[#f3efe6] placeholder-[#716e66] focus:outline-none focus:border-[#d4a853] disabled:opacity-50"
              />
              <button
                type="submit"
                disabled={isLoading || (!questionInput.trim() && !selectedClueId)}
                className="px-4 py-2 rounded-lg bg-[#d4a853] hover:bg-[#e0b866] text-[#0b0c0e] text-xs sm:text-sm font-semibold flex items-center gap-1.5 whitespace-nowrap shrink-0 cursor-pointer disabled:opacity-40"
              >
                <span>Ask</span>
                <Send className="w-3.5 h-3.5" />
              </button>
            </form>
          </div>
        </section>
      </div>

      {/* Modal 1: Full Alibi & Observed Relationships */}
      {activeModal === "alibi" && (
        <div className="fixed inset-0 z-50 bg-black/85 backdrop-blur-sm flex items-center justify-center p-4">
          <div className="w-full max-w-lg max-h-[85dvh] overflow-y-auto bg-[#14151a] border border-[#2a2c34] rounded-xl p-6 space-y-4 animate-noir-enter">
            <div className="flex items-center justify-between border-b border-[#2a2c34] pb-3">
              <h3 className="font-display text-lg font-bold text-[#f3efe6]">
                {suspect.name} — Alibi &amp; Relationships
              </h3>
              <button
                onClick={() => setActiveModal(null)}
                className="p-1.5 rounded-lg text-[#a19e96] hover:text-[#f3efe6] cursor-pointer"
                aria-label="Close modal"
              >
                <X className="w-4 h-4" />
              </button>
            </div>
            <div className="p-3.5 rounded-lg bg-[#111216] border border-[#2a2c34] space-y-1">
              <div className="text-xs font-mono text-[#d4a853]">Sworn Public Alibi</div>
              <p className="text-sm text-[#f3efe6] italic leading-relaxed">&ldquo;{suspect.publicAlibi}&rdquo;</p>
            </div>
            {suspect.relationships?.length > 0 && (
              <div className="space-y-2">
                <div className="text-xs font-mono text-[#a19e96]">Observed Relationships</div>
                <ul className="space-y-1.5 text-sm text-[#c7c2b6]">
                  {suspect.relationships.map((r, i) => (
                    <li key={i} className="p-2.5 rounded-lg bg-[#111216] border border-[#2a2c34]">
                      {r}
                    </li>
                  ))}
                </ul>
              </div>
            )}
            <div className="flex justify-end pt-2">
              <button
                onClick={() => setActiveModal(null)}
                className="px-4 py-2 rounded-lg bg-[#d4a853] text-[#0b0c0e] text-xs font-semibold cursor-pointer"
              >
                Close
              </button>
            </div>
          </div>
        </div>
      )}

      {/* Modal 2: Contradictions Caught */}
      {activeModal === "contradictions" && (
        <div className="fixed inset-0 z-50 bg-black/85 backdrop-blur-sm flex items-center justify-center p-4">
          <div className="w-full max-w-lg max-h-[82dvh] flex flex-col bg-[#14151a] border border-[#2a2c34] rounded-xl overflow-hidden animate-noir-enter">
            <div className="px-5 py-3.5 border-b border-[#2a2c34] flex items-center justify-between">
              <h3 className="font-display text-lg font-bold text-[#f3efe6]">
                Contradictions Caught: {suspect.name}
              </h3>
              <button
                onClick={() => setActiveModal(null)}
                className="p-1.5 rounded-lg text-[#a19e96] hover:text-[#f3efe6] cursor-pointer"
                aria-label="Close modal"
              >
                <X className="w-4 h-4" />
              </button>
            </div>
            <div className="p-5 overflow-y-auto space-y-3">
              {contradictions.length > 0 ? (
                <ul className="space-y-2 text-xs sm:text-sm text-[#e5d4d4]">
                  {contradictions.map((c, idx) => (
                    <li key={idx} className="p-3 rounded-lg bg-[#2a1215]/70 border border-[#7f1d1d] flex items-start gap-2.5">
                      <ShieldAlert className="w-4 h-4 text-[#f87171] shrink-0 mt-0.5" />
                      <span>{c}</span>
                    </li>
                  ))}
                </ul>
              ) : (
                <div className="p-4 rounded-lg bg-[#111216] border border-[#2a2c34] text-xs sm:text-sm text-[#a19e96]">
                  No contradictions exposed yet. Present forensic clues that conflict with their alibi.
                </div>
              )}
            </div>
          </div>
        </div>
      )}

      {/* Modal 3: Evidence Picker */}
      {activeModal === "evidence" && (
        <div className="fixed inset-0 z-50 bg-black/85 backdrop-blur-sm flex items-center justify-center p-4">
          <div className="w-full max-w-lg max-h-[82dvh] flex flex-col bg-[#14151a] border border-[#2a2c34] rounded-xl overflow-hidden animate-noir-enter">
            <div className="px-5 py-3.5 border-b border-[#2a2c34] flex items-center justify-between">
              <h3 className="font-display text-lg font-bold text-[#f3efe6]">
                Present Evidence to {suspect.name}
              </h3>
              <button
                onClick={() => setActiveModal(null)}
                className="p-1.5 rounded-lg text-[#a19e96] hover:text-[#f3efe6] cursor-pointer"
                aria-label="Close evidence picker"
              >
                <X className="w-4 h-4" />
              </button>
            </div>
            <div className="p-4 overflow-y-auto space-y-2">
              {discoveredClues.length === 0 ? (
                <div className="p-6 text-xs text-[#a19e96] text-center">
                  No clues collected yet. Inspect crime scene hotspots first.
                </div>
              ) : (
                discoveredClues.map((clue) => (
                  <button
                    key={clue.id}
                    type="button"
                    onClick={() => {
                      setSelectedClueId(clue.id);
                      setActiveModal(null);
                    }}
                    className="w-full text-left p-3 rounded-lg bg-[#111216] hover:bg-[#1e2026] border border-[#2a2c34] hover:border-[#d4a853] flex items-start gap-2.5 cursor-pointer"
                  >
                    <CheckCircle2 className="w-4 h-4 text-[#d4a853] shrink-0 mt-0.5" />
                    <div className="min-w-0">
                      <div className="font-semibold text-sm text-[#f3efe6]">{clue.name}</div>
                      <div className="text-xs text-[#a19e96] mt-0.5">{clue.shortDesc}</div>
                    </div>
                  </button>
                ))
              )}
            </div>
          </div>
        </div>
      )}

      {/* Modal 4: Full Transcript */}
      {activeModal === "transcript" && (
        <div className="fixed inset-0 z-50 bg-black/85 backdrop-blur-sm flex items-center justify-center p-4">
          <div className="w-full max-w-xl max-h-[82dvh] flex flex-col bg-[#14151a] border border-[#2a2c34] rounded-xl overflow-hidden animate-noir-enter">
            <div className="px-5 py-3.5 border-b border-[#2a2c34] flex items-center justify-between">
              <h3 className="font-display text-base font-bold text-[#f3efe6]">
                Transcript: {suspect.name}
              </h3>
              <button
                onClick={() => setActiveModal(null)}
                className="p-1.5 rounded-lg text-[#a19e96] hover:text-[#f3efe6] cursor-pointer"
                aria-label="Close transcript"
              >
                <X className="w-4 h-4" />
              </button>
            </div>
            <div className="p-5 overflow-y-auto space-y-3 text-sm">
              {dialogueHistory.length === 0 ? (
                <p className="text-[#a19e96] text-center py-6">No exchanges recorded yet.</p>
              ) : (
                dialogueHistory.map((m) => (
                  <div key={m.id} className="p-3 rounded-lg bg-[#111216] border border-[#2a2c34] space-y-1">
                    <div className="flex justify-between text-xs font-mono text-[#d4a853]">
                      <span>{m.sender === "detective" ? "Detective" : suspect.name}</span>
                      <span className="text-[#a19e96] tabular-nums">{m.timestamp}</span>
                    </div>
                    <p className="text-[#c7c2b6]">{m.text}</p>
                  </div>
                ))
              )}
            </div>
          </div>
        </div>
      )}
    </div>
  );
}

export default DialogueBox;
