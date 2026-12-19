import { getCooperationProfile } from "./caseEngine.ts";

function getXaiConfig(): { apiKey: string | null; model: string; baseUrl: string; provider: string } {
  const placeholders = new Set(["MY_GROQ_API_KEY", "MY_GROK_API_KEY", "your_groq_api_key_here", "None"]);
  const groqKey = (process.env.GROQ_API_KEY || process.env.GROK_API_KEY || "").trim();
  if (groqKey && !placeholders.has(groqKey)) {
    return {
      apiKey: groqKey,
      model: (process.env.GROQ_MODEL || "qwen/qwen3.8-27b").trim(),
      baseUrl: (process.env.GROQ_BASE_URL || "https://api.groq.com/openai/v1").trim(),
      provider: "Groq (Free Tier)"
    };
  }

  return { apiKey: null, model: "unconfigured", baseUrl: "", provider: "unconfigured" };
}

export function getAiStatus() {
  const cfg = getXaiConfig();
  return {
    hasKey: Boolean(cfg.apiKey),
    provider: cfg.provider,
    model: cfg.model
  };
}

async function callModelText(
  systemInstruction: string,
  userInput: string,
  historyTurns: Array<{ sender: string; text: string }> = [],
  jsonSchema?: Record<string, any>
): Promise<{ ok: boolean; text?: string; provider: string; model: string; error?: string }> {
  const cfg = getXaiConfig();
  if (!cfg.apiKey) {
    return {
      ok: false,
      provider: "unconfigured",
      model: "none",
      error: "No free-tier AI key configured on the server."
    };
  }

  try {
    const sysPrompt = jsonSchema
      ? `${systemInstruction}\n\nIMPORTANT: Return ONLY valid JSON matching this schema: ${JSON.stringify(jsonSchema)}`
      : systemInstruction;
    const messages: Array<{ role: string; content: string }> = [
      { role: "system", content: sysPrompt }
    ];
    for (const h of historyTurns.slice(-10)) {
      if (h.text?.trim()) {
        messages.push({ role: h.sender === "detective" ? "user" : "assistant", content: h.text.trim() });
      }
    }
    messages.push({ role: "user", content: userInput });

    const payload: Record<string, any> = {
      model: cfg.model,
      messages,
      temperature: 0.7,
      max_tokens: jsonSchema ? 1400 : 280
    };
    if (jsonSchema) {
      payload.response_format = { type: "json_object" };
    }

    const resp = await fetch(`${cfg.baseUrl}/chat/completions`, {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
        Authorization: `Bearer ${cfg.apiKey}`
      },
      body: JSON.stringify(payload),
      signal: AbortSignal.timeout(20000)
    });
    if (!resp.ok) {
      const errBody = await resp.text();
      return { ok: false, provider: cfg.provider, model: cfg.model, error: `Groq error (${resp.status}): ${errBody}` };
    }
    const data: any = await resp.json();
    let text = data?.choices?.[0]?.message?.content?.trim();
    if (!text) return { ok: false, provider: cfg.provider, model: cfg.model, error: "Groq returned empty content." };
    if (jsonSchema) {
      const start = text.indexOf("{");
      const end = text.lastIndexOf("}");
      if (start !== -1 && end > start) text = text.slice(start, end + 1);
    }
    return { ok: true, text, provider: cfg.provider, model: cfg.model };
  } catch (err: any) {
    return { ok: false, provider: cfg.provider, model: cfg.model, error: `Groq failed: ${err?.message || err}` };
  }
}

