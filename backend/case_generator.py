"""
Dynamic Murder Mystery Case Generator for The Last Alibi.
Supports AI-driven generation (xAI Grok) and deterministic procedural mystery generation
across multiple 1938 settings and difficulty levels (easy, medium, hard).
"""

import json
import logging
import random
import time
import uuid
from typing import Any, Dict, List, Optional

from game_data import DIFFICULTY_CONFIG

logger = logging.getLogger(__name__)

SETTINGS_BLUEPRINTS = [
    {
        "id": "vance_manor",
        "name": "Vance Manor",
        "era": "October 14, 1938",
        "locationName": "Vance Manor Estate, Briarwood Ridge",
        "weather": "Torrential autumn thunderstorm lashing leaded glass windows",
        "victimPool": [
            {
                "name": "Arthur Vance",
                "age": 62,
                "occupation": "Financial Magnate & Industrialist",
                "cause": "Blunt force trauma from a heavy bronze study statuette.",
                "scene": "The Ground-Floor Study",
                "timeOfDeath": "10:22 PM",
                "discoveredAt": "10:48 PM"
            },
            {
                "name": "Lord Alistair Ravenscroft",
                "age": 58,
                "occupation": "Railway Baron & Rare Antiquarian",
                "cause": "Acute potassium cyanide poisoning in a cut-crystal brandy snifter.",
                "scene": "The Mahogany Library",
                "timeOfDeath": "10:15 PM",
                "discoveredAt": "10:45 PM"
            }
        ],
        "locations": [
            {
                "id": "entrance",
                "name": "Grand Entrance Foyer",
                "subtitle": "Black-and-white marble hall",
                "description": "Chandeliers flicker dimly as rain beats against double oak doors. The guest arrival log rests on the mahogany credenza.",
                "ambientTone": "Echoing grandfather clock and distant thunder",
                "theme": "entrance",
                "hotspots": [
                    {"id": "hs_register", "label": "Guest Arrival Register", "type": "clue", "x": 28, "y": 64, "icon": "book", "description": "Leather-bound logbook recording arrival times, coats, and footwear notes."},
                    {"id": "hs_coat", "label": "Damp Raincoat Rack", "type": "flavor", "x": 74, "y": 46, "icon": "shirt", "description": "A tailored trench coat hanging near the vestibule, hems still dripping cold rainwater."},
                    {"id": "hs_clock", "label": "Grandfather Clock", "type": "flavor", "x": 51, "y": 30, "icon": "clock", "description": "Mahogany tall-case clock chiming the quarter hours steadily."}
                ]
            },
            {
                "id": "living_room",
                "name": "Drawing Room & Lounge",
                "subtitle": "Hearth fire and velvet armchairs",
                "description": "Shelves of leather volumes flank a stone fireplace. Cigar smoke lingers beside an abandoned crystal decanter.",
                "ambientTone": "Crackling embers and rain tapping French panes",
                "theme": "living_room",
                "hotspots": [
                    {"id": "hs_wastebasket", "label": "Brass Wastebasket", "type": "clue", "x": 66, "y": 72, "icon": "trash", "description": "Woven brass bin beside the writing table containing torn legal parchment."},
                    {"id": "hs_decanter", "label": "Crystal Brandy Decanter", "type": "flavor", "x": 36, "y": 52, "icon": "glass", "description": "Two crystal tumblers sit half-empty on a silver tray."},
                    {"id": "hs_hearth", "label": "Stone Fireplace", "type": "flavor", "x": 50, "y": 39, "icon": "flame", "description": "Warm embers glow beneath charred scraps of paper."}
                ]
            },
            {
                "id": "study",
                "name": "The Study (Crime Scene)",
                "subtitle": "Mahogany desk and tall windows",
                "description": "The victim's private sanctum. Rain lashes the terrace doors while the brass desk lamp casts sharp shadows across the crime scene.",
                "ambientTone": "Howling wind outside rattling terrace latches",
                "theme": "study",
                "hotspots": [
                    {"id": "hs_watch", "label": "Shattered Pocket Timepiece", "type": "clue", "x": 42, "y": 65, "icon": "watch", "description": "Victim's gold pocket watch with a fractured crystal and jammed balance wheel."},
                    {"id": "hs_footprint", "label": "Muddy Footwear Impression", "type": "clue", "x": 63, "y": 77, "icon": "footprint", "description": "Damp red-clay shoe impression stamped behind the oak writing desk."},
                    {"id": "hs_safe", "label": "Open Wall Safe", "type": "clue", "x": 78, "y": 35, "icon": "safe", "description": "Heavy steel safe concealed behind a tilted oil portrait, door swung ajar."},
                    {"id": "hs_terrace_door", "label": "Unlatched Terrace Doors", "type": "flavor", "x": 19, "y": 44, "icon": "door", "description": "French doors slightly ajar, allowing cold rain onto the Persian rug."}
                ]
            },
            {
                "id": "kitchen",
                "name": "Service Pantry & Kitchen",
                "subtitle": "Copper cookware and staff logbook",
                "description": "Cast-iron stoves and rows of copper skillets. The servant annunciator board sits above the service counter.",
                "ambientTone": "Hissing radiator steam and rain on courtyard stone",
                "theme": "kitchen",
                "hotspots": [
                    {"id": "hs_log", "label": "Caretaker's Maintenance Log", "type": "clue", "x": 33, "y": 58, "icon": "notebook", "description": "Handwritten estate duty ledger noting electrical outages and circuit checks."},
                    {"id": "hs_bell_board", "label": "Call Bell Annunciator", "type": "flavor", "x": 69, "y": 35, "icon": "bell", "description": "Antique brass indicator panel showing the study bell tripped earlier."},
                    {"id": "hs_boots", "label": "Rubber Mud Boots", "type": "flavor", "x": 80, "y": 78, "icon": "footwear", "description": "Heavy wide-tread rubber work boots drying near the hearth."}
                ]
            },
            {
                "id": "garden",
                "name": "Rose Garden Terrace",
                "subtitle": "Rain-slicked stone colonnade",
                "description": "Wet flagstones lead past overgrown rose trellises toward the dark manor drive. A tripped floodlight hangs dark above the arch.",
                "ambientTone": "Pouring rain and rustling wind through wet hedges",
                "theme": "garden",
                "hotspots": [
                    {"id": "hs_fabric", "label": "Snagged Silk Handkerchief", "type": "clue", "x": 49, "y": 64, "icon": "handkerchief", "description": "Fine monogrammed cloth caught on thorny rose stems along the garden escape path."},
                    {"id": "hs_fountain", "label": "Weeping Stone Fountain", "type": "flavor", "x": 75, "y": 49, "icon": "droplet", "description": "Rainwater ripples across the mossy stone basin."},
                    {"id": "hs_colonnade", "label": "West Colonnade Arch", "type": "flavor", "x": 21, "y": 41, "icon": "columns", "description": "Covered stone walkway connecting the study terrace to the front drive."}
                ]
            }
        ],
        "suspectArchetypes": [
            {
                "id": "partner",
                "nameTemplate": "Daniel Sterling",
                "role": "Senior Managing Partner",
                "age": 46,
                "locationId": "living_room",
                "footwearNote": "Size 11 Italian diamond-tread leather brogues",
                "personality": "Suave, calculating, impeccably tailored, masks high-stakes financial desperation behind aristocratic poise.",
                "traits": ["Calculating", "Suave", "Manipulative"],
                "portraitSvg": "daniel"
            },
            {
                "id": "daughter",
                "nameTemplate": "Sarah Vance",
                "role": "Estranged Heiress & Socialite",
                "age": 27,
                "locationId": "entrance",
                "footwearNote": "Size 6 satin evening pumps",
                "personality": "Sharp-tongued, proud, burdened by gambling debts and deep family resentment.",
                "traits": ["Defiant", "Volatile", "Guarded"],
                "portraitSvg": "sarah"
            },
            {
                "id": "caretaker",
                "nameTemplate": "Michael Hayes",
                "role": "Estate Groundskeeper",
                "age": 54,
                "locationId": "kitchen",
                "footwearNote": "Size 10 heavy corrugated rubber boots",
                "personality": "Weary, reclusive, terrified that an old burglary conviction will make him the easy scapegoat.",
                "traits": ["Anxious", "Observant", "Loyal"],
                "portraitSvg": "michael"
            },
            {
                "id": "secretary",
                "nameTemplate": "Victoria Cross",
                "role": "Executive Confidential Secretary",
                "age": 35,
                "locationId": "study",
                "footwearNote": "Size 7 low-heeled leather oxfords",
                "personality": "Analytical, composed, forensic-minded, tracks every ledger entry and appointment down to the minute.",
                "traits": ["Analytical", "Composure", "Meticulous"],
                "portraitSvg": "victoria"
            }
        ]
    },
    {
        "id": "orient_express",
        "name": "The Midnight Express",
        "era": "December 21, 1938",
        "locationName": "Sleeping Car No. 4, Trans-Alpine Express (Snowbound)",
        "weather": "Howling alpine blizzard trapping the luxury train inside an icy mountain pass",
        "victimPool": [
            {
                "name": "Viktor Krol",
                "age": 56,
                "occupation": "International Arms Financier & Art Collector",
                "cause": "Struck with a heavy brass locomotive valve wrench inside Stateroom 4B.",
                "scene": "Stateroom 4B",
                "timeOfDeath": "10:38 PM",
                "discoveredAt": "10:55 PM"
            },
            {
                "name": "Baroness Helena Von Lind",
                "age": 61,
                "occupation": "European Banking Heiress",
                "cause": "Lethal dose of concentrated belladonna slipped into vintage Tokaji wine.",
                "scene": "Private Dining Compartment",
                "timeOfDeath": "10:20 PM",
                "discoveredAt": "10:50 PM"
            }
        ],
        "locations": [
            {
                "id": "entrance",
                "name": "Vestibule & Ticket Desk",
                "subtitle": "Teak paneling and frosted carriage windows",
                "description": "Snow drafts seep around brass door seals while the conductor's manifest ledger rests beside the vestibule lamp.",
                "ambientTone": "Howling wind against steel carriage walls",
                "theme": "entrance",
                "hotspots": [
                    {"id": "hs_register", "label": "Conductor's Passenger Manifest", "type": "clue", "x": 30, "y": 60, "icon": "book", "description": "Stamped boarding visas, berth assignments, and baggage descriptions."},
                    {"id": "hs_coat", "label": "Fur-Lined Travelling Cloak", "type": "flavor", "x": 72, "y": 45, "icon": "shirt", "description": "Heavy mink cloak dusted with snow crystals near the vestibule."},
                    {"id": "hs_clock", "label": "Locomotive Chronometer", "type": "flavor", "x": 50, "y": 30, "icon": "clock", "description": "Brass Swiss chronometer bolted into the teak bulkhead."}
                ]
            },
            {
                "id": "living_room",
                "name": "The Dining Car",
                "subtitle": "Crystal glassware and abandoned tables",
                "description": "Linen tablecloths stained with red Bordeaux and silver flatware beneath art-deco wall sconces.",
                "ambientTone": "Clinking glassware and distant locomotive steam",
                "theme": "living_room",
                "hotspots": [
                    {"id": "hs_wastebasket", "label": "Ice Bucket & Waste Bin", "type": "clue", "x": 65, "y": 70, "icon": "trash", "description": "Torn passenger telegram slips and crumpled legal notices under the corner booth."},
                    {"id": "hs_decanter", "label": "Tokaji Wine Decanter", "type": "flavor", "x": 35, "y": 50, "icon": "glass", "description": "Half-empty crystal carafe beside a velvet dining chair."},
                    {"id": "hs_hearth", "label": "Cast-Iron Heating Stove", "type": "flavor", "x": 50, "y": 40, "icon": "flame", "description": "Coal carriage stove glowing dull orange against the alpine freeze."}
                ]
            },
            {
                "id": "study",
                "name": "Stateroom 4B (Crime Scene)",
                "subtitle": "The Victim's Private Cabin",
                "description": "Mahogany berths and silk draperies drawn tight beside an overturned mahogany writing table.",
                "ambientTone": "Draft whistling through ice-rimmed window seals",
                "theme": "study",
                "hotspots": [
                    {"id": "hs_watch", "label": "Shattered Wrist Chronometer", "type": "clue", "x": 42, "y": 66, "icon": "watch", "description": "Cartier wristwatch shattered against the brass berth corner."},
                    {"id": "hs_footprint", "label": "Soot & Snow Boot Print", "type": "clue", "x": 64, "y": 76, "icon": "footprint", "description": "Sharp soot-and-snow boot impression stamped onto the corridor carpet runner."},
                    {"id": "hs_safe", "label": "Drilled Trunk Lockbox", "type": "clue", "x": 78, "y": 38, "icon": "safe", "description": "Reinforced leather travel trunk with a pried brass clasp."},
                    {"id": "hs_terrace_door", "label": "Corridor Sliding Door", "type": "flavor", "x": 20, "y": 45, "icon": "door", "description": "Heavy compartment door with exterior latch left unbolted."}
                ]
            },
            {
                "id": "kitchen",
                "name": "Galley & Steward Office",
                "subtitle": "Narrow steel service corridor",
                "description": "Pantry lockers, telegraph batteries, and the head steward's requisition logbook.",
                "ambientTone": "Hissing steam pipes and telegraph clicks",
                "theme": "kitchen",
                "hotspots": [
                    {"id": "hs_log", "label": "Car Service Roster", "type": "clue", "x": 34, "y": 58, "icon": "notebook", "description": "Steward's log detailing corridor sightings and power breaker trips."},
                    {"id": "hs_bell_board", "label": "Berth Call Annunciator", "type": "flavor", "x": 68, "y": 35, "icon": "bell", "description": "Brass annunciator panel latched on Stateroom 4B."},
                    {"id": "hs_boots", "label": "Conductors' Galoshes", "type": "flavor", "x": 80, "y": 78, "icon": "footwear", "description": "Oversized rubber galoshes drying near the steam radiator."}
                ]
            },
            {
                "id": "garden",
                "name": "Rear Observation Deck",
                "subtitle": "Open-air icy observation rail",
                "description": "Iron railings crusted with ice, roaring mountain gales, and the red tail-lantern glowing in the snow.",
                "ambientTone": "Fierce alpine blizzard and screaming wind",
                "theme": "garden",
                "hotspots": [
                    {"id": "hs_fabric", "label": "Snagged Monogrammed Scarf", "type": "clue", "x": 48, "y": 64, "icon": "handkerchief", "description": "Fine embroidered silk cloth caught on the icy iron platform latch."},
                    {"id": "hs_fountain", "label": "Soot-Stained Snow Drift", "type": "flavor", "x": 75, "y": 50, "icon": "droplet", "description": "Disturbed snow mound beside the rear brake wheel."},
                    {"id": "hs_colonnade", "label": "Vestibule Iron Canopy", "type": "flavor", "x": 22, "y": 42, "icon": "columns", "description": "Frosted gangway canopy linking the rear sleeping cars."}
                ]
            }
        ],
        "suspectArchetypes": [
            {
                "id": "partner",
                "nameTemplate": "Julian Ross",
                "role": "Art Broker & Travelling Partner",
                "age": 44,
                "locationId": "living_room",
                "footwearNote": "Size 11 custom cordovan dress boots",
                "personality": "Smooth, cultured, multilingual, hides predatory financial ruin behind diplomatic charm.",
                "traits": ["Calculating", "Urbane", "Guarded"],
                "portraitSvg": "daniel"
            },
            {
                "id": "daughter",
                "nameTemplate": "Countess Claudia Vane",
                "role": "Disowned Niece & Ward",
                "age": 26,
                "locationId": "entrance",
                "footwearNote": "Size 6 fur-trimmed velvet boots",
                "personality": "Glamorous, high-strung, bitter over stolen family inheritances.",
                "traits": ["High-strung", "Bitter", "Proud"],
                "portraitSvg": "sarah"
            },
            {
                "id": "caretaker",
                "nameTemplate": "Felix Moreau",
                "role": "Sleeping Car Head Conductor",
                "age": 55,
                "locationId": "kitchen",
                "footwearNote": "Size 10 heavy wide-sole galoshes",
                "personality": "Gruff, weary, anxious about police digging into old smuggling rumors.",
                "traits": ["Weary", "Gruff", "Defensive"],
                "portraitSvg": "michael"
            },
            {
                "id": "secretary",
                "nameTemplate": "Dr. Beatrice Linwood",
                "role": "Private Physician & Secretary",
                "age": 34,
                "locationId": "study",
                "footwearNote": "Size 7 rubber-soled clinic shoes",
                "personality": "Sharp-eyed, clinical, notices subtle chemical traces and nervous tells.",
                "traits": ["Clinical", "Observant", "Unsentimental"],
                "portraitSvg": "victoria"
            }
        ]
    },
    {
        "id": "biltmore_penthouse",
        "name": "The Grand Biltmore Penthouse",
        "era": "November 18, 1938",
        "locationName": "Penthouse Suite 32, Grand Biltmore Hotel, Manhattan",
        "weather": "Dense November harbor fog blanketing Manhattan rooftops",
        "victimPool": [
            {
                "name": "Cornelius Sterling",
                "age": 64,
                "occupation": "Wall Street Speculator & Theatre Magnate",
                "cause": "Blunt force blow from a solid brass Art Deco award statuette.",
                "scene": "Penthouse Private Library",
                "timeOfDeath": "10:14 PM",
                "discoveredAt": "10:42 PM"
            },
            {
                "name": "Maxwell Vance",
                "age": 55,
                "occupation": "Newspaper Syndicate Owner",
                "cause": "Carbon monoxide & barbiturate overdose staged beside an unlatched terrace window.",
                "scene": "Executive Penthouse Office",
                "timeOfDeath": "10:25 PM",
                "discoveredAt": "10:52 PM"
            }
        ],
        "locations": [
            {
                "id": "entrance",
                "name": "Private Elevator Lobby",
                "subtitle": "Art Deco brass doors and marble floor",
                "description": "Gilded elevator grilles open onto black marble tiles. The concierge key register sits by the house telephone.",
                "ambientTone": "Distant Manhattan traffic horns through thick fog",
                "theme": "entrance",
                "hotspots": [
                    {"id": "hs_register", "label": "Penthouse Lift Register", "type": "clue", "x": 28, "y": 62, "icon": "book", "description": "Elevator attendant log recording private suite arrivals and attire."},
                    {"id": "hs_coat", "label": "Cashmere Overcoat", "type": "flavor", "x": 74, "y": 46, "icon": "shirt", "description": "Evening coat damp with harbor mist beside the brass umbrella stand."},
                    {"id": "hs_clock", "label": "Art Deco Sunburst Clock", "type": "flavor", "x": 50, "y": 32, "icon": "clock", "description": "Chrome and onyx mantle clock above the elevator alcove."}
                ]
            },
            {
                "id": "living_room",
                "name": "The Skyline Salon",
                "subtitle": "Grand piano and velvet cocktail bar",
                "description": "Floor-to-ceiling windows peer into glowing yellow mist above Central Park.",
                "ambientTone": "Muted saxophone drift from the street 32 floors below",
                "theme": "living_room",
                "hotspots": [
                    {"id": "hs_wastebasket", "label": "Chrome Ice & Waste Bin", "type": "clue", "x": 66, "y": 72, "icon": "trash", "description": "Torn theatrical contract and legal draft shredded beneath ice tongs."},
                    {"id": "hs_decanter", "label": "Rye Whiskey Service", "type": "flavor", "x": 35, "y": 50, "icon": "glass", "description": "Crystal rocks glasses beside a tarnished cocktail shaker."},
                    {"id": "hs_hearth", "label": "Marble Gas Hearth", "type": "flavor", "x": 50, "y": 40, "icon": "flame", "description": "Low blue flames dancing behind brass fire screens."}
                ]
            },
            {
                "id": "study",
                "name": "Penthouse Library (Crime Scene)",
                "subtitle": "Floor-to-ceiling mahogany shelving",
                "description": "Ticker-tape coils spill across a dark walnut desk. The victim lies beside an overturned leather swivel chair.",
                "ambientTone": "Wind whistling along 32nd-floor window ledges",
                "theme": "study",
                "hotspots": [
                    {"id": "hs_watch", "label": "Cracked Gold Wristwatch", "type": "clue", "x": 43, "y": 66, "icon": "watch", "description": "Engraved gold dress watch shattered upon impact with the walnut desk."},
                    {"id": "hs_footprint", "label": "Damp Terrace Shoe Track", "type": "clue", "x": 64, "y": 76, "icon": "footprint", "description": "Wet rooftop soot and planter clay shoe impression behind the chair."},
                    {"id": "hs_safe", "label": "Hidden Ticker Wall Safe", "type": "clue", "x": 78, "y": 36, "icon": "safe", "description": "Wall safe concealed behind a Broadway playbill frame, combination dialed open."},
                    {"id": "hs_terrace_door", "label": "Skyline Balcony Door", "type": "flavor", "x": 20, "y": 45, "icon": "door", "description": "Steel casement door hanging unlatched above the fire escape."}
                ]
            },
            {
                "id": "kitchen",
                "name": "Service Pantry & Dumbwaiter",
                "subtitle": "Tiled staff corridor",
                "description": "Silver chafing dishes, room-service dockets, and the private dumbwaiter shaft.",
                "ambientTone": "Rattling elevator cables and steam pipes",
                "theme": "kitchen",
                "hotspots": [
                    {"id": "hs_log", "label": "Room Service Ledger", "type": "clue", "x": 32, "y": 60, "icon": "notebook", "description": "Stamped service docket noting corridor activity and breaker reset."},
                    {"id": "hs_bell_board", "label": "Dumbwaiter Bell Panel", "type": "flavor", "x": 68, "y": 35, "icon": "bell", "description": "Vintage annunciator connecting directly to the service pantry."},
                    {"id": "hs_boots", "label": "Porter's Rubber Shoes", "type": "flavor", "x": 80, "y": 78, "icon": "footwear", "description": "Soft rubber-soled staff shoes near the fire exit."}
                ]
            },
            {
                "id": "garden",
                "name": "The Skyline Terrace",
                "subtitle": "32nd-floor balcony overlooking Central Park",
                "description": "Chrome railings, wet planter boxes, and fog swirling four hundred feet above Fifth Avenue.",
                "ambientTone": "High-altitude wind and distant harbor foghorns",
                "theme": "garden",
                "hotspots": [
                    {"id": "hs_fabric", "label": "Snagged Silk Handkerchief", "type": "clue", "x": 48, "y": 64, "icon": "handkerchief", "description": "Blood-spotted monogrammed handkerchief snagged on the fire escape rung."},
                    {"id": "hs_fountain", "label": "Planter Soil Tracks", "type": "flavor", "x": 75, "y": 50, "icon": "droplet", "description": "Disturbed wet potting soil beside the terrace parapet."},
                    {"id": "hs_colonnade", "label": "Terrace Stone Pergola", "type": "flavor", "x": 20, "y": 40, "icon": "columns", "description": "Sheltered stone arcade facing south into the Manhattan fog."}
                ]
            }
        ],
        "suspectArchetypes": [
            {
                "id": "partner",
                "nameTemplate": "Harrison Vance",
                "role": "Lead Syndicate Broker",
                "age": 45,
                "locationId": "living_room",
                "footwearNote": "Size 11 bespoke wingtip oxfords",
                "personality": "Ruthless, charismatic, hides an $800,000 margin-call collapse behind a tailored tuxedo.",
                "traits": ["Ruthless", "Polished", "Predatory"],
                "portraitSvg": "daniel"
            },
            {
                "id": "daughter",
                "nameTemplate": "Evelyn Vance",
                "role": "Broadway Starlet & Ward",
                "age": 25,
                "locationId": "entrance",
                "footwearNote": "Size 6 silver evening heels",
                "personality": "Volatile, sharp-witted, guarding scandalous letters that could end her stage career.",
                "traits": ["Volatile", "Dramatic", "Vulnerable"],
                "portraitSvg": "sarah"
            },
            {
                "id": "caretaker",
                "nameTemplate": "Arthur Finch",
                "role": "Private Penthouse Valet",
                "age": 60,
                "locationId": "kitchen",
                "footwearNote": "Size 10 soft crepe-soled service shoes",
                "personality": "Discreet, timid, hides an old Chicago embezzlement arrest.",
                "traits": ["Discreet", "Timid", "Observant"],
                "portraitSvg": "michael"
            },
            {
                "id": "secretary",
                "nameTemplate": "Madeline Kane",
                "role": "Confidential Auditor",
                "age": 32,
                "locationId": "study",
                "footwearNote": "Size 7 sensible walking pumps",
                "personality": "Methodical, stoic, guards accounting ledgers that expose corporate fraud.",
                "traits": ["Methodical", "Incorruptible", "Stoic"],
                "portraitSvg": "victoria"
            }
        ]
    },
    {
        "id": "blackwood_island",
        "name": "Blackwood Island Lighthouse",
        "era": "September 29, 1938",
        "locationName": "Keeper's Lodge, Blackwood Island, Coast of Maine",
        "weather": "North Atlantic hurricane tearing at sea cliffs and severing telegraph lines",
        "victimPool": [
            {
                "name": "Captain Thaddeus Vance",
                "age": 66,
                "occupation": "Retired Shipping Captain & Salvage Baron",
                "cause": "Blunt trauma to the temple from a heavy brass ship's sextant.",
                "scene": "Navigation Parlor",
                "timeOfDeath": "10:28 PM",
                "discoveredAt": "10:52 PM"
            },
            {
                "name": "Dr. Silas Montgomery",
                "age": 59,
                "occupation": "Marine Biologist & Salvage Financier",
                "cause": "Concentrated tetrodotoxin slipped into a pewter mug of chicory coffee.",
                "scene": "Boathouse Study",
                "timeOfDeath": "10:20 PM",
                "discoveredAt": "10:48 PM"
            }
        ],
        "locations": [
            {
                "id": "entrance",
                "name": "Lighthouse Tower Base",
                "subtitle": "Spiral iron stairs and storm doors",
                "description": "Granite walls weeping seawater, oilskins hanging from iron pegs, and the watch log resting by the lantern bench.",
                "ambientTone": "Deafening hurricane gale and crashing surf",
                "theme": "entrance",
                "hotspots": [
                    {"id": "hs_register", "label": "Keepers' Watch Register", "type": "clue", "x": 28, "y": 62, "icon": "book", "description": "Salt-stained watch log recording arrivals, gear, and harbor moorings."},
                    {"id": "hs_coat", "label": "Dripping Oilskin Slicker", "type": "flavor", "x": 74, "y": 48, "icon": "shirt", "description": "Yellow waterproof slicker pooling brine onto flagstones."},
                    {"id": "hs_clock", "label": "Brass Marine Barometer", "type": "flavor", "x": 50, "y": 35, "icon": "clock", "description": "Ship's barometer plunged to 28.4 inches of mercury."}
                ]
            },
            {
                "id": "living_room",
                "name": "The Hearth Parlor",
                "subtitle": "Whale-oil lamps and driftwood fire",
                "description": "Rough-hewn beams, model ships in glass cases, and driftwood flames spitting blue salt sparks.",
                "ambientTone": "Crackling driftwood and rattling storm shutters",
                "theme": "living_room",
                "hotspots": [
                    {"id": "hs_wastebasket", "label": "Iron Kindling Bin", "type": "clue", "x": 65, "y": 72, "icon": "trash", "description": "Charred fragments of an altered inheritance codicil tossed among kindling."},
                    {"id": "hs_decanter", "label": "Dark Rum Jug", "type": "flavor", "x": 35, "y": 52, "icon": "glass", "description": "Stoneware jug of Jamaica rum beside two pewter mugs."},
                    {"id": "hs_hearth", "label": "Granite Hearth", "type": "flavor", "x": 50, "y": 40, "icon": "flame", "description": "Blazing fire casting deep shadows across harpoon racks."}
                ]
            },
            {
                "id": "study",
                "name": "Navigation Room (Crime Scene)",
                "subtitle": "Sea charts and brass sextants",
                "description": "Nautical charts cover the oak drafting table where the victim collapsed beside a shattered casement window.",
                "ambientTone": "Gale screaming through shattered window glass",
                "theme": "study",
                "hotspots": [
                    {"id": "hs_watch", "label": "Cracked Marine Chronometer", "type": "clue", "x": 44, "y": 68, "icon": "watch", "description": "Silver navigation timepiece fractured against the iron desk mount."},
                    {"id": "hs_footprint", "label": "Granite Salt Boot Print", "type": "clue", "x": 62, "y": 74, "icon": "footprint", "description": "Wet coastal shale and salt shoe impression behind the drafting table."},
                    {"id": "hs_safe", "label": "Picked Ship's Strongbox", "type": "clue", "x": 78, "y": 36, "icon": "safe", "description": "Iron strongbox with its brass deadbolt forced open."},
                    {"id": "hs_terrace_door", "label": "Cliffside Casement Window", "type": "flavor", "x": 18, "y": 45, "icon": "door", "description": "Storm casement pushed outward toward the cliff path."}
                ]
            },
            {
                "id": "kitchen",
                "name": "Galley & Radio Shack",
                "subtitle": "Shortwave transmitter and rations",
                "description": "Shelves of kerosene tins and an emergency shortwave radio crackling beside the keeper's logbook.",
                "ambientTone": "Radio static and howling chimney flue",
                "theme": "kitchen",
                "hotspots": [
                    {"id": "hs_log", "label": "Radio & Duty Dispatch", "type": "clue", "x": 32, "y": 60, "icon": "notebook", "description": "Log entry recording a generator trip and a figure rushing toward the slipway."},
                    {"id": "hs_bell_board", "label": "Fog Bell Lanyard", "type": "flavor", "x": 68, "y": 35, "icon": "bell", "description": "Heavy braided rope tied to the bronze fog bell outside."},
                    {"id": "hs_boots", "label": "Lined Deck Boots", "type": "flavor", "x": 80, "y": 78, "icon": "footwear", "description": "Heavy flat-soled deck boots caked with black shale."}
                ]
            },
            {
                "id": "garden",
                "name": "Cliffside Slipway",
                "subtitle": "Sea cliffs battered by hurricane surf",
                "description": "Black rocks slick with kelp and timber rails leading down to the island's lone motor launch.",
                "ambientTone": "Thunderous Atlantic breakers lashing granite cliffs",
                "theme": "garden",
                "hotspots": [
                    {"id": "hs_fabric", "label": "Snagged Monogrammed Cloth", "type": "clue", "x": 48, "y": 65, "icon": "handkerchief", "description": "Bloodstained silk neckcloth snagged on the rusty slipway winch."},
                    {"id": "hs_fountain", "label": "Shale Gravel Track", "type": "flavor", "x": 75, "y": 50, "icon": "droplet", "description": "Churned wet gravel beside the storm seawall."},
                    {"id": "hs_colonnade", "label": "Granite Seawall", "type": "flavor", "x": 20, "y": 40, "icon": "columns", "description": "Reinforced seawall shielding the boat slip from storm surges."}
                ]
            }
        ],
        "suspectArchetypes": [
            {
                "id": "partner",
                "nameTemplate": "Gideon Sterling",
                "role": "Salvage Syndicate Partner",
                "age": 46,
                "locationId": "living_room",
                "footwearNote": "Size 11 waxed leather storm brogues",
                "personality": "Hardened, evasive, domineering, desperate to hide a $500,000 bullion claim fraud.",
                "traits": ["Hardened", "Dominant", "Secretive"],
                "portraitSvg": "daniel"
            },
            {
                "id": "daughter",
                "nameTemplate": "Cordelia Vance",
                "role": "Estranged Foster Daughter",
                "age": 28,
                "locationId": "entrance",
                "footwearNote": "Size 6 narrow leather riding boots",
                "personality": "Proud, fierce, haunted by family betrayal and bitter estate disputes.",
                "traits": ["Fierce", "Proud", "Guarded"],
                "portraitSvg": "sarah"
            },
            {
                "id": "caretaker",
                "nameTemplate": "Enoch Marsh",
                "role": "Assistant Lightkeeper",
                "age": 57,
                "locationId": "kitchen",
                "footwearNote": "Size 10 heavy flat-soled deck boots",
                "personality": "Reclusive, anxious around federal inspectors, deeply protective of the island.",
                "traits": ["Reclusive", "Superstitious", "Anxious"],
                "portraitSvg": "michael"
            },
            {
                "id": "secretary",
                "nameTemplate": "Eleanor Drake",
                "role": "Maritime Legal Inspector",
                "age": 33,
                "locationId": "study",
                "footwearNote": "Size 7 rubber-heeled inspection oxfords",
                "personality": "Cool, authoritative, forensic, carrying sworn federal depositions.",
                "traits": ["Authoritative", "Methodical", "Cool"],
                "portraitSvg": "victoria"
            }
        ]
    }
]

