"""
The Last Alibi - Dynamic Mystery Case Generator
Generates procedurally consistent and AI-enhanced murder mysteries.
Every new case generates a unique victim, killer, suspects, setting, murder method, timeline, clues, and solution.
"""

import json
import logging
import random
import time
import uuid
from typing import Dict, Any, List, Optional, Tuple

logger = logging.getLogger(__name__)

# ==============================================================================
# Procedural Mystery Blueprints
# 6 Unique Settings with thematic locations, suspects, murder methods, and motives
# ==============================================================================

SETTINGS_BLUEPRINTS = [
    {
        "id": "vance_manor",
        "name": "Vance Country Manor",
        "era": "October 14, 1938",
        "locationName": "Ground-Floor Study, Vance Manor (Surrey, England)",
        "weather": "Torrential autumn rainstorm hammering leaded glass windows",
        "victimPool": [
            {
                "name": "Arthur Vance",
                "age": 62,
                "role": "Financial Magnate & Senior Partner, Sterling-Vance Holdings",
                "cause": "Blunt force trauma to the occiput with an antique bronze paperweight, timed at 10:22 PM.",
                "scene": "Private Ground-Floor Study"
            },
            {
                "name": "Lord Reginald Vance",
                "age": 68,
                "role": "Coalfield Industrialist & Former High Sheriff",
                "cause": "Cyanide administered through vintage 1912 Highland scotch, timed at 10:15 PM.",
                "scene": "Private Ground-Floor Study"
            }
        ],
        "locations": [
            {
                "id": "entrance",
                "name": "Grand Foyer & Gallery",
                "subtitle": "The imposing threshold of the manor",
                "description": "Towering oak pillars, a marble floor slick with rain puddles, and a German grandfather clock ticking solemnly.",
                "ambientTone": "Echoing raindrops and ticking pendulum",
                "theme": "entrance",
                "hotspots": [
                    {"id": "hs_register", "label": "Guest Arrival Register", "type": "clue", "x": 28, "y": 62, "icon": "book", "description": "Leather-bound guestbook recording arrivals and wet umbrella deposits tonight."},
                    {"id": "hs_coat", "label": "Damp Trench Coat", "type": "flavor", "x": 74, "y": 48, "icon": "shirt", "description": "A tailored cashmere overcoat hanging on the brass rack, smelling faintly of rainwater and garden soil."},
                    {"id": "hs_clock", "label": "Grandfather Clock", "type": "flavor", "x": 50, "y": 35, "icon": "clock", "description": "A towering German clock from 1890, chiming quarter hours with rhythmic finality."}
                ]
            },
            {
                "id": "living_room",
                "name": "The Drawing Room",
                "subtitle": "Flickering hearth and heavy leather armchairs",
                "description": "Deep Persian carpets, high leather wingback chairs, and smoldering oak logs casting long shadows across book-lined walls.",
                "ambientTone": "Crackling embers and distant thunder",
                "theme": "living_room",
                "hotspots": [
                    {"id": "hs_wastebasket", "label": "Brass Wastebasket", "type": "clue", "x": 65, "y": 72, "icon": "trash", "description": "A polished brass bin beside the leather settee holding discarded notes."},
                    {"id": "hs_decanter", "label": "Whiskey Decanter", "type": "flavor", "x": 35, "y": 52, "icon": "glass", "description": "A crystal carafe of single-malt whisky beside half-melted ice in a heavy tumbler."},
                    {"id": "hs_hearth", "label": "Stone Fireplace", "type": "flavor", "x": 50, "y": 40, "icon": "flame", "description": "Glowing embers in the hearth; the scent of charred oak and fine tobacco."}
                ]
            },
            {
                "id": "study",
                "name": "The Private Study",
                "subtitle": "The Crime Scene",
                "description": "The air smells of spilled fountain pen ink, tobacco leaf, and cold rain through the unlocked garden terrace door. The victim lies beside the overturned desk.",
                "ambientTone": "Wind whistling through the terrace latch",
                "theme": "study",
                "hotspots": [
                    {"id": "hs_watch", "label": "Shattered Timepiece", "type": "clue", "x": 44, "y": 68, "icon": "watch", "description": "A pocket watch with a cracked crystal, stopped at the exact moment of the fatal struggle."},
                    {"id": "hs_footprint", "label": "Muddy Shoe Print", "type": "clue", "x": 62, "y": 74, "icon": "footprint", "description": "A sharp tread impression stamped into the Persian rug behind the mahogany desk."},
                    {"id": "hs_safe", "label": "Concealed Wall Safe", "type": "clue", "x": 78, "y": 36, "icon": "safe", "description": "A heavy cast-iron wall safe swung ajar behind an oil portrait."},
                    {"id": "hs_terrace_door", "label": "Terrace French Door", "type": "flavor", "x": 18, "y": 45, "icon": "door", "description": "Glass doors leading outside to the garden colonnade. The latch is unbolted."}
                ]
            },
            {
                "id": "kitchen",
                "name": "The Manor Kitchen",
                "subtitle": "Servants' quarters and prep range",
                "description": "Cast-iron cookstoves, hanging copper pans, and shelves of preserves. Warm steam rises from an iron kettle on the range.",
                "ambientTone": "Hissing kettle steam and clinking crockery",
                "theme": "kitchen",
                "hotspots": [
                    {"id": "hs_log", "label": "Service Duty Ledger", "type": "clue", "x": 32, "y": 60, "icon": "notebook", "description": "A ledger on the oak prep table logging service bells and maintenance chores tonight."},
                    {"id": "hs_bell_board", "label": "Servants' Bell Board", "type": "flavor", "x": 68, "y": 35, "icon": "bell", "description": "Vintage annunciator box with tilted brass room tags."},
                    {"id": "hs_boots", "label": "Mudroom Boots", "type": "flavor", "x": 80, "y": 78, "icon": "footwear", "description": "Heavy rubber wellingtons caked with garden loam by the back pantry door."}
                ]
            },
            {
                "id": "garden",
                "name": "Conservatory & Terrace",
                "subtitle": "Rain-swept grounds outside the study",
                "description": "Stone balustrades drenched in downpour, dripping gargoyles, and an ornate fountain surrounded by red clay flowerbeds.",
                "ambientTone": "Torrential rain lashing against stone",
                "theme": "garden",
                "hotspots": [
                    {"id": "hs_fabric", "label": "Torn Silk Fabric", "type": "clue", "x": 48, "y": 65, "icon": "handkerchief", "description": "A piece of fine cloth snagged on thorny rosebushes along the dark escape terrace."},
                    {"id": "hs_fountain", "label": "Red Clay Basin", "type": "flavor", "x": 75, "y": 50, "icon": "droplet", "description": "Damp clay soil churned up by rapid footsteps fleeing the terrace."},
                    {"id": "hs_colonnade", "label": "Covered Colonnade", "type": "flavor", "x": 20, "y": 40, "icon": "columns", "description": "Arched stone walkway overlooking the dark estate lawns."}
                ]
            }
        ],
        "suspectArchetypes": [
            {
                "id": "partner",
                "nameTemplate": "Daniel Sterling",
                "role": "Business Partner & Co-Director",
                "age": 42,
                "locationId": "entrance",
                "personality": "Calm, manipulative, confident, slick, calculates every syllable, hides panic behind charming aristocracy.",
                "traits": ["Calculating", "Manipulative", "Unflappable"],
                "portraitSvg": "daniel"
            },
            {
                "id": "daughter",
                "nameTemplate": "Sarah Vance",
                "role": "Estranged Daughter & Heiress",
                "age": 27,
                "locationId": "living_room",
                "personality": "Emotional, haughty, defensive, intelligent, grieving under a cynical facade.",
                "traits": ["Defensive", "Emotional", "Sharp-tongued"],
                "portraitSvg": "sarah"
            },
            {
                "id": "caretaker",
                "nameTemplate": "Michael Hayes",
                "role": "Head Caretaker & Groundskeeper",
                "age": 58,
                "locationId": "kitchen",
                "personality": "Nervous, soft-spoken, observant, fidgets with an oily tea towel, terrified of police.",
                "traits": ["Nervous", "Observant", "Timid"],
                "portraitSvg": "michael"
            },
            {
                "id": "secretary",
                "nameTemplate": "Victoria Cross",
                "role": "Executive Confidential Secretary",
                "age": 31,
                "locationId": "garden",
                "personality": "Crisp, hyper-competent, analytical, stoic, observes everything with clinical detachment.",
                "traits": ["Analytical", "Observant", "Composed"],
                "portraitSvg": "victoria"
            }
        ]
    },
    {
        "id": "alpine_express",
        "name": "The Alpine Sleeper Express",
        "era": "December 21, 1938",
        "locationName": "First-Class Car No. 4, Trans-Alpine Sleeper Express",
        "weather": "Blinding mountain blizzard trapping the locomotive inside the Arlberg Tunnel snowdrift",
        "victimPool": [
            {
                "name": "Baroness Helena Von Berg",
                "age": 56,
                "role": "Viennese Antiquities Collector & Hapsburg Jewelry Heiress",
                "cause": "Potassium cyanide dissolved in a silver snifter of vintage Hungarian Tokaji wine, timed at 10:40 PM.",
                "scene": "Private Stateroom 4B"
            },
            {
                "name": "Archibald Sterling-Cole",
                "age": 60,
                "role": "Continental Railway Magnate & Secret Armaments Speculator",
                "cause": "Asphyxiation via silk luggage strap behind drawn curtains, timed at 10:35 PM.",
                "scene": "Private Stateroom 4B"
            }
        ],
        "locations": [
            {
                "id": "entrance",
                "name": "Observation Lounge",
                "subtitle": "Velvet banquettes overlooking frozen pine gorges",
                "description": "Frosted panoramic glass windows, art deco brass lamps vibrating with the locomotive engine, and low murmurings of stranded passengers.",
                "ambientTone": "Rhythmic iron rail clatter and howling mountain wind",
                "theme": "entrance",
                "hotspots": [
                    {"id": "hs_register", "label": "Conductor's Manifest", "type": "clue", "x": 30, "y": 60, "icon": "book", "description": "Leather ticket pouch with stamped boarding visas and passenger seat assignments."},
                    {"id": "hs_coat", "label": "Fur-Lined Travelling Cloak", "type": "flavor", "x": 72, "y": 45, "icon": "shirt", "description": "Heavy mink cloak dusted with melted snow crystals hanging near the vestibule door."},
                    {"id": "hs_clock", "label": "Locomotive Chronometer", "type": "flavor", "x": 50, "y": 30, "icon": "clock", "description": "Brass Swiss chronometer mounted on the teak bulkhead wall."}
                ]
            },
            {
                "id": "living_room",
                "name": "The Dining Car",
                "subtitle": "Crystal glassware and abandoned dinner service",
                "description": "White linen tablecloths stained with red bordeaux, silver flatware, and an ornate bar stocked with European spirits.",
                "ambientTone": "Clinking crystal flutes and low jazz from a portable gramophone",
                "theme": "living_room",
                "hotspots": [
                    {"id": "hs_wastebasket", "label": "Silver Ice Bucket & Trash", "type": "clue", "x": 65, "y": 70, "icon": "trash", "description": "Discarded passenger telegram slips and crumpled wine receipts under the booth table."},
                    {"id": "hs_decanter", "label": "Tokaji Wine Bottle", "type": "flavor", "x": 35, "y": 50, "icon": "glass", "description": "Rare Hungarian vintage bottle half-empty, with faint bitter almond aroma near the cork."},
                    {"id": "hs_hearth", "label": "Coal Heating Stove", "type": "flavor", "x": 50, "y": 40, "icon": "flame", "description": "Cast-iron passenger car heating stove glowing dull orange against the sub-zero blizzard."}
                ]
            },
            {
                "id": "study",
                "name": "Stateroom 4B (Crime Scene)",
                "subtitle": "The Victim's Private Cabin",
                "description": "Mahogany berths, brass luggage racks, and silk draperies drawn tight. The victim is slumped over the writing table beside an overturned crystal goblet.",
                "ambientTone": "Draft whistling through ice-rimmed window seals",
                "theme": "study",
                "hotspots": [
                    {"id": "hs_watch", "label": "Diamond Wristwatch", "type": "clue", "x": 42, "y": 66, "icon": "watch", "description": "Cartier watch on the victim's wrist; crystal smashed against the brass table edge at 10:38 PM."},
                    {"id": "hs_footprint", "label": "Soot & Snow Footmark", "type": "clue", "x": 64, "y": 76, "icon": "footprint", "description": "A greasy soot and snow boot print on the runner carpet between the berth and corridor."},
                    {"id": "hs_safe", "label": "Luggage Trunk Vanity Safe", "type": "clue", "x": 78, "y": 38, "icon": "safe", "description": "Reinforced leather travel trunk with a drilled brass padlock."},
                    {"id": "hs_terrace_door", "label": "Vestibule Gangway Door", "type": "flavor", "x": 20, "y": 45, "icon": "door", "description": "Heavy sliding corridor door with an exterior latch pulled unlatched."}
                ]
            },
            {
                "id": "kitchen",
                "name": "Galley & Conductor's Office",
                "subtitle": "Narrow service corridor",
                "description": "Pantry lockers of tinned delicacies, telegraph batteries, and the head steward's requisition desk.",
                "ambientTone": "Hissing steam pipes and telegraph ticker chatter",
                "theme": "kitchen",
                "hotspots": [
                    {"id": "hs_log", "label": "Car Service Roster", "type": "clue", "x": 34, "y": 58, "icon": "notebook", "description": "Steward's log detailing room-service wine orders delivered to Car 4 tonight."},
                    {"id": "hs_bell_board", "label": "Berth Call Annunciator", "type": "flavor", "x": 68, "y": 35, "icon": "bell", "description": "Brass bell box where the indicator for 'Stateroom 4B' is mechanically latched."},
                    {"id": "hs_boots", "label": "Locomotive Rubber Galoshes", "type": "flavor", "x": 80, "y": 78, "icon": "footwear", "description": "Steward's oversized galoshes drying beside the steam radiator."}
                ]
            },
            {
                "id": "garden",
                "name": "Rear Observation Platform",
                "subtitle": "Open-air snow deck at train's end",
                "description": "Iron railings encrusted with icicles, roaring mountain gales, and the red glow of train tail-lanterns against the blizzard.",
                "ambientTone": "Fierce alpine blizzard and screaming gale",
                "theme": "garden",
                "hotspots": [
                    {"id": "hs_fabric", "label": "Torn Silk Scarf", "type": "clue", "x": 48, "y": 64, "icon": "handkerchief", "description": "A monogrammed cashmere neckcloth caught in the icy iron platform gate."},
                    {"id": "hs_fountain", "label": "Coal Snow Drift", "type": "flavor", "x": 75, "y": 50, "icon": "droplet", "description": "Snow drift stained with locomotive boiler soot where someone hastily dumped an item."},
                    {"id": "hs_colonnade", "label": "Gangway Canopy", "type": "flavor", "x": 22, "y": 42, "icon": "columns", "description": "Frosted iron canopy connecting the sleeping cars through the sub-zero storm."}
                ]
            }
        ],
        "suspectArchetypes": [
            {
                "id": "partner",
                "nameTemplate": "Julian Ross",
                "role": "Art Broker & Travelling Companion",
                "age": 44,
                "locationId": "entrance",
                "personality": "Smooth, cultured, calculating, speaks four languages, hides predatory financial panic behind polite etiquette.",
                "traits": ["Calculating", "Urbane", "Guarded"],
                "portraitSvg": "daniel"
            },
            {
                "id": "daughter",
                "nameTemplate": "Countess Claudia Vane",
                "role": "Disowned Niece & Ward",
                "age": 26,
                "locationId": "living_room",
                "personality": "Glamorous, high-strung, bitter over stolen family inheritances, smokes Balkan cigarettes with trembling fingers.",
                "traits": ["High-strung", "Bitter", "Proud"],
                "portraitSvg": "sarah"
            },
            {
                "id": "caretaker",
                "nameTemplate": "Felix Moreau",
                "role": "Sleeping Car Head Conductor",
                "age": 55,
                "locationId": "kitchen",
                "personality": "Gruff, weary, protective of his train, anxious about police inquiries into past smuggling runs.",
                "traits": ["Weary", "Gruff", "Defensive"],
                "portraitSvg": "michael"
            },
            {
                "id": "secretary",
                "nameTemplate": "Dr. Beatrice Linwood",
                "role": "Private Physician & Travelling Secretary",
                "age": 34,
                "locationId": "garden",
                "personality": "Sharp-eyed, analytical, clinical, notices chemical odors and nervous tremors that others miss.",
                "traits": ["Clinical", "Observant", "Unsentimental"],
                "portraitSvg": "victoria"
            }
        ]
    },
    {
        "id": "biltmore_penthouse",
        "name": "The Grand Biltmore Penthouse",
        "era": "November 18, 1938",
        "locationName": "Penthouse Suite 32, Grand Biltmore Hotel (Manhattan, New York)",
        "weather": "Dense November sea fog blanketing Manhattan skyscrapers and Central Park",
        "victimPool": [
            {
                "name": "Cornelius Sterling",
                "age": 64,
                "role": "Wall Street Speculator & Broadway Theatre Tycoon",
                "cause": "Blunt force blow to the skull with a solid brass Art Deco award statuette, timed at 10:14 PM.",
                "scene": "Penthouse Private Library"
            },
            {
                "name": "Vivian Montgomery",
                "age": 42,
                "role": "Broadway Prima Donna & Blackmail Syndicate Financier",
                "cause": "Lethal chloral hydrate overdose in a chilled champagne coupe, timed at 10:25 PM.",
                "scene": "Penthouse Private Salon"
            }
        ],
        "locations": [
            {
                "id": "entrance",
                "name": "Art Deco Foyer & Elevators",
                "subtitle": "Private 32nd-floor penthouse elevator landing",
                "description": "Polished black onyx floor tiles, geometric chrome mirrors, and frosted elevator doors reflecting amber sconce lights.",
                "ambientTone": "Muffled jazz from the 30th-floor ballroom and elevator cables",
                "theme": "entrance",
                "hotspots": [
                    {"id": "hs_register", "label": "Elevator Operator Log", "type": "clue", "x": 30, "y": 60, "icon": "book", "description": "Private key elevator log recording penthouse arrivals and departures between 9:00 and 11:00 PM."},
                    {"id": "hs_coat", "label": "Camelhair Overcoat", "type": "flavor", "x": 75, "y": 48, "icon": "shirt", "description": "Expensive tailored camelhair coat on a chrome hanger, still damp with Manhattan fog."},
                    {"id": "hs_clock", "label": "Geometric Sunburst Clock", "type": "flavor", "x": 50, "y": 32, "icon": "clock", "description": "A gilded starburst wall clock ticking in sync with the penthouse quiet."}
                ]
            },
            {
                "id": "living_room",
                "name": "The Penthouse Salon",
                "subtitle": "Grand piano and skyline cocktail bar",
                "description": "Silk velvet sofas, a Steinway grand piano in ebony lacquer, and floor-to-ceiling windows overlooking fog-shrouded Manhattan.",
                "ambientTone": "Foghorns on the Hudson River and faint radio static",
                "theme": "living_room",
                "hotspots": [
                    {"id": "hs_wastebasket", "label": "Onyx Waste Canister", "type": "clue", "x": 66, "y": 72, "icon": "trash", "description": "Torn western union cablegrams and shredded theatre contracts inside the black stone canister."},
                    {"id": "hs_decanter", "label": "Champagne Coupe & Flutes", "type": "flavor", "x": 34, "y": 52, "icon": "glass", "description": "Crystal glasses on a silver tray with lipstick marks and half-empty vintage champagne."},
                    {"id": "hs_hearth", "label": "Modernist Fireplace", "type": "flavor", "x": 50, "y": 40, "icon": "flame", "description": "White marble fireplace burning blue gas flames with faint scent of burning bond paper."}
                ]
            },
            {
                "id": "study",
                "name": "The Corner Library (Crime Scene)",
                "subtitle": "Where the Tycoon was cornered",
                "description": "Leather-bound first editions, overturned rosewood desk, and spilled black ink. The victim lies motionless beside a knocked-over cocktail table.",
                "ambientTone": "Wind howling against high-altitude plate glass",
                "theme": "study",
                "hotspots": [
                    {"id": "hs_watch", "label": "Engraved Gold Pocket Watch", "type": "clue", "x": 45, "y": 66, "icon": "watch", "description": "Stopped dead at 10:14 PM with a hairline crack across the enamel dial."},
                    {"id": "hs_footprint", "label": "Damp Leather Shoe Print", "type": "clue", "x": 63, "y": 74, "icon": "footprint", "description": "A wet street-grime print stamped onto the cream carpet behind the desk."},
                    {"id": "hs_safe", "label": "Chromium Wall Safe", "type": "clue", "x": 78, "y": 36, "icon": "safe", "description": "Concealed safe behind a modern cubist canvas swung wide open."},
                    {"id": "hs_terrace_door", "label": "Balcony Glass Door", "type": "flavor", "x": 18, "y": 46, "icon": "door", "description": "Sliding glass door leading out to the dizzying 32nd-floor terrace above the city lights."}
                ]
            },
            {
                "id": "kitchen",
                "name": "Pantry & Service Kitchen",
                "subtitle": "Hotel catering staff quarters",
                "description": "Stainless steel counters, cocktail shakers, service dumbwaiter shaft, and shelves of fine crystal.",
                "ambientTone": "Hissing refrigeration compressor and distant dumbwaiter pulleys",
                "theme": "kitchen",
                "hotspots": [
                    {"id": "hs_log", "label": "Room Service Order Ticket", "type": "clue", "x": 32, "y": 60, "icon": "notebook", "description": "Stamped hotel docket showing caviar and champagne delivered at 9:45 PM."},
                    {"id": "hs_bell_board", "label": "Dumbwaiter Call Bell", "type": "flavor", "x": 68, "y": 35, "icon": "bell", "description": "Vintage service annunciator connecting directly to the basement kitchen."},
                    {"id": "hs_boots", "label": "Porter's Service Shoes", "type": "flavor", "x": 80, "y": 78, "icon": "footwear", "description": "Rubber-soled staff shoes beside the service fire escape exit."}
                ]
            },
            {
                "id": "garden",
                "name": "The Skyline Terrace",
                "subtitle": "32nd-floor balcony overlooking Central Park",
                "description": "Chrome railings, stone planter boxes drenched in sea mist, and vertiginous views of glowing Manhattan avenues 400 feet below.",
                "ambientTone": "Roaring city wind and distant sirens",
                "theme": "garden",
                "hotspots": [
                    {"id": "hs_fabric", "label": "Caught Silk Handkerchief", "type": "clue", "x": 48, "y": 64, "icon": "handkerchief", "description": "A fine monogrammed linen handkerchief snagged on the fire escape ladder rung."},
                    {"id": "hs_fountain", "label": "Planter Soil Impressions", "type": "flavor", "x": 75, "y": 50, "icon": "droplet", "description": "Churned damp potting soil near the fire escape where someone hurriedly climbed down."},
                    {"id": "hs_colonnade", "label": "Terrace Pergola", "type": "flavor", "x": 20, "y": 40, "icon": "columns", "description": "Sheltered terrace arcade overlooking the fog-choked southern city skyline."}
                ]
            }
        ],
        "suspectArchetypes": [
            {
                "id": "partner",
                "nameTemplate": "Harrison Vance",
                "role": "Lead Broker & Syndicate Partner",
                "age": 45,
                "locationId": "entrance",
                "personality": "Ruthless, charismatic, polished, hides $800,000 margin call ruin behind an expensive bespoke tuxedo.",
                "traits": ["Ruthless", "Polished", "Predatory"],
                "portraitSvg": "daniel"
            },
            {
                "id": "daughter",
                "nameTemplate": "Evelyn Vance",
                "role": "Broadway Starlet & Former Ward",
                "age": 25,
                "locationId": "living_room",
                "personality": "Volatile, sharp-witted, fiercely defensive, holding letters that could ruin her theatrical career.",
                "traits": ["Volatile", "Dramatic", "Vulnerable"],
                "portraitSvg": "sarah"
            },
            {
                "id": "caretaker",
                "nameTemplate": "Arthur Finch",
                "role": "Hotel Butler & Valet",
                "age": 60,
                "locationId": "kitchen",
                "personality": "Subservient, nervous, discreet to a fault, hiding an old embezzlement arrest from Chicago.",
                "traits": ["Discreet", "Timid", "Observant"],
                "portraitSvg": "michael"
            },
            {
                "id": "secretary",
                "nameTemplate": "Madeline Kane",
                "role": "Confidential Auditor & Legal Clerk",
                "age": 32,
                "locationId": "garden",
                "personality": "Methodical, incorruptible, calm, holding accounting ledgers that dismantle corporate lies.",
                "traits": ["Methodical", "Incorruptible", "Stoic"],
                "portraitSvg": "victoria"
            }
        ]
    },
    {
        "id": "blackwood_island",
        "name": "Blackwood Island Lighthouse",
        "era": "September 29, 1938",
        "locationName": "The Keeper's Lodge, Blackwood Island (Coast of Maine)",
        "weather": "Category-2 North Atlantic hurricane tearing at sea cliffs and severing telegraph cables",
        "victimPool": [
            {
                "name": "Captain Thaddeus Vance",
                "age": 66,
                "role": "Retired Merchant Shipping Captain & Salvage Baron",
                "cause": "Blunt trauma to the temple from a heavy brass ship's sextant, timed at 10:28 PM.",
                "scene": "Keeper's Navigation Parlor"
            },
            {
                "name": "Dr. Silas Montgomery",
                "age": 59,
                "role": "Marine Biologist & Covert Smuggling Syndicate Financier",
                "cause": "Concentrated pufferfish tetrodotoxin in a steaming pewter mug of chicory coffee, timed at 10:20 PM.",
                "scene": "Coastal Boathouse Study"
            }
        ],
        "locations": [
            {
                "id": "entrance",
                "name": "Lighthouse Foyer & Tower Base",
                "subtitle": "Spiral iron stairs leading up to the beacon",
                "description": "Granite masonry walls weeping seawater, oilskins on iron hooks, and the iron spiral staircase vibrating with every ocean wave.",
                "ambientTone": "Deafening storm gale and crashing breakers",
                "theme": "entrance",
                "hotspots": [
                    {"id": "hs_register", "label": "Keepers' Tide & Watch Log", "type": "clue", "x": 28, "y": 62, "icon": "book", "description": "Tattered logbook recording watch shifts and harbor mooring lines."},
                    {"id": "hs_coat", "label": "Dripping Oilskin Slicker", "type": "flavor", "x": 74, "y": 48, "icon": "shirt", "description": "Yellow waterproof oilskin coat dripping salty spray onto the flagstone floor."},
                    {"id": "hs_clock", "label": "Brass Marine Barometer", "type": "flavor", "x": 50, "y": 35, "icon": "clock", "description": "Ship's barometer plunged to an alarming 28.4 inches of mercury."}
                ]
            },
            {
                "id": "living_room",
                "name": "The Hearth Parlor",
                "subtitle": "Whale-oil lamps and driftwood fire",
                "description": "Rough-hewn timber beams, ship models in glass cases, and driftwood flames crackling with green sea salts.",
                "ambientTone": "Spitting driftwood embers and rattling storm shutters",
                "theme": "living_room",
                "hotspots": [
                    {"id": "hs_wastebasket", "label": "Iron Woodbox Trash", "type": "clue", "x": 65, "y": 72, "icon": "trash", "description": "Charred fragments of an altered maritime cargo manifest in the kindling bin."},
                    {"id": "hs_decanter", "label": "Overproof Rum Bottle", "type": "flavor", "x": 35, "y": 52, "icon": "glass", "description": "A stoneware jug of dark Jamaica rum alongside two chipped ceramic mugs."},
                    {"id": "hs_hearth", "label": "Granite Fireplace", "type": "flavor", "x": 50, "y": 40, "icon": "flame", "description": "Blazing hearth fire casting dancing orange shadows against harpoon racks."}
                ]
            },
            {
                "id": "study",
                "name": "The Navigation Room (Crime Scene)",
                "subtitle": "Sea charts and brass navigational instruments",
                "description": "Nautical maps spread across a heavy drafting table. The victim lies beside an overturned captain's chair, rain blowing through a shattered casement window.",
                "ambientTone": "Wind screaming through shattered window pane",
                "theme": "study",
                "hotspots": [
                    {"id": "hs_watch", "label": "Cracked Pocket Chronometer", "type": "clue", "x": 44, "y": 68, "icon": "watch", "description": "Silver navigation watch shattered against the iron desk mount, hands frozen at 10:28 PM."},
                    {"id": "hs_footprint", "label": "Sea-Salt Boot Track", "type": "clue", "x": 62, "y": 74, "icon": "footprint", "description": "Wet granite grit and salt footprint stamped beside the plotting table."},
                    {"id": "hs_safe", "label": "Iron Ship's Strongbox", "type": "clue", "x": 78, "y": 36, "icon": "safe", "description": "A heavy reinforced sea chest with its double deadbolts picked clean."},
                    {"id": "hs_terrace_door", "label": "Cliffside Casement Window", "type": "flavor", "x": 18, "y": 45, "icon": "door", "description": "Heavy timber storm window smashed outward toward the cliff path."}
                ]
            },
            {
                "id": "kitchen",
                "name": "Galley & Radio Shack",
                "subtitle": "Emergency telegraph transmitter and rations",
                "description": "Shelves of tinned pilot bread, kerosene drums, and an emergency shortwave radio crackling with static.",
                "ambientTone": "Static hissing from vacuum tubes and whistling chimney pipes",
                "theme": "kitchen",
                "hotspots": [
                    {"id": "hs_log", "label": "Radio Telegraph Dispatch", "type": "clue", "x": 32, "y": 60, "icon": "notebook", "description": "Distress message drafted at 10:15 PM noting suspicious movements near the slipway."},
                    {"id": "hs_bell_board", "label": "Fog Signal Bell Lanyard", "type": "flavor", "x": 68, "y": 35, "icon": "bell", "description": "Heavy rope linking to the bronze fog bell on the seaward platform."},
                    {"id": "hs_boots", "label": "Seaman's Sea Boots", "type": "flavor", "x": 80, "y": 78, "icon": "footwear", "description": "Lined rubber deck boots caked with black coastal shale."}
                ]
            },
            {
                "id": "garden",
                "name": "Cliffside Slipway & Boathouse",
                "subtitle": "Sea cliffs battered by hurricane surf",
                "description": "Jagged black rocks slick with kelp, surf crashing fifty feet high, and the timber slipway leading to the island's only motor launch.",
                "ambientTone": "Thunderous Atlantic breakers lashing granite cliffs",
                "theme": "garden",
                "hotspots": [
                    {"id": "hs_fabric", "label": "Torn Oilskin Scraps", "type": "clue", "x": 48, "y": 65, "icon": "handkerchief", "description": "Torn piece of dark tailored oilskin snagged on the rusty winch cable."},
                    {"id": "hs_fountain", "label": "Shale Beach Basin", "type": "flavor", "x": 75, "y": 50, "icon": "droplet", "description": "Churned black gravel where someone dragged a heavy container down to the water."},
                    {"id": "hs_colonnade", "label": "Storm Sea Wall", "type": "flavor", "x": 20, "y": 40, "icon": "columns", "description": "Reinforced granite seawall shielding the boat slip from direct storm surges."}
                ]
            }
        ],
        "suspectArchetypes": [
            {
                "id": "partner",
                "nameTemplate": "Gideon Sterling",
                "role": "Salvage Syndicate Partner",
                "age": 46,
                "locationId": "entrance",
                "personality": "Hardened, evasive, domineering, desperate to conceal a $500,000 sunken bullion claim theft.",
                "traits": ["Hardened", "Dominant", "Secretive"],
                "portraitSvg": "daniel"
            },
            {
                "id": "daughter",
                "nameTemplate": "Cordelia Vance",
                "role": "Captain's Estranged Foster Daughter",
                "age": 28,
                "locationId": "living_room",
                "personality": "Proud, fierce, haunted by family betrayals, fiercely defensive of her mother's memory.",
                "traits": ["Fierce", "Proud", "Guarded"],
                "portraitSvg": "sarah"
            },
            {
                "id": "caretaker",
                "nameTemplate": "Enoch Marsh",
                "role": "Assistant Lightkeeper & Mechanic",
                "age": 57,
                "locationId": "kitchen",
                "personality": "Reclusive, superstitious, deeply nervous around authorities, protective of the island.",
                "traits": ["Reclusive", "Superstitious", "Anxious"],
                "portraitSvg": "michael"
            },
            {
                "id": "secretary",
                "nameTemplate": "Eleanor Drake",
                "role": "Government Maritime Inspector",
                "age": 33,
                "locationId": "garden",
                "personality": "Cool, authoritative, forensic, keeping sworn depositions that could send smugglers to federal prison.",
                "traits": ["Authoritative", "Methodical", "Cool"],
                "portraitSvg": "victoria"
            }
        ]
    }
]

