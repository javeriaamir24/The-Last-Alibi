import React, { useState, useEffect } from "react";
import { 
  INITIAL_LOCATIONS, INITIAL_SUSPECTS, INITIAL_CLUES 
} from "./data/gameData";
import { noirAudio } from "./utils/audio";
import { api } from "./api";
import { Header } from "./components/Header";
import { LocationNav } from "./components/LocationNav";
import { LocationScene } from "./components/LocationScene";
import { DialogueBox } from "./components/DialogueBox";
import { EvidenceModal } from "./components/EvidenceModal";
import { SuspectsModal } from "./components/SuspectsModal";
import { AccusationModal } from "./components/AccusationModal";
import { EndingScreen } from "./components/EndingScreen";
import { IntroScreen } from "./components/IntroScreen";
import { HotspotModal } from "./components/HotspotModal";
import { Sparkles, Dices, AlertCircle, Loader2 } from "lucide-react";

export function App() {
  const [screen, setScreen] = useState("intro"); // "intro" | "investigation" | "ending"
  const [caseId, setCaseId] = useState("");
  const [story, setStory] = useState(null);
  const [motives, setMotives] = useState([]);
  const [locations, setLocations] = useState(INITIAL_LOCATIONS);
  const [currentLocationId, setCurrentLocationId] = useState("entrance");
  const [suspects, setSuspects] = useState(INITIAL_SUSPECTS);
  const [allClues, setAllClues] = useState(INITIAL_CLUES);
  const [discoveredClueIds, setDiscoveredClueIds] = useState([]);
  const [inspectedHotspotIds, setInspectedHotspotIds] = useState([]);
  
  // Stress & psychology per suspect
  const [characterStressMap, setCharacterStressMap] = useState({});
  const [characterStatesMap, setCharacterStatesMap] = useState({});

  // Conversation history per suspect
  const [dialogueHistories, setDialogueHistories] = useState({});

  // Active UI Modals
  const [activeInterrogationSuspect, setActiveInterrogationSuspect] = useState(null);
  const [activeModal, setActiveModal] = useState("none"); // "none" | "dossier" | "suspects" | "accuse" | "hotspot"
  const [selectedHotspotData, setSelectedHotspotData] = useState(null);
  const [accusationResult, setAccusationResult] = useState(null);

  // System states
  const [isAudioPlaying, setIsAudioPlaying] = useState(false);
  const [hasGrokKey, setHasGrokKey] = useState(false);
  const [aiProvider, setAiProvider] = useState("AI");
  const [grokModel, setGrokModel] = useState("grok-2-latest");
  const [isLoading, setIsLoading] = useState(false);
  const [isGeneratingCase, setIsGeneratingCase] = useState(false);
  const [bannerNotice, setBannerNotice] = useState(null);
  const [aiErrorNotice, setAiErrorNotice] = useState(null);

  const showNotification = (msg) => {
    setBannerNotice(msg);
    setTimeout(() => {
      setBannerNotice(null);
    }, 4500);
  };

  // Sync with Flask backend on mount
  useEffect(() => {
    async function loadGameMetadata() {
      try {
        const data = await api.getGame();
        if (data) {
          if (data.case_id) setCaseId(data.case_id);
          if (data.story) setStory(data.story);
          if (data.motives) setMotives(data.motives);
          if (data.locations) setLocations(data.locations);
          if (data.suspects) {
            setSuspects(data.suspects);
            const stressInit = {};
            const stateInit = {};
            const dialogueInit = {};
            data.suspects.forEach(s => {
              stressInit[s.id] = s.currentStress ?? s.stressBase ?? 30;
              stateInit[s.id] = s.psychologicalState ?? "composed";
              dialogueInit[s.id] = [];
            });
            setCharacterStressMap(stressInit);
            setCharacterStatesMap(stateInit);
            setDialogueHistories(dialogueInit);
          }
          if (data.clues) setAllClues(data.clues);
          if (data.session) {
            if (data.session.discovered_clues) setDiscoveredClueIds(data.session.discovered_clues);
            if (data.session.inspected_hotspots) setInspectedHotspotIds(data.session.inspected_hotspots);
          }
          if (typeof data.hasGrokKey === "boolean") setHasGrokKey(data.hasGrokKey);
          if (data.aiProvider) setAiProvider(data.aiProvider);
          if (data.grokModel) setGrokModel(data.grokModel);
        }
      } catch (err) {
        console.warn("Could not reach Flask backend /api/game, using local client fallback:", err);
      }

      // Check health endpoint for Grok connectivity status
      try {
        const health = await api.getHealth();
        if (health?.has_xai_key !== undefined) {
          setHasGrokKey(health.has_xai_key);
          if (health.provider) setAiProvider(health.provider);
          if (health.model) setGrokModel(health.model);
        }
      } catch (err) {
        // Backend might still be starting
      }
    }
    loadGameMetadata();
  }, []);

  // Generate a brand-new murder mystery
  const handleStartNewCase = async (options = {}) => {
    try {
      setIsGeneratingCase(true);
      setIsLoading(true);
      const data = await api.newCase(options);
      if (data && data.success) {
        setCaseId(data.case_id);
        if (data.story) setStory(data.story);
        if (data.locations && data.locations.length > 0) {
          setLocations(data.locations);
          setCurrentLocationId(data.locations[0].id);
        }
        if (data.suspects) {
          setSuspects(data.suspects);
          const stressInit = {};
          const stateInit = {};
          const dialogueInit = {};
          data.suspects.forEach(s => {
            stressInit[s.id] = s.currentStress ?? s.stressBase ?? 30;
            stateInit[s.id] = s.psychologicalState ?? "composed";
            dialogueInit[s.id] = [];
          });
          setCharacterStressMap(stressInit);
          setCharacterStatesMap(stateInit);
          setDialogueHistories(dialogueInit);
        }
        if (data.clues) setAllClues(data.clues);
        if (data.motives) setMotives(data.motives);
        if (data.aiProvider) setAiProvider(data.aiProvider);

        // Reset progression
        setDiscoveredClueIds([]);
        setInspectedHotspotIds([]);
        setActiveInterrogationSuspect(null);
        setActiveModal("none");
        setSelectedHotspotData(null);
        setAccusationResult(null);
        setAiErrorNotice(null);

        showNotification(`New Case Generated: ${data.story?.title || "New Mystery"}`);
      }
    } catch (err) {
      console.error("Failed to generate new case:", err);
      showNotification("Failed to generate case from server. Using current case.");
    } finally {
      setIsGeneratingCase(false);
      setIsLoading(false);
    }
  };

  const currentLocation = locations.find((l) => l.id === currentLocationId) || locations[0];
  const suspectsInCurrentLocation = suspects.filter((s) => s.locationId === currentLocationId);
  const discoveredClues = allClues.filter((c) => discoveredClueIds.includes(c.id));

  // Audio Toggle
  const handleToggleAudio = () => {
    const newState = noirAudio.toggle();
    setIsAudioPlaying(newState);
  };

  // Inspect an interactive object / clue hotspot
  const handleInspectHotspot = async (hotspot) => {
    let clueObj = undefined;
    let isNew = false;

    if (hotspot.clueId) {
      clueObj = allClues.find((c) => c.id === hotspot.clueId);
      if (clueObj && !discoveredClueIds.includes(clueObj.id)) {
        setDiscoveredClueIds((prev) => [...prev, clueObj.id]);
        isNew = true;
        showNotification(`New Clue Secured: "${clueObj.name}" added to Case Dossier`);
      }
    }

    if (!inspectedHotspotIds.includes(hotspot.id)) {
      setInspectedHotspotIds((prev) => [...prev, hotspot.id]);
    }

    // Inform Flask backend
    try {
      await api.collectEvidence(hotspot.id, hotspot.clueId);
    } catch (err) {
      console.warn("Backend collectEvidence sync warning:", err);
    }

    // Open detailed inspection modal
    setSelectedHotspotData({
      hotspot,
      clue: clueObj,
      isNewClue: isNew,
    });
    setActiveModal("hotspot");
  };

  // Start Interrogation
  const handleStartInterrogation = (suspect) => {
    setActiveInterrogationSuspect(suspect);
  };

  // Submit Detective Interrogation Prompt
  const handleSendMessage = async (userQuestion, presentedClueId) => {
    if (!activeInterrogationSuspect || !userQuestion.trim()) return;

    const suspectId = activeInterrogationSuspect.id;
    const currentStress = characterStressMap[suspectId] ?? activeInterrogationSuspect.stressBase ?? 30;

    const presentedClue = presentedClueId 
      ? allClues.find(c => c.id === presentedClueId) 
      : null;

    const detectiveMsg = {
      id: `det_${Date.now()}`,
      sender: "detective",
      text: userQuestion,
      timestamp: new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' }),
      presentedClueName: presentedClue?.name,
    };

    setDialogueHistories((prev) => ({
      ...prev,
      [suspectId]: [...(prev[suspectId] || []), detectiveMsg],
    }));

    setIsLoading(true);
    setAiErrorNotice(null);

    try {
      const response = await api.interrogate({
        characterId: suspectId,
        question: userQuestion,
        stress: currentStress,
        conversationHistory: dialogueHistories[suspectId] || [],
        presentedClueId: presentedClueId,
      });

      if (response) {
        const suspectMsg = {
          id: `susp_${Date.now()}`,
          sender: "suspect",
          text: response.response,
          timestamp: new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' }),
          contradictionExposed: response.contradiction_exposed,
          aiSource: response.ai_source,
        };

        setDialogueHistories((prev) => ({
          ...prev,
          [suspectId]: [...(prev[suspectId] || []), suspectMsg],
        }));

        if (typeof response.new_stress === "number") {
          setCharacterStressMap((prev) => ({
            ...prev,
            [suspectId]: response.new_stress,
          }));
        }

        if (response.psychological_state) {
          setCharacterStatesMap((prev) => ({
            ...prev,
            [suspectId]: response.psychological_state,
          }));
        }

        if (response.contradiction_exposed) {
          showNotification(`CRITICAL CONTRADICTION EXPOSED: ${activeInterrogationSuspect.name}'s alibi has broken!`);
        }

        if (response.ai_error && response.ai_source !== "ai" && response.ai_source !== "grok") {
          setAiErrorNotice(response.ai_error);
        }
      }
    } catch (err) {
      console.error("Interrogation API error:", err);
      const fallbackMsg = {
        id: `susp_${Date.now()}`,
        sender: "suspect",
        text: "I... I have nothing further to add to that, Detective. Present real evidence or speak with my attorney.",
        timestamp: new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' }),
        aiSource: "client_fallback",
      };

      setDialogueHistories((prev) => ({
        ...prev,
        [suspectId]: [...(prev[suspectId] || []), fallbackMsg],
      }));
      setAiErrorNotice("AI service unavailable. Scripted dialogue engine engaged.");
    } finally {
      setIsLoading(false);
    }
  };

  // Submit Accusation to Flask
  const handleSubmitAccusation = async (suspectId, motiveId, evidenceId) => {
    setIsLoading(true);
    try {
      const outcome = await api.submitAccusation({
        suspectId,
        motive: motiveId,
        evidenceId,
      });

      setAccusationResult(outcome);
      setActiveModal("none");
      setScreen("ending");
    } catch (err) {
      console.error("Accusation failed:", err);
      showNotification("Failed to deliver indictment. Please try again.");
    } finally {
      setIsLoading(false);
    }
  };

  const handleRestartGame = async () => {
    await handleStartNewCase();
    setScreen("intro");
  };

  // Screen 1: Intro Briefing
  if (screen === "intro") {
    return (
      <IntroScreen
        story={story}
        suspects={suspects}
        onStartInvestigation={() => setScreen("investigation")}
        onGenerateNewCase={() => handleStartNewCase()}
        isGeneratingCase={isGeneratingCase}
        hasGrokKey={hasGrokKey}
        aiProvider={aiProvider}
      />
    );
  }

  // Screen 2: Case Resolution
  if (screen === "ending" && accusationResult) {
    return (
      <EndingScreen
        result={accusationResult}
        discoveredClues={discoveredClues}
        allCluesCount={allClues.length}
        suspects={suspects}
        characterStressMap={characterStressMap}
        onRestartGame={handleRestartGame}
      />
    );
  }

  // Screen 3: Main Investigation Screen
  return (
    <div className="min-h-screen bg-neutral-950 text-neutral-100 flex flex-col antialiased">
      {/* Dynamic Case Generation Modal Overlay */}
      {isGeneratingCase && (
        <div className="fixed inset-0 z-50 bg-neutral-950/95 backdrop-blur-md flex flex-col items-center justify-center p-4 text-center animate-in fade-in duration-200">
          <div className="p-4 rounded-full bg-amber-500/10 border border-amber-500/30 text-amber-500 mb-4 animate-bounce">
            <Dices className="w-8 h-8" />
          </div>
          <h2 className="font-cinzel text-xl sm:text-2xl text-neutral-100 font-bold tracking-wider">
            ARCHITECTING NEW MURDER MYSTERY...
          </h2>
          <p className="text-xs font-mono text-neutral-400 mt-2 max-w-md">
            Selecting a fresh victim and killer, calculating secret movements, seeding physical forensics, and establishing timeline contradictions.
          </p>
          <div className="mt-4 flex items-center gap-2 text-xs font-mono text-amber-400">
            <Loader2 className="w-4 h-4 animate-spin" />
            <span>Consulting case records...</span>
          </div>
        </div>
      )}

      {/* Top Header */}
      <Header
        discoveredCluesCount={discoveredClues.length}
        totalCluesCount={allClues.length}
        onOpenDossier={() => setActiveModal("dossier")}
        onOpenSuspects={() => setActiveModal("suspects")}
        onOpenAccusation={() => setActiveModal("accuse")}
        onNewCase={() => handleStartNewCase()}
        isAudioPlaying={isAudioPlaying}
        onToggleAudio={handleToggleAudio}
        hasGrokKey={hasGrokKey}
        aiProvider={aiProvider}
        story={story}
        isGeneratingCase={isGeneratingCase}
      />

      {/* Location Navigation Floorplan */}
      <LocationNav
        locations={locations}
        currentLocationId={currentLocationId}
        onSelectLocation={(locId) => {
          setCurrentLocationId(locId);
          setActiveInterrogationSuspect(null);
        }}
        suspects={suspects}
        allClues={allClues}
        discoveredClueIds={discoveredClueIds}
      />

      {/* Banner Toast Notification */}
      {bannerNotice && (
        <div className="fixed top-16 left-1/2 -translate-x-1/2 z-50 px-4 py-2 rounded-xl bg-amber-500 text-neutral-950 font-mono text-xs font-bold shadow-2xl flex items-center gap-2 border border-amber-300 animate-in slide-in-from-top-2 duration-200">
          <Sparkles className="w-4 h-4 fill-current" />
          <span>{bannerNotice}</span>
        </div>
      )}

      {/* Main Investigation Stage */}
      <main className="flex-1 max-w-7xl w-full mx-auto p-3 sm:p-5 flex flex-col gap-4">
        {/* 2D Room Graphic Scene */}
        <LocationScene
          location={currentLocation}
          suspectsInLocation={suspectsInCurrentLocation}
          discoveredClueIds={discoveredClueIds}
          inspectedHotspotIds={inspectedHotspotIds}
          onInspectHotspot={handleInspectHotspot}
          onInterrogateSuspect={handleStartInterrogation}
          characterStressMap={characterStressMap}
        />

        {/* Active Interrogation Panel if suspect clicked */}
        {activeInterrogationSuspect && (
          <div className="animate-in fade-in slide-in-from-bottom-4 duration-300">
            <DialogueBox
              suspect={activeInterrogationSuspect}
              stress={characterStressMap[activeInterrogationSuspect.id] ?? activeInterrogationSuspect.stressBase ?? 30}
              psychologicalState={characterStatesMap[activeInterrogationSuspect.id] ?? "composed"}
              dialogueHistory={dialogueHistories[activeInterrogationSuspect.id] || []}
              discoveredClues={discoveredClues}
              onSendMessage={handleSendMessage}
              onClose={() => setActiveInterrogationSuspect(null)}
              isLoading={isLoading}
              hasGrokKey={hasGrokKey}
              aiErrorNotice={aiErrorNotice}
            />
          </div>
        )}

        {/* Ambient Case Objectives Footer Bar */}
        <div className="p-4 rounded-xl bg-neutral-900/60 border border-neutral-800 flex flex-col sm:flex-row items-center justify-between gap-3 text-xs font-mono text-neutral-400">
          <div className="flex items-center gap-2">
            <span className="w-2 h-2 rounded-full bg-emerald-500" />
            <span>
              Active Case: {story?.caseName || "The Investigation"}. Inspect rooms for forensic clues, then confront the 4 suspects.
            </span>
          </div>
          <div className="flex items-center gap-4">
            <span>
              Evidence: <strong className="text-amber-400">{discoveredClues.length} / {allClues.length}</strong>
            </span>
            <span>·</span>
            <span>
              Contradictions Found: <strong className="text-amber-400">
                {discoveredClues.filter(c => c.contradictsSuspectId).length}
              </strong>
            </span>
          </div>
        </div>
      </main>

      {/* Modals */}
      {activeModal === "dossier" && (
        <EvidenceModal
          discoveredClues={discoveredClues}
          allClues={allClues}
          suspects={suspects}
          onClose={() => setActiveModal("none")}
        />
      )}

      {activeModal === "suspects" && (
        <SuspectsModal
          suspects={suspects}
          characterStressMap={characterStressMap}
          onClose={() => setActiveModal("none")}
          onInterrogate={(s) => {
            setActiveModal("none");
            handleStartInterrogation(s);
          }}
        />
      )}

      {activeModal === "accuse" && (
        <AccusationModal
          suspects={suspects}
          discoveredClues={discoveredClues}
          motives={motives}
          victimName={story?.victim?.name}
          onClose={() => setActiveModal("none")}
          onSubmitAccusation={handleSubmitAccusation}
          isLoading={isLoading}
        />
      )}

      {activeModal === "hotspot" && selectedHotspotData && (
        <HotspotModal
          hotspot={selectedHotspotData.hotspot}
          clue={selectedHotspotData.clue}
          isNewClue={selectedHotspotData.isNewClue}
          activeSuspectInRoom={suspectsInCurrentLocation[0]}
          onClose={() => setActiveModal("none")}
          onInterrogateWithClue={(suspect, clue) => {
            setActiveModal("none");
            handleStartInterrogation(suspect);
            handleSendMessage(`Explain this item: "${clue.name}"`, clue.id);
          }}
        />
      )}
    </div>
  );
}

export default App;