MOTIVE_TEMPLATES = [
    {
        "id": "embezzlement",
        "label": "Financial Embezzlement & Imminent Exposure",
        "desc": "To destroy proof of systemic fraud before federal prosecutors receive the audit at dawn."
    },
    {
        "id": "inheritance",
        "label": "Disinheritance & Altered Will Dispute",
        "desc": "In desperation after learning the victim finalized a secret legal draft cutting them out completely."
    },
    {
        "id": "blackmail",
        "label": "Silencing a Merciless Blackmailer",
        "desc": "To permanently stop the victim from publishing ruinous letters and criminal dossiers."
    },
    {
        "id": "theft",
        "label": "Theft of Invaluable Assets or Patents",
        "desc": "To seize exclusive control over bearer bonds, rare antiquities, or industrial claims."
    }
]


class CaseHistoryTracker:
    def __init__(self, max_history: int = 8):
        self.history: List[Dict[str, Any]] = []
        self.max_history = max_history

    def record_case(self, setting_id: str, killer_id: str, motive_id: str, victim_name: str):
        self.history.append({
            "setting_id": setting_id,
            "killer_id": killer_id,
            "motive_id": motive_id,
            "victim_name": victim_name,
            "timestamp": time.time()
        })
        if len(self.history) > self.max_history:
            self.history.pop(0)


