/**
 * Centralized REST API Client for The Last Alibi
 */

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || "/api";
const SESSION_KEY = "the_last_alibi_session_id";
const CASE_KEY = "the_last_alibi_case_id";

export function getSessionId() {
  let sid = sessionStorage.getItem(SESSION_KEY);
  if (!sid) {
    sid = "session_" + Math.random().toString(36).substring(2, 11) + "_" + Date.now();
    sessionStorage.setItem(SESSION_KEY, sid);
  }
  return sid;
}

export function resetSessionId(newId) {
  if (newId) sessionStorage.setItem(SESSION_KEY, newId);
  else sessionStorage.removeItem(SESSION_KEY);
}

export function getCaseId() {
  return sessionStorage.getItem(CASE_KEY) || "";
}

export function setCaseId(caseId) {
  if (caseId) sessionStorage.setItem(CASE_KEY, caseId);
  else sessionStorage.removeItem(CASE_KEY);
}

function getCookie(name) {
  const match = document.cookie.match(new RegExp("(?:^|; )" + name + "=([^;]*)"));
  return match ? decodeURIComponent(match[1]) : "";
}

async function fetchApi(endpoint, options = {}) {
  const sessionId = getSessionId();
  const caseId = getCaseId();
  const csrfToken = getCookie("tla_csrf_token");
  const url = `${API_BASE_URL}${endpoint}`;

  const defaultHeaders = {
    "Content-Type": "application/json",
    "X-Session-ID": sessionId,
  };
  if (caseId) {
    defaultHeaders["X-Case-ID"] = caseId;
  }
  if (csrfToken) {
    defaultHeaders["X-CSRF-Token"] = csrfToken;
  }

  const response = await fetch(url, {
    credentials: "include",
    ...options,
    headers: {
      ...defaultHeaders,
      ...(options.headers || {}),
    },
  });

  const data = await response.json().catch(() => null);
  if (!response.ok) {
    const err = new Error(data?.error || data?.ai_error || `Request failed (${response.status})`);
    err.status = response.status;
    err.data = data;
    throw err;
  }
  return data;
}

export const api = {
  getHealth() {
    return fetchApi("/health");
  },

  getGame() {
    return fetchApi("/game");
  },

  async newCase(params = {}) {
    const res = await fetchApi("/cases/generate", {
      method: "POST",
      body: JSON.stringify(params),
    });
    if (res?.case_id) setCaseId(res.case_id);
    if (res?.session?.session_id) resetSessionId(res.session.session_id);
    return res;
  },

  getCaseImages(caseId) {
    const cid = caseId || getCaseId();
    return fetchApi(`/cases/${cid}/images`);
  },

  triggerCaseImages(caseId) {
    const cid = caseId || getCaseId();
    return fetchApi(`/cases/${cid}/images/generate`, { method: "POST", body: JSON.stringify({ async_mode: true }) });
  },

  getCasesHistory() {
    return fetchApi("/cases/history");
  },

  getMlStatus() {
    return fetchApi("/ml/status");
  },

  classifyPattern(text) {
    return fetchApi("/ml/classify", {
      method: "POST",
      body: JSON.stringify({ text }),
    });
  },

  getSuspects() {
    return fetchApi("/suspects");
  },

  getLocations() {
    return fetchApi("/locations");
  },

  getEvidence() {
    return fetchApi("/evidence");
  },

  collectEvidence(hotspotId, clueId) {
    return fetchApi("/collect-evidence", {
      method: "POST",
      body: JSON.stringify({ hotspot_id: hotspotId, clue_id: clueId }),
    });
  },

  interrogate({ characterId, question, presentedClueId }) {
    return fetchApi("/interrogate", {
      method: "POST",
      body: JSON.stringify({
        character_id: characterId,
        question,
        presented_clue_id: presentedClueId || null,
      }),
    });
  },

  analyzeEvidence(clueId) {
    return fetchApi("/analyze-evidence", {
      method: "POST",
      body: JSON.stringify({ clue_id: clueId }),
    });
  },

  getHint() {
    return fetchApi("/hint", { method: "POST" });
  },

  evaluateAccusation({ suspectId, motive, evidenceId, reasoning }) {
    return fetchApi("/evaluate-accusation", {
      method: "POST",
      body: JSON.stringify({
        suspect_id: suspectId,
        motive,
        evidence_id: evidenceId,
        reasoning,
      }),
    });
  },

  submitAccusation({ suspectId, motive, evidenceId, reasoning }) {
    return fetchApi("/accuse", {
      method: "POST",
      body: JSON.stringify({
        suspect_id: suspectId,
        motive,
        evidence_id: evidenceId,
        reasoning,
      }),
    });
  },

  saveJournal(notes) {
    return fetchApi("/journal", {
      method: "POST",
      body: JSON.stringify({ notes }),
    });
  },

  saveBoardLinks(links, boardState = null) {
    return fetchApi("/board-links", {
      method: "POST",
      body: JSON.stringify({
        links,
        ...(boardState ? { board_state: boardState } : {}),
      }),
    });
  },

  getSolution() {
    return fetchApi("/case/solution");
  },

  // Auth, Profile, Case History & Leaderboard
  register(payload) {
    return fetchApi("/auth/register", {
      method: "POST",
      body: JSON.stringify(payload),
    });
  },

  login(payload) {
    return fetchApi("/auth/login", {
      method: "POST",
      body: JSON.stringify(payload),
    });
  },

  logout() {
    return fetchApi("/auth/logout", { method: "POST" });
  },

  getMe() {
    return fetchApi("/auth/me");
  },

  getProfile() {
    return fetchApi("/player/profile");
  },

  updateProfile(payload) {
    return fetchApi("/player/profile", {
      method: "PATCH",
      body: JSON.stringify(payload),
    });
  },

  getPlayerStats() {
    return fetchApi("/player/stats");
  },

  getPlayerCases() {
    return fetchApi("/player/cases");
  },

  getPlayerCaseDetail(attemptId) {
    return fetchApi(`/player/cases/${attemptId}`);
  },

  getLeaderboard({ timeframe = "all_time", search = "", page = 1, limit = 10 } = {}) {
    const qs = new URLSearchParams({ timeframe, search, page: String(page), limit: String(limit) });
    return fetchApi(`/leaderboard?${qs.toString()}`);
  },

  getMyLeaderboardRank(timeframe = "all_time") {
    return fetchApi(`/leaderboard/me?timeframe=${encodeURIComponent(timeframe)}`);
  },
};

export default api;
