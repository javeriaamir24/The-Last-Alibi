import crypto from "crypto";

export interface DifficultyConfigItem {
  id: "easy" | "medium" | "hard";
  label: string;
  maxHints: number;
  stressMultiplier: number;
  allowSecondChance: boolean;
  description: string;
}

export const DIFFICULTY_CONFIG: Record<"easy" | "medium" | "hard", DifficultyConfigItem> = {
  easy: {
    id: "easy",
    label: "Easy",
    maxHints: 4,
    stressMultiplier: 1.25,
    allowSecondChance: true,
    description: "Clearer forensic leads, 4 detective hints, and a warning before a premature arrest."
  },
  medium: {
    id: "medium",
    label: "Medium",
    maxHints: 2,
    stressMultiplier: 1.0,
    allowSecondChance: false,
    description: "Balanced 1938 investigation. Cross-reference initials, timelines, and footwear treads. 2 hints."
  },
  hard: {
    id: "hard",
    label: "Hard",
    maxHints: 1,
    stressMultiplier: 0.85,
    allowSecondChance: false,
    description: "Subtle forensic trails, plausible overlapping red herrings, tougher suspect composure, 1 hint."
  }
};

export const PSYCHOLOGICAL_STATES = [
  { id: "composed", label: "Composed", min: 0, max: 24 },
  { id: "guarded", label: "Guarded", min: 25, max: 49 },
  { id: "defensive", label: "Defensive", min: 50, max: 69 },
  { id: "agitated", label: "Agitated", min: 70, max: 84 },
  { id: "breaking_down", label: "Breaking Down", min: 85, max: 100 }
];

export function calculateStressState(stress: number): string {
  if (stress < 25) return "composed";
  if (stress < 50) return "guarded";
  if (stress < 70) return "defensive";
  if (stress < 85) return "agitated";
  return "breaking_down";
}

export function getPsychologicalLabel(stateId: string): string {
  return PSYCHOLOGICAL_STATES.find((s) => s.id === stateId)?.label ?? "Composed";
}

export const MOTIVE_TEMPLATES = [
  {
    id: "embezzlement",
    label: "Financial Embezzlement & Imminent Exposure",
    desc: "To destroy proof of systemic fraud before federal prosecutors receive the audit at dawn."
  },
  {
    id: "inheritance",
    label: "Disinheritance & Altered Will Dispute",
    desc: "In desperation after learning the victim finalized a secret legal draft cutting them out completely."
  },
  {
    id: "blackmail",
    label: "Silencing a Merciless Blackmailer",
    desc: "To permanently stop the victim from publishing ruinous letters and criminal dossiers."
  },
  {
    id: "theft",
    label: "Theft of Invaluable Assets or Patents",
    desc: "To seize exclusive control over bearer bonds, rare antiquities, or industrial claims."
  }
];

