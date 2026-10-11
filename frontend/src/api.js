/**
 * Centralized API Client for The Last Alibi
 * Handles communication with Python Flask backend via REST API.
 */

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || '/api';

const SESSION_KEY = 'the_last_alibi_session_id';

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
 * Generic JSON fetch helper with error handling and session header.
 */
async function fetchApi(endpoint, options = {}) {
  const sessionId = getSessionId();
  const url = `${API_BASE_URL}${endpoint}`;

  const defaultHeaders = {
    'Content-Type': 'application/json',
    'X-Session-ID': sessionId,
  };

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
   * Health check and xAI Grok status
   */
  async getHealth() {
    return fetchApi('/health');
  },

  /**
   * Full game metadata and case facts
   */
  async getGame() {
    return fetchApi('/game');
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
   * All manor room locations and hotspots
   */
  async getLocations() {
    return fetchApi('/locations');
  },

  /**
   * All forensic evidence items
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
   * Interrogate a suspect via xAI Grok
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
   * Submit formal accusation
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
   * Reset game state for the active player session
   */
  async resetGame() {
    const res = await fetchApi('/reset-game', {
      method: 'POST',
    });
    if (res?.session_id) {
      resetSessionId(res.session_id);
    }
    return res;
  },
};

export default api;
