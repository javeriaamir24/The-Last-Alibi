import React from "react";
import { 
  FolderArchive, Users, Gavel, Volume2, VolumeX, 
  Clock, Sparkles, RefreshCw, Dices
} from "lucide-react";

export function Header({
  discoveredCluesCount,
  totalCluesCount,
  onOpenDossier,
  onOpenSuspects,
  onOpenAccusation,
  onNewCase,
  isAudioPlaying,
  onToggleAudio,
  hasGrokKey,
  aiProvider,
  story = {},
  isGeneratingCase = false,
}) {
  const caseTitle = story?.title || "THE LAST ALIBI";
  const caseDate = story?.date || "OCT 14, 1938";
  const locationSub = story?.locationName || story?.victim?.scene || "Ground-Floor Study";

  return (
    <header className="w-full bg-neutral-950/90 backdrop-blur-md border-b border-neutral-800 sticky top-0 z-40 px-3 sm:px-4 py-2.5">
      <div className="max-w-7xl mx-auto flex items-center justify-between gap-3 sm:gap-4">
        {/* Title & Atmosphere */}
        <div className="flex items-center gap-2.5 sm:gap-3 min-w-0">
          <div className="p-2 rounded-xl bg-amber-500/10 border border-amber-500/30 text-amber-500 flex items-center justify-center flex-shrink-0">
            <Clock className="w-4 h-4" />
          </div>
          <div className="min-w-0">
            <div className="flex items-center gap-2">
              <h1 className="font-cinzel font-extrabold text-sm sm:text-base md:text-lg tracking-wider text-neutral-100 truncate">
                {caseTitle}
              </h1>
              <span className="text-[10px] font-mono px-2 py-0.5 rounded bg-neutral-900 border border-neutral-800 text-neutral-400 hidden md:inline flex-shrink-0">
                {caseDate}
              </span>
            </div>
            <p className="text-[11px] font-mono text-neutral-400 truncate">
              {locationSub}
            </p>
          </div>
        </div>

        {/* Action Controls */}
        <div className="flex items-center gap-1.5 sm:gap-2.5 flex-shrink-0">
          {/* AI Status Badge */}
          <div className="hidden lg:flex items-center gap-1.5 px-2.5 py-1 rounded-lg bg-neutral-900 border border-neutral-800 text-[10px] font-mono">
            <span className={`w-2 h-2 rounded-full ${hasGrokKey ? 'bg-emerald-400 animate-pulse' : 'bg-amber-400'}`} />
            <span className="text-neutral-400">
              ENGINE: <strong className={hasGrokKey ? 'text-emerald-300' : 'text-amber-300'}>
                {hasGrokKey ? `${aiProvider || 'AI'} Active` : 'Procedural Engine'}
              </strong>
            </span>
          </div>

          {/* New Case Button */}
          <button
            onClick={onNewCase}
            disabled={isGeneratingCase}
            className="p-2 sm:px-3 sm:py-2 rounded-xl bg-amber-500/10 hover:bg-amber-500/20 text-amber-400 hover:text-amber-300 border border-amber-500/30 text-xs font-cinzel font-bold flex items-center gap-1.5 transition-all shadow-sm cursor-pointer disabled:opacity-50"
            title="Generate a brand-new murder mystery with a new killer, story, and evidence"
          >
            <Dices className={`w-4 h-4 ${isGeneratingCase ? 'animate-spin' : ''}`} />
            <span className="hidden sm:inline">
              {isGeneratingCase ? "Generating..." : "New Case"}
            </span>
          </button>

          {/* Ambient Rain Audio Toggle */}
          <button
            onClick={onToggleAudio}
            className={`p-2 rounded-xl border transition-colors flex items-center gap-1.5 text-xs font-mono cursor-pointer ${
              isAudioPlaying
                ? "bg-amber-950/60 border-amber-700/80 text-amber-300"
                : "bg-neutral-900 border-neutral-800 text-neutral-400 hover:text-neutral-200"
            }`}
            title={isAudioPlaying ? "Mute ambient rain & thunder" : "Play noir rain atmosphere"}
          >
            {isAudioPlaying ? (
              <Volume2 className="w-4 h-4 text-amber-400" />
            ) : (
              <VolumeX className="w-4 h-4" />
            )}
            <span className="hidden xl:inline">
              {isAudioPlaying ? "Rain Audio On" : "Audio Off"}
            </span>
          </button>

          {/* Suspects Button */}
          <button
            onClick={onOpenSuspects}
            className="px-2.5 sm:px-3 py-2 rounded-xl bg-neutral-900 hover:bg-neutral-850 text-neutral-200 border border-neutral-800 hover:border-neutral-700 text-xs font-cinzel font-bold flex items-center gap-1.5 transition-all shadow-sm cursor-pointer"
          >
            <Users className="w-4 h-4 text-amber-400" />
            <span className="hidden md:inline">Suspects</span>
          </button>

          {/* Evidence Dossier Button */}
          <button
            onClick={onOpenDossier}
            className="px-2.5 sm:px-3 py-2 rounded-xl bg-neutral-900 hover:bg-neutral-850 text-neutral-200 border border-neutral-800 hover:border-neutral-700 text-xs font-cinzel font-bold flex items-center gap-1.5 transition-all shadow-sm cursor-pointer"
          >
            <FolderArchive className="w-4 h-4 text-amber-400" />
            <span className="hidden md:inline">Evidence</span>
            <span className="text-[11px] font-mono text-amber-400">
              ({discoveredCluesCount}/{totalCluesCount})
            </span>
          </button>

          {/* Accuse / Indict Button */}
          <button
            onClick={onOpenAccusation}
            className="px-3 sm:px-4 py-2 rounded-xl bg-red-700 hover:bg-red-600 text-white border border-red-500/60 text-xs font-cinzel font-bold flex items-center gap-1.5 transition-all shadow-lg hover:shadow-red-900/30 cursor-pointer"
          >
            <Gavel className="w-4 h-4" />
            <span className="tracking-wide">ACCUSE</span>
          </button>
        </div>
      </div>
    </header>
  );
}

export default Header;