HISTORY_TRACKER = CaseHistoryTracker()


def _build_relationships(suspects_dict: Dict[str, Any], victim_name: str) -> None:
    sids = list(suspects_dict.keys())
    for sid, s in suspects_dict.items():
        rels = []
        for other_id in sids:
            if other_id == sid:
                continue
            other = suspects_dict[other_id]
            if other_id == "partner":
                rels.append(f"Distrusts {other['name']}'s slick financial maneuvers around {victim_name}.")
            elif other_id == "daughter":
                rels.append(f"Witnessed {other['name']} arguing bitterly with {victim_name} earlier this evening.")
            elif other_id == "caretaker":
                rels.append(f"Knows {other['name']} keeps quiet about their past and patrols the grounds after dusk.")
            elif other_id == "secretary":
                rels.append(f"Respects—or fears—{other['name']}'s razor-sharp records of {victim_name}'s affairs.")
        s["relationships"] = rels


def generate_procedural_case(
    preferred_setting_id: Optional[str] = None,
    difficulty: str = "medium"
) -> Dict[str, Any]:
    diff = difficulty if difficulty in DIFFICULTY_CONFIG else "medium"
    available_settings = SETTINGS_BLUEPRINTS[:]
    if preferred_setting_id and preferred_setting_id != "random":
        found_bp = next((s for s in available_settings if s["id"] == preferred_setting_id), None)
        if found_bp is not None:
            setting = found_bp
        else:
            from ai.prompt_builder import EXTENDED_SETTINGS
            ext = next((e for e in EXTENDED_SETTINGS if e["id"] == preferred_setting_id), None)
            base_bp = random.choice(available_settings)
            if ext:
                setting = dict(base_bp)
                setting["id"] = ext["id"]
                setting["name"] = ext["name"]
                setting["era"] = ext["era"]
                setting["locationName"] = ext["locationName"]
                setting["weather"] = ext["weather"]
            else:
                setting = available_settings[0]
    else:
        unseen = [
            s for s in available_settings
            if not any(h["setting_id"] == s["id"] for h in HISTORY_TRACKER.history[-2:])
        ]
        setting = random.choice(unseen) if unseen else random.choice(available_settings)

    victim = dict(random.choice(setting["victimPool"]))
    suspect_templates = [dict(s) for s in setting["suspectArchetypes"]]
    random.shuffle(suspect_templates)

    recent_killers = [h["killer_id"] for h in HISTORY_TRACKER.history[-2:]]
    possible_killers = [s for s in suspect_templates if s["id"] not in recent_killers]
    killer_suspect = random.choice(possible_killers) if possible_killers else random.choice(suspect_templates)
    killer_id = killer_suspect["id"]

    recent_motives = [h["motive_id"] for h in HISTORY_TRACKER.history[-2:]]
    possible_motives = [m for m in MOTIVE_TEMPLATES if m["id"] not in recent_motives]
    motive = random.choice(possible_motives) if possible_motives else random.choice(MOTIVE_TEMPLATES)
    motive_id = motive["id"]

    HISTORY_TRACKER.record_case(setting["id"], killer_id, motive_id, victim["name"])
    case_id = f"case_{setting['id'][:4]}_{uuid.uuid4().hex[:8]}_{int(time.time())}"

    murder_time_str = victim.get("timeOfDeath", "10:22 PM")
    discovery_time_str = victim.get("discoveredAt", "10:48 PM")
    base_stress_mod = -5 if diff == "hard" else (5 if diff == "easy" else 0)

    suspects_dict: Dict[str, Any] = {}
    for s_temp in suspect_templates:
        sid = s_temp["id"]
        is_killer = (sid == killer_id)
        if is_killer:
            public_alibi = (
                f"I concluded my brief conversation with {victim['name']} before 9:50 PM and remained in the "
                f"lounge reading until {discovery_time_str}. I never returned to {victim['scene']}."
            )
            secret = (
                f"{victim['name']} uncovered indisputable evidence of my {motive['label'].lower()} and planned "
                f"to summon federal investigators at sunrise."
            )
            true_knowledge = (
                f"At {murder_time_str}, I slipped back into {victim['scene']} to purge the safe. When {victim['name']} "
                f"caught me, we struggled; I cut my wrist on shattered glass, dropped my monogrammed cloth escaping "
                f"outside, and left damp footprints behind the desk."
            )
            contradictions = [
                f"Claims they never entered {victim['scene']} after 9:50 PM, yet footwear impressions matching {s_temp['footwearNote']} sit behind the desk.",
                "Claims they remained indoors all evening, yet their monogrammed silk cloth with fresh blood was snagged along the exterior escape path.",
                f"Claims cordial dealings with {victim['name']}, yet the wall safe dossier proves {motive['label'].lower()}."
            ]
            stress_base = max(15, 35 + base_stress_mod)
        else:
            if sid == "daughter":
                public_alibi = f"I retreated to my private wing before 9:30 PM and stayed on a long-distance telephone call until {discovery_time_str}."
                secret = f"I tore up a draft will during a furious row with {victim['name']} at 9:00 PM over unpaid debts."
                true_knowledge = f"I heard raised voices near {victim['scene']} around 10:15 PM while still on the telephone exchange."
                contradictions = [f"Concealed the 9:00 PM argument with {victim['name']} over the torn codicil draft."]
                stress_base = max(20, 42 + base_stress_mod)
            elif sid == "caretaker":
                public_alibi = f"I was down in the service quarters inspecting the tripped floodlight breaker between 10:10 PM and {discovery_time_str}."
                secret = "I served time for burglary twenty years ago and panicked that the constabulary would blame me automatically."
                true_knowledge = f"At 10:25 PM I saw a figure wearing {killer_suspect['footwearNote'].split(' ')[-1]} hurrying along the exterior path clutching a bleeding wrist."
                contradictions = ["Hid the sighting of a fleeing figure out of fear of police scrutiny."]
                stress_base = max(20, 46 + base_stress_mod)
            elif sid == "secretary":
                public_alibi = f"I was cataloguing confidential ledgers in the adjacent alcove from 9:40 PM until {discovery_time_str}."
                secret = f"I secretly compiled the audit exposing {killer_suspect['nameTemplate']}'s misconduct and placed it in {victim['name']}'s safe."
                true_knowledge = f"I knew {victim['name']} intended to confront {killer_suspect['nameTemplate']} tonight and overheard footsteps near {victim['scene']} at {murder_time_str}."
                contradictions = ["Withheld knowledge of the safe audit to protect ongoing legal testimony."]
                stress_base = max(10, 18 + base_stress_mod)
            else:
                public_alibi = f"I spent the entire hour between 9:45 PM and {discovery_time_str} reviewing contracts in the parlor."
                secret = f"I owed private speculative debts to {victim['name']} and feared public embarrassment."
                true_knowledge = f"I noticed {killer_suspect['nameTemplate']} slipping toward the exterior corridor shortly before {murder_time_str}."
                contradictions = ["Minimized private debt disputes with the victim."]
                stress_base = max(15, 28 + base_stress_mod)

        suspects_dict[sid] = {
            "id": sid,
            "name": s_temp["nameTemplate"],
            "role": s_temp["role"],
            "age": s_temp["age"],
            "locationId": s_temp["locationId"],
            "footwearNote": s_temp["footwearNote"],
            "personality": s_temp["personality"],
            "traits": s_temp["traits"],
            "publicAlibi": public_alibi,
            "secret": secret,
            "trueKnowledge": true_knowledge,
            "isKiller": is_killer,
            "contradictions": contradictions,
            "stressBase": stress_base,
            "portraitSvg": s_temp.get("portraitSvg", sid)
        }

    _build_relationships(suspects_dict, victim["name"])

    killer = suspects_dict[killer_id]
    killer_initials = ".".join([part[0] for part in killer["name"].split()[:2]]) + "."
    innocent_daughter = suspects_dict.get("daughter", list(suspects_dict.values())[0])
    innocent_caretaker = suspects_dict.get("caretaker", list(suspects_dict.values())[1])

    # Difficulty-aware forensic descriptions (never straight-up reveal the killer on Medium/Hard)
    footprint_detail = (
        f"A crisp damp impression behind the desk matching {killer['footwearNote']}. "
        f"{'Cross-reference the arrival register footwear entries.' if diff != 'hard' else 'Tread geometry narrows it to bespoke evening dress footwear.'}"
    )
    cloth_detail = (
        f"Snagged along the escape route and stained with fresh arterial drops. Embroidered in crimson thread with the initials '{killer_initials}'."
    )
    safe_detail = (
        f"Recovered from the forced safe: signed transfer slips, an ultimatum dated tomorrow morning, and proof of {motive['label'].lower()} "
        f"{'implicating ' + killer['name'] if diff == 'easy' else 'signed by initials matching the embezzlement ledger'}."
    )

    clues_dict = {
        "timepiece": {
            "id": "timepiece",
            "name": "Shattered Pocket Timepiece",
            "category": "Forensic",
            "shortDesc": f"Victim's timepiece fractured with balance wheel jammed at {murder_time_str}.",
            "detailedDesc": (
                f"Recovered from {victim['name']}'s grip in {victim['scene']}. The crystal shattered during a violent struggle, "
                f"locking the hands at precisely {murder_time_str}."
            ),
            "locationId": "study",
            "relatedSuspectId": killer_id,
            "contradictsSuspectId": killer_id,
            "contradictionNote": f"Establishes the exact moment of death ({murder_time_str}), testing every alibi covering 10:10–10:35 PM.",
            "importance": "critical",
            "iconType": "watch"
        },
        "footprint": {
            "id": "footprint",
            "name": "Distinct Footwear Impression",
            "category": "Forensic",
            "shortDesc": f"Damp shoe tread stamped behind the victim's desk ({' '.join(killer['footwearNote'].split(' ')[:2])}...).",
            "detailedDesc": footprint_detail,
            "locationId": "study",
            "relatedSuspectId": killer_id,
            "contradictsSuspectId": killer_id,
            "contradictionNote": f"Directly disproves {killer['name']}'s sworn claim that they never entered {victim['scene']}.",
            "importance": "critical",
            "iconType": "footprint"
        },
        "escape_cloth": {
            "id": "escape_cloth",
            "name": f"Bloodstained Cloth ('{killer_initials}')",
            "category": "Personal",
            "shortDesc": f"Monogrammed silk cloth caught along the escape path, initials '{killer_initials}'.",
            "detailedDesc": cloth_detail,
            "locationId": "garden",
            "relatedSuspectId": killer_id,
            "contradictsSuspectId": killer_id,
            "contradictionNote": f"Places {killer['name']} along the exterior escape route with a fresh bleeding wound.",
            "importance": "critical",
            "iconType": "handkerchief"
        },
        "safe_document": {
            "id": "safe_document",
            "name": "Confidential Safe Dossier",
            "category": "Documentary",
            "shortDesc": f"Forced safe file documenting {motive['label']}.",
            "detailedDesc": safe_detail,
            "locationId": "study",
            "relatedSuspectId": killer_id,
            "contradictsSuspectId": killer_id,
            "contradictionNote": f"Exposes the decisive motive ({motive['label']}) tied to {killer['name']}.",
            "importance": "critical",
            "iconType": "folder"
        },
        "torn_draft": {
            "id": "torn_draft",
            "name": "Torn Codicil Draft",
            "category": "Documentary",
            "shortDesc": f"Shredded inheritance draft tied to {innocent_daughter['name']}'s earlier row.",
            "detailedDesc": (
                f"Crumpled legal pages discarded in the bin detailing a heated dispute between {victim['name']} and {innocent_daughter['name']} at 9:00 PM. "
                f"However, switchboard records confirm {innocent_daughter['name']} remained on a connected trunk call through {murder_time_str}."
            ),
            "locationId": "living_room",
            "relatedSuspectId": innocent_daughter["id"],
            "contradictsSuspectId": innocent_daughter["id"],
            "contradictionNote": f"Explains {innocent_daughter['name']}'s hostility at 9:00 PM while her phone record clears her for {murder_time_str}.",
            "importance": "medium",
            "iconType": "document"
        },
        "service_log": {
            "id": "service_log",
            "name": "Maintenance & Watch Log",
            "category": "Witness",
            "shortDesc": f"Ledger kept by {innocent_caretaker['name']} noting a 10:18 PM outage and fleeing figure.",
            "detailedDesc": (
                f"Handwritten entries by {innocent_caretaker['name']} recording an exterior breaker trip at 10:18 PM "
                f"and spotting a silhouette wearing formal evening attire rushing away from {victim['scene']} clutching a wrapped wrist."
            ),
            "locationId": "kitchen",
            "relatedSuspectId": innocent_caretaker["id"],
            "contradictsSuspectId": innocent_caretaker["id"],
            "contradictionNote": f"Corroborates {innocent_caretaker['name']}'s breaker check while placing a formally dressed killer outside at {murder_time_str}.",
            "importance": "high",
            "iconType": "notebook"
        },
        "arrival_register": {
            "id": "arrival_register",
            "name": "Arrival & Footwear Register",
            "category": "Documentary",
            "shortDesc": "Check-in ledger listing arrival times and footwear worn by every suspect tonight.",
            "detailedDesc": (
                "Foyer logbook recording tonight's guests and staff footwear inspections: "
                + "; ".join([f"{s['name']} ({s['footwearNote']})" for s in suspects_dict.values()])
                + "."
            ),
            "locationId": "entrance",
            "relatedSuspectId": killer_id,
            "importance": "high",
            "iconType": "book"
        }
    }

    locations_dict = {}
    clue_assignment = {
        "entrance": ("hs_register", "arrival_register"),
        "living_room": ("hs_wastebasket", "torn_draft"),
        "study": [("hs_watch", "timepiece"), ("hs_footprint", "footprint"), ("hs_safe", "safe_document")],
        "kitchen": ("hs_log", "service_log"),
        "garden": ("hs_fabric", "escape_cloth")
    }

    for loc in setting["locations"]:
        lid = loc["id"]
        loc_copy = {
            "id": lid,
            "name": loc["name"],
            "subtitle": loc["subtitle"],
            "description": loc["description"],
            "ambientTone": loc["ambientTone"],
            "theme": loc.get("theme", lid),
            "hotspots": [dict(h) for h in loc["hotspots"]]
        }
        assign = clue_assignment.get(lid)
        if assign:
            pairs = assign if isinstance(assign, list) else [assign]
            for hs_id, clue_id in pairs:
                for hs in loc_copy["hotspots"]:
                    if hs["id"] == hs_id:
                        hs["clueId"] = clue_id
        locations_dict[lid] = loc_copy

    wrong_accusations = {}
    for sid, s in suspects_dict.items():
        if sid != killer_id:
            wrong_accusations[sid] = (
                f"You indicted {s['name']} ({s['role']}). Under judicial review, their alibi held firm and physical forensics "
                f"eliminated their footwear and movements. Meanwhile, {killer['name']} vanished before dawn."
            )

    from generation.timeline_validator import parse_time_minutes
    _tod_mins = parse_time_minutes(murder_time_str) or (22 * 60 + 22)
    _esc_mins = _tod_mins + 3
    _esc_h24 = (_esc_mins // 60) % 24
    _esc_m = _esc_mins % 60
    _esc_ampm = "AM" if _esc_h24 < 12 else "PM"
    _esc_h12 = _esc_h24 % 12 or 12
    escape_time_str = f"{_esc_h12}:{_esc_m:02d} {_esc_ampm}"

    timeline_steps = [
        {"time": "9:00 PM", "event": f"{innocent_daughter['name']} and {victim['name']} argue over the draft codicil before she retires to her quarters."},
        {"time": "9:45 PM", "event": f"{killer['name']} learns {victim['name']} locked the {motive['label'].lower()} dossier in the safe for sunrise prosecutors."},
        {"time": "10:10 PM", "event": f"Exterior lighting breaker trips; {innocent_caretaker['name']} descends to inspect the service panel."},
        {"time": murder_time_str, "event": f"{killer['name']} confronts {victim['name']} in {victim['scene']}; the struggle shatters the timepiece and leaves a damp shoe impression."},
        {"time": escape_time_str, "event": f"{killer['name']} flees via the exterior route, snagging the '{killer_initials}' bloodstained silk cloth."},
        {"time": discovery_time_str, "event": f"{victim['name']} is discovered dead; the estate is sealed until sunrise."}
    ]

    clue_connections = [
        f"Shattered Timepiece ({murder_time_str}) + Maintenance Log (10:10 PM outage) pinpoints the fatal window.",
        f"Footwear Impression + Arrival Register matches {killer['footwearNote']} worn exclusively by {killer['name']}.",
        f"Bloodstained Cloth ('{killer_initials}') confirms {killer['name']}'s panicked escape route.",
        f"Safe Dossier establishes {motive['label']} as {killer['name']}'s decisive motive."
    ]

    clean_setting_name = setting["name"][4:] if setting["name"].startswith("The ") else setting["name"]
    story = {
        "title": f"The Last Alibi: {setting['name']}",
        "caseName": f"The {clean_setting_name} Homicide",
        "caseId": case_id,
        "date": setting["era"],
        "settingId": setting["id"],
        "difficulty": diff,
        "weather": setting["weather"],
        "locationName": setting["locationName"],
        "victim": victim,
        "prologue": (
            f"{setting['weather']}. At {discovery_time_str} inside {victim['scene']} at {setting['locationName']}, "
            f"{victim['name']} ({victim['age']}, {victim['occupation']}) was found murdered. {victim['cause']} "
            f"Four individuals remain trapped inside until dawn. One of them crafted a lethal alibi—and left forensic traces behind."
        )
    }

    solution = {
        "killerId": killer_id,
        "killerName": killer["name"],
        "killerPortrait": killer["portraitSvg"],
        "motiveId": motive_id,
        "motiveLabel": motive["label"],
        "smokingGunClueIds": ["footprint", "escape_cloth", "safe_document", "timepiece"],
        "timeline": " ".join([f"[{t['time']}] {t['event']}" for t in timeline_steps]),
        "timelineSteps": timeline_steps,
        "clueConnections": clue_connections,
        "explanation": (
            f"{killer['name']} ({killer['role']}) murdered {victim['name']} at {murder_time_str} over {motive['label'].lower()}. "
            f"The footwear impression matching {killer['footwearNote']}, the '{killer_initials}' bloodstained silk cloth on the escape route, "
            f"and the forced safe dossier dismantle {killer['name']}'s fabricated alibi."
        ),
        "confession": (
            f"\"You don't understand what {victim['name']} was about to do! Everything I built would have burned to ashes by sunrise! "
            f"I only meant to retrieve the papers from the safe... when they reached for the bell, I lost control!\""
        ),
        "wrongAccusations": wrong_accusations
    }

    return {
        "case_id": case_id,
        "difficulty": diff,
        "story": story,
        "suspects": suspects_dict,
        "locations": locations_dict,
        "clues": clues_dict,
        "motives": MOTIVE_TEMPLATES,
        "solution": solution,
        "generation_source": "procedural_engine",
        "created_at": time.time()
    }


def generate_case_via_ai(
    preferred_setting: Optional[str] = None,
    difficulty: str = "medium"
) -> Optional[Dict[str, Any]]:
    try:
        from grok_service import get_client, get_ai_credentials
        api_key, model, _, provider = get_ai_credentials()
        if not api_key:
            return None
        client = get_client()
        if not client:
            return None

        setting_hint = f"Setting preference: {preferred_setting}." if preferred_setting and preferred_setting != "random" else "Choose an atmospheric 1930s enclosed setting."
        prompt = f"""Design a 100% original 1938 noir murder mystery case. Difficulty: {difficulty}. {setting_hint}
Return strict JSON only with:
- title, caseName, date, locationName, weather, prologue
- victim: {{ name, age, occupation, timeOfDeath, discoveredAt, cause, scene }}
- suspects: array of 4 suspects ({{ id, name, role, age, locationId (one of entrance,living_room,study,kitchen,garden), footwearNote, personality, traits, publicAlibi, secret, trueKnowledge, isKiller (exactly 1 true), contradictions, stressBase, portraitSvg (daniel|sarah|michael|victoria) }})
- motives: array of 4 motives ({{ id, label, desc }})
- clues: array of 6-7 clues ({{ id, name, category (Forensic|Documentary|Witness|Personal), shortDesc, detailedDesc, locationId, relatedSuspectId, contradictsSuspectId, contradictionNote, importance, iconType }})
- solution: {{ killerId, motiveId, smokingGunClueIds, timelineSteps (array of {{time, event}}), clueConnections (array of strings), explanation, confession }}"""

        res = client.chat.completions.create(
            model=model,
            messages=[
                {"role": "system", "content": "You are a master 1930s mystery architect. Output valid JSON only."},
                {"role": "user", "content": prompt}
            ],
            temperature=0.85,
            max_tokens=1800,
            timeout=25.0
        )
        raw = (res.choices[0].message.content or "").strip()
        start = raw.find("{")
        end = raw.rfind("}")
        if start == -1 or end <= start:
            return None
        data = json.loads(raw[start:end + 1])

        suspects_raw = data.get("suspects", [])
        if len(suspects_raw) < 4 or sum(1 for s in suspects_raw if s.get("isKiller")) != 1:
            return None

        case_id = f"case_ai_{uuid.uuid4().hex[:8]}_{int(time.time())}"
        suspects_dict = {s["id"]: s for s in suspects_raw}
        _build_relationships(suspects_dict, data["victim"]["name"])
        clues_dict = {c["id"]: c for c in data.get("clues", [])}

        base_bp = next((s for s in SETTINGS_BLUEPRINTS if s["id"] == preferred_setting), random.choice(SETTINGS_BLUEPRINTS))
        locations_dict = {}
        for loc in base_bp["locations"]:
            lid = loc["id"]
            locations_dict[lid] = {
                "id": lid,
                "name": loc["name"],
                "subtitle": loc["subtitle"],
                "description": loc["description"],
                "ambientTone": loc["ambientTone"],
                "theme": loc.get("theme", lid),
                "hotspots": [dict(h) for h in loc["hotspots"]]
            }

        loc_keys = list(locations_dict.keys())
        for i, ck in enumerate(clues_dict.keys()):
            target_loc = clues_dict[ck].get("locationId")
            if target_loc not in locations_dict:
                target_loc = loc_keys[i % len(loc_keys)]
                clues_dict[ck]["locationId"] = target_loc
            assigned = False
            for hs in locations_dict[target_loc]["hotspots"]:
                if "clueId" not in hs:
                    hs["clueId"] = ck
                    assigned = True
                    break
            if not assigned and locations_dict[target_loc]["hotspots"]:
                locations_dict[target_loc]["hotspots"][0]["clueId"] = ck

        killer_id = data["solution"]["killerId"]
        killer = suspects_dict.get(killer_id, list(suspects_dict.values())[0])
        wrong_accusations = {
            sid: f"You indicted {s['name']}, whose alibi held under scrutiny while {killer['name']} escaped."
            for sid, s in suspects_dict.items() if sid != killer_id
        }

        timeline_steps = data["solution"].get("timelineSteps", [])
        return {
            "case_id": case_id,
            "difficulty": difficulty,
            "story": {
                "title": data.get("title", f"The Last Alibi: {data.get('caseName', 'Mystery')}"),
                "caseName": data.get("caseName", "Case File"),
                "caseId": case_id,
                "date": data.get("date", "October 1938"),
                "settingId": preferred_setting or "ai_generated",
                "difficulty": difficulty,
                "weather": data.get("weather", "Midnight storm"),
                "locationName": data.get("locationName", base_bp["locationName"]),
                "victim": data["victim"],
                "prologue": data.get("prologue", "")
            },
            "suspects": suspects_dict,
            "locations": locations_dict,
            "clues": clues_dict,
            "motives": data.get("motives", MOTIVE_TEMPLATES),
            "solution": {
                "killerId": killer_id,
                "killerName": killer["name"],
                "killerPortrait": killer.get("portraitSvg", killer_id),
                "motiveId": data["solution"].get("motiveId", "motive_1"),
                "motiveLabel": next((m["label"] for m in data.get("motives", MOTIVE_TEMPLATES) if m["id"] == data["solution"].get("motiveId")), "Hidden Motive"),
                "smokingGunClueIds": data["solution"].get("smokingGunClueIds", list(clues_dict.keys())[:3]),
                "timeline": " ".join([f"[{t['time']}] {t['event']}" for t in timeline_steps]),
                "timelineSteps": timeline_steps,
                "clueConnections": data["solution"].get("clueConnections", []),
                "explanation": data["solution"].get("explanation", ""),
                "confession": data["solution"].get("confession", ""),
                "wrongAccusations": wrong_accusations
            },
            "generation_source": "ai",
            "ai_provider": provider,
            "created_at": time.time()
        }
    except Exception as exc:
        logger.warning(f"AI case generation failed: {exc}")
        return None


def create_new_case(
    force_procedural: bool = False,
    preferred_setting: Optional[str] = None,
    difficulty: str = "medium"
) -> Dict[str, Any]:
    if not force_procedural:
        ai_case = generate_case_via_ai(preferred_setting=preferred_setting, difficulty=difficulty)
        if ai_case:
            return ai_case
    return generate_procedural_case(preferred_setting_id=preferred_setting, difficulty=difficulty)
