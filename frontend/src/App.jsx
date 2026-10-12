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
import { Sparkles, AlertCircle } from "lucide-react";

export function App() {
  const [screen, setScreen] = useState("intro"); // "intro" | "investigation" | "ending"
  const [locations, setLocations] = useState(INITIAL_LOCATIONS);
  const [currentLocationId, setCurrentLocationId] = useState("entrance");
  const [suspects, setSuspects] = useState(INITIAL_SUSPECTS);
  const [allClues, setAllClues] = useState(INITIAL_CLUES);
  const [discoveredClueIds, setDiscoveredClueIds] = useState([]);
  const [inspectedHotspotIds, setInspectedHotspotIds] = useState([]);
  
  // Stress & psychology per suspect
  const [characterStressMap, setCharacterStressMap] = useState({
    sarah: 25,
    daniel: 35,
    michael: 45,
    victoria: 15,
  });
  const [characterStatesMap, setCharacterStatesMap] = useState({
    sarah: "composed",
    daniel: "composed",
    michael: "guarded",
    victoria: "composed",
  });

  // Conversation history per suspect
  const [dialogueHistories, setDialogueHistories] = useState({
    sarah: [],
    daniel: [],
    michael: [],
    victoria: [],
  });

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
  const [bannerNotice, setBannerNotice] = useState(null);
  const [aiErrorNotice, setAiErrorNotice] = useState(null);

  // Sync with Flask backend on mount
  useEffect(() => {
    async function loadGameMetadata() {
      try {
        const data = await api.getGame();
        if (data) {
          if (data.locations) setLocations(data.locations);
          if (data.suspects) {
            setSuspects(data.suspects);
            // Populate initial stress & states from server
            const stressInit = {};
            const stateInit = {};
            data.suspects.forEach(s => {
              stressInit[s.id] = s.currentStress ?? s.stressBase;
              stateInit[s.id] = s.psychologicalState ?? "composed";
            });
            setCharacterStressMap(prev => ({ ...prev, ...stressInit }));
            setCharacterStatesMap(prev => ({ ...prev, ...stateInit }));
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

  const showNotification = (msg) => {
    setBannerNotice(msg);
    setTimeout(() => {
      setBannerNotice(null);
    }, 4500);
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

    // Inform backend of evidence collection
    try {
      await api.collectEvidence(hotspot.id, clueObj?.id);
    } catch (err) {
      console.warn("Evidence tracking sync with server failed:", err);
    }

    setSelectedHotspotData({
      hotspot,
      clue: clueObj,
      isNewClue: isNew,
    });
    setActiveModal("hotspot");
  };

  // Interrogate Suspect
  const handleStartInterrogation = (suspect) => {
    setActiveInterrogationSuspect(suspect);
    setAiErrorNotice(null);
  };

  const handleSendMessage = async (question, presentedClueId) => {
    if (!activeInterrogationSuspect || isLoading) return;
    setIsLoading(true);
    setAiErrorNotice(null);

    const suspectId = activeInterrogationSuspect.id;
    const currentStress = characterStressMap[suspectId] ?? activeInterrogationSuspect.stressBase;
    const presentedClue = presentedClueId ? allClues.find((c) => c.id === presentedClueId) : undefined;

    const detectiveMsg = {
      id: `det_${Date.now()}`,
      sender: "detective",
      text: question,
      timestamp: new Date().toLocaleTimeString([], { hour: "2-digit", minute: "2-digit" }),
      cluePresentedName: presentedClue?.name,
    };

    // Update dialogue history optimistically
    setDialogueHistories((prev) => ({
      ...prev,
      [suspectId]: [...(prev[suspectId] || []), detectiveMsg],
    }));

    try {
      const data = await api.interrogate({
        characterId: suspectId,
        question,
        stress: currentStress,
        conversationHistory: (dialogueHistories[suspectId] || []).map((m) => ({
          sender: m.sender,
          text: m.text,
        })),
        presentedClueId,
      });

      const suspectMsg = {
        id: `susp_${Date.now()}`,
        sender: "suspect",
        text: data.response,
        timestamp: new Date().toLocaleTimeString([], { hour: "2-digit", minute: "2-digit" }),
        stressDelta: data.stress_change,
        contradictionExposed: data.contradiction_exposed,
        aiSource: data.ai_source,
      };

      setDialogueHistories((prev) => ({
        ...prev,
        [suspectId]: [...(prev[suspectId] || []), suspectMsg],
      }));

      setCharacterStressMap((prev) => ({
        ...prev,
        [suspectId]: data.new_stress,
      }));

      setCharacterStatesMap((prev) => ({
        ...prev,
        [suspectId]: data.psychological_state,
      }));

      if (data.contradiction_exposed) {
        showNotification(`Contradiction Exposed! ${activeInterrogationSuspect.name}'s stress jumped.`);
      }

      // Check if AI had an error notice
      if (data.ai_error) {
        setAiErrorNotice(`xAI Grok notice: ${data.ai_error}`);
      }
    } catch (err) {
      console.error("Interrogation error:", err);
      const errMsg = err?.message || "Failed to communicate with suspect.";
      setAiErrorNotice(`AI Request Error: ${errMsg}`);
      showNotification(`Interrogation Error: ${errMsg}`);

      // Fallback message
      const fallbackMsg = {
        id: `susp_err_${Date.now()}`,
        sender: "suspect",
        text: "I... I have nothing more to say to that. You're wasting precious time badgering me.",
        timestamp: new Date().toLocaleTimeString([], { hour: "2-digit", minute: "2-digit" }),
        aiSource: "fallback",
      };
      setDialogueHistories((prev) => ({
        ...prev,
        [suspectId]: [...(prev[suspectId] || []), fallbackMsg],
      }));
    } finally {
      setIsLoading(false);
    }
  };

  // Formal Accusation
  const handleSubmitAccusation = async (suspectId, motive, evidenceId) => {
    setIsLoading(true);
    try {
      const outcome = await api.submitAccusation({
        suspectId,
        motive,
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
    try {
      await api.resetGame();
    } catch (err) {
      console.warn("Reset call to server failed, proceeding client-side:", err);
    }

    setDiscoveredClueIds([]);
    setInspectedHotspotIds([]);
    setCurrentLocationId("entrance");
    setActiveInterrogationSuspect(null);
    setActiveModal("none");
    setAccusationResult(null);
    setAiErrorNotice(null);
    setCharacterStressMap({
      sarah: 25,
      daniel: 35,
      michael: 45,
      victoria: 15,
    });
    setCharacterStatesMap({
      sarah: "composed",
      daniel: "composed",
      michael: "guarded",
      victoria: "composed",
    });
    setDialogueHistories({
      sarah: [],
      daniel: [],
      michael: [],
      victoria: [],
    });
    setScreen("intro");
  };

  if (screen === "intro") {
    return (
      <IntroScreen
        onStartInvestigation={() => setScreen("investigation")}
        hasGrokKey={hasGrokKey}
      />
    );
  }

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

  return (
    <div className="min-h-screen bg-neutral-950 text-neutral-100 flex flex-col antialiased">
      {/* Top Header */}
      <Header
        discoveredCluesCount={discoveredClues.length}
        totalCluesCount={allClues.length}
        onOpenDossier={() => setActiveModal("dossier")}
        onOpenSuspects={() => setActiveModal("suspects")}
        onOpenAccusation={() => setActiveModal("accuse")}
        isAudioPlaying={isAudioPlaying}
        onToggleAudio={handleToggleAudio}
        hasGrokKey={hasGrokKey}
        aiProvider={aiProvider}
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
              stress={characterStressMap[activeInterrogationSuspect.id] ?? activeInterrogationSuspect.stressBase}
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
              Investigation Active: Inspect rooms for forensic clues, then confront the 4 suspects.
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