function postureInstructions(state: string, isKiller: boolean): string {
  const map: Record<string, string> = {
    composed:
      "Calm, polished, and unbothered. Speak in smooth, measured sentences with poised confidence and subtle disdain.",
    guarded:
      "Careful and calculating. Keep answers brief, withhold private details, and eye the Detective warily.",
    defensive:
      "Irritated and tense. Push back sharply against insinuations, justify yourself too quickly, and show slight cracks in composure.",
    agitated: isKiller
      ? "Visibly rattled and starting to tremble. Let short stammers ('I—', 'Look—') or nervous physical tells (fidgeting, swallowing hard) slip into your dialogue while trying desperately to patch your alibi."
      : "Visibly trembling and shaken. Speak with shaky pauses and nervous urgency, accidentally letting pieces of your private secret slip out while pleading that you had nothing to do with the murder.",
    breaking_down: isKiller
      ? "Under extreme, overwhelming stress—voice trembling, stuttering, sweating, composure shattering. You fumble your timeline, blurt out partial admissions or defensive half-truths, and spill damning details when pressed with proof."
      : "In complete panic and trembling uncontrollably—voice shaking, stammering badly. Spill the full truth about your private secret AND blurt out everything you actually saw or heard that night to clear your name."
  };
  return map[state] || map.composed;
}

export async function generateInterrogationReply(params: {
  suspect: any;
  question: string;
  stress: number;
  psychologicalState: string;
  history: Array<{ sender: string; text: string }>;
  presentedClue?: any;
  caseData: any;
  memory: any;
}) {
  const { suspect, question, stress, psychologicalState, history, presentedClue, caseData, memory } = params;
  const victim = caseData.story.victim;
  const relText = (suspect.relationships || []).map((r: string) => `  * ${r}`).join("\n");

  const memParts: string[] = [];
  if (memory?.presented_clues?.length) memParts.push(`- Evidence previously shown: ${memory.presented_clues.join(", ")}`);
  if (memory?.exposed_contradictions?.length) memParts.push(`- Contradictions already exposed: ${memory.exposed_contradictions.join("; ")}`);
  if (memory?.accusation_count > 0) memParts.push(`- Accused/pressured ${memory.accusation_count} time(s) previously.`);

  const contradictionCount = (memory?.exposed_contradictions || []).length;
  const coop = getCooperationProfile(contradictionCount, stress);

  const killerBlock = suspect.isKiller
    ? `YES, YOU ARE THE ACTUAL MURDERER.
- You killed ${victim.name} in ${victim.scene} around ${victim.timeOfDeath}.
- Motive: ${suspect.secret}
- Truth: ${caseData.solution.timeline}
- When stress < 65: protect your public alibi ("${suspect.publicAlibi}") firmly and deflect blame.
- When stress is 65-84: tremble, hesitate, and accidentally let minor timeline slips or nervous contradictions escape.
- When stress >= 85 or multiple contradictions are exposed: your voice shakes badly, your cover fractures, and you spill damaging half-truths or desperate excuses.`
    : `NO, YOU ARE INNOCENT OF THE MURDER.
- You did NOT kill ${victim.name}.
- Private secret (makes you nervous, not guilty): "${suspect.secret}"
- What you genuinely know: "${suspect.trueKnowledge}"
- As stress rises above 60, tremble and gradually spill your private secret and true observations to prove you aren't the killer.`;

  const clueClause = presentedClue
    ? `\nTHE DETECTIVE JUST PRESENTED PHYSICAL EVIDENCE: "${presentedClue.name}" (${presentedClue.detailedDesc}). React directly to this item.`
    : "";

  const systemInstruction = `You are roleplaying as ${suspect.name}, a suspect in a 1938 noir murder mystery game ("The Last Alibi").
Age: ${suspect.age} | Role: ${suspect.role}
Personality: ${suspect.personality}
Traits: ${(suspect.traits || []).join(", ")}

CASE CONTEXT:
- Setting: ${caseData.story.locationName} (${caseData.story.date})
- Victim: ${victim.name} (${victim.occupation}), found dead in ${victim.scene} (${victim.cause}, approx. ${victim.timeOfDeath}).
- Public Alibi: "${suspect.publicAlibi}"
- Relationships:
${relText}

GROUND TRUTH (SECRET):
${killerBlock}

PERSISTENT MEMORY:
${memParts.length ? memParts.join("\n") : "Opening of interrogation."}

HIDDEN INTERNAL STRESS & RESPONSE DIRECTIVE (NEVER state stress numbers out loud; express them purely through voice, trembling, hesitation, and truth-spilling):
- Internal Stress: ${stress}/100 (${psychologicalState.toUpperCase().replace("_", " ")})
- Contradictions Caught: ${contradictionCount} | Cooperation: ${coop.cooperationLabel} | Defensiveness: ${coop.defensivenessTier}
- Delivery & Truth Directive: ${postureInstructions(psychologicalState, Boolean(suspect.isKiller))}
${clueClause}

RULES:
1. Stay 100% in character with 1930s noir diction. Never break character, mention AI, or quote stress percentages/meters.
2. Express rising stress organically: calm poise at low stress; clipped defensiveness at medium stress; trembling hands, stammering speech, nervous pauses, and involuntary spilling of hidden truths at high stress.
3. Stay consistent with everything discussed earlier in this interrogation.
4. Only know what your character personally witnessed.
5. Keep replies punchy and dramatic: 2 to 4 sentences.`;

  const userPrompt = presentedClue
    ? `Detective asks: "${question}" [Detective places physical evidence on the table: ${presentedClue.name}]`
    : `Detective asks: "${question}"`;

  const res = await callModelText(systemInstruction, userPrompt, history);
  if (!res.ok || !res.text) {
    return {
      ai_available: false,
      source: "unavailable",
      text: null,
      provider: res.provider,
      model: res.model,
      error: res.error || "AI service unavailable."
    };
  }
  return {
    ai_available: true,
    source: "ai",
    text: res.text.replace(/^"|"$/g, ""),
    provider: res.provider,
    model: res.model
  };
}