export const SETTINGS_BLUEPRINTS = [
  {
    id: "vance_manor",
    name: "Vance Manor",
    era: "October 14, 1938",
    locationName: "Vance Manor Estate, Briarwood Ridge",
    weather: "Torrential autumn thunderstorm lashing leaded glass windows",
    victimPool: [
      {
        name: "Arthur Vance",
        age: 62,
        occupation: "Financial Magnate & Industrialist",
        cause: "Blunt force trauma from a heavy bronze study statuette.",
        scene: "The Ground-Floor Study",
        timeOfDeath: "10:22 PM",
        discoveredAt: "10:48 PM"
      },
      {
        name: "Lord Alistair Ravenscroft",
        age: 58,
        occupation: "Railway Baron & Rare Antiquarian",
        cause: "Acute potassium cyanide poisoning in a cut-crystal brandy snifter.",
        scene: "The Mahogany Library",
        timeOfDeath: "10:15 PM",
        discoveredAt: "10:45 PM"
      }
    ],
    locations: [
      {
        id: "entrance",
        name: "Grand Entrance Foyer",
        subtitle: "Black-and-white marble hall",
        description: "Chandeliers flicker dimly as rain beats against double oak doors. The guest arrival log rests on the mahogany credenza.",
        ambientTone: "Echoing grandfather clock and distant thunder",
        theme: "entrance",
        hotspots: [
          { id: "hs_register", label: "Guest Arrival Register", type: "clue", x: 28, y: 64, icon: "book", description: "Leather-bound logbook recording arrival times, coats, and footwear notes." },
          { id: "hs_coat", label: "Damp Raincoat Rack", type: "flavor", x: 74, y: 46, icon: "shirt", description: "A tailored trench coat hanging near the vestibule, hems still dripping cold rainwater." },
          { id: "hs_clock", label: "Grandfather Clock", type: "flavor", x: 51, y: 30, icon: "clock", description: "Mahogany tall-case clock chiming the quarter hours steadily." }
        ]
      },
      {
        id: "living_room",
        name: "Drawing Room & Lounge",
        subtitle: "Hearth fire and velvet armchairs",
        description: "Shelves of leather volumes flank a stone fireplace. Cigar smoke lingers beside an abandoned crystal decanter.",
        ambientTone: "Crackling embers and rain tapping French panes",
        theme: "living_room",
        hotspots: [
          { id: "hs_wastebasket", label: "Brass Wastebasket", type: "clue", x: 66, y: 72, icon: "trash", description: "Woven brass bin beside the writing table containing torn legal parchment." },
          { id: "hs_decanter", label: "Crystal Brandy Decanter", type: "flavor", x: 36, y: 52, icon: "glass", description: "Two crystal tumblers sit half-empty on a silver tray." },
          { id: "hs_hearth", label: "Stone Fireplace", type: "flavor", x: 50, y: 39, icon: "flame", description: "Warm embers glow beneath charred scraps of paper." }
        ]
      },
      {
        id: "study",
        name: "The Study (Crime Scene)",
        subtitle: "Mahogany desk and tall windows",
        description: "The victim's private sanctum. Rain lashes the terrace doors while the brass desk lamp casts sharp shadows across the crime scene.",
        ambientTone: "Howling wind outside rattling terrace latches",
        theme: "study",
        hotspots: [
          { id: "hs_watch", label: "Shattered Pocket Timepiece", type: "clue", x: 42, y: 65, icon: "watch", description: "Victim's gold pocket watch with a fractured crystal and jammed balance wheel." },
          { id: "hs_footprint", label: "Muddy Footwear Impression", type: "clue", x: 63, y: 77, icon: "footprint", description: "Damp red-clay shoe impression stamped behind the oak writing desk." },
          { id: "hs_safe", label: "Open Wall Safe", type: "clue", x: 78, y: 35, icon: "safe", description: "Heavy steel safe concealed behind a tilted oil portrait, door swung ajar." },
          { id: "hs_terrace_door", label: "Unlatched Terrace Doors", type: "flavor", x: 19, y: 44, icon: "door", description: "French doors slightly ajar, allowing cold rain onto the Persian rug." }
        ]
      },
      {
        id: "kitchen",
        name: "Service Pantry & Kitchen",
        subtitle: "Copper cookware and staff logbook",
        description: "Cast-iron stoves and rows of copper skillets. The servant annunciator board sits above the service counter.",
        ambientTone: "Hissing radiator steam and rain on courtyard stone",
        theme: "kitchen",
        hotspots: [
          { id: "hs_log", label: "Caretaker's Maintenance Log", type: "clue", x: 33, y: 58, icon: "notebook", description: "Handwritten estate duty ledger noting electrical outages and circuit checks." },
          { id: "hs_bell_board", label: "Call Bell Annunciator", type: "flavor", x: 69, y: 35, icon: "bell", description: "Antique brass indicator panel showing the study bell tripped earlier." },
          { id: "hs_boots", label: "Rubber Mud Boots", type: "flavor", x: 80, y: 78, icon: "footwear", description: "Heavy wide-tread rubber work boots drying near the hearth." }
        ]
      },
      {
        id: "garden",
        name: "Rose Garden Terrace",
        subtitle: "Rain-slicked stone colonnade",
        description: "Wet flagstones lead past overgrown rose trellises toward the dark manor drive. A tripped floodlight hangs dark above the arch.",
        ambientTone: "Pouring rain and rustling wind through wet hedges",
        theme: "garden",
        hotspots: [
          { id: "hs_fabric", label: "Snagged Silk Handkerchief", type: "clue", x: 49, y: 64, icon: "handkerchief", description: "Fine monogrammed cloth caught on thorny rose stems along the garden escape path." },
          { id: "hs_fountain", label: "Weeping Stone Fountain", type: "flavor", x: 75, y: 49, icon: "droplet", description: "Rainwater ripples across the mossy stone basin." },
          { id: "hs_colonnade", label: "West Colonnade Arch", type: "flavor", x: 21, y: 41, icon: "columns", description: "Covered stone walkway connecting the study terrace to the front drive." }
        ]
      }
    ],
    suspectArchetypes: [
      {
        id: "partner",
        nameTemplate: "Daniel Sterling",
        role: "Senior Managing Partner",
        age: 46,
        locationId: "living_room",
        footwearNote: "Size 11 Italian diamond-tread leather brogues",
        personality: "Suave, calculating, impeccably tailored, masks high-stakes financial desperation behind aristocratic poise.",
        traits: ["Calculating", "Suave", "Manipulative"],
        portraitSvg: "daniel"
      },
      {
        id: "daughter",
        nameTemplate: "Sarah Vance",
        role: "Estranged Heiress & Socialite",
        age: 27,
        locationId: "entrance",
        footwearNote: "Size 6 satin evening pumps",
        personality: "Sharp-tongued, proud, burdened by gambling debts and deep family resentment.",
        traits: ["Defiant", "Volatile", "Guarded"],
        portraitSvg: "sarah"
      },
      {
        id: "caretaker",
        nameTemplate: "Michael Hayes",
        role: "Estate Groundskeeper",
        age: 54,
        locationId: "kitchen",
        footwearNote: "Size 10 heavy corrugated rubber boots",
        personality: "Weary, reclusive, terrified that an old burglary conviction will make him the easy scapegoat.",
        traits: ["Anxious", "Observant", "Loyal"],
        portraitSvg: "michael"
      },
      {
        id: "secretary",
        nameTemplate: "Victoria Cross",
        role: "Executive Confidential Secretary",
        age: 35,
        locationId: "study",
        footwearNote: "Size 7 low-heeled leather oxfords",
        personality: "Analytical, composed, forensic-minded, tracks every ledger entry and appointment down to the minute.",
        traits: ["Analytical", "Composed", "Meticulous"],
        portraitSvg: "victoria"
      }
    ]
  },
  {
    id: "orient_express",
    name: "The Midnight Express",
    era: "December 21, 1938",
    locationName: "Sleeping Car No. 4, Trans-Alpine Express (Snowbound)",
    weather: "Howling alpine blizzard trapping the luxury train inside an icy mountain pass",
    victimPool: [
      {
        name: "Viktor Krol",
        age: 56,
        occupation: "International Arms Financier & Art Collector",
        cause: "Struck with a heavy brass locomotive valve wrench inside Stateroom 4B.",
        scene: "Stateroom 4B",
        timeOfDeath: "10:38 PM",
        discoveredAt: "10:55 PM"
      },
      {
        name: "Baroness Helena Von Lind",
        age: 61,
        occupation: "European Banking Heiress",
        cause: "Lethal dose of concentrated belladonna slipped into vintage Tokaji wine.",
        scene: "Private Dining Compartment",
        timeOfDeath: "10:20 PM",
        discoveredAt: "10:50 PM"
      }
    ],
    locations: [
      {
        id: "entrance",
        name: "Vestibule & Ticket Desk",
        subtitle: "Teak paneling and frosted carriage windows",
        description: "Snow drafts seep around brass door seals while the conductor's manifest ledger rests beside the vestibule lamp.",
        ambientTone: "Howling wind against steel carriage walls",
        theme: "entrance",
        hotspots: [
          { id: "hs_register", label: "Conductor's Passenger Manifest", type: "clue", x: 30, y: 60, icon: "book", description: "Stamped boarding visas, berth assignments, and baggage descriptions." },
          { id: "hs_coat", label: "Fur-Lined Travelling Cloak", type: "flavor", x: 72, y: 45, icon: "shirt", description: "Heavy mink cloak dusted with snow crystals near the vestibule." },
          { id: "hs_clock", label: "Locomotive Chronometer", type: "flavor", x: 50, y: 30, icon: "clock", description: "Brass Swiss chronometer bolted into the teak bulkhead." }
        ]
      },
      {
        id: "living_room",
        name: "The Dining Car",
        subtitle: "Crystal glassware and abandoned tables",
        description: "Linen tablecloths stained with red Bordeaux and silver flatware beneath art-deco wall sconces.",
        ambientTone: "Clinking glassware and distant locomotive steam",
        theme: "living_room",
        hotspots: [
          { id: "hs_wastebasket", label: "Ice Bucket & Waste Bin", type: "clue", x: 65, y: 70, icon: "trash", description: "Torn passenger telegram slips and crumpled legal notices under the corner booth." },
          { id: "hs_decanter", label: "Tokaji Wine Decanter", type: "flavor", x: 35, y: 50, icon: "glass", description: "Half-empty crystal carafe beside a velvet dining chair." },
          { id: "hs_hearth", label: "Cast-Iron Heating Stove", type: "flavor", x: 50, y: 40, icon: "flame", description: "Coal carriage stove glowing dull orange against the alpine freeze." }
        ]
      },
      {
        id: "study",
        name: "Stateroom 4B (Crime Scene)",
        subtitle: "The Victim's Private Cabin",
        description: "Mahogany berths and silk draperies drawn tight beside an overturned mahogany writing table.",
        ambientTone: "Draft whistling through ice-rimmed window seals",
        theme: "study",
        hotspots: [
          { id: "hs_watch", label: "Shattered Wrist Chronometer", type: "clue", x: 42, y: 66, icon: "watch", description: "Cartier wristwatch shattered against the brass berth corner." },
          { id: "hs_footprint", label: "Soot & Snow Boot Print", type: "clue", x: 64, y: 76, icon: "footprint", description: "Sharp soot-and-snow boot impression stamped onto the corridor carpet runner." },
          { id: "hs_safe", label: "Drilled Trunk Lockbox", type: "clue", x: 78, y: 38, icon: "safe", description: "Reinforced leather travel trunk with a pried brass clasp." },
          { id: "hs_terrace_door", label: "Corridor Sliding Door", type: "flavor", x: 20, y: 45, icon: "door", description: "Heavy compartment door with exterior latch left unbolted." }
        ]
      },
      {
        id: "kitchen",
        name: "Galley & Steward Office",
        subtitle: "Narrow steel service corridor",
        description: "Pantry lockers, telegraph batteries, and the head steward's requisition logbook.",
        ambientTone: "Hissing steam pipes and telegraph clicks",
        theme: "kitchen",
        hotspots: [
          { id: "hs_log", label: "Car Service Roster", type: "clue", x: 34, y: 58, icon: "notebook", description: "Steward's log detailing corridor sightings and power breaker trips." },
          { id: "hs_bell_board", label: "Berth Call Annunciator", type: "flavor", x: 68, y: 35, icon: "bell", description: "Brass annunciator panel latched on Stateroom 4B." },
          { id: "hs_boots", label: "Conductors' Galoshes", type: "flavor", x: 80, y: 78, icon: "footwear", description: "Oversized rubber galoshes drying near the steam radiator." }
        ]
      },
      {
        id: "garden",
        name: "Rear Observation Deck",
        subtitle: "Open-air icy observation rail",
        description: "Iron railings crusted with ice, roaring mountain gales, and the red tail-lantern glowing in the snow.",
        ambientTone: "Fierce alpine blizzard and screaming wind",
        theme: "garden",
        hotspots: [
          { id: "hs_fabric", label: "Snagged Monogrammed Scarf", type: "clue", x: 48, y: 64, icon: "handkerchief", description: "Fine embroidered silk cloth caught on the icy iron platform latch." },
          { id: "hs_fountain", label: "Soot-Stained Snow Drift", type: "flavor", x: 75, y: 50, icon: "droplet", description: "Disturbed snow mound beside the rear brake wheel." },
          { id: "hs_colonnade", label: "Vestibule Iron Canopy", type: "flavor", x: 22, y: 42, icon: "columns", description: "Frosted gangway canopy linking the rear sleeping cars." }
        ]
      }
    ],
    suspectArchetypes: [
      {
        id: "partner",
        nameTemplate: "Julian Ross",
        role: "Art Broker & Travelling Partner",
        age: 44,
        locationId: "living_room",
        footwearNote: "Size 11 custom cordovan dress boots",
        personality: "Smooth, cultured, multilingual, hides predatory financial ruin behind diplomatic charm.",
        traits: ["Calculating", "Urbane", "Guarded"],
        portraitSvg: "daniel"
      },
      {
        id: "daughter",
        nameTemplate: "Countess Claudia Vane",
        role: "Disowned Niece & Ward",
        age: 26,
        locationId: "entrance",
        footwearNote: "Size 6 fur-trimmed velvet boots",
        personality: "Glamorous, high-strung, bitter over stolen family inheritances.",
        traits: ["High-strung", "Bitter", "Proud"],
        portraitSvg: "sarah"
      },
      {
        id: "caretaker",
        nameTemplate: "Felix Moreau",
        role: "Sleeping Car Head Conductor",
        age: 55,
        locationId: "kitchen",
        footwearNote: "Size 10 heavy wide-sole galoshes",
        personality: "Gruff, weary, anxious about police digging into old smuggling rumors.",
        traits: ["Weary", "Gruff", "Defensive"],
        portraitSvg: "michael"
      },
      {
        id: "secretary",
        nameTemplate: "Dr. Beatrice Linwood",
        role: "Private Physician & Secretary",
        age: 34,
        locationId: "study",
        footwearNote: "Size 7 rubber-soled clinic shoes",
        personality: "Sharp-eyed, clinical, notices subtle chemical traces and nervous tells.",
        traits: ["Clinical", "Observant", "Unsentimental"],
        portraitSvg: "victoria"
      }
    ]
  },
  {
    id: "biltmore_penthouse",
    name: "The Grand Biltmore Penthouse",
    era: "November 18, 1938",
    locationName: "Penthouse Suite 32, Grand Biltmore Hotel, Manhattan",
    weather: "Dense November harbor fog blanketing Manhattan rooftops",
    victimPool: [
      {
        name: "Cornelius Sterling",
        age: 64,
        occupation: "Wall Street Speculator & Theatre Magnate",
        cause: "Blunt force blow from a solid brass Art Deco award statuette.",
        scene: "Penthouse Private Library",
        timeOfDeath: "10:14 PM",
        discoveredAt: "10:42 PM"
      },
      {
        name: "Maxwell Vance",
        age: 55,
        occupation: "Newspaper Syndicate Owner",
        cause: "Carbon monoxide & barbiturate overdose staged beside an unlatched terrace window.",
        scene: "Executive Penthouse Office",
        timeOfDeath: "10:25 PM",
        discoveredAt: "10:52 PM"
      }
    ],
    locations: [
      {
        id: "entrance",
        name: "Private Elevator Lobby",
        subtitle: "Art Deco brass doors and marble floor",
        description: "Gilded elevator grilles open onto black marble tiles. The concierge key register sits by the house telephone.",
        ambientTone: "Distant Manhattan traffic horns through thick fog",
        theme: "entrance",
        hotspots: [
          { id: "hs_register", label: "Penthouse Lift Register", type: "clue", x: 28, y: 62, icon: "book", description: "Elevator attendant log recording private suite arrivals and attire." },
          { id: "hs_coat", label: "Cashmere Overcoat", type: "flavor", x: 74, y: 46, icon: "shirt", description: "Evening coat damp with harbor mist beside the brass umbrella stand." },
          { id: "hs_clock", label: "Art Deco Sunburst Clock", type: "flavor", x: 50, y: 32, icon: "clock", description: "Chrome and onyx mantle clock above the elevator alcove." }
        ]
      },
      {
        id: "living_room",
        name: "The Skyline Salon",
        subtitle: "Grand piano and velvet cocktail bar",
        description: "Floor-to-ceiling windows peer into glowing yellow mist above Central Park.",
        ambientTone: "Muted saxophone drift from the street 32 floors below",
        theme: "living_room",
        hotspots: [
          { id: "hs_wastebasket", label: "Chrome Ice & Waste Bin", type: "clue", x: 66, y: 72, icon: "trash", description: "Torn theatrical contract and legal draft shredded beneath ice tongs." },
          { id: "hs_decanter", label: "Rye Whiskey Service", type: "flavor", x: 35, y: 50, icon: "glass", description: "Crystal rocks glasses beside a tarnished cocktail shaker." },
          { id: "hs_hearth", label: "Marble Gas Hearth", type: "flavor", x: 50, y: 40, icon: "flame", description: "Low blue flames dancing behind brass fire screens." }
        ]
      },
      {
        id: "study",
        name: "Penthouse Library (Crime Scene)",
        subtitle: "Floor-to-ceiling mahogany shelving",
        description: "Ticker-tape coils spill across a dark walnut desk. The victim lies beside an overturned leather swivel chair.",
        ambientTone: "Wind whistling along 32nd-floor window ledges",
        theme: "study",
        hotspots: [
          { id: "hs_watch", label: "Cracked Gold Wristwatch", type: "clue", x: 43, y: 66, icon: "watch", description: "Engraved gold dress watch shattered upon impact with the walnut desk." },
          { id: "hs_footprint", label: "Damp Terrace Shoe Track", type: "clue", x: 64, y: 76, icon: "footprint", description: "Wet rooftop soot and planter clay shoe impression behind the chair." },
          { id: "hs_safe", label: "Hidden Ticker Wall Safe", type: "clue", x: 78, y: 36, icon: "safe", description: "Wall safe concealed behind a Broadway playbill frame, combination dialed open." },
          { id: "hs_terrace_door", label: "Skyline Balcony Door", type: "flavor", x: 20, y: 45, icon: "door", description: "Steel casement door hanging unlatched above the fire escape." }
        ]
      },
      {
        id: "kitchen",
        name: "Service Pantry & Dumbwaiter",
        subtitle: "Tiled staff corridor",
        description: "Silver chafing dishes, room-service dockets, and the private dumbwaiter shaft.",
        ambientTone: "Rattling elevator cables and steam pipes",
        theme: "kitchen",
        hotspots: [
          { id: "hs_log", label: "Room Service Ledger", type: "clue", x: 32, y: 60, icon: "notebook", description: "Stamped service docket noting corridor activity and breaker reset." },
          { id: "hs_bell_board", label: "Dumbwaiter Bell Panel", type: "flavor", x: 68, y: 35, icon: "bell", description: "Vintage annunciator connecting directly to the service pantry." },
          { id: "hs_boots", label: "Porter's Rubber Shoes", type: "flavor", x: 80, y: 78, icon: "footwear", description: "Soft rubber-soled staff shoes near the fire exit." }
        ]
      },
      {
        id: "garden",
        name: "The Skyline Terrace",
        subtitle: "32nd-floor balcony overlooking Central Park",
        description: "Chrome railings, wet planter boxes, and fog swirling four hundred feet above Fifth Avenue.",
        ambientTone: "High-altitude wind and distant harbor foghorns",
        theme: "garden",
        hotspots: [
          { id: "hs_fabric", label: "Snagged Silk Handkerchief", type: "clue", x: 48, y: 64, icon: "handkerchief", description: "Blood-spotted monogrammed handkerchief snagged on the fire escape rung." },
          { id: "hs_fountain", label: "Planter Soil Tracks", type: "flavor", x: 75, y: 50, icon: "droplet", description: "Disturbed wet potting soil beside the terrace parapet." },
          { id: "hs_colonnade", label: "Terrace Stone Pergola", type: "flavor", x: 20, y: 40, icon: "columns", description: "Sheltered stone arcade facing south into the Manhattan fog." }
        ]
      }
    ],
    suspectArchetypes: [
      {
        id: "partner",
        nameTemplate: "Harrison Vance",
        role: "Lead Syndicate Broker",
        age: 45,
        locationId: "living_room",
        footwearNote: "Size 11 bespoke wingtip oxfords",
        personality: "Ruthless, charismatic, hides an $800,000 margin-call collapse behind a tailored tuxedo.",
        traits: ["Ruthless", "Polished", "Predatory"],
        portraitSvg: "daniel"
      },
      {
        id: "daughter",
        nameTemplate: "Evelyn Vance",
        role: "Broadway Starlet & Ward",
        age: 25,
        locationId: "entrance",
        footwearNote: "Size 6 silver evening heels",
        personality: "Volatile, sharp-witted, guarding scandalous letters that could end her stage career.",
        traits: ["Volatile", "Dramatic", "Vulnerable"],
        portraitSvg: "sarah"
      },
      {
        id: "caretaker",
        nameTemplate: "Arthur Finch",
        role: "Private Penthouse Valet",
        age: 60,
        locationId: "kitchen",
        footwearNote: "Size 10 soft crepe-soled service shoes",
        personality: "Discreet, timid, hides an old Chicago embezzlement arrest.",
        traits: ["Discreet", "Timid", "Observant"],
        portraitSvg: "michael"
      },
      {
        id: "secretary",
        nameTemplate: "Madeline Kane",
        role: "Confidential Auditor",
        age: 32,
        locationId: "study",
        footwearNote: "Size 7 sensible walking pumps",
        personality: "Methodical, stoic, guards accounting ledgers that expose corporate fraud.",
        traits: ["Methodical", "Incorruptible", "Stoic"],
        portraitSvg: "victoria"
      }
    ]
  },
  {
    id: "blackwood_island",
    name: "Blackwood Island Lighthouse",
    era: "September 29, 1938",
    locationName: "Keeper's Lodge, Blackwood Island, Coast of Maine",
    weather: "North Atlantic hurricane tearing at sea cliffs and severing telegraph lines",
    victimPool: [
      {
        name: "Captain Thaddeus Vance",
        age: 66,
        occupation: "Retired Shipping Captain & Salvage Baron",
        cause: "Blunt trauma to the temple from a heavy brass ship's sextant.",
        scene: "Navigation Parlor",
        timeOfDeath: "10:28 PM",
        discoveredAt: "10:52 PM"
      },
      {
        name: "Dr. Silas Montgomery",
        age: 59,
        occupation: "Marine Biologist & Salvage Financier",
        cause: "Concentrated tetrodotoxin slipped into a pewter mug of chicory coffee.",
        scene: "Boathouse Study",
        timeOfDeath: "10:20 PM",
        discoveredAt: "10:48 PM"
      }
    ],
    locations: [
      {
        id: "entrance",
        name: "Lighthouse Tower Base",
        subtitle: "Spiral iron stairs and storm doors",
        description: "Granite walls weeping seawater, oilskins hanging from iron pegs, and the watch log resting by the lantern bench.",
        ambientTone: "Deafening hurricane gale and crashing surf",
        theme: "entrance",
        hotspots: [
          { id: "hs_register", label: "Keepers' Watch Register", type: "clue", x: 28, y: 62, icon: "book", description: "Salt-stained watch log recording arrivals, gear, and harbor moorings." },
          { id: "hs_coat", label: "Dripping Oilskin Slicker", type: "flavor", x: 74, y: 48, icon: "shirt", description: "Yellow waterproof slicker pooling brine onto flagstones." },
          { id: "hs_clock", label: "Brass Marine Barometer", type: "flavor", x: 50, y: 35, icon: "clock", description: "Ship's barometer plunged to 28.4 inches of mercury." }
        ]
      },
      {
        id: "living_room",
        name: "The Hearth Parlor",
        subtitle: "Whale-oil lamps and driftwood fire",
        description: "Rough-hewn beams, model ships in glass cases, and driftwood flames spitting blue salt sparks.",
        ambientTone: "Crackling driftwood and rattling storm shutters",
        theme: "living_room",
        hotspots: [
          { id: "hs_wastebasket", label: "Iron Kindling Bin", type: "clue", x: 65, y: 72, icon: "trash", description: "Charred fragments of an altered inheritance codicil tossed among kindling." },
          { id: "hs_decanter", label: "Dark Rum Jug", type: "flavor", x: 35, y: 52, icon: "glass", description: "Stoneware jug of Jamaica rum beside two pewter mugs." },
          { id: "hs_hearth", label: "Granite Hearth", type: "flavor", x: 50, y: 40, icon: "flame", description: "Blazing fire casting deep shadows across harpoon racks." }
        ]
      },
      {
        id: "study",
        name: "Navigation Room (Crime Scene)",
        subtitle: "Sea charts and brass sextants",
        description: "Nautical charts cover the oak drafting table where the victim collapsed beside a shattered casement window.",
        ambientTone: "Gale screaming through shattered window glass",
        theme: "study",
        hotspots: [
          { id: "hs_watch", label: "Cracked Marine Chronometer", type: "clue", x: 44, y: 68, icon: "watch", description: "Silver navigation timepiece fractured against the iron desk mount." },
          { id: "hs_footprint", label: "Granite Salt Boot Print", type: "clue", x: 62, y: 74, icon: "footprint", description: "Wet coastal shale and salt shoe impression behind the drafting table." },
          { id: "hs_safe", label: "Picked Ship's Strongbox", type: "clue", x: 78, y: 36, icon: "safe", description: "Iron strongbox with its brass deadbolt forced open." },
          { id: "hs_terrace_door", label: "Cliffside Casement Window", type: "flavor", x: 18, y: 45, icon: "door", description: "Storm casement pushed outward toward the cliff path." }
        ]
      },
      {
        id: "kitchen",
        name: "Galley & Radio Shack",
        subtitle: "Shortwave transmitter and rations",
        description: "Shelves of kerosene tins and an emergency shortwave radio crackling beside the keeper's logbook.",
        ambientTone: "Radio static and howling chimney flue",
        theme: "kitchen",
        hotspots: [
          { id: "hs_log", label: "Radio & Duty Dispatch", type: "clue", x: 32, y: 60, icon: "notebook", description: "Log entry recording a generator trip and a figure rushing toward the slipway." },
          { id: "hs_bell_board", label: "Fog Bell Lanyard", type: "flavor", x: 68, y: 35, icon: "bell", description: "Heavy braided rope tied to the bronze fog bell outside." },
          { id: "hs_boots", label: "Lined Deck Boots", type: "flavor", x: 80, y: 78, icon: "footwear", description: "Heavy flat-soled deck boots caked with black shale." }
        ]
      },
      {
        id: "garden",
        name: "Cliffside Slipway",
        subtitle: "Sea cliffs battered by hurricane surf",
        description: "Black rocks slick with kelp and timber rails leading down to the island's lone motor launch.",
        ambientTone: "Thunderous Atlantic breakers lashing granite cliffs",
        theme: "garden",
        hotspots: [
          { id: "hs_fabric", label: "Snagged Monogrammed Cloth", type: "clue", x: 48, y: 65, icon: "handkerchief", description: "Bloodstained silk neckcloth snagged on the rusty slipway winch." },
          { id: "hs_fountain", label: "Shale Gravel Track", type: "flavor", x: 75, y: 50, icon: "droplet", description: "Churned wet gravel beside the storm seawall." },
          { id: "hs_colonnade", label: "Granite Seawall", type: "flavor", x: 20, y: 40, icon: "columns", description: "Reinforced seawall shielding the boat slip from storm surges." }
        ]
      }
    ],
    suspectArchetypes: [
      {
        id: "partner",
        nameTemplate: "Gideon Sterling",
        role: "Salvage Syndicate Partner",
        age: 46,
        locationId: "living_room",
        footwearNote: "Size 11 waxed leather storm brogues",
        personality: "Hardened, evasive, domineering, desperate to hide a $500,000 bullion claim fraud.",
        traits: ["Hardened", "Dominant", "Secretive"],
        portraitSvg: "daniel"
      },
      {
        id: "daughter",
        nameTemplate: "Cordelia Vance",
        role: "Estranged Foster Daughter",
        age: 28,
        locationId: "entrance",
        footwearNote: "Size 6 narrow leather riding boots",
        personality: "Proud, fierce, haunted by family betrayal and bitter estate disputes.",
        traits: ["Fierce", "Proud", "Guarded"],
        portraitSvg: "sarah"
      },
      {
        id: "caretaker",
        nameTemplate: "Enoch Marsh",
        role: "Assistant Lightkeeper",
        age: 57,
        locationId: "kitchen",
        footwearNote: "Size 10 heavy flat-soled deck boots",
        personality: "Reclusive, anxious around federal inspectors, deeply protective of the island.",
        traits: ["Reclusive", "Superstitious", "Anxious"],
        portraitSvg: "michael"
      },
      {
        id: "secretary",
        nameTemplate: "Eleanor Drake",
        role: "Maritime Legal Inspector",
        age: 33,
        locationId: "study",
        footwearNote: "Size 7 rubber-heeled inspection oxfords",
        personality: "Cool, authoritative, forensic, carrying sworn federal depositions.",
        traits: ["Authoritative", "Methodical", "Cool"],
        portraitSvg: "victoria"
      }
    ]
  }
];