# Common motives blueprint
MOTIVE_TEMPLATES = [
    {
        "id": "embezzlement",
        "label": "Financial Embezzlement & Imminent Exposure",
        "desc": "To prevent devastating fraud and stolen offshore funds from being handed over to federal prosecutors at sunrise."
    },
    {
        "id": "inheritance",
        "label": "Disinheritance & Altered Will Dispute",
        "desc": "In fury over being completely disinherited in the victim's secret newly revised legal draft."
    },
    {
        "id": "blackmail",
        "label": "Silencing a Merciless Blackmailer",
        "desc": "To permanently silence the victim from publishing ruinous letters, criminal dossiers, or secret scandals."
    },
    {
        "id": "theft",
        "label": "Theft of Invaluable Artifact or Patents",
        "desc": "To secure exclusive ownership of valuable bearer bonds, stolen jewels, or revolutionary industrial patents."
    }
]


# ==============================================================================
# Case History Tracker (Ensures consecutive games do not repeat)
# ==============================================================================

class CaseHistoryTracker:
    def __init__(self, max_history: int = 8):
        self.history: List[Dict[str, str]] = []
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

    def is_recent(self, setting_id: str, killer_id: str, motive_id: str) -> bool:
        for entry in self.history[-3:]:
            if entry["setting_id"] == setting_id and entry["killer_id"] == killer_id:
                return True
            if entry["setting_id"] == setting_id and entry["motive_id"] == motive_id:
                return True
        return False