export async function analyzeEvidenceViaAi(params: {
  clue: any;
  discoveredClues: any[];
  suspects: any[];
  caseData: any;
}) {
  const { clue, discoveredClues, suspects, caseData } = params;
  const victim = caseData.story.victim;
  const other = discoveredClues
    .filter((c) => c.id !== clue.id)
    .map((c) => `- ${c.name}: ${c.shortDesc}`)
    .join("\n") || "None yet.";
  const suspectLines = suspects.map((s) => `- ${s.name} (${s.role}): Alibi: ${s.publicAlibi}`).join("\n");

  const systemInstruction = "You are a 1930s forensic crime lab advisor assisting a detective. Never reveal or name who the killer is. Return valid JSON matching the schema.";
  const prompt = `CASE: ${caseData.story.caseName} at ${caseData.story.locationName}
VICTIM: ${victim.name}, ${victim.cause}, time of death ${victim.timeOfDeath}.

EXAMINED CLUE: ${clue.name} (${clue.category || "Forensic"})
Details: ${clue.detailedDesc || clue.shortDesc}

OTHER DISCOVERED CLUES:
${other}

SUSPECT ALIBIS:
${suspectLines}`;

  const schema = {
    type: "object",
    properties: {
      significance: { type: "string" },
      connections: { type: "array", items: { type: "string" } },
      inconsistencies: { type: "string" },
      nextSteps: { type: "array", items: { type: "string" } }
    },
    required: ["significance", "connections", "inconsistencies", "nextSteps"]
  };

  const res = await callModelText(systemInstruction, prompt, [], schema);
  if (!res.ok || !res.text) {
    return { ai_available: false, source: "unavailable", error: res.error };
  }
  try {
    return { ai_available: true, source: "ai", provider: res.provider, analysis: JSON.parse(res.text) };
  } catch {
    return { ai_available: false, source: "unavailable", error: "Malformed AI analysis response." };
  }
}

