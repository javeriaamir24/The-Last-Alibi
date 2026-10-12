/**
 * Centralized API Client for The Last Alibi
 * Handles communication with Python Flask backend via REST API.
 * Supports dynamic murder mystery case generation, session isolation,
 * evidence tracking, and suspect interrogation.
 */

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || '/api';

const SESSION_KEY = 'the_last_alibi_session_id';
const CASE_KEY = 'the_last_alibi_case_id';

/**
 * Gets or initializes an active session ID stored in sessionStorage.
 */
export function getSessionId() {
  let sid = sessionStorage.getItem(SESSION_KEY);
  if (!sid) {
    sid = 'session_' + Math.random().toString(36).substring(2, 11) + '_' + Date.now();
    sessionStorage.setItem(SESSION_KEY, sid);
  }
  return sid;
}

/**
 * Clears or updates the session ID.
 */
export function resetSessionId(newId) {
  if (newId) {
    sessionStorage.setItem(SESSION_KEY, newId);
  } else {
    sessionStorage.removeItem(SESSION_KEY);
  }
}

/**
 * Gets currently active case ID.
 */
export function getCaseId() {
  return sessionStorage.getItem(CASE_KEY) || '';
}

/**
 * Sets active case ID in sessionStorage.
 */
export function setCaseId(caseId) {
  if (caseId) {
    sessionStorage.setItem(CASE_KEY, caseId);
  } else {
    sessionStorage.removeItem(CASE_KEY);
  }
}

/**
 * Generic JSON fetch helper with error handling, session header, and case header.
 */
async function fetchApi(endpoint, options = {}) {
  const sessionId = getSessionId();
  const caseId = getCaseId();
  const url = `${API_BASE_URL}${endpoint}`;

  const defaultHeaders = {
    'Content-Type': 'application/json',
    'X-Session-ID': sessionId,
  };

  if (caseId) {
    defaultHeaders['X-Case-ID'] = caseId;
  }

  const config = {
    ...options,
    headers: {
      ...defaultHeaders,
      ...(options.headers || {}),
    },
  };

  try {
    const response = await fetch(url, config);
    const data = await response.json().catch(() => null);

    if (!response.ok) {
      const errorMsg = data?.error || `Request failed with status ${response.status}`;
      const error = new Error(errorMsg);
      error.status = response.status;
      error.data = data;
      throw error;
    }

    return data;
  } catch (err) {
    console.error(`[API Error] ${options.method || 'GET'} ${endpoint}:`, err);
    throw err;
  }
}

export const api = {
  /**
   * Health check, active case, and AI status
   */
  async getHealth() {
    return fetchApi('/health');
  },

  /**
   * Full game metadata and case facts for active case
   */
  async getGame() {
    return fetchApi('/game');
  },

  /**
   * Generate a brand-new, unique murder mystery case
   */
  async newCase(params = {}) {
    const res = await fetchApi('/new-case', {
      method: 'POST',
      body: JSON.stringify(params),
    });
    if (res?.case_id) {
      setCaseId(res.case_id);
    }
    if (res?.session?.session_id) {
      resetSessionId(res.session.session_id);
    }
    return res;
  },

  /**
   * List of all suspects with active stress
   */
  async getSuspects() {
    return fetchApi('/suspects');
  },

  /**
   * Single suspect details
   */
  async getSuspect(suspectId) {
    return fetchApi(`/suspects/${encodeURIComponent(suspectId)}`);
  },

  /**
   * All locations and hotspots for active case
   */
  async getLocations() {
    return fetchApi('/locations');
  },

  /**
   * All forensic evidence items for active case
   */
  async getEvidence() {
    return fetchApi('/evidence');
  },

  /**
   * Inspect hotspot and secure evidence in session
   */
  async collectEvidence(hotspotId, clueId) {
    return fetchApi('/collect-evidence', {
      method: 'POST',
      body: JSON.stringify({
        hotspot_id: hotspotId,
        clue_id: clueId,
      }),
    });
  },

  /**
   * Interrogate a suspect via AI or procedural dialogue engine
   */
  async interrogate({ characterId, question, stress, conversationHistory, presentedClueId }) {
    return fetchApi('/interrogate', {
      method: 'POST',
      body: JSON.stringify({
        character_id: characterId,
        question,
        stress,
        conversation_history: conversationHistory,
        presented_clue_id: presentedClueId,
      }),
    });
  },

  /**
   * Submit formal accusation to solve case
   */
  async submitAccusation({ suspectId, motive, evidenceId }) {
    return fetchApi('/accuse', {
      method: 'POST',
      body: JSON.stringify({
        suspect_id: suspectId,
        motive,
        evidence_id: evidenceId,
      }),
    });
  },

  /**
   * Retrieve full revealed solution after case is finished
   */
  async getSolution() {
    return fetchApi('/case/solution');
  },

  /**
   * Reset game state for active case session
   */
  async resetGame() {
    const res = await fetchApi('/reset-game', {
      method: 'POST',
    });
    if (res?.case_id) {
      setCaseId(res.case_id);
    }
    if (res?.session_id) {
      resetSessionId(res.session_id);
    }
    return res;
  },
};

export default api;