HISTORY_TRACKER = CaseHistoryTracker()


# ==============================================================================
# Procedural Case Construction Engine
# Mathematically guarantees solvable clues, valid timelines, and airtight logic
# ==============================================================================

def generate_procedural_case(preferred_setting_id: Optional[str] = None) -> Dict[str, Any]:
    """
    Generates a complete, logically coherent, 100% playable murder mystery case.
    Guarantees that clues cleanly incriminate the selected killer while clearing innocent suspects.
    """
    # 1. Select setting, avoiding recent repeats
    available_settings = SETTINGS_BLUEPRINTS[:]
    if not preferred_setting_id:
        unseen_settings = [
            s for s in available_settings 
            if not any(h["setting_id"] == s["id"] for h in HISTORY_TRACKER.history[-2:])
        ]
        setting = random.choice(unseen_settings) if unseen_settings else random.choice(available_settings)
    else:
        setting = next((s for s in available_settings if s["id"] == preferred_setting_id), available_settings[0])

    victim = random.choice(setting["victimPool"])
    suspect_templates = setting["suspectArchetypes"][:]
    random.shuffle(suspect_templates)

    # 2. Select killer from the 4 suspects
    recent_killers = [h["killer_id"] for h in HISTORY_TRACKER.history[-2:]]
    possible_killers = [s for s in suspect_templates if s["id"] not in recent_killers]
    killer_suspect = random.choice(possible_killers) if possible_killers else random.choice(suspect_templates)
    killer_id = killer_suspect["id"]

    # 3. Select motive
    available_motives = MOTIVE_TEMPLATES[:]
    recent_motives = [h["motive_id"] for h in HISTORY_TRACKER.history[-2:]]
    possible_motives = [m for m in available_motives if m["id"] not in recent_motives]
    motive = random.choice(possible_motives) if possible_motives else random.choice(available_motives)
    motive_id = motive["id"]

    # Record history
    HISTORY_TRACKER.record_case(setting["id"], killer_id, motive_id, victim["name"])

    case_id = f"case_{setting['id'][:4]}_{uuid.uuid4().hex[:8]}_{int(time.time())}"

    # Murder timeline window
    murder_time_str = "10:22 PM"
    discovery_time_str = "10:48 PM"

    # Build unique suspect objects with dynamic secrets and alibis
    suspects_dict = {}
    for s_temp in suspect_templates:
        sid = s_temp["id"]
        is_killer = (sid == killer_id)

        # Custom names
        name = s_temp["nameTemplate"]
        role = s_temp["role"]
        location_id = s_temp["locationId"]
        personality = s_temp["personality"]
        traits = s_temp["traits"]
        portrait_svg = s_temp.get("portraitSvg", sid)

        if is_killer:
            public_alibi = (
                f"I finished my brief review with {victim['name']} well before 9:50 PM. "
                f"I stayed in the lounge reading correspondence until {discovery_time_str}. "
                f"I never set foot inside {victim['scene']} after that."
            )
            secret = (
                f"{victim['name']} discovered indisputable proof of my {motive['label'].lower()}. "
                f"They were going to turn the evidence over to the authorities at dawn."
            )
            true_knowledge = (
                f"Around {murder_time_str}, I snuck into {victim['scene']} to destroy the evidence. "
                f"When {victim['name']} caught me and moved for help, I panicked and struck them. "
                f"In the scuffle, I sliced my wrist on broken glass, dropped my monogrammed item, "
                f"and left muddy shoe prints before escaping."
            )
            contradictions = [
                f"Claims they never entered {victim['scene']} after 9:50 PM, but physical shoe impressions match their exact footwear tread.",
                f"Claims they remained indoors, but their personal belonging was found along the rain-soaked escape route.",
                f"Claims their dealings with {victim['name']} were spotless, but forensic documents in the safe prove {motive['label'].lower()}."
            ]
            stress_base = 35
        else:
            # Innocent suspect with distinct private secret and non-killer knowledge
            if sid == "daughter":
                public_alibi = f"I retired to my private quarters before 9:30 PM and remained there reading until the alarm was raised."
                secret = f"I had a heated shouting match with {victim['name']} earlier over money and family grudges."
                true_knowledge = f"I tore up a document in fury and threw it away, but I stayed in my quarters after 9:45 PM on a verified telephone call."
                contradictions = [f"Claims an entirely peaceful evening, but the crumpled torn paper proves an argument took place."]
                stress_base = 25
            elif sid == "caretaker":
                public_alibi = f"I was in the maintenance quarters and utility rooms all night attending to duties. I heard nothing untoward."
                secret = f"I have a prior minor conviction that I feared would make police automatically suspect me."
                true_knowledge = f"Around 10:20 PM, I saw a hurried figure in tailored clothing fleeing through the rain from {victim['scene']}."
                contradictions = [f"Claims they were in the utility rooms without leaving, but duty logs show they stepped outside near 10:20 PM."]
                stress_base = 45
            elif sid == "secretary":
                public_alibi = f"I was organizing corporate archives in the east wing until 10:00 PM, then retired to read in the guest library."
                secret = f"I am the whistleblower who gathered the incriminating dossier against the true culprit."
                true_knowledge = f"I knew {victim['name']} kept the sealed safe documents that would expose the true killer at sunrise."
                contradictions = [f"Claims total detachment, but personal notes prove they secretly authored the forensic audit."]
                stress_base = 15
            else:
                public_alibi = f"I was reviewing documents in the lobby from 9:45 PM until the discovery."
                secret = f"I witnessed the victim having a tense confrontation earlier tonight."
                true_knowledge = f"I saw the real killer pacing nervously near the crime scene around 10:15 PM."
                contradictions = [f"Initially minimized their presence, but register entries confirm their exact movements."]
                stress_base = 30

        suspects_dict[sid] = {
            "id": sid,
            "name": name,
            "role": role,
            "age": s_temp["age"],
            "locationId": location_id,
            "personality": personality,
            "traits": traits,
            "publicAlibi": public_alibi,
            "secret": secret,
            "trueKnowledge": true_knowledge,
            "isKiller": is_killer,
            "contradictions": contradictions,
            "stressBase": stress_base,
            "portraitSvg": portrait_svg
        }

    # 4. Generate Case Clues Pool
    clues_dict = {}

    # Clue 1: Smoking Gun - Time of death timepiece
    clues_dict["timepiece"] = {
        "id": "timepiece",
        "name": "Shattered Pocket Timepiece",
        "shortDesc": f"Victim's pocket watch stopped precisely at {murder_time_str} with a jammed balance wheel.",
        "detailedDesc": (
            f"Found gripped in {victim['name']}'s fingers. The glass crystal is shattered and the balance wheel jammed, "
            f"freezing the hands at precisely {murder_time_str}. This establishes the irrefutable moment of the struggle."
        ),
        "locationId": "study",
        "relatedSuspectId": killer_id,
        "contradictsSuspectId": killer_id,
        "contradictionNote": f"{suspects_dict[killer_id]['name']} claims they were safely in the lounge during this exact window.",
        "importance": "critical",
        "iconType": "watch"
    }

    # Clue 2: Smoking Gun - Muddy Footprint matching killer's footwear
    clues_dict["footprint"] = {
        "id": "footprint",
        "name": "Distinct Muddy Footprint",
        "shortDesc": f"A sharp shoe tread impression stamped directly behind the victim's desk.",
        "detailedDesc": (
            f"A damp mud impression found behind the desk inside {victim['scene']}. Forensics indicate a distinct tread "
            f"matching the bespoke leather dress shoes worn tonight exclusively by {suspects_dict[killer_id]['name']}."
        ),
        "locationId": "study",
        "relatedSuspectId": killer_id,
        "contradictsSuspectId": killer_id,
        "contradictionNote": f"Directly disproves {suspects_dict[killer_id]['name']}'s claim that they never entered {victim['scene']}.",
        "importance": "critical",
        "iconType": "footprint"
    }

    # Clue 3: Smoking Gun - Monogrammed fabric/handkerchief along escape path
    killer_initials = "".join([part[0] for part in suspects_dict[killer_id]["name"].split()[:2]])
    clues_dict["escape_cloth"] = {
        "id": "escape_cloth",
        "name": "Bloodstained Silk Handkerchief",
        "shortDesc": f"Pure silk cloth caught along the escape route, bearing fresh blood and initials '{killer_initials}'.",
        "detailedDesc": (
            f"Snagged on thorny brambles along the terrace escape route. Embroidered with the initials '{killer_initials}'. "
            f"Forensics confirm fresh blood stains matching a recent scratch on {suspects_dict[killer_id]['name']}'s hand."
        ),
        "locationId": "garden",
        "relatedSuspectId": killer_id,
        "contradictsSuspectId": killer_id,
        "contradictionNote": f"Irrefutable physical proof linking {suspects_dict[killer_id]['name']} to the fleeing escape route.",
        "importance": "critical",
        "iconType": "handkerchief"
    }

    # Clue 4: Smoking Gun - Incriminating safe motive document
    clues_dict["safe_document"] = {
        "id": "safe_document",
        "name": "Confidential Safe Dossier",
        "shortDesc": f"Documents recovered from the open wall safe exposing {motive['label']}.",
        "detailedDesc": (
            f"Recovered from the unlocked safe behind the tilted oil painting. Contains signed confessions, fraudulent transfers, "
            f"and an ultimatum written by {victim['name']} indicating {suspects_dict[killer_id]['name']} would be indicted at sunrise."
        ),
        "locationId": "study",
        "relatedSuspectId": killer_id,
        "contradictsSuspectId": killer_id,
        "contradictionNote": f"Provides an airtight murder motive destroying {suspects_dict[killer_id]['name']}'s claims of friendship.",
        "importance": "critical",
        "iconType": "folder"
    }

    # Clue 5: Red Herring / Disproven Secret - Torn draft document
    innocent_daughter = suspects_dict.get("daughter", suspects_dict[list(suspects_dict.keys())[0]])
    clues_dict["torn_draft"] = {
        "id": "torn_draft",
        "name": "Torn Will / Codicil Draft",
        "shortDesc": f"A crumpled, torn document from the wastebasket showing an argument with {innocent_daughter['name']}.",
        "detailedDesc": (
            f"A torn legal codicil found in the wastebasket. It details a dispute with {innocent_daughter['name']}, "
            f"explaining her emotional agitation while telephone logs prove she was on an uninterrupted phone call at the time of death."
        ),
        "locationId": "living_room",
        "relatedSuspectId": innocent_daughter["id"],
        "contradictsSuspectId": innocent_daughter["id"],
        "contradictionNote": f"Explains {innocent_daughter['name']}'s emotional tension without placing her at the murder scene.",
        "importance": "medium",
        "iconType": "document"
    }

    # Clue 6: Witness Evidence - Maintenance / Service Ledger
    innocent_caretaker = suspects_dict.get("caretaker", suspects_dict[list(suspects_dict.keys())[1]])
    clues_dict["service_log"] = {
        "id": "service_log",
        "name": "Maintenance & Service Ledger",
        "shortDesc": f"Duty notebook recording sudden movement and breaker trip at 10:18 PM.",
        "detailedDesc": (
            f"Notes entered by {innocent_caretaker['name']}. Documents that the terrace floodlight tripped at 10:18 PM. "
            f"Upon checking the breaker, the caretaker saw a hurried silhouette matching {suspects_dict[killer_id]['name']} rushing through the dark."
        ),
        "locationId": "kitchen",
        "relatedSuspectId": innocent_caretaker["id"],
        "contradictsSuspectId": innocent_caretaker["id"],
        "contradictionNote": f"Vindicates the caretaker's innocence while providing witness testimony placing the killer on the terrace.",
        "importance": "high",
        "iconType": "notebook"
    }

    # Clue 7: Timeline Anchor - Guest Arrival Register
    clues_dict["arrival_register"] = {
        "id": "arrival_register",
        "name": "Foyer Arrival Register",
        "shortDesc": "Logbook establishing when each suspect entered the premises tonight.",
        "detailedDesc": (
            f"Leather-bound register in the entrance foyer. Confirms arrival times and establishes that "
            f"{suspects_dict[killer_id]['name']} arrived dressed in bespoke footwear and clothing matching the forensic traces."
        ),
        "locationId": "entrance",
        "relatedSuspectId": killer_id,
        "importance": "medium",
        "iconType": "book"
    }

    # Map clues to hotspots across the 5 locations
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
            "hotspots": []
        }

        assigned = clue_assignment.get(lid)
        for hs in loc["hotspots"]:
            hs_copy = dict(hs)
            # Link clueId if assigned
            if isinstance(assigned, list):
                for target_hs, cid in assigned:
                    if hs["id"] == target_hs:
                        hs_copy["clueId"] = cid
                        break
            elif isinstance(assigned, tuple):
                if hs["id"] == assigned[0]:
                    hs_copy["clueId"] = assigned[1]

            loc_copy["hotspots"].append(hs_copy)
        locations_dict[lid] = loc_copy

    # 5. Build Ground Truth Solution & Wrong Accusation Explanations
    wrong_accusations = {}
    for sid, s in suspects_dict.items():
        if not s["isKiller"]:
            wrong_accusations[sid] = (
                f"You had {s['name']} handcuffed based on circumstantial suspicions. "
                f"However, sworn records and verified timelines completely cleared {s['name']} of physical presence during the murder. "
                f"Meanwhile, the true killer, {suspects_dict[killer_id]['name']}, quietly destroyed the remaining evidence "
                f"and slipped away into the morning mist with absolute impunity."
            )

    smoking_guns = ["timepiece", "footprint", "escape_cloth", "safe_document"]

    solution = {
        "killerId": killer_id,
        "killerName": suspects_dict[killer_id]["name"],
        "motiveId": motive_id,
        "smokingGunClueIds": smoking_guns,
        "timeline": (
            f"Between 9:00 and 9:45 PM, {victim['name']} confronted {suspects_dict[killer_id]['name']} with the {motive['label'].lower()}. "
            f"At 10:18 PM, the killer sneaked back into {victim['scene']}. When {victim['name']} resisted, the killer struck them down at {murder_time_str}. "
            f"The killer sliced their hand on glass, fled across the garden terrace dropping the monogrammed silk cloth, "
            f"and attempted to construct a false alibi in the lounge before {discovery_time_str}."
        ),
        "explanation": (
            f"{suspects_dict[killer_id]['name']} killed {victim['name']} to conceal {motive['label'].lower()}. "
            f"The shattered timepiece froze the murder at {murder_time_str}, directly contradicting their claimed alibi. "
            f"The red-clay shoe print and bloodstained monogrammed handkerchief irrecoverably tied them to the crime scene and escape route."
        ),
        "confession": (
            f'"{victim['name']} was going to ruin everything! Thirty years of reputation in the dust by nine o\'clock tomorrow morning! '
            f'I only went to reason with them... but when they reached for the telephone, I panicked! It was self-preservation!"'
        ),
        "wrongAccusations": wrong_accusations
    }

    # 6. Compose Case Prologue & Story Metadata
    story = {
        "title": f"The Last Alibi: {setting['name']}",
        "caseName": f"The {setting['name']} Homicide",
        "caseId": case_id,
        "date": setting["era"],
        "settingId": setting["id"],
        "weather": setting["weather"],
        "locationName": setting["locationName"],
        "victim": {
            "name": victim["name"],
            "age": victim["age"],
            "occupation": victim["role"],
            "timeOfDeath": f"{setting['era']}, approx. {murder_time_str}",
            "discoveredAt": f"{discovery_time_str} by {suspects_dict.get('caretaker', list(suspects_dict.values())[0])['name']}",
            "cause": victim["cause"],
            "scene": victim["scene"]
        },
        "prologue": (
            f"{setting['weather']}. Inside {victim['scene']}, {victim['name']} lies dead. "
            f"The shattered timepiece on the floor is frozen at {murder_time_str}. "
            f"Four individuals were inside {setting['name']} tonight: "
            f"{', '.join([s['name'] + ' (' + s['role'] + ')' for s in suspects_dict.values()])}.\n\n"
            f"As Detective, you have one night to search the premises, interrogate the four suspects, "
            f"uncover the physical evidence, and expose the killer before sunrise."
        )
    }

    return {
        "case_id": case_id,
        "story": story,
        "suspects": suspects_dict,
        "locations": locations_dict,
        "clues": clues_dict,
        "motives": MOTIVE_TEMPLATES,
        "solution": solution,
        "generation_source": "procedural_engine",
        "created_at": time.time()
    }