export async function generateHintViaAi(params: {
  caseData: any;
  discoveredIds: string[];
  suspects: any[];
  dialogueHistories: Record<string, any[]>;
}) {
  const { caseData, discoveredIds, suspects, dialogueHistories } = params;
  const allClues = Object.values(caseData.clues) as any[];
  const missing = allClues.filter((c) => !discoveredIds.includes(c.id));
  const found = allClues.filter((c) => discoveredIds.includes(c.id));
  const counts = suspects.map((s) => `${s.name}: ${(dialogueHistories[s.id] || []).length} turns`).join(", ");

  const res = await callModelText(
    "You are a veteran 1938 homicide mentor giving a subtle 2-sentence investigative nudge without ever naming or spoiling the killer.",
    `Found clues (${found.length}/${allClues.length}): ${found.map((c) => c.name).join(", ") || "None"}.
Unsearched clue rooms: ${[...new Set(missing.map((c) => c.locationId))].join(", ") || "All rooms searched"}.
Interrogations: ${counts}.`
  );
  if (!res.ok || !res.text) {
    return { ai_available: false, source: "unavailable", error: res.error };
  }
  return { ai_available: true, source: "ai", provider: res.provider, hint: res.text };
}

export async function evaluateAccusationViaAi(params: {
  caseData: any;
  suspect: any;
  motiveId: string;
  evidenceId: string;
  reasoning: string;
  discoveredClues: any[];
}) {
  const { caseData, suspect, motiveId, evidenceId, reasoning, discoveredClues } = params;
  const chosenClue = caseData.clues[evidenceId];
  const schema = {
    type: "object",
    properties: {
      strengthLabel: { type: "string" },
      strengthScore: { type: "integer" },
      assessment: { type: "string" },
      missingGaps: { type: "array", items: { type: "string" } }
    },
    required: ["strengthLabel", "strengthScore", "assessment", "missingGaps"]
  };

  const res = await callModelText(
    "You are a 1938 District Attorney auditing an arrest brief. Never reveal whether the accused is actually guilty. Output JSON.",
    `Accused: ${suspect.name} (${suspect.role})
Selected Motive: ${motiveId}
Selected Smoking Gun: ${chosenClue?.name || "None"}
Collected Clues (${discoveredClues.length}): ${discoveredClues.map((c) => c.name).join(", ") || "None"}
Detective Reasoning: "${reasoning || "None provided"}"`,
    [],
    schema
  );
  if (!res.ok || !res.text) {
    return { ai_available: false, source: "unavailable", error: res.error };
  }
  try {
    return { ai_available: true, source: "ai", provider: res.provider, evaluation: JSON.parse(res.text) };
  } catch {
    return { ai_available: false, source: "unavailable", error: "Malformed AI evaluation." };
  }
}

export async function generateReportViaAi(params: {
  caseData: any;
  outcome: any;
  metrics: any;
}) {
  const { caseData, outcome, metrics } = params;
  const schema = {
    type: "object",
    properties: {
      executiveSummary: { type: "string" },
      interrogationAssessment: { type: "string" },
      deductionCritique: { type: "string" }
    },
    required: ["executiveSummary", "interrogationAssessment", "deductionCritique"]
  };

  const res = await callModelText(
    "You are the Chief Inspector writing a personalized post-case detective evaluation report in crisp 1938 prose. Output JSON.",
    `Case: ${caseData.story.caseName}
Correct Verdict: ${outcome.correct}
Rank: ${outcome.rating}
Clues Found: ${metrics.cluesFoundCount}/${metrics.totalCluesCount}
Missed Clues: ${metrics.missedClueNames.join(", ") || "None"}
Contradictions Exposed: ${metrics.contradictionsExposed}
Questions Asked: ${metrics.totalQuestions}
Evidence Presented: ${metrics.evidencePresentedCount}
Reasoning: "${metrics.reasoning || "None"}"
True Solution: ${caseData.solution.explanation}`,
    [],
    schema
  );
  if (!res.ok || !res.text) {
    return { ai_available: false, source: "unavailable", error: res.error };
  }
  try {
    return { ai_available: true, source: "ai", provider: res.provider, report: JSON.parse(res.text) };
  } catch {
    return { ai_available: false, source: "unavailable", error: "Malformed AI report." };
  }
}