const RECENT_HISTORY: Array<{ settingId: string; killerId: string; motiveId: string }> = [];

function pickRandom<T>(arr: T[]): T {
  return arr[Math.floor(Math.random() * arr.length)];
}

function shuffle<T>(arr: T[]): T[] {
  const copy = [...arr];
  for (let i = copy.length - 1; i > 0; i--) {
    const j = Math.floor(Math.random() * (i + 1));
    [copy[i], copy[j]] = [copy[j], copy[i]];
  }
  return copy;
}

export function generateProceduralCase(
  preferredSettingId?: string,
  difficulty: "easy" | "medium" | "hard" = "medium"
): any {
  const diff = DIFFICULTY_CONFIG[difficulty] ? difficulty : "medium";
  let setting = SETTINGS_BLUEPRINTS[0];
  if (preferredSettingId && preferredSettingId !== "random") {
    setting = SETTINGS_BLUEPRINTS.find((s) => s.id === preferredSettingId) ?? SETTINGS_BLUEPRINTS[0];
  } else {
    const unseen = SETTINGS_BLUEPRINTS.filter(
      (s) => !RECENT_HISTORY.slice(-2).some((h) => h.settingId === s.id)
    );
    setting = pickRandom(unseen.length > 0 ? unseen : SETTINGS_BLUEPRINTS);
  }

  const victim = { ...pickRandom(setting.victimPool) };
  const suspectTemplates = shuffle(setting.suspectArchetypes.map((s) => ({ ...s })));
  const recentKillers = RECENT_HISTORY.slice(-2).map((h) => h.killerId);
  const possibleKillers = suspectTemplates.filter((s) => !recentKillers.includes(s.id));
  const killerSuspect = pickRandom(possibleKillers.length > 0 ? possibleKillers : suspectTemplates);
  const killerId = killerSuspect.id;

  const recentMotives = RECENT_HISTORY.slice(-2).map((h) => h.motiveId);
  const possibleMotives = MOTIVE_TEMPLATES.filter((m) => !recentMotives.includes(m.id));
  const motive = pickRandom(possibleMotives.length > 0 ? possibleMotives : MOTIVE_TEMPLATES);
  const motiveId = motive.id;

  RECENT_HISTORY.push({ settingId: setting.id, killerId, motiveId });
  if (RECENT_HISTORY.length > 8) RECENT_HISTORY.shift();

  const caseId = `case_${setting.id.slice(0, 4)}_${crypto.randomBytes(4).toString("hex")}_${Math.floor(Date.now() / 1000)}`;
  const murderTimeStr = victim.timeOfDeath || "10:22 PM";
  const discoveryTimeStr = victim.discoveredAt || "10:48 PM";
  const baseStressMod = diff === "hard" ? -5 : diff === "easy" ? 5 : 0;

  const suspectsDict: Record<string, any> = {};
  for (const sTemp of suspectTemplates) {
    const sid = sTemp.id;
    const isKiller = sid === killerId;
    let publicAlibi = "";
    let secret = "";
    let trueKnowledge = "";
    let contradictions: string[] = [];
    let stressBase = 30;

    if (isKiller) {
      publicAlibi = `I concluded my brief conversation with ${victim.name} before 9:50 PM and remained in the lounge reading until ${discoveryTimeStr}. I never returned to ${victim.scene}.`;
      secret = `${victim.name} uncovered indisputable evidence of my ${motive.label.toLowerCase()} and planned to summon federal investigators at sunrise.`;
      trueKnowledge = `At ${murderTimeStr}, I slipped back into ${victim.scene} to purge the safe. When ${victim.name} caught me, we struggled; I cut my wrist on shattered glass, dropped my monogrammed cloth escaping outside, and left damp footprints behind the desk.`;
      contradictions = [
        `Claims they never entered ${victim.scene} after 9:50 PM, yet footwear impressions matching ${sTemp.footwearNote} sit behind the desk.`,
        `Claims they remained indoors all evening, yet their monogrammed silk cloth with fresh blood was snagged along the exterior escape path.`,
        `Claims cordial dealings with ${victim.name}, yet the wall safe dossier proves ${motive.label.toLowerCase()}.`
      ];
      stressBase = Math.max(15, 35 + baseStressMod);
    } else if (sid === "daughter") {
      publicAlibi = `I retreated to my private wing before 9:30 PM and stayed on a long-distance telephone call until ${discoveryTimeStr}.`;
      secret = `I tore up a draft will during a furious row with ${victim.name} at 9:00 PM over unpaid debts.`;
      trueKnowledge = `I heard raised voices near ${victim.scene} around 10:15 PM while still on the telephone exchange.`;
      contradictions = [`Concealed the 9:00 PM argument with ${victim.name} over the torn codicil draft.`];
      stressBase = Math.max(20, 42 + baseStressMod);
    } else if (sid === "caretaker") {
      publicAlibi = `I was down in the service quarters inspecting the tripped floodlight breaker between 10:10 PM and ${discoveryTimeStr}.`;
      secret = `I served time for burglary twenty years ago and panicked that the constabulary would blame me automatically.`;
      trueKnowledge = `At 10:25 PM I saw a figure wearing dress footwear hurrying along the exterior path clutching a bleeding wrist.`;
      contradictions = [`Hid the sighting of a fleeing figure out of fear of police scrutiny.`];
      stressBase = Math.max(20, 46 + baseStressMod);
    } else if (sid === "secretary") {
      publicAlibi = `I was cataloguing confidential ledgers in the adjacent alcove from 9:40 PM until ${discoveryTimeStr}.`;
      secret = `I secretly compiled the audit exposing ${killerSuspect.nameTemplate}'s misconduct and placed it in ${victim.name}'s safe.`;
      trueKnowledge = `I knew ${victim.name} intended to confront ${killerSuspect.nameTemplate} tonight and overheard footsteps near ${victim.scene} at ${murderTimeStr}.`;
      contradictions = [`Withheld knowledge of the safe audit to protect ongoing legal testimony.`];
      stressBase = Math.max(10, 18 + baseStressMod);
    } else {
      publicAlibi = `I spent the entire hour between 9:45 PM and ${discoveryTimeStr} reviewing contracts in the parlor.`;
      secret = `I owed private speculative debts to ${victim.name} and feared public embarrassment.`;
      trueKnowledge = `I noticed ${killerSuspect.nameTemplate} slipping toward the exterior corridor shortly before ${murderTimeStr}.`;
      contradictions = [`Minimized private debt disputes with the victim.`];
      stressBase = Math.max(15, 28 + baseStressMod);
    }

    suspectsDict[sid] = {
      id: sid,
      name: sTemp.nameTemplate,
      role: sTemp.role,
      age: sTemp.age,
      locationId: sTemp.locationId,
      footwearNote: sTemp.footwearNote,
      personality: sTemp.personality,
      traits: sTemp.traits,
      publicAlibi,
      secret,
      trueKnowledge,
      isKiller,
      contradictions,
      stressBase,
      portraitSvg: sTemp.portraitSvg || sid,
      relationships: [] as string[]
    };
  }

  for (const [sid, s] of Object.entries(suspectsDict)) {
    const rels: string[] = [];
    for (const [otherId, other] of Object.entries(suspectsDict)) {
      if (otherId === sid) continue;
      if (otherId === "partner") rels.push(`Distrusts ${other.name}'s financial maneuvers around ${victim.name}.`);
      else if (otherId === "daughter") rels.push(`Witnessed ${other.name} arguing bitterly with ${victim.name} earlier tonight.`);
      else if (otherId === "caretaker") rels.push(`Knows ${other.name} guards their past quietly while patrolling the grounds.`);
      else if (otherId === "secretary") rels.push(`Wary of ${other.name}'s meticulous records of ${victim.name}'s confidential files.`);
    }
    s.relationships = rels;
  }

  const killer = suspectsDict[killerId];
  const killerInitials = killer.name.split(" ").slice(0, 2).map((p: string) => p[0]).join(".") + ".";
  const innocentDaughter = suspectsDict["daughter"] || Object.values(suspectsDict)[0];
  const innocentCaretaker = suspectsDict["caretaker"] || Object.values(suspectsDict)[1];

  const cluesDict: Record<string, any> = {
    timepiece: {
      id: "timepiece",
      name: "Shattered Pocket Timepiece",
      category: "Forensic",
      shortDesc: `Victim's timepiece fractured with balance wheel jammed at ${murderTimeStr}.`,
      detailedDesc: `Recovered from ${victim.name}'s grip in ${victim.scene}. The crystal shattered during a violent struggle, locking the hands at precisely ${murderTimeStr}.`,
      locationId: "study",
      relatedSuspectId: killerId,
      contradictsSuspectId: killerId,
      contradictionNote: `Establishes the exact moment of death (${murderTimeStr}), testing every alibi covering 10:10–10:35 PM.`,
      importance: "critical",
      iconType: "watch"
    },
    footprint: {
      id: "footprint",
      name: "Distinct Footwear Impression",
      category: "Forensic",
      shortDesc: `Damp shoe tread stamped behind the victim's desk (${killer.footwearNote.split(" ").slice(0, 2).join(" ")}...).`,
      detailedDesc: `A crisp damp impression behind the desk matching ${killer.footwearNote}. ${diff !== "hard" ? "Cross-reference the arrival register footwear entries." : "Tread geometry narrows it to bespoke evening dress footwear."}`,
      locationId: "study",
      relatedSuspectId: killerId,
      contradictsSuspectId: killerId,
      contradictionNote: `Directly disproves ${killer.name}'s sworn claim that they never entered ${victim.scene}.`,
      importance: "critical",
      iconType: "footprint"
    },
    escape_cloth: {
      id: "escape_cloth",
      name: `Bloodstained Cloth ('${killerInitials}')`,
      category: "Personal",
      shortDesc: `Monogrammed silk cloth caught along the escape path, initials '${killerInitials}'.`,
      detailedDesc: `Snagged along the escape route and stained with fresh arterial drops. Embroidered in crimson thread with the initials '${killerInitials}'.`,
      locationId: "garden",
      relatedSuspectId: killerId,
      contradictsSuspectId: killerId,
      contradictionNote: `Places ${killer.name} along the exterior escape route with a fresh bleeding wound.`,
      importance: "critical",
      iconType: "handkerchief"
    },
    safe_document: {
      id: "safe_document",
      name: "Confidential Safe Dossier",
      category: "Documentary",
      shortDesc: `Forced safe file documenting ${motive.label}.`,
      detailedDesc: `Recovered from the forced safe: signed transfer slips, an ultimatum dated tomorrow morning, and proof of ${motive.label.toLowerCase()} ${diff === "easy" ? `implicating ${killer.name}` : "signed by initials matching the disputed ledger"}.`,
      locationId: "study",
      relatedSuspectId: killerId,
      contradictsSuspectId: killerId,
      contradictionNote: `Exposes the decisive motive (${motive.label}) tied to ${killer.name}.`,
      importance: "critical",
      iconType: "folder"
    },
    torn_draft: {
      id: "torn_draft",
      name: "Torn Codicil Draft",
      category: "Documentary",
      shortDesc: `Shredded inheritance draft tied to ${innocentDaughter.name}'s earlier row.`,
      detailedDesc: `Crumpled legal pages discarded in the bin detailing a heated dispute between ${victim.name} and ${innocentDaughter.name} at 9:00 PM. Switchboard records confirm ${innocentDaughter.name} remained on a connected trunk call through ${murderTimeStr}.`,
      locationId: "living_room",
      relatedSuspectId: innocentDaughter.id,
      contradictsSuspectId: innocentDaughter.id,
      contradictionNote: `Explains ${innocentDaughter.name}'s hostility at 9:00 PM while her phone record clears her for ${murderTimeStr}.`,
      importance: "medium",
      iconType: "document"
    },
    service_log: {
      id: "service_log",
      name: "Maintenance & Watch Log",
      category: "Witness",
      shortDesc: `Ledger kept by ${innocentCaretaker.name} noting a 10:18 PM outage and fleeing figure.`,
      detailedDesc: `Handwritten entries by ${innocentCaretaker.name} recording an exterior breaker trip at 10:18 PM and spotting a silhouette wearing formal evening attire rushing away from ${victim.scene} clutching a wrapped wrist.`,
      locationId: "kitchen",
      relatedSuspectId: innocentCaretaker.id,
      contradictsSuspectId: innocentCaretaker.id,
      contradictionNote: `Corroborates ${innocentCaretaker.name}'s breaker check while placing a formally dressed killer outside at ${murderTimeStr}.`,
      importance: "high",
      iconType: "notebook"
    },
    arrival_register: {
      id: "arrival_register",
      name: "Arrival & Footwear Register",
      category: "Documentary",
      shortDesc: "Check-in ledger listing arrival times and footwear worn by every suspect tonight.",
      detailedDesc: "Foyer logbook recording tonight's guests and staff footwear inspections: " + Object.values(suspectsDict).map((s: any) => `${s.name} (${s.footwearNote})`).join("; ") + ".",
      locationId: "entrance",
      relatedSuspectId: killerId,
      importance: "high",
      iconType: "book"
    }
  };

  const locationsDict: Record<string, any> = {};
  const clueAssign: Record<string, Array<[string, string]>> = {
    entrance: [["hs_register", "arrival_register"]],
    living_room: [["hs_wastebasket", "torn_draft"]],
    study: [["hs_watch", "timepiece"], ["hs_footprint", "footprint"], ["hs_safe", "safe_document"]],
    kitchen: [["hs_log", "service_log"]],
    garden: [["hs_fabric", "escape_cloth"]]
  };

  for (const loc of setting.locations) {
    const hotspots = loc.hotspots.map((h) => ({ ...h }));
    const pairs = clueAssign[loc.id] || [];
    for (const [hsId, clueId] of pairs) {
      const target = hotspots.find((h) => h.id === hsId);
      if (target) (target as any).clueId = clueId;
    }
    locationsDict[loc.id] = {
      ...loc,
      hotspots
    };
  }

  const wrongAccusations: Record<string, string> = {};
  for (const [sid, s] of Object.entries(suspectsDict)) {
    if (sid !== killerId) {
      wrongAccusations[sid] = `You indicted ${s.name} (${s.role}). Under judicial review, their alibi held firm and physical forensics eliminated their footwear and movements. Meanwhile, ${killer.name} vanished before dawn.`;
    }
  }

  const timelineSteps = [
    { time: "9:00 PM", event: `${innocentDaughter.name} and ${victim.name} argue over the draft codicil before she retires to her quarters.` },
    { time: "9:45 PM", event: `${killer.name} learns ${victim.name} locked the ${motive.label.toLowerCase()} dossier in the safe for sunrise prosecutors.` },
    { time: "10:18 PM", event: `Exterior lighting breaker trips; ${innocentCaretaker.name} descends to inspect the service panel.` },
    { time: murderTimeStr, event: `${killer.name} confronts ${victim.name} in ${victim.scene}; the struggle shatters the timepiece and leaves a damp shoe impression.` },
    { time: "10:25 PM", event: `${killer.name} flees via the exterior route, snagging the '${killerInitials}' bloodstained silk cloth.` },
    { time: discoveryTimeStr, event: `${victim.name} is discovered dead; the estate is sealed until sunrise.` }
  ];

  const clueConnections = [
    `Shattered Timepiece (${murderTimeStr}) + Maintenance Log (10:18 PM outage) pinpoints the fatal window.`,
    `Footwear Impression + Arrival Register matches ${killer.footwearNote} worn exclusively by ${killer.name}.`,
    `Bloodstained Cloth ('${killerInitials}') confirms ${killer.name}'s panicked escape route.`,
    `Safe Dossier establishes ${motive.label} as ${killer.name}'s decisive motive.`
  ];

  return {
    case_id: caseId,
    difficulty: diff,
    story: {
      title: `The Last Alibi: ${setting.name}`,
      caseName: `The ${setting.name} Homicide`,
      caseId,
      date: setting.era,
      settingId: setting.id,
      difficulty: diff,
      weather: setting.weather,
      locationName: setting.locationName,
      victim,
      prologue: `${setting.weather}. At ${discoveryTimeStr} inside ${victim.scene} at ${setting.locationName}, ${victim.name} (${victim.age}, ${victim.occupation}) was found murdered. ${victim.cause} Four individuals remain trapped inside until dawn. One of them crafted a lethal alibi—and left forensic traces behind.`
    },
    suspects: suspectsDict,
    locations: locationsDict,
    clues: cluesDict,
    motives: MOTIVE_TEMPLATES,
    solution: {
      killerId,
      killerName: killer.name,
      killerPortrait: killer.portraitSvg,
      motiveId,
      motiveLabel: motive.label,
      smokingGunClueIds: ["footprint", "escape_cloth", "safe_document", "timepiece"],
      timeline: timelineSteps.map((t) => `[${t.time}] ${t.event}`).join(" "),
      timelineSteps,
      clueConnections,
      explanation: `${killer.name} (${killer.role}) murdered ${victim.name} at ${murderTimeStr} over ${motive.label.toLowerCase()}. The footwear impression matching ${killer.footwearNote}, the '${killerInitials}' bloodstained silk cloth on the escape route, and the forced safe dossier dismantle ${killer.name}'s fabricated alibi.`,
      confession: `"You don't understand what ${victim.name} was about to do! Everything I built would have burned to ashes by sunrise! I only meant to retrieve the papers from the safe... when they reached for the bell, I lost control!"`,
      wrongAccusations
    },
    generation_source: "procedural_engine",
    created_at: Date.now()
  };
}