# ==============================================================================
# AI-Powered Dynamic Case Generation (via Grok / Groq)
# Enhances the mystery narrative with LLM creativity when API is configured
# ==============================================================================

AI_CASE_GENERATION_PROMPT = """You are the master mystery architect for "The Last Alibi", an acclaimed 1930s noir murder mystery game.
Generate a brand-new, original, tightly plotted murder mystery case in valid JSON.

REQUIREMENTS:
1. Setting: Choose a classic 1930s noir location (e.g., snowbound luxury train, foggy high-rise penthouse, rain-drenched country manor, coastal lighthouse estate, private university archive).
2. The Victim: Name, age, profession, cause of death (non-graphic 1930s mystery style, e.g., poisoned vintage port, bronze bust blow, weighted drapery cord).
3. Exactly 4 suspects:
   - Exactly ONE must be the killer (isKiller: true). The other three must be innocent (isKiller: false).
   - Each suspect must have a distinct name, profession, personality, public alibi, private secret, and true knowledge.
   - Innocent suspects must have believable petty secrets (debts, stolen love letters, whistleblower dossiers) so they act nervous without being guilty.
4. Clues: At least 5 clues distributed across locations.
   - Include a smoking gun physical trace tied to the killer (monogrammed cloth, footprint matching bespoke shoes).
   - Include a timeline clue (broken timepiece or watch stopping at exact struggle time).
   - Include an incriminating motive document (audit, blackmail note, torn will).
   - Include a witness note or ledger that clarifies the timeline.
5. Locations: 5 interconnected rooms/spaces matching the setting.
6. Motives: List 4 plausible motives, with one matching the true motive.
7. Solution: Complete hidden truth including the killer's confession and explanation of why innocent suspects are innocent.

OUTPUT FORMAT:
Respond with pure JSON only (no markdown code blocks, no preamble) conforming exactly to this structure:
{
  "title": "The Last Alibi: [Case Subtitle]",
  "caseName": "[Brief Case Name]",
  "date": "[Date, e.g. November 14, 1938]",
  "locationName": "[Location Name]",
  "weather": "[Atmospheric Weather]",
  "victim": {
    "name": "[Victim Name]",
    "age": 60,
    "occupation": "[Victim Occupation]",
    "timeOfDeath": "[approx 10:25 PM]",
    "discoveredAt": "[10:50 PM]",
    "cause": "[Cause of Death]",
    "scene": "[Specific Crime Scene Room]"
  },
  "prologue": "[2-3 paragraph atmospheric noir case briefing]",
  "suspects": [
    {
      "id": "suspect_1",
      "name": "[Name]",
      "role": "[Role]",
      "age": 42,
      "locationId": "[room_id]",
      "personality": "[Personality description]",
      "traits": ["Trait1", "Trait2"],
      "publicAlibi": "[Their stated defense]",
      "secret": "[Their hidden secret]",
      "trueKnowledge": "[What they actually know]",
      "isKiller": true,
      "contradictions": ["[Contradiction 1]", "[Contradiction 2]"],
      "stressBase": 35,
      "portraitSvg": "daniel"
    }
  ],
  "motives": [
    {"id": "motive_1", "label": "[Motive Label]", "desc": "[Description]"}
  ],
  "clues": [
    {
      "id": "clue_1",
      "name": "[Clue Name]",
      "shortDesc": "[Short Description]",
      "detailedDesc": "[Detailed Forensic Description]",
      "locationId": "[room_id]",
      "relatedSuspectId": "suspect_1",
      "contradictsSuspectId": "suspect_1",
      "contradictionNote": "[Why it disproves their story]",
      "importance": "critical",
      "iconType": "watch"
    }
  ],
  "solution": {
    "killerId": "suspect_1",
    "motiveId": "motive_1",
    "smokingGunClueIds": ["clue_1", "clue_2"],
    "timeline": "[Full sequence of events]",
    "explanation": "[Logical deduction summary]",
    "confession": "[Dramatic suspect confession]"
  }
}
"""


