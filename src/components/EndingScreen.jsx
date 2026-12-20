import React, { useState } from "react";
import { motion } from "motion/react";
import { CharacterPortrait } from "./CharacterPortrait";
import { NoirAtmosphere } from "./NoirAtmosphere";
import {
  RotateCcw,
  CheckCircle2,
  XCircle,
  Award,
  Clock,
  Link2,
  Sparkles,
  Newspaper,
} from "lucide-react";

export function EndingScreen({
  result,
  suspects = [],
  characterStressMap = {},
  localAchievements = [],
  onNewCase,
  onBackToTitle,
  onOpenDashboard,
}) {
  const [activeWindow, setActiveWindow] = useState("chronicle"); // "chronicle" | "timeline" | "connections" | "report"

  if (!result) return null;

  const metrics = result.metrics || {};
  const aiReport = result.aiReport;
  const timelineSteps = result.timelineSteps || [];
  const clueConnections = result.clueConnections || [];
  const achievements = [...new Set([...(result.achievements || []), ...localAchievements])];

  return (
    <div className="h-[100dvh] overflow-hidden bg-[#08090b] text-[#f3efe6] flex flex-col relative">
      <NoirAtmosphere rain={false} fog grain spotlight="top" intensity="subtle" />

      {/* Top Verdict & Window Switcher Bar */}
      <header className="relative z-10 shrink-0 bg-[#111216]/95 border-b border-[#2a2c34]">
        <div className="max-w-5xl mx-auto px-4 sm:px-6 py-2.5 flex flex-wrap items-center justify-between gap-2.5">
          <div className="flex items-center gap-2 text-xs font-mono font-semibold">
            {result.correct ? (
              <span className="inline-flex items-center gap-1.5 text-[#6ee7b7]">
                <CheckCircle2 className="w-4 h-4" />
                <span>CASE SOLVED · {result.score ?? 0}/100 ({result.rating})</span>
              </span>
            ) : (
              <span className="inline-flex items-center gap-1.5 text-[#f87171]">
                <XCircle className="w-4 h-4" />
                <span>WRONGFUL ARREST · {result.score ?? 0}/100 ({result.rating})</span>
              </span>
            )}
          </div>

          <div className="flex flex-wrap items-center gap-1.5">
            {[
              { id: "chronicle", label: "Chronicle", Icon: Newspaper },
              { id: "timeline", label: "Timeline", Icon: Clock },
              { id: "connections", label: "Connections", Icon: Link2 },
              { id: "report", label: "Bureau Report", Icon: Sparkles },
            ].map(({ id, label, Icon }) => (
              <button
                key={id}
                onClick={() => setActiveWindow(id)}
                className={`px-3 py-1.5 rounded-lg border text-xs font-medium flex items-center gap-1.5 cursor-pointer transition-colors ${
                  activeWindow === id
                    ? "bg-[#d4a853] text-[#0b0c0e] border-[#d4a853] font-semibold"
                    : "bg-[#14151a] text-[#a19e96] border-[#2a2c34] hover:text-[#f3efe6]"
                }`}
              >
                <Icon className="w-3.5 h-3.5" />
                <span>{label}</span>
              </button>
            ))}
          </div>
        </div>
      </header>

      {/* Active Ending Window Stage */}
      <main className="relative z-10 flex-1 min-h-0 overflow-y-auto max-w-5xl w-full mx-auto px-4 sm:px-6 py-4 flex flex-col">
        <motion.div
          key={activeWindow}
          initial={{ opacity: 0, y: 10 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.25, ease: [0.16, 1, 0.3, 1] }}
          className="my-auto py-1"
        >
          {activeWindow === "chronicle" && (
            <article className="bg-[#f4efe2] text-[#171614] p-5 sm:p-8 rounded-xl border border-[#c7beaa] space-y-5 shadow-2xl noir-paper-texture">
              <div className="text-center border-b-2 border-[#171614] pb-3 space-y-1">
                <div className="flex items-center justify-between text-[11px] font-mono text-[#4c4840] border-b border-[#b7ae99] pb-1">
                  <span>Special Morning Edition</span>
                  <span>The Morning Chronicle</span>
                  <span>Three Cents</span>
                </div>
                <h1 className="font-display text-2xl sm:text-4xl font-black tracking-tight text-[#171614] pt-1">
                  {result.headline}
                </h1>
                <p className="text-xs sm:text-sm italic text-[#4c4840]">{result.title}</p>
              </div>

              <div className="grid grid-cols-1 md:grid-cols-3 gap-6 pt-1">
                <div className="space-y-3 md:border-r md:border-[#c7beaa] md:pr-6">
                  <div className="p-3 bg-[#e9e2d0] rounded-lg border border-[#b7ae99] flex flex-col items-center text-center space-y-2">
                    <CharacterPortrait
                      suspectId={result.killerId || result.suspectId}
                      portraitSvg={result.killerPortrait || result.killerId}
                      name={result.killerName || "Culprit"}
                      size="lg"
                    />
                    <div>
                      <div className="text-[11px] font-mono text-[#4c4840]">True Perpetrator</div>
                      <div className="font-display font-bold text-base text-[#171614]">
                        {result.killerName}
                      </div>
                      {result.motiveLabel && (
                        <div className="text-xs text-[#7f1d1d] font-medium mt-0.5">
                          Motive: {result.motiveLabel}
                        </div>
                      )}
                    </div>
                  </div>
                </div>

                <div className="md:col-span-2 space-y-3 text-sm leading-relaxed text-[#22201c]">
                  <p>{result.summary}</p>
                  {result.confession && (
                    <div className="p-3.5 rounded-lg bg-[#e9e2d0] border border-[#b7ae99] italic text-xs sm:text-sm">
                      <div className="text-[11px] font-mono not-italic font-semibold text-[#4c4840] mb-1">
                        Signed Deposition
                      </div>
                      {result.confession}
                    </div>
                  )}
                  <p className="font-semibold text-[#171614]">{result.verdict}</p>
                </div>
              </div>
            </article>
          )}

          {activeWindow === "timeline" && (
            <section className="p-5 sm:p-6 rounded-xl bg-[#14151a] border border-[#2a2c34] space-y-4">
              <div className="flex items-center gap-2 border-b border-[#2a2c34] pb-3">
                <Clock className="w-5 h-5 text-[#d4a853]" />
                <h2 className="font-display text-xl font-bold text-[#f3efe6]">
                  Reconstructed Murder Timeline
                </h2>
              </div>
              <div className="space-y-3">
                {timelineSteps.map((step, i) => (
                  <div key={i} className="p-3 rounded-lg bg-[#111216] border border-[#2a2c34] flex items-start gap-4 text-sm">
                    <span className="font-mono text-xs text-[#d4a853] tabular-nums shrink-0 pt-0.5 w-16">
                      {step.time}
                    </span>
                    <p className="text-[#c7c2b6] leading-relaxed">{step.event}</p>
                  </div>
                ))}
              </div>
            </section>
          )}

          {activeWindow === "connections" && (
            <section className="p-5 sm:p-6 rounded-xl bg-[#14151a] border border-[#2a2c34] space-y-4">
              <div className="flex items-center gap-2 border-b border-[#2a2c34] pb-3">
                <Link2 className="w-5 h-5 text-[#d4a853]" />
                <h2 className="font-display text-xl font-bold text-[#f3efe6]">
                  How the Evidence Connects
                </h2>
              </div>
              <ul className="space-y-3 text-sm text-[#c7c2b6] leading-relaxed">
                {clueConnections.map((conn, i) => (
                  <li key={i} className="p-3.5 rounded-lg bg-[#111216] border border-[#2a2c34]">
                    {conn}
                  </li>
                ))}
              </ul>
            </section>
          )}

          {activeWindow === "report" && (
            <section className="p-5 sm:p-6 rounded-xl bg-[#14151a] border border-[#2a2c34] space-y-4">
              <div className="flex flex-wrap items-center justify-between gap-3 border-b border-[#2a2c34] pb-3">
                <div className="flex items-center gap-2">
                  <Sparkles className="w-5 h-5 text-[#d4a853]" />
                  <h2 className="font-display text-xl font-bold text-[#f3efe6]">
                    Detective Bureau Evaluation Report
                  </h2>
                </div>
                {achievements.length > 0 && (
                  <div className="flex flex-wrap items-center gap-2 text-xs font-mono text-[#d4a853]">
                    <Award className="w-4 h-4" />
                    <span>{achievements.join(" · ")}</span>
                  </div>
                )}
              </div>

              <div className="grid grid-cols-2 sm:grid-cols-4 gap-3 text-sm">
                <div className="p-3 rounded-lg bg-[#111216] border border-[#2a2c34]">
                  <div className="text-xs text-[#a19e96]">Clues Recovered</div>
                  <div className="font-mono text-lg font-bold text-[#f3efe6] tabular-nums mt-0.5">
                    {metrics.cluesFoundCount ?? 0} / {metrics.totalCluesCount ?? 7}
                  </div>
                </div>
                <div className="p-3 rounded-lg bg-[#111216] border border-[#2a2c34]">
                  <div className="text-xs text-[#a19e96]">Contradictions Exposed</div>
                  <div className="font-mono text-lg font-bold text-[#d4a853] tabular-nums mt-0.5">
                    {metrics.contradictionsExposed ?? 0}
                  </div>
                </div>
                <div className="p-3 rounded-lg bg-[#111216] border border-[#2a2c34]">
                  <div className="text-xs text-[#a19e96]">Questions Asked</div>
                  <div className="font-mono text-lg font-bold text-[#f3efe6] tabular-nums mt-0.5">
                    {metrics.totalQuestions ?? 0}
                  </div>
                </div>
                <div className="p-3 rounded-lg bg-[#111216] border border-[#2a2c34]">
                  <div className="text-xs text-[#a19e96]">Evidence Presented</div>
                  <div className="font-mono text-lg font-bold text-[#f3efe6] tabular-nums mt-0.5">
                    {metrics.evidencePresentedCount ?? 0}
                  </div>
                </div>
              </div>

              {aiReport?.ai_available && aiReport?.report ? (
                <div className="grid grid-cols-1 md:grid-cols-3 gap-3 text-xs">
                  <div className="p-3.5 rounded-lg bg-[#111216] border border-[#2a2c34] space-y-1">
                    <div className="font-mono text-[#d4a853]">Executive Summary</div>
                    <p className="text-[#c7c2b6] leading-relaxed">{aiReport.report.executiveSummary}</p>
                  </div>
                  <div className="p-3.5 rounded-lg bg-[#111216] border border-[#2a2c34] space-y-1">
                    <div className="font-mono text-[#d4a853]">Interrogation Effectiveness</div>
                    <p className="text-[#c7c2b6] leading-relaxed">{aiReport.report.interrogationAssessment}</p>
                  </div>
                  <div className="p-3.5 rounded-lg bg-[#111216] border border-[#2a2c34] space-y-1">
                    <div className="font-mono text-[#d4a853]">Deduction Critique</div>
                    <p className="text-[#c7c2b6] leading-relaxed">{aiReport.report.deductionCritique}</p>
                  </div>
                </div>
              ) : (
                <div className="text-xs text-[#a19e96] p-3 rounded-lg bg-[#111216] border border-[#2a2c34]">
                  {metrics.missedClueNames?.length > 0
                    ? `Missed Clues: ${metrics.missedClueNames.join(", ")}.`
                    : "All physical and documentary clues were recovered."}
                </div>
              )}

              <div className="grid grid-cols-2 sm:grid-cols-4 gap-3">
                {suspects.map((s) => (
                  <div
                    key={s.id}
                    className="p-2.5 rounded-lg bg-[#111216] border border-[#2a2c34] flex items-center gap-2.5"
                  >
                    <CharacterPortrait
                      suspectId={s.id}
                      portraitSvg={s.portraitSvg}
                      imageUrl={s.imageUrl}
                      imageStatus={s.imageStatus}
                      name={s.name}
                      size="xs"
                    />
                    <div className="min-w-0">
                      <div className="text-xs font-semibold text-[#f3efe6] truncate">{s.name}</div>
                      <div className="text-[11px] font-mono text-[#a19e96] truncate">
                        {s.role}
                      </div>
                    </div>
                  </div>
                ))}
              </div>
            </section>
          )}
        </motion.div>
      </main>

      {/* Bottom Action Bar */}
      <footer className="shrink-0 bg-[#111216] border-t border-[#2a2c34]">
        <div className="max-w-5xl mx-auto px-4 sm:px-6 py-2.5 flex flex-wrap items-center justify-between gap-2.5">
          <div className="flex items-center gap-2">
            <button
              onClick={onBackToTitle}
              className="px-4 py-2 rounded-lg bg-[#1e2026] hover:bg-[#2a2c34] text-xs sm:text-sm text-[#f3efe6] cursor-pointer"
            >
              Return to Title
            </button>
            {onOpenDashboard && (
              <button
                onClick={onOpenDashboard}
                className="px-4 py-2 rounded-lg bg-[#17181d] hover:bg-[#22242c] border border-[#d4a853]/60 text-xs sm:text-sm text-[#d4a853] cursor-pointer"
              >
                Detective Dashboard
              </button>
            )}
          </div>
          {result.score_breakdown && (
            <div className="text-[11px] font-mono text-[#a19e96] tabular-nums">
              Final Score: <strong className="text-[#d4a853]">{result.score_breakdown.final_score} pts</strong>
              {" "}(×{result.score_breakdown.difficulty_multiplier})
              {result.is_replay && (
                <span> · Prev Best: {result.previous_best_score} · Δ+{result.leaderboard_points_delta}</span>
              )}
            </div>
          )}
          <button
            onClick={onNewCase}
            className="px-5 py-2 rounded-lg bg-[#d4a853] hover:bg-[#e0b866] text-[#0b0c0e] font-semibold text-xs sm:text-sm flex items-center gap-2 cursor-pointer"
          >
            <RotateCcw className="w-4 h-4" />
            <span>Investigate a New Mystery</span>
          </button>
        </div>
      </footer>
    </div>
  );
}

export default EndingScreen;