export function getCooperationProfile(contradictionCount: number, stress: number) {
  if (contradictionCount >= 3) {
    return {
      cooperationLevel: "fracturing",
      cooperationLabel: "Hostile / Fracturing",
      defensivenessTier: "Critical",
      toneDirective:
        "Cornered, frayed, and erratic. Your credibility is shattered—you either snap defensively, scramble to rewrite your story, or slip crucial admissions."
    };
  }
  if (contradictionCount === 2) {
    return {
      cooperationLevel: "evasive",
      cooperationLabel: "Evasive",
      defensivenessTier: "High",
      toneDirective:
        "Sharp, adversarial, and uncooperative. Refuse to volunteer extra details, accuse the Detective of tunnel vision, and actively deflect blame onto others."
    };
  }
  if (contradictionCount === 1) {
    return {
      cooperationLevel: "cautious",
      cooperationLabel: "Guarded",
      defensivenessTier: "Moderate",
      toneDirective:
        "Wary, clipped, and protective. Challenge the Detective's interpretation and downplay the discrepancy as a harmless coincidence."
    };
  }
  if (stress >= 60) {
    return {
      cooperationLevel: "cautious",
      cooperationLabel: "Guarded",
      defensivenessTier: "Moderate",
      toneDirective:
        "Visibly tense despite no formal contradictions proven yet. Keep answers tight and measured."
    };
  }
  return {
    cooperationLevel: "cooperative",
    cooperationLabel: "Willing",
    defensivenessTier: "Low",
    toneDirective:
      "Composed and superficially cooperative. Answer routine questions smoothly to appear helpful and above suspicion."
  };
}

