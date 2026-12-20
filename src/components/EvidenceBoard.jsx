import React, { useState, useEffect, useMemo } from "react";
import { VisualCorkboard } from "./VisualCorkboard";
import { EvidenceArtifactVisual } from "./EvidenceArtifactVisual";
import {
  FolderArchive,
  Network,
  BookMarked,
  Clock,
  Sparkles,
  AlertTriangle,
  CheckCircle2,
  Lock,
  Loader2,
  Save,
  X,
  ShieldAlert,
} from "lucide-react";

const CATEGORIES = ["All", "Forensic", "Documentary", "Witness", "Personal"];

export function EvidenceBoard({
  story = null,
  allClues = [],
  discoveredClues = [],
  suspects = [],
  locations = [],
  analyses = {},
  onAnalyzeClue,
  analyzingClueId = null,
  analysisError = null,
  boardLinks = [],
  boardState = { nodes: [], edges: [] },
  onUpdateBoardLinks,
  journalNotes = "",
  onSaveJournal,
  initialSelectedClueId = null,
}) {
  const [subTab, setSubTab] = useState("dossier"); // "dossier" | "board" | "timeline" | "journal"
  const [categoryFilter, setCategoryFilter] = useState("All");
  const [modalClueId, setModalClueId] = useState(initialSelectedClueId || null);
  const [draftJournal, setDraftJournal] = useState(journalNotes);
  const [journalSavedBanner, setJournalSavedBanner] = useState(false);

  useEffect(() => {
    setDraftJournal(journalNotes);
  }, [journalNotes]);

  useEffect(() => {
    if (initialSelectedClueId) {
      setSubTab("dossier");
      setModalClueId(initialSelectedClueId);
    }
  }, [initialSelectedClueId]);

  const discoveredIds = new Set(discoveredClues.map((c) => c.id));
  const filteredClues = allClues.filter((c) =>
    categoryFilter === "All" ? true : (c.category || "Forensic") === categoryFilter
  );
  const modalClue = modalClueId ? allClues.find((c) => c.id === modalClueId) : null;
  const isModalDiscovered = modalClue && discoveredIds.has(modalClue.id);
  const modalAnalysis = modalClue ? analyses[modalClue.id] : null;

  const getLocationName = (locId) =>
    locations.find((l) => l.id === locId)?.name?.replace(" (Crime Scene)", "") || locId;

  const timelineEntries = useMemo(() => {
    const entries = [];
    const victim = story?.victim;

    if (victim) {
      entries.push({
        id: "tl_tod",
        time: victim.timeOfDeath || "10:22 PM",
        kind: "crime",
        title: `Estimated Time of Death — ${victim.name}`,
        detail: `${victim.cause} Scene: ${victim.scene}.`,
      });
      if (victim.discoveredAt) {
        entries.push({
          id: "tl_disc",
          time: victim.discoveredAt,
          kind: "crime",
          title: "Body Discovered & Household Alarm Raised",
          detail: `Authorities notified and all exits sealed at ${story?.locationName || "the estate"}.`,
        });
      }
    }

    suspects.forEach((s) => {
      const timeMatch = (s.publicAlibi || "").match(/\b\d{1,2}:\d{2}\s*(?:AM|PM)?\b/i);
      entries.push({
        id: `tl_alibi_${s.id}`,
        time: timeMatch ? timeMatch[0].toUpperCase() : "Evening",
        kind: s.contradictionsExposed > 0 ? "contradiction" : "alibi",
        title: `${s.name} — Sworn Alibi`,
        detail: `"${s.publicAlibi}"`,
        contradictions: s.exposedContradictions || [],
      });
    });

    discoveredClues.forEach((clue) => {
      const timeMatch = `${clue.shortDesc} ${clue.detailedDesc}`.match(/\b\d{1,2}:\d{2}\s*(?:AM|PM)?\b/i);
      entries.push({
        id: `tl_clue_${clue.id}`,
        time: timeMatch ? timeMatch[0].toUpperCase() : "Logged",
        kind: "clue",
        title: `Evidence Recovered: ${clue.name}`,
        detail: clue.shortDesc,
      });
    });

    return entries;
  }, [story, suspects, discoveredClues]);

  const handleSaveNotes = async () => {
    await onSaveJournal(draftJournal);
    setJournalSavedBanner(true);
    setTimeout(() => setJournalSavedBanner(false), 2500);
  };

  return (
    <div className="h-full min-h-0 flex flex-col gap-3 animate-noir-enter">
      {/* Sub-navigation bar */}
      <div className="shrink-0 flex flex-wrap items-center justify-between gap-3 border-b border-[#2a2c34] pb-2.5">
        <div className="flex items-center gap-1 p-1 bg-[#14151a] border border-[#2a2c34] rounded-lg overflow-x-auto no-scrollbar">
          <button
            onClick={() => setSubTab("dossier")}
            className={`px-3 py-1.5 rounded-md text-xs font-medium flex items-center gap-1.5 whitespace-nowrap cursor-pointer ${
              subTab === "dossier" ? "bg-[#d4a853] text-[#0b0c0e]" : "text-[#a19e96] hover:text-[#f3efe6]"
            }`}
          >
            <FolderArchive className="w-3.5 h-3.5" />
            <span>Evidence Dossier</span>
          </button>
          <button
            onClick={() => setSubTab("board")}
            className={`px-3 py-1.5 rounded-md text-xs font-medium flex items-center gap-1.5 whitespace-nowrap cursor-pointer ${
              subTab === "board" ? "bg-[#d4a853] text-[#0b0c0e]" : "text-[#a19e96] hover:text-[#f3efe6]"
            }`}
          >
            <Network className="w-3.5 h-3.5" />
            <span>Visual Caseboard</span>
          </button>
          <button
            onClick={() => setSubTab("timeline")}
            className={`px-3 py-1.5 rounded-md text-xs font-medium flex items-center gap-1.5 whitespace-nowrap cursor-pointer ${
              subTab === "timeline" ? "bg-[#d4a853] text-[#0b0c0e]" : "text-[#a19e96] hover:text-[#f3efe6]"
            }`}
          >
            <Clock className="w-3.5 h-3.5" />
            <span>Case Timeline</span>
          </button>
          <button
            onClick={() => setSubTab("journal")}
            className={`px-3 py-1.5 rounded-md text-xs font-medium flex items-center gap-1.5 whitespace-nowrap cursor-pointer ${
              subTab === "journal" ? "bg-[#d4a853] text-[#0b0c0e]" : "text-[#a19e96] hover:text-[#f3efe6]"
            }`}
          >
            <BookMarked className="w-3.5 h-3.5" />
            <span>Detective Journal</span>
          </button>
        </div>

        <div className="text-xs font-mono text-[#a19e96] tabular-nums">
          Collected: <strong className="text-[#d4a853]">{discoveredClues.length}</strong> / {allClues.length}
        </div>
      </div>

      {/* TAB 1: EVIDENCE DOSSIER */}
      {subTab === "dossier" && (
        <div className="flex-1 min-h-0 flex flex-col gap-3 overflow-hidden">
          <div className="shrink-0 flex items-center justify-between gap-3">
            <div className="flex items-center gap-1.5 overflow-x-auto no-scrollbar">
              {CATEGORIES.map((cat) => (
                <button
                  key={cat}
                  onClick={() => setCategoryFilter(cat)}
                  className={`px-3 py-1.5 rounded-lg text-xs border whitespace-nowrap shrink-0 cursor-pointer ${
                    categoryFilter === cat
                      ? "bg-[#1e2026] text-[#f3efe6] border-[#d4a853]"
                      : "bg-[#14151a] text-[#a19e96] border-[#2a2c34] hover:text-[#f3efe6]"
                  }`}
                >
                  {cat}
                </button>
              ))}
            </div>
            <span className="hidden sm:inline text-xs text-[#a19e96]">
              Click any exhibit to inspect photo, document &amp; forensic lab report
            </span>
          </div>

          <div className="flex-1 min-h-0 overflow-y-auto">
            <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-3 content-start pb-1">
              {filteredClues.map((clue) => {
                const found = discoveredIds.has(clue.id);
                const hasAi = Boolean(analyses[clue.id]);
                return (
                  <button
                    key={clue.id}
                    type="button"
                    onClick={() => setModalClueId(clue.id)}
                    className={`text-left p-3.5 rounded-xl border transition-all cursor-pointer flex flex-col justify-between gap-2.5 ${
                      found
                        ? "bg-[#14151a] hover:bg-[#191a21] border-[#2a2c34] hover:border-[#d4a853] hover:-translate-y-0.5 shadow-md"
                        : "bg-[#111216] border-[#2a2c34]/70 opacity-75 hover:opacity-100"
                    }`}
                  >
                    <div className="space-y-2.5">
                      {found && <EvidenceArtifactVisual clue={clue} compact />}
                      <div className="flex items-start justify-between gap-2">
                        <div className="min-w-0 space-y-1">
                          <div className="text-[11px] font-mono text-[#a19e96] truncate">
                            {clue.category || "Forensic"} · {getLocationName(clue.locationId)}
                          </div>
                          <div className="font-display font-bold text-sm text-[#f3efe6] truncate">
                            {found ? clue.name : "Uncollected Evidence"}
                          </div>
                          <p className="text-xs text-[#a19e96] line-clamp-2">
                            {found ? clue.shortDesc : `Search ${getLocationName(clue.locationId)} to uncover this item.`}
                          </p>
                        </div>
                        {found ? (
                          <CheckCircle2 className="w-4 h-4 text-[#6ee7b7] shrink-0 mt-0.5" />
                        ) : (
                          <Lock className="w-4 h-4 text-[#716e66] shrink-0 mt-0.5" />
                        )}
                      </div>
                    </div>

                    <div className="pt-2 border-t border-[#2a2c34]/80 flex items-center justify-between text-[11px] font-mono">
                      <span className={found ? "text-[#d4a853]" : "text-[#716e66]"}>
                        {found ? "Inspect Exhibit →" : "Locked"}
                      </span>
                      {hasAi && <span className="text-[#6ee7b7]">Lab Examined</span>}
                    </div>
                  </button>
                );
              })}
            </div>
          </div>
        </div>
      )}

      {/* TAB 2: INTERACTIVE VISUAL CORKBOARD */}
      {subTab === "board" && (
        <VisualCorkboard
          discoveredClues={discoveredClues}
          suspects={suspects}
          boardState={boardState}
          boardLinks={boardLinks}
          onChangeBoard={onUpdateBoardLinks}
        />
      )}

      {/* TAB 3: CASE TIMELINE & CONTRADICTIONS */}
      {subTab === "timeline" && (
        <div className="flex-1 min-h-0 flex flex-col gap-3 p-4 sm:p-5 rounded-xl bg-[#14151a] border border-[#2a2c34] overflow-hidden">
          <div className="shrink-0 flex flex-wrap items-center justify-between gap-2 border-b border-[#2a2c34] pb-3">
            <div>
              <h3 className="font-display text-lg font-bold text-[#f3efe6]">
                Reconstructed Evening Timeline
              </h3>
              <p className="text-xs text-[#a19e96]">
                Cross-reference victim discovery times, sworn alibis, recovered forensics, and caught lies.
              </p>
            </div>
            <span className="text-xs font-mono text-[#d4a853] tabular-nums">
              {timelineEntries.length} Events Tracked
            </span>
          </div>

          <div className="flex-1 min-h-0 overflow-y-auto space-y-2.5 pr-1">
            {timelineEntries.map((entry) => {
              const isContradiction = entry.kind === "contradiction";
              const isCrime = entry.kind === "crime";
              return (
                <div
                  key={entry.id}
                  className={`p-3.5 rounded-lg border flex flex-col sm:flex-row sm:items-start gap-3 ${
                    isContradiction
                      ? "bg-[#241114] border-[#7f1d1d]"
                      : isCrime
                      ? "bg-[#1a1712] border-[#6e5627]"
                      : "bg-[#111216] border-[#2a2c34]"
                  }`}
                >
                  <span
                    className={`font-mono text-xs tabular-nums shrink-0 sm:w-24 pt-0.5 ${
                      isContradiction
                        ? "text-[#f87171]"
                        : isCrime
                        ? "text-[#d4a853]"
                        : "text-[#a19e96]"
                    }`}
                  >
                    {entry.time}
                  </span>
                  <div className="flex-1 min-w-0 space-y-1">
                    <div className="flex items-center gap-2 text-sm font-semibold text-[#f3efe6]">
                      {isContradiction && <ShieldAlert className="w-4 h-4 text-[#f87171] shrink-0" />}
                      <span>{entry.title}</span>
                    </div>
                    <p className="text-xs text-[#c7c2b6] leading-relaxed">{entry.detail}</p>
                    {entry.contradictions?.length > 0 && (
                      <ul className="mt-1.5 space-y-1 text-xs text-[#fca5a5]">
                        {entry.contradictions.map((c, idx) => (
                          <li key={idx}>• Contradiction: {c}</li>
                        ))}
                      </ul>
                    )}
                  </div>
                </div>
              );
            })}
          </div>
        </div>
      )}

      {/* TAB 4: DETECTIVE JOURNAL */}
      {subTab === "journal" && (
        <div className="flex-1 min-h-0 flex flex-col gap-3 p-5 rounded-xl bg-[#14151a] border border-[#2a2c34]">
          <div className="shrink-0 flex flex-wrap items-center justify-between gap-3">
            <div>
              <h3 className="font-display text-lg font-bold text-[#f3efe6]">Detective Case Notes</h3>
              <p className="text-xs text-[#a19e96]">
                Track suspect movements, contradictory timestamps, and your working indictment theory.
              </p>
            </div>
            <button
              onClick={handleSaveNotes}
              className="px-4 py-2 rounded-lg bg-[#d4a853] hover:bg-[#e0b866] text-[#0b0c0e] text-xs font-semibold flex items-center gap-1.5 cursor-pointer"
            >
              <Save className="w-3.5 h-3.5" />
              <span>{journalSavedBanner ? "Saved" : "Save Notes"}</span>
            </button>
          </div>
          <textarea
            value={draftJournal}
            onChange={(e) => setDraftJournal(e.target.value)}
            placeholder="Record suspicious inconsistencies, timeline gaps, and motive theories..."
            className="flex-1 min-h-0 w-full p-4 rounded-lg bg-[#0b0c0e] border border-[#2a2c34] text-sm text-[#f3efe6] placeholder-[#716e66] focus:outline-none focus:border-[#d4a853] leading-relaxed resize-none"
          />
        </div>
      )}

      {/* Clue Forensic Inspection & AI Lab Modal Window */}
      {modalClue && (
        <div className="fixed inset-0 z-50 bg-black/85 backdrop-blur-sm flex items-center justify-center p-4">
          <div className="w-full max-w-2xl max-h-[88dvh] flex flex-col bg-[#14151a] border border-[#2a2c34] rounded-xl overflow-hidden animate-noir-enter shadow-2xl">
            <div className="px-6 py-4 bg-[#111216] border-b border-[#2a2c34] flex items-center justify-between gap-4">
              <div>
                <div className="text-xs font-mono text-[#d4a853]">
                  {modalClue.category || "Forensic"} · {getLocationName(modalClue.locationId)}
                  {isModalDiscovered ? ` · Significance: ${modalClue.importance}` : ""}
                </div>
                <h3 className="font-display text-xl font-bold text-[#f3efe6]">
                  {isModalDiscovered ? modalClue.name : "Uncollected Evidence"}
                </h3>
              </div>
              <button
                onClick={() => setModalClueId(null)}
                className="p-1.5 rounded-lg text-[#a19e96] hover:text-[#f3efe6] cursor-pointer"
                aria-label="Close clue window"
              >
                <X className="w-4 h-4" />
              </button>
            </div>

            <div className="p-6 overflow-y-auto space-y-4">
              {isModalDiscovered ? (
                <>
                  <EvidenceArtifactVisual clue={modalClue} />

                  <p className="text-sm text-[#c7c2b6] leading-relaxed">{modalClue.detailedDesc}</p>

                  {modalClue.contradictionNote && (
                    <div className="p-4 rounded-lg bg-[#2a1215]/70 border border-[#7f1d1d] flex items-start gap-3">
                      <AlertTriangle className="w-4 h-4 text-[#f87171] shrink-0 mt-0.5" />
                      <div className="text-xs sm:text-sm text-[#fca5a5] leading-relaxed">
                        <strong className="block text-[#f3efe6] mb-0.5">Investigative Significance</strong>
                        {modalClue.contradictionNote}
                      </div>
                    </div>
                  )}

                  <div className="pt-3 border-t border-[#2a2c34] space-y-3">
                    <div className="flex flex-wrap items-center justify-between gap-3">
                      <h4 className="font-display text-base font-bold text-[#f3efe6]">
                        Forensic Lab Analysis
                      </h4>
                      <button
                        onClick={() => onAnalyzeClue(modalClue.id)}
                        disabled={analyzingClueId === modalClue.id}
                        className="px-3.5 py-2 rounded-lg bg-[#d4a853] hover:bg-[#e0b866] text-[#0b0c0e] text-xs font-semibold flex items-center gap-1.5 cursor-pointer disabled:opacity-50"
                      >
                        {analyzingClueId === modalClue.id ? (
                          <Loader2 className="w-3.5 h-3.5 animate-spin" />
                        ) : (
                          <Sparkles className="w-3.5 h-3.5" />
                        )}
                        <span>
                          {analyzingClueId === modalClue.id
                            ? "Analyzing Clue..."
                            : modalAnalysis
                            ? "Refresh Analysis"
                            : "Analyze Evidence"}
                        </span>
                      </button>
                    </div>

                    {analysisError && (
                      <div className="p-3 rounded-lg bg-[#2a1215] border border-[#7f1d1d] text-xs text-[#fca5a5]">
                        {analysisError}
                      </div>
                    )}

                    {modalAnalysis ? (
                      <div className="p-4 rounded-lg bg-[#111216] border border-[#2a2c34] space-y-3 text-xs sm:text-sm">
                        <div>
                          <span className="font-mono text-[#d4a853] block mb-0.5">Forensic Importance</span>
                          <p className="text-[#c7c2b6] leading-relaxed">{modalAnalysis.significance}</p>
                        </div>
                        {modalAnalysis.connections?.length > 0 && (
                          <div>
                            <span className="font-mono text-[#d4a853] block mb-0.5">Potential Connections</span>
                            <ul className="list-disc pl-4 space-y-1 text-[#c7c2b6]">
                              {modalAnalysis.connections.map((conn, i) => (
                                <li key={i}>{conn}</li>
                              ))}
                            </ul>
                          </div>
                        )}
                        {modalAnalysis.inconsistencies && (
                          <div>
                            <span className="font-mono text-[#d4a853] block mb-0.5">Timeline &amp; Alibi Tension</span>
                            <p className="text-[#c7c2b6]">{modalAnalysis.inconsistencies}</p>
                          </div>
                        )}
                        {modalAnalysis.nextSteps?.length > 0 && (
                          <div>
                            <span className="font-mono text-[#d4a853] block mb-0.5">Suggested Inquiries</span>
                            <ul className="list-disc pl-4 space-y-1 text-[#a19e96]">
                              {modalAnalysis.nextSteps.map((st, i) => (
                                <li key={i}>{st}</li>
                              ))}
                            </ul>
                          </div>
                        )}
                      </div>
                    ) : (
                      <p className="text-xs text-[#a19e96]">
                        Run forensic lab analysis to uncover subtle connections, inconsistencies, and
                        suggested interrogation leads without spoiling the culprit.
                      </p>
                    )}
                  </div>
                </>
              ) : (
                <div className="py-10 flex flex-col items-center justify-center text-center text-[#a19e96] space-y-2">
                  <Lock className="w-8 h-8 text-[#716e66]" />
                  <p className="text-sm">
                    This item has not yet been recovered. Inspect{" "}
                    <strong className="text-[#f3efe6]">{getLocationName(modalClue.locationId)}</strong>{" "}
                    in Crime Scene view first.
                  </p>
                </div>
              )}
            </div>
          </div>
        </div>
      )}
    </div>
  );
}

export default EvidenceBoard;
