import React, { useState } from "react";
import { CharacterPortrait } from "./CharacterPortrait";
import {
  Gavel,
  X,
  AlertTriangle,
  CheckCircle2,
  ShieldCheck,
  Loader2,
  ChevronRight,
  ChevronLeft,
} from "lucide-react";

const STEPS = [
  { id: 1, label: "1. Suspect" },
  { id: 2, label: "2. Motive" },
  { id: 3, label: "3. Proof" },
  { id: 4, label: "4. Verdict" },
];

export function AccusationModal({
  suspects = [],
  discoveredClues = [],
  motives = [],
  victimName = "the victim",
  onClose,
  onEvaluateAccusation,
  onSubmitAccusation,
  isLoading = false,
}) {
  const [step, setStep] = useState(1);
  const [selectedSuspectId, setSelectedSuspectId] = useState("");
  const [selectedMotive, setSelectedMotive] = useState("");
  const [selectedEvidenceId, setSelectedEvidenceId] = useState("");
  const [reasoning, setReasoning] = useState("");
  const [auditResult, setAuditResult] = useState(null);
  const [isAuditing, setIsAuditing] = useState(false);
  const [warningNotice, setWarningNotice] = useState(null);

  const isFormValid = Boolean(selectedSuspectId && selectedMotive && selectedEvidenceId);

  const handleAudit = async () => {
    if (!selectedSuspectId) return;
    setIsAuditing(true);
    try {
      const res = await onEvaluateAccusation({
        suspectId: selectedSuspectId,
        motive: selectedMotive,
        evidenceId: selectedEvidenceId,
        reasoning,
      });
      if (res?.evaluation) {
        setAuditResult(res);
      }
    } finally {
      setIsAuditing(false);
    }
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    if (!isFormValid || isLoading) return;
    const res = await onSubmitAccusation({
      suspectId: selectedSuspectId,
      motive: selectedMotive,
      evidenceId: selectedEvidenceId,
      reasoning,
    });
    if (res?.secondChanceWarning) {
      setWarningNotice(res.message);
    }
  };

  const canAdvance =
    (step === 1 && Boolean(selectedSuspectId)) ||
    (step === 2 && Boolean(selectedMotive)) ||
    (step === 3 && Boolean(selectedEvidenceId)) ||
    step === 4;

  return (
    <div className="fixed inset-0 z-50 bg-black/85 backdrop-blur-sm flex items-center justify-center p-3 sm:p-4">
      <div className="w-full max-w-3xl max-h-[92dvh] bg-[#14151a] border border-[#2a2c34] rounded-xl overflow-hidden flex flex-col animate-noir-enter">
        {/* Header */}
        <div className="shrink-0 px-5 sm:px-6 py-3.5 bg-[#1c1012] border-b border-[#4a1c20] flex items-center justify-between gap-4">
          <div className="flex items-center gap-3 min-w-0">
            <Gavel className="w-5 h-5 text-[#f87171] shrink-0" />
            <div className="min-w-0">
              <h2 className="font-display text-lg font-bold text-[#f3efe6] truncate">
                Formal Indictment
              </h2>
              <p className="text-xs text-[#a19e96] truncate">
                Step through each stage below to lock in your warrant.
              </p>
            </div>
          </div>
          <button
            onClick={onClose}
            className="p-2 rounded-lg text-[#a19e96] hover:text-[#f3efe6] hover:bg-[#2a2c34] cursor-pointer"
            aria-label="Close accusation form"
          >
            <X className="w-4 h-4" />
          </button>
        </div>

        {/* Clickable Step Tabs */}
        <div className="shrink-0 px-4 sm:px-6 py-2.5 bg-[#111216] border-b border-[#2a2c34] grid grid-cols-4 gap-1.5 sm:gap-2">
          {STEPS.map((s) => {
            const active = step === s.id;
            const done =
              (s.id === 1 && Boolean(selectedSuspectId)) ||
              (s.id === 2 && Boolean(selectedMotive)) ||
              (s.id === 3 && Boolean(selectedEvidenceId)) ||
              (s.id === 4 && isFormValid);
            return (
              <button
                key={s.id}
                type="button"
                onClick={() => setStep(s.id)}
                className={`px-2 sm:px-3 py-1.5 rounded-lg border text-[11px] sm:text-xs font-mono transition-colors cursor-pointer flex items-center justify-center truncate ${
                  active
                    ? "bg-[#d4a853] text-[#0b0c0e] border-[#d4a853] font-semibold"
                    : done
                    ? "bg-[#1a221d] text-[#6ee7b7] border-[#2d6a4f]"
                    : "bg-[#14151a] text-[#a19e96] border-[#2a2c34] hover:text-[#f3efe6]"
                }`}
              >
                <span>{s.label}</span>
              </button>
            );
          })}
        </div>

        {/* Step Form Body (Scroll-safe on short screens) */}
        <form onSubmit={handleSubmit} className="flex-1 min-h-0 overflow-y-auto p-5 sm:p-6 space-y-5">
          {warningNotice && (
            <div className="p-3 rounded-lg bg-[#261f12] border border-[#d4a853] flex items-start gap-2.5 text-xs text-[#f3efe6]">
              <AlertTriangle className="w-4 h-4 text-[#d4a853] shrink-0 mt-0.5" />
              <span>{warningNotice}</span>
            </div>
          )}

          {discoveredClues.length < 3 && !warningNotice && (
            <div className="p-3 rounded-lg bg-[#1e1a12] border border-[#6e5627] flex items-center gap-2.5 text-xs text-[#e0b866]">
              <AlertTriangle className="w-4 h-4 shrink-0" />
              <span>
                You have collected {discoveredClues.length} piece(s) of evidence. Search more rooms
                for stronger proof.
              </span>
            </div>
          )}

          {/* STEP 1: SUSPECT */}
          {step === 1 && (
            <div className="space-y-3">
              <label className="block text-xs font-mono text-[#d4a853]">
                Step 1 — Who Murdered {victimName}?
              </label>
              <div className="grid grid-cols-2 sm:grid-cols-4 gap-3">
                {suspects.map((s) => {
                  const isSelected = selectedSuspectId === s.id;
                  return (
                    <button
                      key={s.id}
                      type="button"
                      onClick={() => setSelectedSuspectId(s.id)}
                      className={`p-3 rounded-lg border text-left transition-colors flex flex-col items-center text-center gap-2 cursor-pointer ${
                        isSelected
                          ? "bg-[#2a1215] border-[#9f2b2b]"
                          : "bg-[#111216] border-[#2a2c34] hover:border-[#4b4f5c]"
                      }`}
                    >
                      <CharacterPortrait
                        suspectId={s.id}
                        portraitSvg={s.portraitSvg}
                        imageUrl={s.imageUrl}
                        imageStatus={s.imageStatus}
                        name={s.name}
                        size="sm"
                      />
                      <div className="min-w-0 w-full">
                        <div className="font-display font-bold text-xs text-[#f3efe6] truncate">
                          {s.name}
                        </div>
                        <div className="text-[11px] text-[#a19e96] truncate">{s.role}</div>
                      </div>
                    </button>
                  );
                })}
              </div>
            </div>
          )}

          {/* STEP 2: MOTIVE */}
          {step === 2 && (
            <div className="space-y-3">
              <label className="block text-xs font-mono text-[#d4a853]">
                Step 2 — What Was the True Motive?
              </label>
              <div className="grid grid-cols-1 sm:grid-cols-2 gap-2.5">
                {motives.map((m) => {
                  const isSelected = selectedMotive === m.id;
                  return (
                    <button
                      key={m.id}
                      type="button"
                      onClick={() => setSelectedMotive(m.id)}
                      className={`w-full text-left p-3.5 rounded-lg border transition-colors cursor-pointer ${
                        isSelected
                          ? "bg-[#2a1215] border-[#9f2b2b]"
                          : "bg-[#111216] border-[#2a2c34] hover:border-[#4b4f5c]"
                      }`}
                    >
                      <div className="font-display font-bold text-sm text-[#f3efe6]">{m.label}</div>
                      <div className="text-xs text-[#a19e96] mt-0.5 line-clamp-2">{m.desc}</div>
                    </button>
                  );
                })}
              </div>
            </div>
          )}

          {/* STEP 3: SMOKING GUN EVIDENCE */}
          {step === 3 && (
            <div className="space-y-3">
              <label className="block text-xs font-mono text-[#d4a853]">
                Step 3 — Select Decisive Physical Proof
              </label>
              {discoveredClues.length === 0 ? (
                <p className="text-xs text-[#a19e96] p-4 rounded-lg bg-[#111216] border border-[#2a2c34]">
                  No clues collected yet. Inspect crime scene hotspots first.
                </p>
              ) : (
                <div className="grid grid-cols-1 sm:grid-cols-2 gap-2.5">
                  {discoveredClues.map((c) => {
                    const isSelected = selectedEvidenceId === c.id;
                    return (
                      <button
                        key={c.id}
                        type="button"
                        onClick={() => setSelectedEvidenceId(c.id)}
                        className={`text-left p-3 rounded-lg border flex items-start gap-2.5 transition-colors cursor-pointer ${
                          isSelected
                            ? "bg-[#2a1215] border-[#9f2b2b]"
                            : "bg-[#111216] border-[#2a2c34] hover:border-[#4b4f5c]"
                        }`}
                      >
                        <CheckCircle2
                          className={`w-4 h-4 shrink-0 mt-0.5 ${
                            isSelected ? "text-[#f87171]" : "text-[#716e66]"
                          }`}
                        />
                        <div className="min-w-0">
                          <div className="text-xs font-semibold text-[#f3efe6] truncate">{c.name}</div>
                          <div className="text-[11px] text-[#a19e96] line-clamp-1">{c.shortDesc}</div>
                        </div>
                      </button>
                    );
                  })}
                </div>
              )}
            </div>
          )}

          {/* STEP 4: REASONING, AUDIT & FINAL SUBMIT */}
          {step === 4 && (
            <div className="space-y-4">
              <div className="p-3 rounded-lg bg-[#111216] border border-[#2a2c34] grid grid-cols-3 gap-2 text-xs">
                <div>
                  <span className="text-[#a19e96] font-mono block">Suspect</span>
                  <strong className="text-[#f3efe6] truncate block">
                    {suspects.find((s) => s.id === selectedSuspectId)?.name || "Not selected"}
                  </strong>
                </div>
                <div>
                  <span className="text-[#a19e96] font-mono block">Motive</span>
                  <strong className="text-[#f3efe6] truncate block">
                    {motives.find((m) => m.id === selectedMotive)?.label || "Not selected"}
                  </strong>
                </div>
                <div>
                  <span className="text-[#a19e96] font-mono block">Proof</span>
                  <strong className="text-[#d4a853] truncate block">
                    {discoveredClues.find((c) => c.id === selectedEvidenceId)?.name || "Not selected"}
                  </strong>
                </div>
              </div>

              <div className="space-y-1.5">
                <label className="block text-xs font-mono text-[#d4a853]">
                  Step 4 — Explain Your Reasoning (Optional Case Brief)
                </label>
                <textarea
                  value={reasoning}
                  onChange={(e) => setReasoning(e.target.value)}
                  rows={3}
                  placeholder="Summarize how the timeline, physical forensics, and contradictions prove this suspect's guilt..."
                  className="w-full p-3 rounded-lg bg-[#0b0c0e] border border-[#2a2c34] text-sm text-[#f3efe6] placeholder-[#716e66] focus:outline-none focus:border-[#d4a853] resize-none"
                />
              </div>

              {auditResult?.evaluation && (
                <div className="p-3.5 rounded-lg bg-[#111216] border border-[#2a2c34] space-y-1.5 text-xs">
                  <div className="flex items-center justify-between">
                    <span className="font-mono text-[#d4a853]">
                      Case Brief Audit ({auditResult.ai_available ? "District Attorney's Office" : "Bureau Review"})
                    </span>
                    <span className="font-mono font-semibold text-[#f3efe6] tabular-nums">
                      {auditResult.evaluation.strengthLabel} ({auditResult.evaluation.strengthScore}/100)
                    </span>
                  </div>
                  <p className="text-[#c7c2b6]">{auditResult.evaluation.assessment}</p>
                </div>
              )}
            </div>
          )}

          {/* Footer Navigation & Action Buttons */}
          <div className="pt-4 border-t border-[#2a2c34] flex flex-wrap items-center justify-between gap-3">
            <div className="flex items-center gap-2">
              {step > 1 ? (
                <button
                  type="button"
                  onClick={() => setStep((s) => Math.max(1, s - 1))}
                  className="px-3.5 py-2 rounded-lg bg-[#1e2026] hover:bg-[#2a2c34] text-xs text-[#f3efe6] flex items-center gap-1 cursor-pointer"
                >
                  <ChevronLeft className="w-3.5 h-3.5" />
                  <span>Back</span>
                </button>
              ) : (
                <button
                  type="button"
                  onClick={onClose}
                  className="px-3.5 py-2 rounded-lg text-xs text-[#a19e96] hover:text-[#f3efe6] cursor-pointer"
                >
                  Keep Investigating
                </button>
              )}

              {step === 4 && (
                <button
                  type="button"
                  onClick={handleAudit}
                  disabled={!selectedSuspectId || isAuditing}
                  className="px-3.5 py-2 rounded-lg bg-[#1e2026] hover:bg-[#2a2c34] border border-[#2a2c34] text-xs font-medium text-[#d4a853] flex items-center gap-1.5 cursor-pointer disabled:opacity-40"
                >
                  {isAuditing ? <Loader2 className="w-3.5 h-3.5 animate-spin" /> : <ShieldCheck className="w-3.5 h-3.5" />}
                  <span>{isAuditing ? "Auditing..." : "Audit Case"}</span>
                </button>
              )}
            </div>

            <div className="flex items-center gap-2">
              {step < 4 ? (
                <button
                  type="button"
                  disabled={!canAdvance}
                  onClick={() => setStep((s) => Math.min(4, s + 1))}
                  className="px-5 py-2 rounded-lg bg-[#d4a853] hover:bg-[#e0b866] text-[#0b0c0e] text-xs sm:text-sm font-semibold flex items-center gap-1.5 cursor-pointer disabled:opacity-40"
                >
                  <span>Next Step</span>
                  <ChevronRight className="w-4 h-4" />
                </button>
              ) : (
                <button
                  type="submit"
                  disabled={!isFormValid || isLoading}
                  className="px-5 py-2 rounded-lg bg-[#9f2b2b] hover:bg-[#b83333] text-[#f3efe6] text-xs sm:text-sm font-semibold flex items-center gap-2 cursor-pointer disabled:opacity-40"
                >
                  {isLoading ? <Loader2 className="w-4 h-4 animate-spin" /> : <Gavel className="w-4 h-4" />}
                  <span>{isLoading ? "Filing Indictment..." : "Submit Final Accusation"}</span>
                </button>
              )}
            </div>
          </div>
        </form>
      </div>
    </div>
  );
}

export default AccusationModal;
