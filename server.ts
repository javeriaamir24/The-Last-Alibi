import "dotenv/config";
import crypto from "crypto";
import express from "express";
import path from "path";
import { fileURLToPath } from "url";
import {
  DIFFICULTY_CONFIG,
  SETTINGS_BLUEPRINTS,
  calculateStressState,
  generateProceduralCase,
  getCooperationProfile,
  getPsychologicalLabel
} from "./server/caseEngine.ts";
import {
  analyzeEvidenceViaAi,
  evaluateAccusationViaAi,
  generateAiCaseViaModel,
  generateHintViaAi,
  generateInterrogationReply,
  generateReportViaAi,
  getAiStatus
} from "./server/aiService.ts";

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const PORT = Number(process.env.PORT) || 3000;
const FLASK_URL = process.env.FLASK_BACKEND_URL?.trim();
const FLASK_PROXY_TIMEOUT_MS = Number(process.env.FLASK_PROXY_TIMEOUT_MS) || 90000;

const CASES = new Map<string, any>();
let ACTIVE_CASE_ID: string | null = null;
const SESSIONS = new Map<string, any>();

function getActiveCase(requestedCaseId?: string): any {
  if (requestedCaseId && CASES.has(requestedCaseId)) {
    return CASES.get(requestedCaseId);
  }
  if (ACTIVE_CASE_ID && CASES.has(ACTIVE_CASE_ID)) {
    return CASES.get(ACTIVE_CASE_ID);
  }
  const initial = generateProceduralCase(undefined, "medium");
  ACTIVE_CASE_ID = initial.case_id;
  CASES.set(initial.case_id, initial);
  return initial;
}

function getOrCreateSession(sessionId?: string, caseId?: string): any {
  const activeCase = getActiveCase(caseId);
  const cid = activeCase.case_id;
  if (!sessionId || !SESSIONS.has(sessionId) || SESSIONS.get(sessionId).case_id !== cid) {
    const newId = sessionId || crypto.randomUUID();
    const suspectStress: Record<string, number> = {};
    const suspectStates: Record<string, string> = {};
    const stressHistory: Record<string, any[]> = {};
    const dialogueHistory: Record<string, any[]> = {};
    const suspectMemory: Record<string, any> = {};

    for (const [sid, s] of Object.entries<any>(activeCase.suspects)) {
      const base = s.stressBase ?? 30;
      const st = calculateStressState(base);
      suspectStress[sid] = base;
      suspectStates[sid] = st;
      stressHistory[sid] = [
        {
          timestamp: new Date().toLocaleTimeString([], { hour: "2-digit", minute: "2-digit" }),
          delta: 0,
          stressAfter: base,
          psychologicalState: st,
          reason: "Initial baseline dossier assessment",
          contradictionExposed: false
        }
      ];
      dialogueHistory[sid] = [];
      suspectMemory[sid] = {
        presented_clues: [],
        exposed_contradictions: [],
        accusation_count: 0,
        revealed_facts: []
      };
    }

    const created = {
      session_id: newId,
      case_id: cid,
      difficulty: activeCase.difficulty || "medium",
      created_at: Date.now(),
      discovered_clues: [] as string[],
      inspected_hotspots: [] as string[],
      suspect_stress: suspectStress,
      suspect_states: suspectStates,
      stress_history: stressHistory,
      dialogue_history: dialogueHistory,
      suspect_memory: suspectMemory,
      evidence_analyses: {} as Record<string, any>,
      hints_used: 0,
      journal_notes: "",
      board_links: [] as any[],
      board_state: { nodes: [] as any[], edges: [] as any[] },
      second_chance_used: false,
      game_status: "investigating",
      accusation_result: null
    };
    SESSIONS.set(newId, created);
    return created;
  }
  return SESSIONS.get(sessionId);
}

function extractSessionId(req: express.Request): string | undefined {
  const hdr = req.header("X-Session-ID");
  if (hdr) return hdr.trim();
  if (req.body?.session_id) return String(req.body.session_id).trim();
  if (req.query?.session_id) return String(req.query.session_id).trim();
  return undefined;
}

function extractCaseId(req: express.Request): string | undefined {
  const hdr = req.header("X-Case-ID");
  if (hdr) return hdr.trim();
  if (req.body?.case_id) return String(req.body.case_id).trim();
  if (req.query?.case_id) return String(req.query.case_id).trim();
  return undefined;
}

