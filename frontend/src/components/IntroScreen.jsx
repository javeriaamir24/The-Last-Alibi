import React, { useState } from "react";
import { 
  Play, FileText, Clock, MapPin, 
  ChevronRight, Dices, Sparkles, RefreshCw
} from "lucide-react";
import { CharacterPortrait } from "./CharacterPortrait";

export function IntroScreen({
  story = {},
  suspects = [],
  onStartInvestigation,
  onGenerateNewCase,
  isGeneratingCase = false,
  hasGrokKey = false,
  aiProvider = "AI",
}) {
  const [step, setStep] = useState("title");

  const title = story?.title || "THE LAST ALIBI";
  const caseName = story?.caseName || "The Homicide File";
  const dateStr = story?.date || "October 14, 1938";
  const victim = story?.victim || {
    name: "Arthur Vance",
    age: 62,
    occupation: "Tycoon",
    cause: "Blunt force trauma",
    scene: "Private Study",
    timeOfDeath: "approx. 10:22 PM",
  };
  const locationName = story?.locationName || "The Estate";
  const prologue = story?.prologue || (
    `A dark storm is brewing over ${locationName}. Inside ${victim.scene}, ${victim.name} lies dead. One of four suspects is lying.`
  );

  return (
    <div className="min-h-screen bg-neutral-950 text-neutral-100 flex flex-col items-center justify-center p-4 sm:p-8 selection:bg-amber-900/50">
      {step === "title" ? (
        <div className="max-w-2xl w-full text-center space-y-8 animate-in fade-in duration-500">
          {/* Noir Seal Badge */}
          <div className="flex items-center justify-center">
            <div className="w-16 h-16 rounded-full bg-neutral-900 border-2 border-amber-500/50 flex items-center justify-center shadow-2xl ring-8 ring-amber-500/10">
              <Clock className="w-8 h-8 text-amber-500" />
            </div>
          </div>

          <div className="space-y-3">
            <span className="text-xs font-mono tracking-widest text-amber-500 uppercase">
              1930s AI Noir Mystery Engine · {dateStr}
            </span>
            <h1 className="font-cinzel text-3xl sm:text-5xl md:text-6xl font-black tracking-wider text-neutral-100 drop-shadow-lg">
              {title.toUpperCase()}
            </h1>
            <p className="text-sm sm:text-base text-neutral-400 font-editorial italic max-w-lg mx-auto">
              "{story?.weather || 'A rain-lashed crime scene'}. {victim.name} lies dead in {victim.scene}. One of four suspects is the killer."
            </p>
          </div>

          {/* Feature Highlights */}
          <div className="grid grid-cols-1 sm:grid-cols-3 gap-3 text-left max-w-xl mx-auto py-2">
            <div className="p-3 rounded-xl bg-neutral-900/80 border border-neutral-800">
              <div className="text-xs font-cinzel font-bold text-amber-400">
                Dynamic Mystery
              </div>
              <p className="text-[11px] text-neutral-400 font-mono mt-1">
                Every game randomly generates a new killer, victim, setting, and timeline.
              </p>
            </div>
            <div className="p-3 rounded-xl bg-neutral-900/80 border border-neutral-800">
              <div className="text-xs font-cinzel font-bold text-amber-400">
                {hasGrokKey ? `${aiProvider} Powered` : 'Procedural Engine'}
              </div>
              <p className="text-[11px] text-neutral-400 font-mono mt-1">
                Context-aware suspect psychology, contradiction exposure, & stress gauges.
              </p>
            </div>
            <div className="p-3 rounded-xl bg-neutral-900/80 border border-neutral-800">
              <div className="text-xs font-cinzel font-bold text-amber-400">
                Solvable Deduction
              </div>
              <p className="text-[11px] text-neutral-400 font-mono mt-1">
                Server-side ground truth. Physical forensics reveal the decisive contradiction.
              </p>
            </div>
          </div>

          <div className="pt-4 flex flex-col sm:flex-row items-center justify-center gap-3">
            <button
              onClick={() => setStep("briefing")}
              className="w-full sm:w-auto px-8 py-3.5 rounded-xl bg-amber-600 hover:bg-amber-500 text-neutral-950 font-cinzel font-black text-sm sm:text-base tracking-widest uppercase transition-all shadow-xl hover:scale-105 flex items-center justify-center gap-2 cursor-pointer"
            >
              <Play className="w-5 h-5 fill-current" />
              <span>START INVESTIGATION</span>
            </button>

            {onGenerateNewCase && (
              <button
                onClick={onGenerateNewCase}
                disabled={isGeneratingCase}
                className="w-full sm:w-auto px-6 py-3.5 rounded-xl bg-neutral-900 hover:bg-neutral-800 text-amber-400 border border-amber-500/40 font-cinzel font-bold text-sm tracking-wider flex items-center justify-center gap-2 transition-all shadow-lg cursor-pointer disabled:opacity-50"
              >
                <Dices className={`w-4 h-4 ${isGeneratingCase ? 'animate-spin' : ''}`} />
                <span>{isGeneratingCase ? "GENERATING CASE..." : "GENERATE NEW MYSTERY"}</span>
              </button>
            )}
          </div>
          <p className="text-[11px] font-mono text-neutral-500">
            Case: {caseName} · Python Flask + React JSX
          </p>
        </div>
      ) : (
        /* Briefing Screen */
        <div className="max-w-3xl w-full bg-neutral-900 border border-neutral-700/80 rounded-2xl shadow-2xl overflow-hidden font-editorial animate-in fade-in duration-300">
          <div className="px-6 py-4 bg-neutral-950 border-b border-neutral-800 flex items-center justify-between">
            <div className="flex items-center gap-2">
              <FileText className="w-5 h-5 text-amber-500" />
              <h2 className="font-cinzel font-bold text-base sm:text-lg text-neutral-100 tracking-wider">
                CONFIDENTIAL POLICE DISPATCH: {caseName.toUpperCase()}
              </h2>
            </div>
            <span className="text-xs font-mono text-neutral-500">
              STRICT DISCRETION
            </span>
          </div>

          <div className="p-6 space-y-6 max-h-[75vh] overflow-y-auto">
            {/* The Crime Summary */}
            <div className="p-4 rounded-xl bg-neutral-950 border border-neutral-800 space-y-2">
              <div className="flex items-center gap-2 text-xs font-mono text-amber-400 font-bold uppercase">
                <MapPin className="w-3.5 h-3.5" />
                <span>The Crime Scene: {victim.scene} ({locationName})</span>
              </div>
              <p className="text-sm sm:text-base text-neutral-200 leading-relaxed font-serif whitespace-pre-line">
                {prologue}
              </p>
            </div>

            {/* Suspects Briefing */}
            <div>
              <h3 className="font-cinzel font-bold text-sm text-neutral-300 uppercase tracking-wider mb-3">
                Persons of Interest Detained Tonight (4)
              </h3>
              <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
                {suspects.map((s) => (
                  <div
                    key={s.id}
                    className="p-3 rounded-xl bg-neutral-950 border border-neutral-800 flex items-center gap-3"
                  >
                    <CharacterPortrait suspectId={s.id} portraitSvg={s.portraitSvg} size="sm" />
                    <div className="text-xs font-serif min-w-0">
                      <strong className="text-neutral-100 block font-cinzel truncate">
                        {s.name}
                      </strong>
                      <span className="text-neutral-400 text-[11px] block truncate">
                        {s.role}
                      </span>
                    </div>
                  </div>
                ))}
              </div>
            </div>

            {/* Detective Directives */}
            <div className="p-4 rounded-xl bg-amber-950/20 border border-amber-800/40 text-xs sm:text-sm text-amber-200/90 space-y-1 font-serif">
              <strong className="font-cinzel text-amber-300 block mb-1">
                Your Directives, Detective:
              </strong>
              <ul className="list-disc pl-5 space-y-1">
                <li>Search the rooms to secure physical evidence and discover timeline contradictions.</li>
                <li>Interrogate each of the 4 suspects; observe their stress gauge as you press them.</li>
                <li>Present contradicting evidence to shatter their fabricated alibi.</li>
                <li>Formally accuse the killer and name their true motive before sunrise.</li>
              </ul>
            </div>
          </div>

          <div className="px-6 py-4 bg-neutral-950 border-t border-neutral-800 flex items-center justify-between">
            <button
              onClick={() => setStep("title")}
              className="text-xs font-mono text-neutral-400 hover:text-neutral-200 cursor-pointer"
            >
              Back to Overview
            </button>

            <button
              onClick={onStartInvestigation}
              className="px-6 py-2.5 rounded-xl bg-amber-600 hover:bg-amber-500 text-neutral-950 font-cinzel font-bold text-xs sm:text-sm tracking-wider flex items-center gap-2 transition-all shadow-lg hover:scale-105 cursor-pointer"
            >
              <span>ENTER THE CRIME SCENE</span>
              <ChevronRight className="w-4 h-4" />
            </button>
          </div>
        </div>
      )}
    </div>
  );
}

export default IntroScreen;
