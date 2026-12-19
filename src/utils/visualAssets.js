/**
 * Centralized visual asset registry for The Last Alibi.
 * Maps all generated 1938 noir photography & portraits cleanly, including fallback mapping
 * for dynamically AI-generated suspects and locations.
 */

export const NOIR_BACKDROPS = {
  landing: "/src/assets/images/noir_landing_backdrop_1797357192286.jpg",
  evidenceTable: "/src/assets/images/noir_evidence_table_1797357193905.jpg",
  interrogationRoom: "/src/assets/images/interrogation_room_noir_1797361009707.jpg",
};

export const LOCATION_BACKDROPS = {
  entrance: "/src/assets/images/scene_entrance_noir_1797361007477.jpg",
  living_room: "/src/assets/images/scene_lounge_noir_1797361007700.jpg",
  lounge: "/src/assets/images/scene_lounge_noir_1797361007700.jpg",
  study: "/src/assets/images/scene_study_noir_1797361008020.jpg",
  library: "/src/assets/images/scene_study_noir_1797361008020.jpg",
  kitchen: "/src/assets/images/scene_kitchen_noir_1797361008457.jpg",
  pantry: "/src/assets/images/scene_kitchen_noir_1797361008457.jpg",
  garden: "/src/assets/images/scene_garden_noir_1797361009369.jpg",
  terrace: "/src/assets/images/scene_garden_noir_1797361009369.jpg",
};

export const SUSPECT_PORTRAITS = {
  daniel: "/src/assets/images/portrait_suspect_daniel_1797357191965.jpg",
  partner: "/src/assets/images/portrait_suspect_daniel_1797357191965.jpg",
  sarah: "/src/assets/images/portrait_suspect_sarah_1797357192599.jpg",
  daughter: "/src/assets/images/portrait_suspect_sarah_1797357192599.jpg",
  michael: "/src/assets/images/portrait_suspect_michael_1797357193204.jpg",
  caretaker: "/src/assets/images/portrait_suspect_michael_1797357193204.jpg",
  victoria: "/src/assets/images/portrait_suspect_victoria_1797357196673.jpg",
  secretary: "/src/assets/images/portrait_suspect_victoria_1797357196673.jpg",
};

const PORTRAIT_ROTATION = [
  SUSPECT_PORTRAITS.daniel,
  SUSPECT_PORTRAITS.sarah,
  SUSPECT_PORTRAITS.michael,
  SUSPECT_PORTRAITS.victoria,
];

export function resolveLocationBackdrop(location, visualManifest = null) {
  if (!location) return LOCATION_BACKDROPS.study;
  const manifestUrl = visualManifest?.locations?.[location.id]?.image_url;
  if (location.imageUrl) return location.imageUrl;
  if (manifestUrl) return manifestUrl;
  const theme = String(location.theme || location.id || "").toLowerCase();
  if (LOCATION_BACKDROPS[theme]) return LOCATION_BACKDROPS[theme];
  for (const [key, url] of Object.entries(LOCATION_BACKDROPS)) {
    if (theme.includes(key)) return url;
  }
  return LOCATION_BACKDROPS.study;
}

export function resolveSuspectPortrait(suspectId, portraitSvg, name = "", imageUrl = null) {
  if (imageUrl) return imageUrl;
  const candidates = [portraitSvg, suspectId].filter(Boolean).map((v) => String(v).toLowerCase());
  for (const key of candidates) {
    if (SUSPECT_PORTRAITS[key]) return SUSPECT_PORTRAITS[key];
    for (const [known, url] of Object.entries(SUSPECT_PORTRAITS)) {
      if (key.includes(known)) return url;
    }
  }
  if (candidates.some((k) => k === "victim" || k === "arthur")) {
    return null;
  }
  // Deterministic fallback portrait for any dynamically generated suspect name/id
  const seed = (suspectId || name || "suspect")
    .split("")
    .reduce((acc, ch) => acc + ch.charCodeAt(0), 0);
  return PORTRAIT_ROTATION[seed % PORTRAIT_ROTATION.length];
}