function sanitizeSuspects(activeCase: any, session: any) {
  return Object.values<any>(activeCase.suspects).map((s) => {
    const stress = session.suspect_stress[s.id] ?? s.stressBase ?? 30;
    const state = session.suspect_states[s.id] ?? calculateStressState(stress);
    const mem = session.suspect_memory[s.id] ?? {};
    const exposedList = mem.exposed_contradictions || [];
    const coop = getCooperationProfile(exposedList.length, stress);
    const historyEntries = session.stress_history?.[s.id] || [];
    const lastDelta = historyEntries.length ? historyEntries[historyEntries.length - 1].delta : 0;
    return {
      id: s.id,
      name: s.name,
      role: s.role,
      age: s.age,
      locationId: s.locationId,
      footwearNote: s.footwearNote || "",
      personality: s.personality,
      traits: s.traits || [],
      relationships: s.relationships || [],
      publicAlibi: s.publicAlibi,
      stressBase: s.stressBase ?? 30,
      portraitSvg: s.portraitSvg || s.id,
      currentStress: stress,
      lastStressDelta: lastDelta,
      stressHistory: historyEntries.slice(-12),
      psychologicalState: state,
      psychologicalLabel: getPsychologicalLabel(state),
      cooperationLevel: coop.cooperationLevel,
      cooperationLabel: coop.cooperationLabel,
      defensivenessTier: coop.defensivenessTier,
      dialogueCount: (session.dialogue_history[s.id] || []).length,
      contradictionsExposed: exposedList.length,
      exposedContradictions: exposedList,
      presentedCluesCount: (mem.presented_clues || []).length
    };
  });
}

function evaluateQuestionTension(
  question: string,
  presentedClueId: string | undefined,
  suspectId: string,
  activeCase: any,
  session: any
): { delta: number; contradiction: boolean; contradictionDetail: string | null } {
  const q = question.toLowerCase();
  const diff = (activeCase.difficulty || "medium") as "easy" | "medium" | "hard";
  const mult = DIFFICULTY_CONFIG[diff]?.stressMultiplier ?? 1.0;
  let delta = 4;
  let contradiction = false;
  let contradictionDetail: string | null = null;

  const clue = presentedClueId ? activeCase.clues[presentedClueId] : null;
  const discoveredIds = new Set<string>(session.discovered_clues || []);
  const suspect = activeCase.suspects[suspectId];

  if (clue) {
    delta += 14;
    if (clue.contradictsSuspectId === suspectId) {
      delta += 18;
      contradiction = true;
      contradictionDetail = clue.contradictionNote || `${clue.name} directly contradicts ${suspect.name}'s alibi.`;
    }
  }

  if (!contradiction && suspect?.isKiller) {
    const victimTime = (activeCase.story?.victim?.timeOfDeath || "10:22 PM").toLowerCase();
    const checks: Array<[boolean, string[], string]> = [
      [
        discoveredIds.has("footprint") || discoveredIds.has("arrival_register"),
        ["shoe", "brogue", "boot", "footprint", "tread", "size"],
        "Physical footwear evidence behind the desk contradicts their denial of entering the crime scene."
      ],
      [
        discoveredIds.has("escape_cloth"),
        ["handkerchief", "scarf", "cloth", "initial", "monogram", "blood", "wrist"],
        "The bloodstained monogrammed cloth along the escape route clashes with their claim of staying indoors."
      ],
      [
        discoveredIds.has("timepiece"),
        [victimTime, "10:22", "10:14", "10:28", "10:38", "watch", "chronometer", "alibi"],
        "Timeline questioning against the shattered timepiece exposes an unaccounted gap in their alibi."
      ],
      [
        discoveredIds.has("safe_document"),
        ["safe", "audit", "dossier", "embezzle", "fraud", "will", "blackmail"],
        "The safe dossier exposes a hidden motive directly contradicting their claim of cordial relations."
      ]
    ];
    for (const [hasClue, keywords, detail] of checks) {
      if (hasClue && keywords.some((kw) => q.includes(kw))) {
        delta += 14;
        contradiction = true;
        contradictionDetail = detail;
        break;
      }
    }
  }

  const highKw = ["blood", "murder", "kill", "handkerchief", "footprint", "safe", "audit", "embezzle", "fraud", "liar", "confess", "arrest", "weapon"];
  const medKw = ["where were you", "alibi", "terrace", "garden", "argument", "will", "money", "debt", "witness", "time", "clock"];
  const calmKw = ["sorry", "condolences", "calm", "breathe", "water", "tea", "take your time", "understand"];

  if (highKw.some((kw) => q.includes(kw))) delta += 12;
  else if (medKw.some((kw) => q.includes(kw))) delta += 7;
  else if (calmKw.some((kw) => q.includes(kw))) delta -= 8;

  const scaled = delta > 0 ? Math.round(delta * mult) : delta;
  return { delta: scaled, contradiction, contradictionDetail };
}

