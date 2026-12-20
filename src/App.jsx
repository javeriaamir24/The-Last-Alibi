import React, { useState, useEffect } from "react";
import { motion, AnimatePresence } from "motion/react";
import { api } from "./api";
import { noirAudio } from "./utils/audio";
import { LandingScreen } from "./components/LandingScreen";
import { CaseIntroScreen } from "./components/CaseIntroScreen";
import { Header } from "./components/Header";
import { LocationNav } from "./components/LocationNav";
import { LocationScene } from "./components/LocationScene";
import { HotspotModal } from "./components/HotspotModal";
import { DialogueBox } from "./components/DialogueBox";
import { EvidenceBoard } from "./components/EvidenceBoard";
import { SuspectsView } from "./components/SuspectsView";
import { AccusationModal } from "./components/AccusationModal";
import { EndingScreen } from "./components/EndingScreen";
import { TutorialOverlay } from "./components/TutorialOverlay";
import { AuthModal } from "./components/AuthModal";
import { PlayerHubModal } from "./components/PlayerHubModal";
import {
  Lightbulb,
  Volume2,
  VolumeX,
  Dices,
  Loader2,
  Sparkles,
  Award,
  X,
  Bell,
  BellOff,
} from "lucide-react";

export function App() {
  const [screen, setScreen] = useState(() => {
    const saved = sessionStorage.getItem("tla_screen");
    return saved === "intro" || saved === "investigation" ? saved : "landing";
  }); // "landing" | "intro" | "investigation" | "ending"
  const [activeTab, setActiveTab] = useState(() => {
    const saved = sessionStorage.getItem("tla_active_tab");
    return ["scene", "interrogate", "board", "suspects"].includes(saved) ? saved : "scene";
  }); // "scene" | "interrogate" | "board" | "suspects"

  useEffect(() => {
    if (screen === "ending") {
      sessionStorage.setItem("tla_screen", "landing");
    } else {
      sessionStorage.setItem("tla_screen", screen);
    }
  }, [screen]);

  useEffect(() => {
    sessionStorage.setItem("tla_active_tab", activeTab);
  }, [activeTab]);

  // Case & Session State
  const [story, setStory] = useState(null);
  const [difficulty, setDifficulty] = useState("medium");
  const [preferredSetting, setPreferredSetting] = useState("random");
  const [mysteryType, setMysteryType] = useState("random");
  const [availableSettings, setAvailableSettings] = useState([]);
  const [availableThemes, setAvailableThemes] = useState([]);
  const [motives, setMotives] = useState([]);
  const [locations, setLocations] = useState([]);
  const [currentLocationId, setCurrentLocationId] = useState("study");
  const [suspects, setSuspects] = useState([]);
  const [allClues, setAllClues] = useState([]);
  const [discoveredClueIds, setDiscoveredClueIds] = useState([]);
  const [inspectedHotspotIds, setInspectedHotspotIds] = useState([]);

  // Interrogation, Behavioral Observation & Contradiction Tracker State (internal stress hidden)
  const [suspectTrackerMap, setSuspectTrackerMap] = useState({});
  const [dialogueHistories, setDialogueHistories] = useState({});
  const [activeSuspectId, setActiveSuspectId] = useState(null);

  // Evidence Lab, Hints, Board Links, Journal & Achievements
  const [evidenceAnalyses, setEvidenceAnalyses] = useState({});
  const [analyzingClueId, setAnalyzingClueId] = useState(null);
  const [analysisError, setAnalysisError] = useState(null);
  const [selectedBoardClueId, setSelectedBoardClueId] = useState(null);
  const [boardLinks, setBoardLinks] = useState([]);
  const [boardState, setBoardState] = useState({ nodes: [], edges: [] });
  const [journalNotes, setJournalNotes] = useState("");
  const [hintsUsed, setHintsUsed] = useState(0);
  const [maxHints, setMaxHints] = useState(2);
  const [activeHintText, setActiveHintText] = useState(null);
  const [showHintModal, setShowHintModal] = useState(false);
  const [unlockedAchievements, setUnlockedAchievements] = useState([]);
  const [achievementToast, setAchievementToast] = useState(null);
  const [recentClueBanner, setRecentClueBanner] = useState(null);

  // UI & Settings State
  const [selectedHotspotData, setSelectedHotspotData] = useState(null);
  const [showAccuseModal, setShowAccuseModal] = useState(false);
  const [showTutorial, setShowTutorial] = useState(false);
  const [accusationResult, setAccusationResult] = useState(null);
  const [isAudioPlaying, setIsAudioPlaying] = useState(false);
  const [isSfxEnabled, setIsSfxEnabled] = useState(true);
  const [showSuggestions, setShowSuggestions] = useState(true);
  const [hasAiKey, setHasAiKey] = useState(false);
  const [aiProvider, setAiProvider] = useState("AI");
  const [generationTelemetry, setGenerationTelemetry] = useState(null);
  const [visualManifest, setVisualManifest] = useState(null);
  const [currentUser, setCurrentUser] = useState(null);
  const [showAuthModal, setShowAuthModal] = useState(false);
  const [authModalMode, setAuthModalMode] = useState("login");
  const [pendingAction, setPendingAction] = useState(null);
  const [showPlayerHub, setShowPlayerHub] = useState(false);
  const [playerHubTab, setPlayerHubTab] = useState("dashboard");
  const [isLoading, setIsLoading] = useState(false);
  const [isGeneratingCase, setIsGeneratingCase] = useState(false);
  const [isGettingHint, setIsGettingHint] = useState(false);
  const [bannerNotice, setBannerNotice] = useState(null);
  const [aiErrorNotice, setAiErrorNotice] = useState(null);

  const showNotification = (msg) => {
    setBannerNotice(msg);
    setTimeout(() => setBannerNotice(null), 4200);
  };

  const unlockAchievement = (title, subtitle) => {
    setUnlockedAchievements((prev) => {
      if (prev.includes(title)) return prev;
      noirAudio.playAchievementChime();
      setAchievementToast({ title, subtitle });
      setTimeout(() => setAchievementToast(null), 4600);
      return [...prev, title];
    });
  };

  const applyCasePayload = (data) => {
    if (!data) return;
    if (data.story) setStory(data.story);
    if (data.difficulty) setDifficulty(data.difficulty);
    if (data.settings?.length) setAvailableSettings(data.settings);
    if (data.mysteryThemes?.length) setAvailableThemes(data.mysteryThemes);
    if (data.motives) setMotives(data.motives);
    if (data.locations?.length) {
      setLocations(data.locations);
      const studyLoc = data.locations.find((l) => l.id === "study");
      setCurrentLocationId(studyLoc ? studyLoc.id : data.locations[0].id);
    }
    if (data.suspects?.length) {
      setSuspects(data.suspects);
      setActiveSuspectId(data.suspects[0].id);
      const trackerInit = {};
      const histInit = {};
      data.suspects.forEach((s) => {
        trackerInit[s.id] = {
          behaviorCue: s.behaviorCue ?? "Answers evenly and keeps their posture measured.",
          contradictionsExposed: s.contradictionsExposed ?? 0,
          exposedContradictions: s.exposedContradictions ?? [],
        };
        histInit[s.id] = data.session?.dialogue_histories?.[s.id] || [];
      });
      setSuspectTrackerMap(trackerInit);
      setDialogueHistories(histInit);
    }
    if (data.clues) setAllClues(data.clues);
    if (data.session) {
      setDiscoveredClueIds(data.session.discovered_clues || []);
      setInspectedHotspotIds(data.session.inspected_hotspots || []);
      setHintsUsed(data.session.hints_used || 0);
      setMaxHints(data.session.max_hints ?? data.difficultyConfig?.maxHints ?? 2);
      setJournalNotes(data.session.journal_notes || "");
      setBoardLinks(data.session.board_links || []);
      setBoardState(data.session.board_state || { nodes: [], edges: [] });
    }
    if (typeof data.hasAiKey === "boolean") setHasAiKey(data.hasAiKey);
    else if (typeof data.hasGrokKey === "boolean") setHasAiKey(data.hasGrokKey);
    if (data.aiProvider) setAiProvider(data.aiProvider);
    if (data.images) {
      setVisualManifest(data.images);
    }
    if (data.generation_telemetry && Object.keys(data.generation_telemetry).length > 0) {
      setGenerationTelemetry(data.generation_telemetry);
    } else if (data.generation_source) {
      setGenerationTelemetry({
        generation_mode: data.generation_source === "ai" ? "ai" : "procedural",
        model: data.generation_metadata?.model || null,
      });
    }
  };

  useEffect(() => {
    async function init() {
      try {
        const [data, me] = await Promise.all([
          api.getGame(),
          api.getMe().catch(() => null),
        ]);
        applyCasePayload(data);
        if (me?.authenticated && me?.user) {
          setCurrentUser(me.user);
        } else {
          setScreen("landing");
        }
      } catch (err) {
        console.error("Failed to load initial case:", err);
        showNotification("The case archives are temporarily unavailable.");
      }
    }
    init();
  }, []);

  const handleOpenAuth = (mode = "login") => {
    setAuthModalMode(mode);
    setShowAuthModal(true);
  };

  const handleOpenHub = (tab = "dashboard") => {
    setPlayerHubTab(tab);
    setShowPlayerHub(true);
  };

  const handleLogout = async () => {
    try {
      await api.logout();
    } catch {
      // Ignore logout network glitch
    }
    setCurrentUser(null);
    setPendingAction(null);
    setShowPlayerHub(false);
    setScreen("landing");
    showNotification("Signed out of the Detective Bureau.");
  };

  useEffect(() => {
    if (currentUser && pendingAction) {
      const action = pendingAction;
      setPendingAction(null);
      action();
    }
  }, [currentUser, pendingAction]);

  useEffect(() => {
    if (!visualManifest?.case_id || visualManifest?.status !== "generating") return;
    const cid = visualManifest.case_id;
    const timer = setInterval(async () => {
      try {
        const nextManifest = await api.getCaseImages(cid);
        if (!nextManifest) return;
        setVisualManifest(nextManifest);
        setSuspects((prev) =>
          prev.map((s) => {
            const m = nextManifest.suspects?.[s.id];
            return m ? { ...s, imageUrl: m.image_url || s.imageUrl, imageStatus: m.status } : s;
          })
        );
        setLocations((prev) =>
          prev.map((l) => {
            const m = nextManifest.locations?.[l.id];
            return m ? { ...l, imageUrl: m.image_url || l.imageUrl, imageStatus: m.status } : l;
          })
        );
        setAllClues((prev) =>
          prev.map((c) => {
            const m = nextManifest.evidence?.[c.id];
            return c.discovered && m ? { ...c, imageUrl: m.image_url || c.imageUrl, imageStatus: m.status } : c;
          })
        );
        if (nextManifest.status !== "generating") {
          clearInterval(timer);
        }
      } catch {
        // Ignore transient poll errors
      }
    }, 3500);
    return () => clearInterval(timer);
  }, [visualManifest?.case_id, visualManifest?.status]);

  const handleGenerateNewCase = async (options = {}) => {
    if (!currentUser) {
      setPendingAction(() => () => handleGenerateNewCase(options));
      setAuthModalMode("login");
      setShowAuthModal(true);
      showNotification("Sign in or create a detective account to open a case file.");
      return;
    }
    setIsGeneratingCase(true);
    try {
      const data = await api.newCase({
        preferred_setting: options.preferred_setting || preferredSetting,
        mystery_type: options.mystery_type ?? (mysteryType === "random" ? undefined : mysteryType),
        difficulty: options.difficulty || difficulty,
      });
      applyCasePayload(data);
      setEvidenceAnalyses({});
      setAnalysisError(null);
      setActiveHintText(null);
      setShowHintModal(false);
      setAccusationResult(null);
      setShowAccuseModal(false);
      setAiErrorNotice(null);
      setUnlockedAchievements([]);
      setActiveTab("scene");
      showNotification(`New Case Ready: ${data.story?.caseName || "Mystery"}`);
    } catch {
      showNotification("Unable to open a new case file.");
    } finally {
      setIsGeneratingCase(false);
    }
  };

  const handleInspectHotspot = async (hotspot) => {
    let clueObj = null;
    let isNew = false;
    if (hotspot.clueId) {
      clueObj = allClues.find((c) => c.id === hotspot.clueId) || null;
      isNew = !discoveredClueIds.includes(hotspot.clueId);
      if (isNew) {
        const nextClues = [...discoveredClueIds, hotspot.clueId];
        setDiscoveredClueIds(nextClues);
        noirAudio.playClueChime();
        if (clueObj?.name) {
          setRecentClueBanner(clueObj.name);
          setTimeout(() => setRecentClueBanner(null), 3200);
        }
        if (nextClues.length === 1) {
          unlockAchievement("First Forensic Break", "Recovered your first piece of physical evidence.");
        } else if (allClues.length > 0 && nextClues.length >= allClues.length) {
          unlockAchievement("Clean Sweep", "Recovered every piece of evidence across all rooms.");
        }
      } else {
        noirAudio.playTap();
      }
    } else {
      noirAudio.playTap();
    }

    if (!inspectedHotspotIds.includes(hotspot.id)) {
      setInspectedHotspotIds((prev) => [...prev, hotspot.id]);
    }
    try {
      const res = await api.collectEvidence(hotspot.id, hotspot.clueId || null);
      if (res?.clue) {
        clueObj = res.clue;
        setAllClues((prev) => prev.map((c) => (c.id === res.clue.id ? { ...c, ...res.clue, discovered: true } : c)));
        if (isNew && res.clue.name) {
          setRecentClueBanner(res.clue.name);
        }
      }
    } catch {
      // Local state already reflects inspection
    }
    setSelectedHotspotData({ hotspot, clue: clueObj, isNewClue: isNew });
  };

  const handleSendMessage = async (questionText, presentedClueId = null) => {
    const suspect = suspects.find((s) => s.id === activeSuspectId);
    if (!suspect || !questionText.trim()) return;

    const presentedClue = presentedClueId ? allClues.find((c) => c.id === presentedClueId) : null;
    const ts = new Date().toLocaleTimeString([], { hour: "2-digit", minute: "2-digit" });
    const detMsg = {
      id: `det_${Date.now()}`,
      sender: "detective",
      text: questionText,
      timestamp: ts,
      presentedClueName: presentedClue?.name || null,
    };

    setDialogueHistories((prev) => ({
      ...prev,
      [suspect.id]: [...(prev[suspect.id] || []), detMsg],
    }));
    setIsLoading(true);
    setAiErrorNotice(null);

    const applyTrackerFromPayload = (payload) => {
      if (!payload) return;
      setSuspectTrackerMap((prev) => ({
        ...prev,
        [suspect.id]: {
          behaviorCue: payload.behavior_cue ?? prev[suspect.id]?.behaviorCue ?? "Answers evenly and keeps their posture measured.",
          contradictionsExposed:
            payload.contradictions_count ??
            payload.exposed_contradictions?.length ??
            prev[suspect.id]?.contradictionsExposed ??
            0,
          exposedContradictions:
            payload.exposed_contradictions ?? prev[suspect.id]?.exposedContradictions ?? [],
        },
      }));
    };

    try {
      const res = await api.interrogate({
        characterId: suspect.id,
        question: questionText,
        presentedClueId,
      });

      applyTrackerFromPayload(res);
      if (res.contradiction_exposed) {
        noirAudio.playContradictionSting();
        showNotification(`Contradiction Exposed: ${suspect.name}'s alibi faltered!`);
        unlockAchievement("Caught in a Lie", `Exposed an alibi contradiction during ${suspect.name}'s interrogation.`);
      }

      if (res.ai_available && res.response) {
        const suspMsg = {
          id: `susp_${Date.now() + 1}`,
          sender: "suspect",
          text: res.response,
          timestamp: new Date().toLocaleTimeString([], { hour: "2-digit", minute: "2-digit" }),
          contradictionExposed: res.contradiction_exposed,
          contradictionDetail: res.contradiction_detail,
        };
        setDialogueHistories((prev) => ({
          ...prev,
          [suspect.id]: [...(prev[suspect.id] || []), suspMsg],
        }));
      } else {
        setAiErrorNotice(res.ai_error || "The suspect refuses to answer at this moment.");
      }
    } catch (err) {
      const msg = err?.data?.ai_error || err?.message || "The interrogation has encountered an interruption.";
      setAiErrorNotice(msg);
      applyTrackerFromPayload(err?.data);
    } finally {
      setIsLoading(false);
    }
  };

  const handleAnalyzeClue = async (clueId) => {
    setAnalyzingClueId(clueId);
    setAnalysisError(null);
    try {
      const res = await api.analyzeEvidence(clueId);
      if (res?.analysis) {
        setEvidenceAnalyses((prev) => ({ ...prev, [clueId]: res.analysis }));
        noirAudio.playClueChime();
        unlockAchievement("Forensic Lab", "Completed a forensic laboratory examination.");
      }
    } catch (err) {
      setAnalysisError(err?.message || "The forensic laboratory is temporarily unavailable.");
    } finally {
      setAnalyzingClueId(null);
    }
  };

  const handleRequestHint = async () => {
    setIsGettingHint(true);
    try {
      const res = await api.getHint();
      if (res?.hint) {
        setActiveHintText(res.hint);
        setHintsUsed(res.hints_used);
        setMaxHints(res.max_hints);
        setShowHintModal(true);
      }
    } catch (err) {
      showNotification(err?.message || "The detective's notes could not be retrieved right now.");
    } finally {
      setIsGettingHint(false);
    }
  };

  const handleUpdateBoard = async (links, nextBoardState) => {
    setBoardLinks(links);
    if (nextBoardState) setBoardState(nextBoardState);
    if (links.length >= 1) {
      unlockAchievement("Caseboard Architect", "Connected clues and suspects on your caseboard.");
    }
    try {
      await api.saveBoardLinks(links, nextBoardState);
    } catch {
      // Keep optimistic state
    }
  };

  const handleSaveJournal = async (notes) => {
    setJournalNotes(notes);
    try {
      await api.saveJournal(notes);
    } catch {
      // Keep local notes
    }
  };

  const handleSubmitAccusation = async (payload) => {
    setIsLoading(true);
    try {
      const outcome = await api.submitAccusation(payload);
      if (outcome?.secondChanceWarning) {
        return outcome;
      }
      setAccusationResult(outcome);
      setShowAccuseModal(false);
      setScreen("ending");
      return outcome;
    } catch {
      showNotification("Failed to submit accusation.");
      return null;
    } finally {
      setIsLoading(false);
    }
  };

  const discoveredClues = allClues.filter((c) => discoveredClueIds.includes(c.id));
  const currentLocation = locations.find((l) => l.id === currentLocationId) || locations[0];
  const suspectsInCurrentLocation = suspects.filter((s) => s.locationId === currentLocationId);
  const activeSuspect = suspects.find((s) => s.id === activeSuspectId) || suspects[0];
  const evidencePct = allClues.length ? Math.round((discoveredClues.length / allClues.length) * 100) : 0;
  const totalDialogueTurns = Object.values(dialogueHistories).reduce((acc, h) => acc + (h?.length || 0), 0);
  const hasActiveInvestigation = Boolean(
    discoveredClueIds.length > 0 || inspectedHotspotIds.length > 0 || totalDialogueTurns > 0
  );

  if (screen === "landing") {
    return (
      <>
        <LandingScreen
          story={story}
          coverImageUrl={visualManifest?.cover?.image_url || null}
          currentUser={currentUser}
          hasActiveInvestigation={hasActiveInvestigation}
          onContinueInvestigation={() => {
            if (!currentUser) {
              setPendingAction(() => () => {
                noirAudio.playTap();
                setScreen("investigation");
              });
              setAuthModalMode("login");
              setShowAuthModal(true);
              showNotification("Sign in or create a detective account to continue your investigation.");
              return;
            }
            noirAudio.playTap();
            setScreen("investigation");
          }}
          onOpenAuth={handleOpenAuth}
          onOpenHub={handleOpenHub}
          hasAiKey={hasAiKey}
        aiProvider={aiProvider}
        difficulty={difficulty}
        onChangeDifficulty={setDifficulty}
        preferredSetting={preferredSetting}
        onChangePreferredSetting={setPreferredSetting}
        mysteryType={mysteryType}
        onChangeMysteryType={setMysteryType}
        availableSettings={availableSettings}
        availableThemes={availableThemes}
        isAudioPlaying={isAudioPlaying}
        onToggleAudio={() => setIsAudioPlaying(noirAudio.toggle())}
        isSfxEnabled={isSfxEnabled}
        onToggleSfx={() => setIsSfxEnabled(noirAudio.toggleSfx())}
        showSuggestions={showSuggestions}
        onToggleSuggestions={() => setShowSuggestions((v) => !v)}
        isGeneratingCase={isGeneratingCase}
          onStartInvestigation={() => {
            if (!currentUser) {
              setPendingAction(() => () => {
                noirAudio.playTap();
                setScreen("intro");
              });
              setAuthModalMode("login");
              setShowAuthModal(true);
              showNotification("Sign in or create a detective account to start an investigation.");
              return;
            }
            noirAudio.playTap();
            setScreen("intro");
          }}
          onGenerateNewCase={handleGenerateNewCase}
        />
        {showAuthModal && (
          <AuthModal
            initialMode={authModalMode}
            onClose={() => setShowAuthModal(false)}
            onAuthenticated={(res) => {
              setCurrentUser(res.user);
              showNotification(`Welcome, ${res.user.username}!`);
            }}
          />
        )}
        {showPlayerHub && (
          <PlayerHubModal
            initialTab={playerHubTab}
            currentUser={currentUser}
            onClose={() => setShowPlayerHub(false)}
            onLogout={handleLogout}
            onProfileUpdated={(u) => setCurrentUser(u)}
            onOpenAuth={() => { setShowPlayerHub(false); handleOpenAuth("login"); }}
          />
        )}
      </>
    );
  }

  if (screen === "intro") {
    return (
      <CaseIntroScreen
        story={story}
        suspects={suspects}
        victimImageUrl={visualManifest?.victim?.image_url || null}
        coverImageUrl={visualManifest?.cover?.image_url || null}
        difficulty={difficulty}
        isGeneratingCase={isGeneratingCase}
        onBackToLanding={() => setScreen("landing")}
        onGenerateNewCase={() => handleGenerateNewCase()}
        onEnterCrimeScene={() => {
          noirAudio.playTap();
          setScreen("investigation");
          if (!localStorage.getItem("tla_seen_tutorial")) {
            setShowTutorial(true);
            localStorage.setItem("tla_seen_tutorial", "1");
          }
        }}
      />
    );
  }

  if (screen === "ending" && accusationResult) {
    return (
      <>
        <EndingScreen
          result={accusationResult}
          suspects={suspects}
          localAchievements={unlockedAchievements}
          onOpenDashboard={() => handleOpenHub(currentUser ? "dashboard" : "leaderboard")}
          onNewCase={async () => {
            await handleGenerateNewCase();
            setScreen("intro");
          }}
          onBackToTitle={() => setScreen("landing")}
        />
        {showAuthModal && (
          <AuthModal
            initialMode={authModalMode}
            onClose={() => setShowAuthModal(false)}
            onAuthenticated={(res) => {
              setCurrentUser(res.user);
              showNotification(`Welcome, ${res.user.username}!`);
            }}
          />
        )}
        {showPlayerHub && (
          <PlayerHubModal
            initialTab={playerHubTab}
            currentUser={currentUser}
            onClose={() => setShowPlayerHub(false)}
            onLogout={handleLogout}
            onProfileUpdated={(u) => setCurrentUser(u)}
            onOpenAuth={() => { setShowPlayerHub(false); handleOpenAuth("login"); }}
          />
        )}
      </>
    );
  }

  return (
    <div className="h-[100dvh] overflow-hidden bg-[#08090b] text-[#f3efe6] flex flex-col">
      <Header
        activeTab={activeTab}
        onSelectTab={(tab) => {
          noirAudio.playTap();
          if (tab !== "board") setSelectedBoardClueId(null);
          setActiveTab(tab);
        }}
        onGoHome={() => setScreen("landing")}
        onOpenAccusation={() => setShowAccuseModal(true)}
        onOpenHelp={() => setShowTutorial(true)}
        onOpenAuth={handleOpenAuth}
        onOpenHub={handleOpenHub}
        currentUser={currentUser}
        discoveredCluesCount={discoveredClues.length}
        totalCluesCount={allClues.length}
      />

      {/* Mobile Navigation Tabs */}
      <div className="md:hidden shrink-0 bg-[#111216] border-b border-[#2a2c34] px-3 py-1.5 flex items-center gap-1.5 overflow-x-auto no-scrollbar">
        {[
          { id: "scene", label: "Scene" },
          { id: "interrogate", label: "Interrogate" },
          { id: "board", label: `Board (${discoveredClues.length}/${allClues.length})` },
          { id: "suspects", label: "Suspects" },
        ].map((t) => (
          <button
            key={t.id}
            onClick={() => {
              noirAudio.playTap();
              setActiveTab(t.id);
            }}
            className={`px-3 py-1 rounded-md text-xs font-medium whitespace-nowrap shrink-0 cursor-pointer ${
              activeTab === t.id ? "bg-[#d4a853] text-[#0b0c0e]" : "text-[#a19e96]"
            }`}
          >
            {t.label}
          </button>
        ))}
      </div>

      {/* Workspace Case Status, Progress & Utility Bar */}
      <div className="shrink-0 bg-[#111216]/85 border-b border-[#2a2c34]">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 py-1.5 flex flex-wrap items-center justify-between gap-2 text-xs">
          <div className="flex flex-wrap items-center gap-2.5 text-[#a19e96]">
            <span className="font-medium text-[#f3efe6]">{story?.caseName || "Active Case"}</span>
            <span className="hidden sm:inline" aria-hidden="true">·</span>
            <span className="hidden sm:inline capitalize">{difficulty} Mode</span>
            <span aria-hidden="true">·</span>
            <div className="flex items-center gap-2">
              <span className="font-mono tabular-nums">
                Evidence <strong className="text-[#d4a853]">{discoveredClues.length}/{allClues.length}</strong>
              </span>
              <div className="hidden sm:block w-20 h-1.5 rounded-full bg-[#08090b] border border-[#2a2c34] overflow-hidden">
                <div
                  className="h-full bg-[#d4a853] transition-all duration-300"
                  style={{ width: `${evidencePct}%` }}
                />
              </div>
            </div>
          </div>

          <div className="flex items-center gap-1.5 sm:gap-2">
            {activeHintText && (
              <button
                onClick={() => setShowHintModal(true)}
                className="px-2.5 py-1 rounded-lg bg-[#1a1710] hover:bg-[#262116] border border-[#d4a853]/60 text-xs text-[#d4a853] flex items-center gap-1.5 cursor-pointer whitespace-nowrap"
              >
                <Lightbulb className="w-3.5 h-3.5" />
                <span className="hidden sm:inline">View Hint</span>
              </button>
            )}

            <button
              onClick={handleRequestHint}
              disabled={isGettingHint || hintsUsed >= maxHints}
              className="px-2.5 py-1 rounded-lg bg-[#17181d] hover:bg-[#22242c] border border-[#2a2c34] text-xs text-[#d4a853] flex items-center gap-1.5 cursor-pointer disabled:opacity-40 whitespace-nowrap"
            >
              {isGettingHint ? <Loader2 className="w-3.5 h-3.5 animate-spin" /> : <Lightbulb className="w-3.5 h-3.5" />}
              <span className="tabular-nums">Hint ({maxHints - hintsUsed})</span>
            </button>

            <button
              onClick={() => setIsAudioPlaying(noirAudio.toggle())}
              className="p-1.5 rounded-lg bg-[#17181d] hover:bg-[#22242c] border border-[#2a2c34] text-[#c7c2b6] cursor-pointer"
              aria-label={isAudioPlaying ? "Mute ambient storm" : "Play ambient storm"}
              title={isAudioPlaying ? "Mute ambient rain" : "Play ambient rain"}
            >
              {isAudioPlaying ? <Volume2 className="w-3.5 h-3.5 text-[#d4a853]" /> : <VolumeX className="w-3.5 h-3.5" />}
            </button>

            <button
              onClick={() => setIsSfxEnabled(noirAudio.toggleSfx())}
              className="p-1.5 rounded-lg bg-[#17181d] hover:bg-[#22242c] border border-[#2a2c34] text-[#c7c2b6] cursor-pointer"
              aria-label={isSfxEnabled ? "Mute sound effects" : "Enable sound effects"}
              title={isSfxEnabled ? "SFX On" : "SFX Off"}
            >
              {isSfxEnabled ? <Bell className="w-3.5 h-3.5 text-[#d4a853]" /> : <BellOff className="w-3.5 h-3.5" />}
            </button>

            <button
              onClick={() => handleGenerateNewCase()}
              disabled={isGeneratingCase}
              className="px-2.5 py-1 rounded-lg bg-[#17181d] hover:bg-[#22242c] border border-[#2a2c34] text-xs text-[#c7c2b6] hover:text-[#f3efe6] flex items-center gap-1.5 cursor-pointer disabled:opacity-40 whitespace-nowrap"
            >
              <Dices className={`w-3.5 h-3.5 ${isGeneratingCase ? "animate-spin" : ""}`} />
              <span className="hidden sm:inline">New Case</span>
            </button>
          </div>
        </div>
      </div>

      {activeTab === "scene" && (
        <LocationNav
          locations={locations}
          currentLocationId={currentLocationId}
          onSelectLocation={(id) => {
            noirAudio.playTap();
            setCurrentLocationId(id);
          }}
          suspects={suspects}
          discoveredClueIds={discoveredClueIds}
        />
      )}

      {/* Achievement Unlock Notification */}
      <AnimatePresence>
        {achievementToast && (
          <motion.div
            initial={{ opacity: 0, x: 24 }}
            animate={{ opacity: 1, x: 0 }}
            exit={{ opacity: 0, x: 24 }}
            className="fixed top-20 right-5 z-50 px-4 py-3 rounded-xl bg-[#14151a]/95 border border-[#d4a853] shadow-2xl flex items-start gap-3 max-w-xs"
          >
            <Award className="w-5 h-5 text-[#d4a853] shrink-0 mt-0.5" />
            <div>
              <div className="text-[11px] font-mono text-[#d4a853] uppercase tracking-wider">
                Achievement Unlocked
              </div>
              <div className="font-display font-bold text-sm text-[#f3efe6]">
                {achievementToast.title}
              </div>
              <p className="text-xs text-[#a19e96] mt-0.5">{achievementToast.subtitle}</p>
            </div>
          </motion.div>
        )}
      </AnimatePresence>

      {/* Toast Notification */}
      {bannerNotice && (
        <div className="fixed bottom-5 right-5 z-50 px-4 py-2.5 rounded-lg bg-[#d4a853] text-[#0b0c0e] text-xs font-semibold shadow-xl flex items-center gap-2 animate-noir-enter">
          <Sparkles className="w-4 h-4" />
          <span>{bannerNotice}</span>
        </div>
      )}

      <main className="flex-1 min-h-0 overflow-hidden max-w-7xl w-full mx-auto px-3 sm:px-6 py-2.5 sm:py-3 flex flex-col">
        {activeTab === "scene" && (
          <LocationScene
            location={currentLocation}
            suspectsInLocation={suspectsInCurrentLocation}
            discoveredClueIds={discoveredClueIds}
            inspectedHotspotIds={inspectedHotspotIds}
            recentClueBanner={recentClueBanner}
            onInspectHotspot={handleInspectHotspot}
            onInterrogateSuspect={(s) => {
              noirAudio.playTap();
              setActiveSuspectId(s.id);
              setActiveTab("interrogate");
            }}
          />
        )}

        {activeTab === "interrogate" && (
          <DialogueBox
            suspects={suspects.map((s) => ({
              ...s,
              ...(suspectTrackerMap[s.id] || {}),
            }))}
            suspect={activeSuspect}
            onSelectSuspect={(s) => {
              noirAudio.playTap();
              setActiveSuspectId(s.id);
              setAiErrorNotice(null);
            }}
            trackerState={suspectTrackerMap[activeSuspect?.id] || {}}
            dialogueHistory={dialogueHistories[activeSuspect?.id] || []}
            discoveredClues={discoveredClues}
            onSendMessage={handleSendMessage}
            isLoading={isLoading}
            aiErrorNotice={aiErrorNotice}
            showSuggestions={showSuggestions}
            victimName={story?.victim?.name}
          />
        )}

        {activeTab === "board" && (
          <EvidenceBoard
            story={story}
            allClues={allClues}
            discoveredClues={discoveredClues}
            suspects={suspects.map((s) => ({
              ...s,
              ...(suspectTrackerMap[s.id] || {}),
            }))}
            locations={locations}
            analyses={evidenceAnalyses}
            onAnalyzeClue={handleAnalyzeClue}
            analyzingClueId={analyzingClueId}
            analysisError={analysisError}
            boardLinks={boardLinks}
            boardState={boardState}
            onUpdateBoardLinks={handleUpdateBoard}
            journalNotes={journalNotes}
            onSaveJournal={handleSaveJournal}
            initialSelectedClueId={selectedBoardClueId}
          />
        )}

        {activeTab === "suspects" && (
          <SuspectsView
            suspects={suspects.map((s) => ({
              ...s,
              dialogueCount: (dialogueHistories[s.id] || []).length,
              ...(suspectTrackerMap[s.id] || {}),
            }))}
            suspectTrackerMap={suspectTrackerMap}
            onInterrogate={(s) => {
              noirAudio.playTap();
              setActiveSuspectId(s.id);
              setActiveTab("interrogate");
            }}
          />
        )}
      </main>

      {/* Detective Hint Window Modal */}
      {showHintModal && activeHintText && (
        <div className="fixed inset-0 z-50 bg-black/80 backdrop-blur-sm flex items-center justify-center p-4">
          <div className="w-full max-w-lg max-h-[90dvh] overflow-y-auto bg-[#14151a] border border-[#d4a853]/60 rounded-xl p-5 sm:p-6 space-y-4 animate-noir-enter">
            <div className="flex items-center justify-between border-b border-[#2a2c34] pb-3">
              <div className="flex items-center gap-2 text-[#d4a853]">
                <Lightbulb className="w-5 h-5" />
                <h3 className="font-display text-lg font-bold text-[#f3efe6]">Detective Bureau Hint</h3>
              </div>
              <button
                onClick={() => setShowHintModal(false)}
                className="p-1.5 rounded-lg text-[#a19e96] hover:text-[#f3efe6] cursor-pointer"
                aria-label="Close hint window"
              >
                <X className="w-4 h-4" />
              </button>
            </div>
            <p className="text-sm text-[#f3efe6] leading-relaxed">{activeHintText}</p>
            <div className="flex items-center justify-between pt-2 border-t border-[#2a2c34] text-xs text-[#a19e96]">
              <span className="font-mono tabular-nums">Remaining Hints: {maxHints - hintsUsed}</span>
              <button
                onClick={() => setShowHintModal(false)}
                className="px-4 py-2 rounded-lg bg-[#d4a853] text-[#0b0c0e] font-semibold cursor-pointer"
              >
                Close Window
              </button>
            </div>
          </div>
        </div>
      )}

      {selectedHotspotData && (
        <HotspotModal
          hotspot={selectedHotspotData.hotspot}
          clue={selectedHotspotData.clue}
          isNewClue={selectedHotspotData.isNewClue}
          activeSuspectInRoom={suspectsInCurrentLocation[0]}
          onClose={() => setSelectedHotspotData(null)}
          onAnalyzeClue={(clue) => {
            setSelectedHotspotData(null);
            setSelectedBoardClueId(clue.id);
            setActiveTab("board");
          }}
          onInterrogateWithClue={(suspect, clue) => {
            setSelectedHotspotData(null);
            setActiveSuspectId(suspect.id);
            setActiveTab("interrogate");
            handleSendMessage(`Explain your connection to this: "${clue.name}"`, clue.id);
          }}
        />
      )}

      {showAccuseModal && (
        <AccusationModal
          suspects={suspects}
          discoveredClues={discoveredClues}
          motives={motives}
          victimName={story?.victim?.name}
          onClose={() => setShowAccuseModal(false)}
          onEvaluateAccusation={(payload) => api.evaluateAccusation(payload)}
          onSubmitAccusation={handleSubmitAccusation}
          isLoading={isLoading}
        />
      )}

      {showTutorial && <TutorialOverlay onClose={() => setShowTutorial(false)} />}
      {showAuthModal && (
        <AuthModal
          initialMode={authModalMode}
          onClose={() => setShowAuthModal(false)}
          onAuthenticated={(res) => {
            setCurrentUser(res.user);
            showNotification(`Welcome, ${res.user.username}!`);
          }}
        />
      )}
      {showPlayerHub && (
        <PlayerHubModal
          initialTab={playerHubTab}
          currentUser={currentUser}
          onClose={() => setShowPlayerHub(false)}
          onLogout={handleLogout}
          onProfileUpdated={(u) => setCurrentUser(u)}
          onOpenAuth={() => { setShowPlayerHub(false); handleOpenAuth("login"); }}
        />
      )}
    </div>
  );
}

export default App;