export async function generateAiCaseViaModel(preferredSetting?: string, difficulty: string = "medium") {
  const settingHint = preferredSetting && preferredSetting !== "random"
    ? `Setting preference: ${preferredSetting}.`
    : "Choose a fresh, atmospheric 1930s enclosed setting.";
  const prompt = `Create a 100% original 1938 noir murder mystery case. Difficulty: ${difficulty}. ${settingHint}
Must include exactly 4 suspects (only 1 with isKiller=true), 4 motives, 6-7 clues mapped across locations (entrance, living_room, study, kitchen, garden), timelineSteps, clueConnections, and a logically airtight explanation.`;

  const res = await callModelText(
    "You are a master 1930s mystery designer. Output pure JSON only with keys: title, caseName, date, locationName, weather, prologue, victim, suspects, motives, clues, solution.",
    prompt,
    [],
    {
      type: "object",
      properties: {
        title: { type: "string" },
        caseName: { type: "string" },
        date: { type: "string" },
        locationName: { type: "string" },
        weather: { type: "string" },
        prologue: { type: "string" },
        victim: {
          type: "object",
          properties: {
            name: { type: "string" },
            age: { type: "integer" },
            occupation: { type: "string" },
            timeOfDeath: { type: "string" },
            discoveredAt: { type: "string" },
            cause: { type: "string" },
            scene: { type: "string" }
          },
          required: ["name", "age", "occupation", "timeOfDeath", "discoveredAt", "cause", "scene"]
        },
        suspects: {
          type: "array",
          items: {
            type: "object",
            properties: {
              id: { type: "string" },
              name: { type: "string" },
              role: { type: "string" },
              age: { type: "integer" },
              locationId: { type: "string" },
              footwearNote: { type: "string" },
              personality: { type: "string" },
              traits: { type: "array", items: { type: "string" } },
              publicAlibi: { type: "string" },
              secret: { type: "string" },
              trueKnowledge: { type: "string" },
              isKiller: { type: "boolean" },
              contradictions: { type: "array", items: { type: "string" } },
              stressBase: { type: "integer" },
              portraitSvg: { type: "string" }
            },
            required: ["id", "name", "role", "age", "locationId", "personality", "publicAlibi", "secret", "trueKnowledge", "isKiller", "portraitSvg"]
          }
        },
        motives: {
          type: "array",
          items: {
            type: "object",
            properties: { id: { type: "string" }, label: { type: "string" }, desc: { type: "string" } },
            required: ["id", "label", "desc"]
          }
        },
        clues: {
          type: "array",
          items: {
            type: "object",
            properties: {
              id: { type: "string" },
              name: { type: "string" },
              category: { type: "string" },
              shortDesc: { type: "string" },
              detailedDesc: { type: "string" },
              locationId: { type: "string" },
              relatedSuspectId: { type: "string" },
              contradictsSuspectId: { type: "string" },
              contradictionNote: { type: "string" },
              importance: { type: "string" },
              iconType: { type: "string" }
            },
            required: ["id", "name", "shortDesc", "detailedDesc", "locationId", "importance"]
          }
        },
        solution: {
          type: "object",
          properties: {
            killerId: { type: "string" },
            motiveId: { type: "string" },
            smokingGunClueIds: { type: "array", items: { type: "string" } },
            timelineSteps: {
              type: "array",
              items: {
                type: "object",
                properties: { time: { type: "string" }, event: { type: "string" } },
                required: ["time", "event"]
              }
            },
            clueConnections: { type: "array", items: { type: "string" } },
            explanation: { type: "string" },
            confession: { type: "string" }
          },
          required: ["killerId", "motiveId", "smokingGunClueIds", "timelineSteps", "clueConnections", "explanation", "confession"]
        }
      },
      required: ["title", "caseName", "victim", "suspects", "motives", "clues", "solution"]
    }
  );

  if (!res.ok || !res.text) return null;
  try {
    const data = JSON.parse(res.text);
    const killers = (data.suspects || []).filter((s: any) => s.isKiller);
    if (!data.suspects || data.suspects.length < 4 || killers.length !== 1) return null;
    return { data, provider: res.provider };
  } catch {
    return null;
  }
}