function buildAiCaseObject(aiPayload: { data: any; provider: string }, preferredSetting?: string, difficulty: "easy" | "medium" | "hard" = "medium") {
  const { data, provider } = aiPayload;
  const caseId = `case_ai_${crypto.randomBytes(4).toString("hex")}_${Math.floor(Date.now() / 1000)}`;
  const suspectsDict: Record<string, any> = {};
  for (const s of data.suspects) {
    suspectsDict[s.id] = {
      ...s,
      relationships: s.relationships || []
    };
  }
  for (const [sid, s] of Object.entries(suspectsDict)) {
    if (!s.relationships.length) {
      s.relationships = Object.values(suspectsDict)
        .filter((o) => o.id !== sid)
        .map((o) => `Acquainted with ${o.name} (${o.role}) inside ${data.locationName || "the estate"}.`);
    }
  }
  const cluesDict: Record<string, any> = {};
  for (const c of data.clues) {
    cluesDict[c.id] = c;
  }
  const baseBp = SETTINGS_BLUEPRINTS.find((s) => s.id === preferredSetting) ?? SETTINGS_BLUEPRINTS[0];
  const locationsDict: Record<string, any> = {};
  for (const loc of baseBp.locations) {
    locationsDict[loc.id] = { ...loc, hotspots: loc.hotspots.map((h) => ({ ...h })) };
  }
  const locKeys = Object.keys(locationsDict);
  Object.keys(cluesDict).forEach((ck, idx) => {
    let lid = cluesDict[ck].locationId;
    if (!locationsDict[lid]) {
      lid = locKeys[idx % locKeys.length];
      cluesDict[ck].locationId = lid;
    }
    const freeHs = locationsDict[lid].hotspots.find((h: any) => !h.clueId);
    if (freeHs) freeHs.clueId = ck;
    else if (locationsDict[lid].hotspots[0]) locationsDict[lid].hotspots[0].clueId = ck;
  });

  const killerId = data.solution.killerId;
  const killer = suspectsDict[killerId] || Object.values(suspectsDict)[0];
  const wrongAccusations: Record<string, string> = {};
  for (const [sid, s] of Object.entries(suspectsDict)) {
    if (sid !== killerId) {
      wrongAccusations[sid] = `You indicted ${s.name} (${s.role}), whose alibi held under judicial scrutiny while ${killer.name} slipped away.`;
    }
  }
  const timelineSteps = data.solution.timelineSteps || [];

  return {
    case_id: caseId,
    difficulty,
    story: {
      title: data.title || `The Last Alibi: ${data.caseName}`,
      caseName: data.caseName || "Case File",
      caseId,
      date: data.date || "October 1938",
      settingId: preferredSetting || baseBp.id,
      difficulty,
      weather: data.weather || "Midnight storm",
      locationName: data.locationName || baseBp.locationName,
      victim: data.victim,
      prologue: data.prologue
    },
    suspects: suspectsDict,
    locations: locationsDict,
    clues: cluesDict,
    motives: data.motives,
    solution: {
      killerId,
      killerName: killer.name,
      killerPortrait: killer.portraitSvg || killerId,
      motiveId: data.solution.motiveId,
      motiveLabel: data.motives?.find((m: any) => m.id === data.solution.motiveId)?.label || "Hidden Motive",
      smokingGunClueIds: data.solution.smokingGunClueIds || Object.keys(cluesDict).slice(0, 3),
      timeline: timelineSteps.map((t: any) => `[${t.time}] ${t.event}`).join(" "),
      timelineSteps,
      clueConnections: data.solution.clueConnections || [],
      explanation: data.solution.explanation,
      confession: data.solution.confession,
      wrongAccusations
    },
    generation_source: "ai",
    ai_provider: provider,
    created_at: Date.now()
  };
}