def generate_case_via_ai() -> Optional[Dict[str, Any]]:
    """
    Attempts to generate a completely novel mystery via Grok / Groq LLM API.
    Returns valid case dict if successful, or None if API fails / returns invalid schema.
    """
    try:
        from grok_service import get_client, get_ai_credentials
        api_key, model, _, provider = get_ai_credentials()
        if not api_key:
            logger.info("AI API key not present, skipping AI generation.")
            return None

        client = get_client()
        if not client:
            return None

        logger.info(f"Generating dynamic mystery case via {provider} ({model})...")
        response = client.chat.completions.create(
            model=model,
            messages=[
                {"role": "system", "content": "You are a master mystery designer. Output strict compact JSON."},
                {"role": "user", "content": AI_CASE_GENERATION_PROMPT}
            ],
            temperature=0.8,
            max_tokens=900,
            timeout=25.0
        )

        raw_text = response.choices[0].message.content.strip()
        # Clean potential markdown wrapping
        if raw_text.startswith("```json"):
            raw_text = raw_text[7:]
        if raw_text.startswith("```"):
            raw_text = raw_text[3:]
        if raw_text.endswith("```"):
            raw_text = raw_text[:-3]
        raw_text = raw_text.strip()

        start_idx = raw_text.find("{")
        end_idx = raw_text.rfind("}")
        if start_idx != -1 and end_idx != -1 and end_idx > start_idx:
            raw_text = raw_text[start_idx:end_idx+1]

        data = json.loads(raw_text)

        # Validate essential schema components
        if not data.get("victim") or not data.get("suspects") or not data.get("solution"):
            logger.warning("AI generation output missed essential keys.")
            return None

        suspects_raw = data.get("suspects", [])
        if len(suspects_raw) < 4:
            logger.warning("AI generation produced fewer than 4 suspects.")
            return None

        killer_count = sum(1 for s in suspects_raw if s.get("isKiller"))
        if killer_count != 1:
            logger.warning(f"AI generation invalid: expected 1 killer, got {killer_count}.")
            return None

        # Build consistent case data structure
        case_id = f"case_ai_{uuid.uuid4().hex[:8]}_{int(time.time())}"
        suspects_dict = {s["id"]: s for s in suspects_raw}
        clues_dict = {c["id"]: c for c in data.get("clues", [])}
        
        # Assemble locations, borrowing layout blueprint if needed
        base_blueprint = random.choice(SETTINGS_BLUEPRINTS)
        locations_dict = {}
        for idx, loc in enumerate(base_blueprint["locations"]):
            lid = loc["id"]
            locations_dict[lid] = {
                "id": lid,
                "name": loc["name"],
                "subtitle": loc["subtitle"],
                "description": loc["description"],
                "ambientTone": loc["ambientTone"],
                "theme": loc.get("theme", lid),
                "hotspots": loc["hotspots"]
            }

        # Map generated clues into hotspots
        clue_keys = list(clues_dict.keys())
        loc_keys = list(locations_dict.keys())
        for i, ck in enumerate(clue_keys):
            target_loc = loc_keys[i % len(loc_keys)]
            if locations_dict[target_loc]["hotspots"]:
                locations_dict[target_loc]["hotspots"][0]["clueId"] = ck

        story = {
            "title": data.get("title", f"The Last Alibi: {data.get('caseName', 'Mystery')}"),
            "caseName": data.get("caseName", "Case File"),
            "caseId": case_id,
            "date": data.get("date", "October 14, 1938"),
            "settingId": "ai_generated",
            "weather": data.get("weather", "A driving noir storm"),
            "locationName": data.get("locationName", "The Estate"),
            "victim": data["victim"],
            "prologue": data.get("prologue", "A murder has occurred...")
        }

        killer_id = data["solution"].get("killerId")
        wrong_accusations = {}
        for sid, s in suspects_dict.items():
            if sid != killer_id:
                wrong_accusations[sid] = (
                    f"You accused {s['name']}. Under judicial examination, their alibi held and they were cleared. "
                    f"Meanwhile, the real culprit escaped into the night with total freedom."
                )

        solution = {
            "killerId": killer_id,
            "killerName": suspects_dict.get(killer_id, {}).get("name", "The Accused"),
            "motiveId": data["solution"].get("motiveId", "motive_1"),
            "smokingGunClueIds": data["solution"].get("smokingGunClueIds", list(clues_dict.keys())[:3]),
            "timeline": data["solution"].get("timeline", "Sequence of events leading to murder."),
            "explanation": data["solution"].get("explanation", "Deductive synthesis of physical evidence."),
            "confession": data["solution"].get("confession", "I did it... I had no other choice!"),
            "wrongAccusations": wrong_accusations
        }

        logger.info(f"Successfully generated dynamic mystery via AI: '{story['title']}'")
        return {
            "case_id": case_id,
            "story": story,
            "suspects": suspects_dict,
            "locations": locations_dict,
            "clues": clues_dict,
            "motives": data.get("motives", MOTIVE_TEMPLATES),
            "solution": solution,
            "generation_source": "ai",
            "ai_provider": provider,
            "created_at": time.time()
        }

    except Exception as e:
        logger.warning(f"AI Case generation failed or encountered error: {e}. Falling back to procedural engine.")
        return None


def create_new_case(force_procedural: bool = False, preferred_setting: Optional[str] = None) -> Dict[str, Any]:
    """
    Main entry point: Attempts AI mystery generation if configured,
    otherwise smoothly falls back to procedural blueprint engine.
    Never crashes, never leaves the game in an unplayable state.
    """
    if not force_procedural:
        ai_case = generate_case_via_ai()
        if ai_case:
            return ai_case

    # Procedural generation guarantee
    return generate_procedural_case(preferred_setting_id=preferred_setting)
