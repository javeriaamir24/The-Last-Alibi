import React, { useState } from "react";
import { motion } from "motion/react";
import { CharacterPortrait } from "./CharacterPortrait";
import {
  MessageSquare,
  FileText,
  ShieldAlert,
  X,
  Activity,
  Eye,
  Footprints,
  Users,
} from "lucide-react";

const STATE_LABELS = {
  composed: "Composed",
  guarded: "Guarded",
  defensive: "Defensive",
  agitated: "Agitated",
  breaking_down: "Breaking Down",
};

function getSuspicionProfile(stress, contradictionsCount) {
  if (contradictionsCount >= 2 || stress >= 80) {
    return { label: "Prime Suspect", tone: "text-[#f87171]", barColor: "bg-[#b83333]" };
  }
  if (contradictionsCount >= 1 || stress >= 55) {
    return { label: "Under Scrutiny", tone: "text-[#d4a853]", barColor: "bg-[#d4a853]" };
  }
  return { label: "Low Suspicion", tone: "text-[#a19e96]", barColor: "bg-[#5f6473]" };
}

export function SuspectsView({
  suspects = [],
  characterStressMap = {},
  characterStatesMap = {},
  suspectTrackerMap = {},
  onInterrogate,
}) {
  const [dossierSuspect, setDossierSuspect] = useState(null);

  return (
    <div className="h-full min-h-0 flex flex-col gap-3 animate-noir-enter">
      {/* Compact Header */}
      <div className="shrink-0 p-3.5 rounded-xl bg-[#111216] border border-[#2a2c34] flex flex-wrap items-center justify-between gap-2">
        <div>
          <h2 className="font-display text-lg font-bold text-[#f3efe6]">
            Persons of Interest
          </h2>
          <p className="text-xs text-[#a19e96]">
            Compare occupations, relationships, alibis, suspicion indicators, and live stress reactions.
          </p>
        </div>

        <div className="text-xs font-mono text-[#d4a853] tabular-nums">
          Contradictions Caught:{" "}
          <strong>
            {suspects.reduce(
              (acc, s) =>
                acc + (suspectTrackerMap[s.id]?.contradictionsExposed ?? s.contradictionsExposed ?? 0),
              0
            )}
          </strong>
        </div>
      </div>

      {/* Responsive Suspect Cards */}
      <div className="flex-1 min-h-0 overflow-y-auto">
        <div className="grid grid-cols-1 md:grid-cols-2 gap-3.5 pb-1">
          {suspects.map((suspect) => {
            const tr = suspectTrackerMap[suspect.id] || suspect;
            const stress = characterStressMap[suspect.id] ?? suspect.currentStress ?? suspect.stressBase ?? 30;
            const psychKey = characterStatesMap[suspect.id] ?? suspect.psychologicalState ?? "composed";
            const psychLabel = STATE_LABELS[psychKey] || "Composed";
            const liesCaught = tr.contradictionsExposed || 0;
            const suspicion = getSuspicionProfile(stress, liesCaught);

            return (
              <motion.div
                key={suspect.id}
                whileHover={{ y: -2 }}
                transition={{ duration: 0.16, ease: [0.16, 1, 0.3, 1] }}
                className="p-4 rounded-xl bg-[#14151a] border border-[#2a2c34] hover:border-[#4b4f5c] flex flex-col justify-between gap-3 shadow-lg"
              >
                <div className="space-y-3">
                  <div className="flex items-start gap-3.5">
                    <CharacterPortrait
                      suspectId={suspect.id}
                      portraitSvg={suspect.portraitSvg}
                      imageUrl={suspect.imageUrl}
                      imageStatus={suspect.imageStatus}
                      name={suspect.name}
                      size="md"
                      stressLevel={stress}
                    />
                    <div className="flex-1 min-w-0 space-y-1">
                      <div className="flex items-baseline justify-between gap-2">
                        <h3 className="font-display text-base sm:text-lg font-bold text-[#f3efe6] truncate">
                          {suspect.name}
                        </h3>
                        <span className="text-[11px] font-mono text-[#a19e96] tabular-nums shrink-0">
                          Age {suspect.age}
                        </span>
                      </div>
                      <div className="text-xs text-[#d4a853] font-medium truncate">{suspect.role}</div>
                      <div className="flex flex-wrap items-center gap-x-2 text-[11px] text-[#a19e96]">
                        <span>{(suspect.traits || []).slice(0, 2).join(" · ")}</span>
                        <span aria-hidden="true">·</span>
                        <span className={`inline-flex items-center gap-1 font-mono ${suspicion.tone}`}>
                          <Eye className="w-3 h-3" />
                          <span>{suspicion.label}</span>
                        </span>
                      </div>
                    </div>
                  </div>

                  {/* Animated Stress Meter */}
                  <div className="space-y-1 pt-1">
                    <div className="flex items-center justify-between text-[11px] font-mono">
                      <span className="text-[#a19e96] flex items-center gap-1">
                        <Activity className="w-3 h-3 text-[#d4a853]" />
                        <span>Stress · {psychLabel}</span>
                      </span>
                      <span className="text-[#f3efe6] tabular-nums">{stress}%</span>
                    </div>
                    <div className="h-1.5 w-full rounded-full bg-[#0b0c0e] border border-[#2a2c34] overflow-hidden">
                      <motion.div
                        initial={false}
                        animate={{ scaleX: Math.max(0.04, Math.min(1, stress / 100)) }}
                        transition={{ duration: 0.38, ease: [0.16, 1, 0.3, 1] }}
                        style={{ originX: 0 }}
                        className={`h-full w-full ${suspicion.barColor}`}
                      />
                    </div>
                  </div>

                  <div className="space-y-1.5 text-xs">
                    <p className="text-[#c7c2b6] italic line-clamp-2">
                      &ldquo;{suspect.publicAlibi}&rdquo;
                    </p>
                    {suspect.relationships?.[0] && (
                      <p className="text-[11px] text-[#a19e96] line-clamp-1">
                        Relationship: {suspect.relationships[0]}
                      </p>
                    )}
                  </div>
                </div>

                <div className="pt-2.5 border-t border-[#2a2c34] flex flex-wrap items-center justify-between gap-2">
                  <span className="text-[11px] font-mono text-[#a19e96] tabular-nums">
                    {suspect.dialogueCount || 0} turns · {liesCaught} lies caught
                  </span>
                  <div className="flex items-center gap-2 shrink-0">
                    <button
                      type="button"
                      onClick={() => setDossierSuspect(suspect)}
                      className="px-3 py-1.5 rounded-lg bg-[#1e2026] hover:bg-[#2a2c34] border border-[#2a2c34] text-xs text-[#f3efe6] flex items-center gap-1.5 cursor-pointer"
                    >
                      <FileText className="w-3.5 h-3.5 text-[#d4a853]" />
                      <span>Dossier</span>
                    </button>
                    <button
                      type="button"
                      onClick={() => onInterrogate(suspect)}
                      className="px-3.5 py-1.5 rounded-lg bg-[#9f2b2b] hover:bg-[#b83333] text-[#f3efe6] text-xs font-semibold flex items-center gap-1.5 cursor-pointer"
                    >
                      <MessageSquare className="w-3.5 h-3.5" />
                      <span>Interrogate</span>
                    </button>
                  </div>
                </div>
              </motion.div>
            );
          })}
        </div>
      </div>

      {/* Suspect Full Dossier Modal Window */}
      {dossierSuspect && (() => {
        const tr = suspectTrackerMap[dossierSuspect.id] || dossierSuspect;
        const stress = characterStressMap[dossierSuspect.id] ?? dossierSuspect.currentStress ?? dossierSuspect.stressBase ?? 30;
        const psychKey = characterStatesMap[dossierSuspect.id] ?? dossierSuspect.psychologicalState ?? "composed";
        const psychLabel = STATE_LABELS[psychKey] || "Composed";
        const suspicion = getSuspicionProfile(stress, tr.contradictionsExposed || 0);

        return (
          <div className="fixed inset-0 z-50 bg-black/85 backdrop-blur-sm flex items-center justify-center p-4">
            <motion.div
              initial={{ opacity: 0, scale: 0.96, y: 10 }}
              animate={{ opacity: 1, scale: 1, y: 0 }}
              transition={{ duration: 0.2 }}
              className="w-full max-w-xl max-h-[88dvh] flex flex-col bg-[#14151a] border border-[#2a2c34] rounded-xl overflow-hidden shadow-2xl"
            >
              <div className="px-5 py-4 bg-[#111216] border-b border-[#2a2c34] flex items-start justify-between gap-4">
                <div className="flex items-center gap-3.5">
                  <CharacterPortrait
                    suspectId={dossierSuspect.id}
                    portraitSvg={dossierSuspect.portraitSvg}
                    imageUrl={dossierSuspect.imageUrl}
                    imageStatus={dossierSuspect.imageStatus}
                    name={dossierSuspect.name}
                    size="md"
                    stressLevel={stress}
                  />
                  <div>
                    <h3 className="font-display text-xl font-bold text-[#f3efe6]">
                      {dossierSuspect.name}
                    </h3>
                    <div className="text-xs text-[#d4a853]">
                      {dossierSuspect.role} · Age {dossierSuspect.age}
                    </div>
                    <div className={`text-[11px] font-mono mt-0.5 ${suspicion.tone}`}>
                      {suspicion.label} · {psychLabel} ({stress}%)
                    </div>
                  </div>
                </div>
                <button
                  onClick={() => setDossierSuspect(null)}
                  className="p-1.5 rounded-lg text-[#a19e96] hover:text-[#f3efe6] cursor-pointer"
                  aria-label="Close suspect dossier"
                >
                  <X className="w-4 h-4" />
                </button>
              </div>

              <div className="p-5 overflow-y-auto space-y-4">
                <p className="text-xs sm:text-sm text-[#c7c2b6] leading-relaxed">
                  {dossierSuspect.personality}
                </p>

                <div className="p-3.5 rounded-lg bg-[#111216] border border-[#2a2c34] space-y-1">
                  <div className="text-xs font-mono text-[#d4a853]">Sworn Public Alibi</div>
                  <p className="text-sm text-[#f3efe6] italic leading-relaxed">
                    &ldquo;{dossierSuspect.publicAlibi}&rdquo;
                  </p>
                </div>

                {dossierSuspect.footwearNote && (
                  <div className="p-3 rounded-lg bg-[#111216] border border-[#2a2c34] flex items-center gap-2.5 text-xs text-[#c7c2b6]">
                    <Footprints className="w-4 h-4 text-[#d4a853] shrink-0" />
                    <span>{dossierSuspect.footwearNote}</span>
                  </div>
                )}

                {dossierSuspect.relationships?.length > 0 && (
                  <div className="space-y-1.5">
                    <div className="text-xs font-mono text-[#a19e96] flex items-center gap-1.5">
                      <Users className="w-3.5 h-3.5 text-[#d4a853]" />
                      <span>Observed Relationships</span>
                    </div>
                    <ul className="space-y-1.5 text-xs sm:text-sm text-[#c7c2b6]">
                      {dossierSuspect.relationships.map((rel, i) => (
                        <li key={i} className="p-2.5 rounded-lg bg-[#111216] border border-[#2a2c34]">
                          {rel}
                        </li>
                      ))}
                    </ul>
                  </div>
                )}

                {tr.exposedContradictions?.length > 0 && (
                  <div className="p-3.5 rounded-lg bg-[#2a1215]/70 border border-[#7f1d1d] space-y-1.5">
                    <div className="text-xs font-mono text-[#fca5a5] flex items-center gap-1.5">
                      <ShieldAlert className="w-4 h-4 text-[#f87171]" />
                      <span>Contradictions Caught ({tr.exposedContradictions.length})</span>
                    </div>
                    <ul className="space-y-1 text-xs text-[#e5d4d4]">
                      {tr.exposedContradictions.map((c, idx) => (
                        <li key={idx}>• {c}</li>
                      ))}
                    </ul>
                  </div>
                )}
              </div>

              <div className="px-5 py-3 bg-[#111216] border-t border-[#2a2c34] flex items-center justify-end gap-2">
                <button
                  onClick={() => setDossierSuspect(null)}
                  className="px-4 py-2 rounded-lg text-xs text-[#a19e96] hover:text-[#f3efe6] cursor-pointer"
                >
                  Close
                </button>
                <button
                  onClick={() => {
                    const target = dossierSuspect;
                    setDossierSuspect(null);
                    onInterrogate(target);
                  }}
                  className="px-4 py-2 rounded-lg bg-[#9f2b2b] hover:bg-[#b83333] text-[#f3efe6] text-xs font-semibold flex items-center gap-1.5 cursor-pointer"
                >
                  <MessageSquare className="w-3.5 h-3.5" />
                  <span>Interrogate {dossierSuspect.name}</span>
                </button>
              </div>
            </motion.div>
          </div>
        );
      })()}
    </div>
  );
}

export default SuspectsView;