async function startServer() {
  const app = express();
  app.use(express.json({ limit: "1mb" }));

  app.get("/healthz", (_req, res) => {
    res.json({ status: "ok", service: "The Last Alibi Web" });
  });

  // Proxy to Python Flask backend when FLASK_BACKEND_URL is configured
  if (FLASK_URL) {
    app.use("/api", async (req, res, next) => {
      try {
        const controller = new AbortController();
        const timer = setTimeout(() => controller.abort(), FLASK_PROXY_TIMEOUT_MS);
        const target = `${FLASK_URL.replace(/\/$/, "")}/api${req.url}`;
        const fwdProto = req.header("X-Forwarded-Proto") || req.protocol;
        const fwdFor = req.header("X-Forwarded-For") || req.ip || "";
        const fwd = await fetch(target, {
          method: req.method,
          signal: controller.signal,
          headers: {
            "Content-Type": "application/json",
            "X-Forwarded-Proto": fwdProto,
            ...(fwdFor ? { "X-Forwarded-For": fwdFor } : {}),
            ...(req.header("X-Session-ID") ? { "X-Session-ID": req.header("X-Session-ID")! } : {}),
            ...(req.header("X-Case-ID") ? { "X-Case-ID": req.header("X-Case-ID")! } : {}),
            ...(req.header("X-Admin-Key") ? { "X-Admin-Key": req.header("X-Admin-Key")! } : {}),
            ...(req.header("X-CSRF-Token") ? { "X-CSRF-Token": req.header("X-CSRF-Token")! } : {}),
            ...(req.header("Authorization") ? { "Authorization": req.header("Authorization")! } : {}),
            ...(req.header("Cookie") ? { "Cookie": req.header("Cookie")! } : {})
          },
          body: ["GET", "HEAD"].includes(req.method) ? undefined : JSON.stringify(req.body)
        });
        clearTimeout(timer);
        const setCookies = typeof (fwd.headers as any).getSetCookie === "function"
          ? (fwd.headers as any).getSetCookie()
          : (fwd.headers.get("set-cookie") ? [fwd.headers.get("set-cookie")!] : []);
        if (setCookies.length > 0) {
          res.setHeader("Set-Cookie", setCookies);
        }
        const csrfOut = fwd.headers.get("x-csrf-token");
        if (csrfOut) {
          res.setHeader("X-CSRF-Token", csrfOut);
        }
        const contentType = fwd.headers.get("content-type") || "application/json";
        if (contentType.startsWith("image/") || contentType.includes("octet-stream")) {
          const buf = Buffer.from(await fwd.arrayBuffer());
          res.status(fwd.status).type(contentType).send(buf);
        } else {
          const text = await fwd.text();
          res.status(fwd.status).type(contentType).send(text);
        }
      } catch (err) {
        if (process.env.NODE_ENV === "production") {
          console.error("Flask proxy error:", err instanceof Error ? err.message : "unknown");
          res.status(503).json({
            error: "The case archives are temporarily unavailable. Please try again in a moment."
          });
          return;
        }
        next();
      }
    });
  }
  {
    app.get("/api/health", (req, res) => {
      const ai = getAiStatus();
      const c = getActiveCase(extractCaseId(req));
      res.json({
        status: "healthy",
        service: "The Last Alibi API",
        ai_engine: ai.provider,
        provider: ai.provider,
        has_xai_key: ai.hasKey,
        has_ai_key: ai.hasKey,
        model: ai.model,
        active_case_id: c.case_id,
        case_title: c.story.title,
        difficulty: c.difficulty,
        generation_source: c.generation_source,
        total_active_cases: CASES.size,
        active_sessions: SESSIONS.size
      });
    });

    const handleNewCase = async (req: express.Request, res: express.Response) => {
      const forceProcedural = Boolean(req.body?.force_procedural);
      const preferredSetting = req.body?.preferred_setting;
      const rawDiff = req.body?.difficulty;
      const difficulty: "easy" | "medium" | "hard" = ["easy", "medium", "hard"].includes(rawDiff) ? rawDiff : "medium";

      let newMystery: any = null;
      if (!forceProcedural) {
        const aiRes = await generateAiCaseViaModel(preferredSetting, difficulty);
        if (aiRes) {
          newMystery = buildAiCaseObject(aiRes, preferredSetting, difficulty);
        }
      }
      if (!newMystery) {
        newMystery = generateProceduralCase(preferredSetting, difficulty);
      }

      CASES.set(newMystery.case_id, newMystery);
      ACTIVE_CASE_ID = newMystery.case_id;
      const session = getOrCreateSession(extractSessionId(req), newMystery.case_id);
      const ai = getAiStatus();

      res.json({
        success: true,
        case_id: newMystery.case_id,
        difficulty,
        difficultyConfig: DIFFICULTY_CONFIG[difficulty],
        settings: SETTINGS_BLUEPRINTS.map((s) => ({ id: s.id, name: s.name })),
        story: newMystery.story,
        suspects: sanitizeSuspects(newMystery, session),
        locations: Object.values(newMystery.locations),
        clues: Object.values(newMystery.clues),
        motives: newMystery.motives,
        session: {
          session_id: session.session_id,
          case_id: newMystery.case_id,
          discovered_clues: [],
          inspected_hotspots: [],
          hints_used: 0,
          max_hints: DIFFICULTY_CONFIG[difficulty].maxHints,
          journal_notes: "",
          board_links: [],
          board_state: { nodes: [], edges: [] },
          dialogue_histories: session.dialogue_history,
          game_status: "investigating"
        },
        generation_source: newMystery.generation_source,
        hasGrokKey: ai.hasKey,
        hasAiKey: ai.hasKey,
        aiProvider: ai.provider,
        grokModel: ai.model
      });
    };

    app.post("/api/cases/generate", handleNewCase);
    app.post("/api/new-case", handleNewCase);
    app.post("/api/new-game", handleNewCase);
    app.post("/api/reset-game", handleNewCase);

    app.get("/api/game", (req, res) => {
      const c = getActiveCase(extractCaseId(req));
      const session = getOrCreateSession(extractSessionId(req), c.case_id);
      const ai = getAiStatus();
      const diff = (c.difficulty || "medium") as "easy" | "medium" | "hard";
      res.json({
        case_id: c.case_id,
        difficulty: diff,
        difficultyConfig: DIFFICULTY_CONFIG[diff],
        settings: SETTINGS_BLUEPRINTS.map((s) => ({ id: s.id, name: s.name })),
        story: c.story,
        suspects: sanitizeSuspects(c, session),
        locations: Object.values(c.locations),
        clues: Object.values(c.clues),
        motives: c.motives,
        session: {
          session_id: session.session_id,
          case_id: c.case_id,
          discovered_clues: session.discovered_clues,
          inspected_hotspots: session.inspected_hotspots,
          hints_used: session.hints_used,
          max_hints: DIFFICULTY_CONFIG[diff].maxHints,
          journal_notes: session.journal_notes,
          board_links: session.board_links,
          board_state: session.board_state || { nodes: [], edges: [] },
          dialogue_histories: session.dialogue_history,
          game_status: session.game_status
        },
        generation_source: c.generation_source,
        hasGrokKey: ai.hasKey,
        hasAiKey: ai.hasKey,
        aiProvider: ai.provider,
        grokModel: ai.model
      });
    });

    app.get("/api/suspects", (req, res) => {
      const c = getActiveCase(extractCaseId(req));
      const session = getOrCreateSession(extractSessionId(req), c.case_id);
      res.json(sanitizeSuspects(c, session));
    });

    app.get("/api/stress-tracker", (req, res) => {
      const c = getActiveCase(extractCaseId(req));
      const session = getOrCreateSession(extractSessionId(req), c.case_id);
      const tracker: Record<string, any> = {};
      for (const s of sanitizeSuspects(c, session)) {
        tracker[s.id] = {
          id: s.id,
          name: s.name,
          currentStress: s.currentStress,
          lastStressDelta: s.lastStressDelta,
          psychologicalState: s.psychologicalState,
          psychologicalLabel: s.psychologicalLabel,
          cooperationLevel: s.cooperationLevel,
          cooperationLabel: s.cooperationLabel,
          defensivenessTier: s.defensivenessTier,
          contradictionsExposed: s.contradictionsExposed,
          exposedContradictions: s.exposedContradictions,
          stressHistory: s.stressHistory
        };
      }
      res.json({ case_id: c.case_id, suspects: tracker });
    });

    app.get("/api/locations", (req, res) => {
      const c = getActiveCase(extractCaseId(req));
      res.json(Object.values(c.locations));
    });

    app.get("/api/evidence", (req, res) => {
      const c = getActiveCase(extractCaseId(req));
      const session = getOrCreateSession(extractSessionId(req), c.case_id);
      const discovered = new Set(session.discovered_clues);
      res.json(
        Object.values<any>(c.clues).map((clue) => ({
          ...clue,
          discovered: discovered.has(clue.id),
          aiAnalysis: session.evidence_analyses[clue.id] || null
        }))
      );
    });

    app.post("/api/collect-evidence", (req, res) => {
      const { hotspot_id, clue_id } = req.body || {};
      const c = getActiveCase(extractCaseId(req));
      const session = getOrCreateSession(extractSessionId(req), c.case_id);

      if (hotspot_id && !session.inspected_hotspots.includes(hotspot_id)) {
        session.inspected_hotspots.push(hotspot_id);
      }
      let isNew = false;
      let clueObj = null;
      if (clue_id && c.clues[clue_id]) {
        clueObj = c.clues[clue_id];
        if (!session.discovered_clues.includes(clue_id)) {
          session.discovered_clues.push(clue_id);
          isNew = true;
        }
      }
      res.json({
        success: true,
        is_new: isNew,
        clue: clueObj,
        discovered_clues: session.discovered_clues,
        inspected_hotspots: session.inspected_hotspots
      });
    });

    app.post("/api/interrogate", async (req, res) => {
      const characterId = req.body?.character_id || req.body?.suspect_id;
      const question = (req.body?.question || "").trim();
      const presentedClueId = req.body?.presented_clue_id || req.body?.clue_id;

      if (!characterId || !question) {
        return res.status(400).json({ error: "character_id and question are required" });
      }
      const c = getActiveCase(extractCaseId(req));
      const suspect = c.suspects[characterId];
      if (!suspect) {
        return res.status(404).json({ error: `Suspect '${characterId}' not found` });
      }
      const session = getOrCreateSession(extractSessionId(req), c.case_id);
      const currentStress = session.suspect_stress[characterId] ?? suspect.stressBase ?? 30;
      const presentedClue = presentedClueId ? c.clues[presentedClueId] : null;

      const { delta, contradiction, contradictionDetail } = evaluateQuestionTension(
        question,
        presentedClueId,
        characterId,
        c,
        session
      );
      const newStress = Math.max(0, Math.min(100, currentStress + delta));
      const psychologicalState = calculateStressState(newStress);
      session.suspect_stress[characterId] = newStress;
      session.suspect_states[characterId] = psychologicalState;

      const mem = session.suspect_memory[characterId];
      if (presentedClue && !mem.presented_clues.includes(presentedClue.name)) {
        mem.presented_clues.push(presentedClue.name);
      }
      if (contradiction && contradictionDetail && !mem.exposed_contradictions.includes(contradictionDetail)) {
        mem.exposed_contradictions.push(contradictionDetail);
      }
      if (["kill", "murder", "did it", "guilty", "accuse", "liar"].some((w) => question.toLowerCase().includes(w))) {
        mem.accusation_count += 1;
      }

      const contradictionsCount = mem.exposed_contradictions.length;
      const coopProfile = getCooperationProfile(contradictionsCount, newStress);
      const tsNow = new Date().toLocaleTimeString([], { hour: "2-digit", minute: "2-digit" });
      const reasonLabel = contradiction
        ? `Contradiction exposed (${presentedClue ? presentedClue.name : "verbal challenge"})`
        : presentedClue
        ? `Evidence presented: ${presentedClue.name}`
        : "Direct questioning";

      session.stress_history = session.stress_history || {};
      session.stress_history[characterId] = session.stress_history[characterId] || [];
      session.stress_history[characterId].push({
        timestamp: tsNow,
        delta,
        stressAfter: newStress,
        psychologicalState,
        cooperationLabel: coopProfile.cooperationLabel,
        reason: reasonLabel,
        contradictionExposed: contradiction
      });

      const history = session.dialogue_history[characterId] || [];
      const aiRes = await generateInterrogationReply({
        suspect,
        question,
        stress: newStress,
        psychologicalState,
        history,
        presentedClue,
        caseData: c,
        memory: mem
      });

      const trackerPayload = {
        stress_change: delta,
        new_stress: newStress,
        psychological_state: psychologicalState,
        psychological_label: getPsychologicalLabel(psychologicalState),
        contradiction_exposed: contradiction,
        contradiction_detail: contradictionDetail,
        contradictions_count: contradictionsCount,
        exposed_contradictions: mem.exposed_contradictions,
        cooperation_level: coopProfile.cooperationLevel,
        cooperation_label: coopProfile.cooperationLabel,
        defensiveness_tier: coopProfile.defensivenessTier,
        stress_history: session.stress_history[characterId].slice(-12),
        memory_summary: mem
      };

      if (!aiRes.ai_available || !aiRes.text) {
        return res.status(503).json({
          character_id: characterId,
          response: null,
          ...trackerPayload,
          ai_available: false,
          ai_source: "unavailable",
          ai_error: aiRes.error || "Live AI service is currently unavailable.",
          model: aiRes.model
        });
      }

      history.push(
        {
          id: `det_${Date.now()}`,
          sender: "detective",
          text: question,
          timestamp: tsNow,
          presented_clue: presentedClue?.name || null
        },
        {
          id: `susp_${Date.now() + 1}`,
          sender: "suspect",
          text: aiRes.text,
          timestamp: tsNow,
          stress_delta: delta,
          contradiction_exposed: contradiction,
          contradiction_detail: contradictionDetail,
          ai_source: "ai"
        }
      );

      res.json({
        character_id: characterId,
        response: aiRes.text,
        ...trackerPayload,
        ai_available: true,
        ai_source: "ai",
        ai_error: null,
        model: aiRes.model
      });
    });

    app.post("/api/analyze-evidence", async (req, res) => {
      const { clue_id } = req.body || {};
      const c = getActiveCase(extractCaseId(req));
      const session = getOrCreateSession(extractSessionId(req), c.case_id);
      const clue = c.clues[clue_id];
      if (!clue) return res.status(404).json({ error: "Clue not found" });
      if (!session.discovered_clues.includes(clue_id)) {
        return res.status(400).json({ error: "Collect this clue before requesting forensic analysis" });
      }
      const discovered = session.discovered_clues.map((id: string) => c.clues[id]).filter(Boolean);
      const result = await analyzeEvidenceViaAi({
        clue,
        discoveredClues: discovered,
        suspects: sanitizeSuspects(c, session),
        caseData: c
      });
      if (result.ai_available && result.analysis) {
        session.evidence_analyses[clue_id] = result.analysis;
        return res.json({ success: true, clue_id, ...result });
      }
      return res.status(503).json({ success: false, ...result });
    });

    app.post("/api/hint", async (req, res) => {
      const c = getActiveCase(extractCaseId(req));
      const session = getOrCreateSession(extractSessionId(req), c.case_id);
      const diff = (c.difficulty || "medium") as "easy" | "medium" | "hard";
      const maxHints = DIFFICULTY_CONFIG[diff].maxHints;
      if (session.hints_used >= maxHints) {
        return res.status(400).json({ error: `Maximum hints (${maxHints}) used for ${diff} difficulty.` });
      }
      const result = await generateHintViaAi({
        caseData: c,
        discoveredIds: session.discovered_clues,
        suspects: sanitizeSuspects(c, session),
        dialogueHistories: session.dialogue_history
      });
      if (result.ai_available && result.hint) {
        session.hints_used += 1;
        return res.json({
          success: true,
          hint: result.hint,
          hints_used: session.hints_used,
          max_hints: maxHints,
          ai_available: true
        });
      }
      return res.status(503).json({ success: false, ...result });
    });

    app.post("/api/evaluate-accusation", async (req, res) => {
      const { suspect_id, motive = "", evidence_id = "", reasoning = "" } = req.body || {};
      const c = getActiveCase(extractCaseId(req));
      const suspect = c.suspects[suspect_id];
      if (!suspect) return res.status(404).json({ error: "Invalid suspect" });

      const session = getOrCreateSession(extractSessionId(req), c.case_id);
      const discovered = session.discovered_clues.map((id: string) => c.clues[id]).filter(Boolean);
      const critical = Object.values<any>(c.clues).filter((cl) => cl.importance === "critical");
      const foundCritical = critical.filter((cl) => session.discovered_clues.includes(cl.id));

      const aiRes = await evaluateAccusationViaAi({
        caseData: c,
        suspect,
        motiveId: motive,
        evidenceId: evidence_id,
        reasoning,
        discoveredClues: discovered
      });
      if (aiRes.ai_available && aiRes.evaluation) {
        return res.json({ success: true, ...aiRes });
      }
      const score = Math.min(100, Math.round((foundCritical.length / Math.max(1, critical.length)) * 70) + (evidence_id ? 15 : 0) + (reasoning.trim().length >= 20 ? 15 : 0));
      const label = score >= 80 ? "Ironclad" : score >= 55 ? "Persuasive" : score >= 35 ? "Circumstantial" : "Premature";
      const gaps: string[] = [];
      if (critical.length - foundCritical.length > 0) {
        gaps.push(`${critical.length - foundCritical.length} critical forensic clue(s) remain uncollected.`);
      }
      if (reasoning.trim().length < 20) {
        gaps.push("Provide a written chain of reasoning linking motive, timeline, and physical proof.");
      }
      return res.json({
        success: true,
        ai_available: false,
        source: "deterministic_audit",
        evaluation: {
          strengthLabel: label,
          strengthScore: score,
          assessment: `Structural audit: ${discovered.length} clues collected (${foundCritical.length}/${critical.length} critical).`,
          missingGaps: gaps
        }
      });
    });

    app.post("/api/accuse", async (req, res) => {
      const { suspect_id, motive: motiveId, evidence_id: evidenceId, reasoning = "" } = req.body || {};
      if (!suspect_id) return res.status(400).json({ error: "suspect_id is required" });
      const c = getActiveCase(extractCaseId(req));
      const suspect = c.suspects[suspect_id];
      if (!suspect) return res.status(404).json({ error: "Suspect not found" });

      const session = getOrCreateSession(extractSessionId(req), c.case_id);
      const sol = c.solution;
      const diff = (c.difficulty || "medium") as "easy" | "medium" | "hard";
      const discoveredIds = new Set<string>(session.discovered_clues);
      const totalClues = Object.keys(c.clues).length;
      const cluesFoundCount = discoveredIds.size;
      const totalContradictions = Object.values<any>(session.suspect_memory).reduce((acc, m) => acc + (m.exposed_contradictions?.length || 0), 0);
      const totalQuestions = Object.values<any[]>(session.dialogue_history).reduce((acc, h) => acc + h.filter((x) => x.sender === "detective").length, 0);
      const evidencePresentedCount = Object.values<any>(session.suspect_memory).reduce((acc, m) => acc + (m.presented_clues?.length || 0), 0);

      const isCorrect = suspect_id === sol.killerId;
      if (!isCorrect && diff === "easy" && cluesFoundCount < 3 && !session.second_chance_used) {
        session.second_chance_used = true;
        return res.json({
          secondChanceWarning: true,
          message: `Chief Inspector Warning (Easy Mode): You accused ${suspect.name} with only ${cluesFoundCount} clues. Re-examine the crime scene before filing a final warrant!`
        });
      }

      const smokingGunValid = Boolean(evidenceId && sol.smokingGunClueIds.includes(evidenceId));
      const motiveValid = motiveId === sol.motiveId;

      let outcome: any;
      if (isCorrect) {
        let score = 50 + Math.round((cluesFoundCount / Math.max(1, totalClues)) * 20);
        if (smokingGunValid) score += 15;
        if (motiveValid) score += 10;
        score += Math.min(5, totalContradictions * 2);
        const rating = score >= 85 ? "Master Detective (Rank S)" : score >= 65 ? "Senior Inspector (Rank A)" : "Circumstantial Conviction (Rank B)";
        const endingTier = score >= 85 ? "ironclad" : score >= 65 ? "persuasive" : "narrow";
        outcome = {
          correct: true,
          endingTier,
          score,
          suspectId: suspect_id,
          killerId: suspect_id,
          killerName: suspect.name,
          killerPortrait: suspect.portraitSvg || suspect_id,
          motiveLabel: sol.motiveLabel,
          timelineSteps: sol.timelineSteps,
          clueConnections: sol.clueConnections,
          title: `CASE SOLVED — ${c.story.caseName.toUpperCase()} CLOSED`,
          headline: `${suspect.name.toUpperCase()} ARRESTED AS EVIDENCE SHATTERS FABRICATED ALIBI`,
          summary: sol.explanation,
          confession: sol.confession,
          verdict: `${suspect.name} was led away in handcuffs before sunrise. ${endingTier === "ironclad" ? "Every piece of forensic proof locked together without a single seam." : "Although key evidence secured the arrest, prosecutors noted gaps left in the dossier."}`,
          rating
        };
        session.game_status = "solved";
      } else {
        const score = Math.max(10, Math.round((cluesFoundCount / Math.max(1, totalClues)) * 30) + Math.min(15, totalContradictions * 5));
        outcome = {
          correct: false,
          endingTier: "wrongful",
          score,
          suspectId: suspect_id,
          suspect: suspect.name,
          killerId: sol.killerId,
          killerName: sol.killerName,
          killerPortrait: sol.killerPortrait || sol.killerId,
          motiveLabel: sol.motiveLabel,
          timelineSteps: sol.timelineSteps,
          clueConnections: sol.clueConnections,
          title: "WRONGFUL ACCUSATION — THE REAL KILLER ESCAPES",
          headline: `FALSE INDICTMENT: ${suspect.name.toUpperCase()} CLEARED AS KILLER FLEES`,
          summary: sol.wrongAccusations[suspect_id] || "The indictment failed under scrutiny.",
          confession: sol.confession,
          verdict: `Your warrant against ${suspect.name} collapsed. ${sol.killerName} slipped away before dawn.`,
          rating: "Case Unsolved (Rank D)"
        };
        session.game_status = "unsolved";
      }

      const missedClueNames = Object.entries<any>(c.clues)
        .filter(([cid]) => !discoveredIds.has(cid))
        .map(([, cl]) => cl.name);

      const metrics = {
        cluesFoundCount,
        totalCluesCount: totalClues,
        missedClueNames,
        contradictionsExposed: totalContradictions,
        totalQuestions,
        evidencePresentedCount,
        reasoning
      };

      const achievements: string[] = [];
      if (isCorrect) achievements.push("Case Closed");
      if (cluesFoundCount === totalClues) achievements.push("Clean Sweep");
      if (totalContradictions >= 1) achievements.push("Alibi Shattered");
      if (isCorrect && smokingGunValid && motiveValid) achievements.push("Master Deduction");

      const aiReport = await generateReportViaAi({ caseData: c, outcome, metrics });
      outcome.metrics = metrics;
      outcome.achievements = achievements;
      outcome.aiReport = aiReport;
      session.accusation_result = outcome;
      res.json(outcome);
    });

    app.post("/api/journal", (req, res) => {
      const c = getActiveCase(extractCaseId(req));
      const session = getOrCreateSession(extractSessionId(req), c.case_id);
      session.journal_notes = String(req.body?.notes || "").slice(0, 4000);
      res.json({ success: true, notes: session.journal_notes });
    });

    app.post("/api/board-links", (req, res) => {
      const c = getActiveCase(extractCaseId(req));
      const session = getOrCreateSession(extractSessionId(req), c.case_id);
      if (Array.isArray(req.body?.links)) {
        session.board_links = req.body.links.slice(0, 60);
      }
      if (req.body?.board_state && typeof req.body.board_state === "object") {
        const bs = req.body.board_state;
        session.board_state = {
          nodes: Array.isArray(bs.nodes) ? bs.nodes.slice(0, 40) : [],
          edges: Array.isArray(bs.edges) ? bs.edges.slice(0, 60) : []
        };
      }
      res.json({
        success: true,
        links: session.board_links,
        board_state: session.board_state || { nodes: [], edges: [] }
      });
    });

    app.get("/api/case/solution", (req, res) => {
      const c = getActiveCase(extractCaseId(req));
      res.json({ case_id: c.case_id, ...c.solution });
    });
  }

  if (process.env.NODE_ENV !== "production") {
    const { createServer: createViteServer } = await import("vite");
    const vite = await createViteServer({
      server: { middlewareMode: true },
      appType: "spa"
    });
    app.use(vite.middlewares);
  } else {
    const distDir = path.resolve(__dirname, "dist");
    app.use(express.static(distDir));
    app.get("*", (_req, res) => {
      res.sendFile(path.join(distDir, "index.html"));
    });
  }

  app.listen(PORT, "0.0.0.0", () => {
    console.log(`The Last Alibi server running on http://0.0.0.0:${PORT}`);
  });
}

startServer();
