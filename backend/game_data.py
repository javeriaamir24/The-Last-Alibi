"""
The Last Alibi - Murder Mystery Game Data
Case: The Midnight Study Murder (October 14, 1938)
"""

GAME_STORY = {
    "title": "The Last Alibi",
    "caseName": "The Midnight Study Murder",
    "date": "October 14, 1938",
    "victim": {
        "name": "Arthur Vance",
        "age": 62,
        "occupation": "Tycoon & Senior Managing Partner, Sterling-Vance Holdings",
        "timeOfDeath": "October 14th, 10:15 PM – 10:30 PM",
        "discoveredAt": "10:48 PM by Michael Hayes (Caretaker)",
        "cause": "Blunt force trauma to the occipital bone from an antique bronze sculpture, followed by asphyxiation.",
        "scene": "Private Ground-Floor Study, Vance Manor"
    },
    "prologue": (
        "Rain hammers relentlessly against the leaded windows of Vance Manor. Inside the private ground-floor study, "
        "62-year-old financial magnate Arthur Vance lies dead beside his overturned mahogany desk. The heavy bronze "
        "paperweight on the floor bears faint wiped stains; his shattered pocket watch is frozen at 10:22 PM.\n\n"
        "Four people were inside the estate grounds tonight: his estranged daughter Sarah, his suave business partner "
        "Daniel Sterling, the reclusive caretaker Michael Hayes, and his sharp executive secretary Victoria Cross.\n\n"
        "As Detective Vance, you have one night to inspect the manor, interrogate the four suspects, unearth the buried "
        "evidence, and expose the killer before the morning train departs."
    )
}

# Complete suspect profiles with secrets and solution metadata (kept on backend)
SUSPECTS = {
    "sarah": {
        "id": "sarah",
        "name": "Sarah Vance",
        "role": "Victim's Estranged Daughter",
        "age": 27,
        "locationId": "living_room",
        "personality": "Emotional, haughty, defensive, intelligent, grief-stricken under a cynical facade.",
        "traits": ["Defensive", "Emotional", "Sharp-tongued"],
        "publicAlibi": "I was exhausted. After a quiet supper, I retired to my second-floor bedroom before 9:30 PM and didn't step foot downstairs until the caretaker's screams woke the house.",
        "secret": "Had a vicious argument with Arthur at 9:00 PM over her massive debts. Arthur threatened to rewrite his will and disinherit her completely.",
        "trueKnowledge": "She tore up Arthur's draft will in a fury and threw it into the living room wastebasket around 9:15 PM. She then went upstairs and was on a phone call with her college friend till 10:35 PM.",
        "isKiller": False,
        "contradictions": [
            "The torn draft in the living room wastebasket proves she didn't just 'have a quiet supper'."
        ],
        "stressBase": 25,
        "portraitSvg": "sarah"
    },
    "daniel": {
        "id": "daniel",
        "name": "Daniel Sterling",
        "role": "Business Partner & Co-Director",
        "age": 42,
        "locationId": "entrance",
        "personality": "Calm, manipulative, confident, slick, calculates every syllable, hides panic behind a charming aristocrat smirk.",
        "traits": ["Calculating", "Manipulative", "Unflappable"],
        "publicAlibi": "Arthur and I met in the study at 9:30 PM to sign standard lease renewals. I left him in grand spirits by 9:50 PM. Afterward, I stayed right here in the living room sipping bourbon by the fire until 10:45 PM. I never went back into that study.",
        "secret": "Arthur discovered Daniel was siphoning $1.4 million in offshore shell accounts. Arthur planned to deliver the audit to federal prosecutors at 9:00 AM.",
        "trueKnowledge": (
            "At 10:18 PM, Daniel sneaked back through the garden terrace to beg or steal the audit report. When Arthur refused and picked up the telephone, "
            "Daniel struck him with the bronze sculpture, staging the broken watch at 10:22 PM. In the scuffle, Daniel sliced his hand, dropped his silk "
            "handkerchief in the rosebushes, and tracked red clay mud from the fountain back into the study."
        ),
        "isKiller": True,
        "motive": "Imminent federal indictment and ruin for $1.4 million corporate embezzlement.",
        "contradictions": [
            "Claims he never left the living room after 9:50 PM, but size 11 red clay footprints matching his bespoke brogues were found inside the study behind Arthur's desk.",
            "Claims he was never near the garden in the rain, but his monogrammed silk handkerchief ('D.S.') stained with fresh blood was caught in the terrace rosebushes.",
            "Claims his business with Arthur was amicable, but the safe contains a forensic audit showing Daniel's fraudulent signatures and an ultimatum.",
            "The living room was confirmed empty around 10:20 PM by Michael Hayes."
        ],
        "stressBase": 35,
        "portraitSvg": "daniel"
    },
    "michael": {
        "id": "michael",
        "name": "Michael Hayes",
        "role": "Head Caretaker & Groundskeeper",
        "age": 58,
        "locationId": "kitchen",
        "personality": "Nervous, soft-spoken, observant, fidgets constantly with an oily tea towel, terrified of police.",
        "traits": ["Nervous", "Observant", "Timid"],
        "publicAlibi": "I was down in the basement boiler room and then the kitchen peeling potatoes. I didn't see or hear a soul until I brought Mr. Vance his midnight tea and discovered him.",
        "secret": "He was outside the study terrace near 10:20 PM checking a tripped garden lamp. He saw a man in a tailored charcoal suit and silk tie (Daniel) frantically slip through the rain into the rose path.",
        "trueKnowledge": "Michael has a 20-year-old burglary record; he feared the police would immediately blame the ex-con groundskeeper, so he kept quiet out of pure survival.",
        "isKiller": False,
        "contradictions": [
            "Claims he was in the boiler room all night, but the service bell log and tripped fuse confirm he was outside the terrace around 10:20 PM."
        ],
        "stressBase": 45,
        "portraitSvg": "michael"
    },
    "victoria": {
        "id": "victoria",
        "name": "Victoria Cross",
        "role": "Executive Personal Assistant",
        "age": 31,
        "locationId": "garden",
        "personality": "Crisp, hyper-competent, analytical, stoic, observes everything with clinical detachment.",
        "traits": ["Analytical", "Observant", "Composed"],
        "publicAlibi": "I was organizing corporate archives in the east library wing until 10:00 PM, then retired to the guest annex to read. I have no personal stake in Mr. Vance's private affairs.",
        "secret": "She personally gathered the incriminating forensic audit documents that exposed Daniel's embezzlement and handed them to Arthur at 8:00 PM.",
        "trueKnowledge": "She knows the safe code and knew Arthur was going to ruin Daniel. She suspects Daniel did it, but won't speak without seeing whether the detective has real proof.",
        "isKiller": False,
        "contradictions": [
            "Claims she had no personal stake, but she drafted the devastating forensic dossier."
        ],
        "stressBase": 15,
        "portraitSvg": "victoria"
    }
}

# Forensic clues distributed in the manor
CLUES = {
    "pocket_watch": {
        "id": "pocket_watch",
        "name": "Shattered Gold Pocket Watch",
        "shortDesc": "Victim's pocket watch stopped precisely at 10:22 PM with a cracked crystal.",
        "detailedDesc": "Found gripped in Arthur Vance's cold fingers. The glass face is shattered and the balance wheel jammed, freezing the hands at exactly 10:22 PM. This establishes the exact time of the murder struggle.",
        "locationId": "study",
        "relatedSuspectId": "daniel",
        "contradictsSuspectId": "daniel",
        "contradictionNote": "Daniel claims he was calmly drinking bourbon in the living room between 9:50 and 10:45 PM, but Arthur died at 10:22 PM.",
        "importance": "critical",
        "iconType": "watch"
    },
    "torn_will": {
        "id": "torn_will",
        "name": "Torn Will Draft",
        "shortDesc": "A crumpled draft document from the living room wastebasket disinheriting Sarah.",
        "detailedDesc": "A legal codicil drafted this afternoon. It states: 'Due to ongoing reckless fiscal behavior, Sarah Vance is hereby stripped of all residue estate entitlements.' Sarah's teardrop stains mark the paper.",
        "locationId": "living_room",
        "relatedSuspectId": "sarah",
        "contradictsSuspectId": "sarah",
        "contradictionNote": "Contradicts Sarah's claim that she had a peaceful evening without any confrontation.",
        "importance": "medium",
        "iconType": "document"
    },
    "muddy_footprint": {
        "id": "muddy_footprint",
        "name": "Muddy Red-Clay Shoe Print",
        "shortDesc": "Size 11 footprint with distinctive diamond-groove leather brogue tread behind the desk.",
        "detailedDesc": "A wet footprint made of damp red clay soil found behind the victim's mahogany desk. Red clay only exists in Vance Manor along the garden fountain path. The shoe matches size 11 bespoke Italian dress brogues — the exact brand Daniel Sterling wears.",
        "locationId": "study",
        "relatedSuspectId": "daniel",
        "contradictsSuspectId": "daniel",
        "contradictionNote": "Daniel swore on his honor he never entered the study after 9:50 PM and never went out into the rain.",
        "importance": "critical",
        "iconType": "footprint"
    },
    "bloodstained_handkerchief": {
        "id": "bloodstained_handkerchief",
        "name": "Monogrammed Silk Handkerchief",
        "shortDesc": "Pure white silk handkerchief caught in the terrace rose thorns, stained with fresh blood and initials 'D.S.'.",
        "detailedDesc": "Found snagged on sharp rose thorns right outside the study terrace door along the escape path. Embroidered in silver thread with the monogram 'D.S.' (Daniel Sterling). Faint blood stains along the hem match a fresh cut on Daniel's right knuckle.",
        "locationId": "garden",
        "relatedSuspectId": "daniel",
        "contradictsSuspectId": "daniel",
        "contradictionNote": "Irrefutable physical link connecting Daniel Sterling to the study terrace escape route during the rain.",
        "importance": "critical",
        "iconType": "handkerchief"
    },
    "audit_dossier": {
        "id": "audit_dossier",
        "name": "Forensic Audit Dossier",
        "shortDesc": "Confidential report from Arthur's locked safe showing Daniel's $1.4M embezzlement.",
        "detailedDesc": "Recovered from the concealed wall safe behind the maritime portrait. Contains signed promissory notes, wire transfers to Cayman accounts, and an official notice drafted by Arthur declaring Daniel will be handed to federal prosecutors tomorrow at 9:00 AM.",
        "locationId": "study",
        "relatedSuspectId": "daniel",
        "contradictsSuspectId": "daniel",
        "contradictionNote": "Destroys Daniel's story of an 'amicable partnership' and provides an airtight murder motive.",
        "importance": "critical",
        "iconType": "folder"
    },
    "caretaker_log": {
        "id": "caretaker_log",
        "name": "Maintenance Log & Fuse Ticket",
        "shortDesc": "Logbook showing garden circuit trip at 10:18 PM and service bell buzz at 10:21 PM.",
        "detailedDesc": "A grease-stained notebook on the kitchen table. Notes that the garden terrace floodlight blew a fuse at 10:18 PM. Michael went out to fix it and noted seeing a dark silhouette in a tailored suit fleeing toward the rose path.",
        "locationId": "kitchen",
        "relatedSuspectId": "michael",
        "contradictsSuspectId": "michael",
        "contradictionNote": "Contradicts Michael's claim that he stayed in the boiler room all night.",
        "importance": "high",
        "iconType": "notebook"
    },
    "guest_register": {
        "id": "guest_register",
        "name": "Foyer Arrival Register",
        "shortDesc": "Foyer book recording arrival times of all manor guests tonight.",
        "detailedDesc": "Leather-bound logbook in the entrance foyer. Records: Victoria Cross (8:00 PM), Sarah Vance (8:45 PM), Daniel Sterling (9:25 PM). Daniel arrived wearing an expensive charcoal suit and bespoke Italian brogues.",
        "locationId": "entrance",
        "relatedSuspectId": "daniel",
        "importance": "medium",
        "iconType": "book"
    }
}

# Manor locations and clickable hotspots
LOCATIONS = {
    "entrance": {
        "id": "entrance",
        "name": "Grand Foyer & Hall",
        "subtitle": "The gateway to Vance Manor",
        "description": "Towering mahogany pillars, a marble floor slick with rain puddles, and a grandfather clock ticking solemnly.",
        "ambientTone": "Echoing raindrops and ticking pendulum",
        "hotspots": [
            {
                "id": "hs_register",
                "label": "Guest Arrival Register",
                "type": "clue",
                "clueId": "guest_register",
                "x": 28,
                "y": 62,
                "description": "A leather-bound registry resting on an ornate carved pedestal.",
                "icon": "book"
            },
            {
                "id": "hs_coat",
                "label": "Damp Trench Coat",
                "type": "flavor",
                "x": 74,
                "y": 48,
                "description": "A charcoal cashmere coat hanging on the brass rack. The hem is wet with rain and smells faintly of crushed roses.",
                "icon": "shirt"
            },
            {
                "id": "hs_clock",
                "label": "Grandfather Clock",
                "type": "flavor",
                "x": 50,
                "y": 35,
                "description": "A majestic German clock from 1890. Its brass pendulum swings with rhythmic finality.",
                "icon": "clock"
            }
        ]
    },
    "living_room": {
        "id": "living_room",
        "name": "The Drawing Room",
        "subtitle": "Where Sarah Vance waits by the dying hearth",
        "description": "Deep Persian carpets, high leather armchairs, and smoldering oak logs casting long shadows across book-lined walls.",
        "ambientTone": "Crackling embers and distant thunder",
        "hotspots": [
            {
                "id": "hs_wastebasket",
                "label": "Brass Wastebasket",
                "type": "clue",
                "clueId": "torn_will",
                "x": 65,
                "y": 72,
                "description": "A crumpled parchment sits inside the wastebasket beside the leather armchair.",
                "icon": "trash"
            },
            {
                "id": "hs_decanter",
                "label": "Whiskey Decanter",
                "type": "flavor",
                "x": 35,
                "y": 52,
                "description": "A crystal carafe of 25-year scotch. A single crystal tumbler sits half-empty with melted ice cubes.",
                "icon": "glass"
            },
            {
                "id": "hs_hearth",
                "label": "Stone Fireplace",
                "type": "flavor",
                "x": 50,
                "y": 40,
                "description": "Embers glow cherry-red in the ornate fireplace. The scent of pine and charred paper lingers.",
                "icon": "flame"
            }
        ]
    },
    "study": {
        "id": "study",
        "name": "Arthur Vance's Study",
        "subtitle": "The Crime Scene",
        "description": "The air smells of old leather, spilled black ink, and cold rainwater blowing through the terrace latch. Arthur Vance lies beside his overturned desk.",
        "ambientTone": "Wind howling through cracked terrace glass",
        "hotspots": [
            {
                "id": "hs_watch",
                "label": "Shattered Pocket Watch",
                "type": "clue",
                "clueId": "pocket_watch",
                "x": 44,
                "y": 68,
                "description": "Gripped in the victim's outstretched hand on the floor rug.",
                "icon": "watch"
            },
            {
                "id": "hs_footprint",
                "label": "Red Clay Footprint",
                "type": "clue",
                "clueId": "muddy_footprint",
                "x": 62,
                "y": 74,
                "description": "A distinct red-clay shoe print stamped onto the cream Persian carpet behind the desk.",
                "icon": "footprint"
            },
            {
                "id": "hs_safe",
                "label": "Concealed Wall Safe",
                "type": "clue",
                "clueId": "audit_dossier",
                "x": 78,
                "y": 36,
                "description": "Swung ajar behind a tilted oil painting of a clipper ship in storm.",
                "icon": "safe"
            },
            {
                "id": "hs_terrace_door",
                "label": "Terrace French Door",
                "type": "flavor",
                "x": 18,
                "y": 45,
                "description": "Glass door leading outside to the garden colonnade. The bolt is pulled back and raindrops puddle inside.",
                "icon": "door"
            }
        ]
    },
    "kitchen": {
        "id": "kitchen",
        "name": "The Manor Kitchen",
        "subtitle": "Sanctuary of Michael Hayes",
        "description": "Cast-iron cookstoves, hanging copper pans, and shelves of preserves. Warm steam rises from an iron kettle on the range.",
        "ambientTone": "Hissing kettle steam and clinking crockery",
        "hotspots": [
            {
                "id": "hs_log",
                "label": "Caretaker's Notebook",
                "type": "clue",
                "clueId": "caretaker_log",
                "x": 32,
                "y": 60,
                "description": "An open, dog-eared notebook on the oak prep table next to an oil lamp.",
                "icon": "notebook"
            },
            {
                "id": "hs_bell_board",
                "label": "Servants' Bell Board",
                "type": "flavor",
                "x": 68,
                "y": 35,
                "description": "Vintage annunciator box on the wall. The indicator for 'Private Study' remains mechanically tilted down.",
                "icon": "bell"
            },
            {
                "id": "hs_boots",
                "label": "Mudroom Rubber Boots",
                "type": "flavor",
                "x": 80,
                "y": 78,
                "description": "Heavy green rubber Wellington boots caked with ordinary garden loam, size 9 with wide tread.",
                "icon": "footwear"
            }
        ]
    },
    "garden": {
        "id": "garden",
        "name": "Conservatory & Fountain Terrace",
        "subtitle": "Rain-swept grounds outside the study",
        "description": "Stone balustrades drenched in cold downpour, dripping stone gargoyles, and an ornate fountain surrounded by deep red clay flowerbeds.",
        "ambientTone": "Torrential rain lashing against stone",
        "hotspots": [
            {
                "id": "hs_handkerchief",
                "label": "Caught Silk Cloth",
                "type": "clue",
                "clueId": "bloodstained_handkerchief",
                "x": 48,
                "y": 65,
                "description": "A white fabric snagged in the dripping thorny rosebushes beside the fountain path.",
                "icon": "handkerchief"
            },
            {
                "id": "hs_fountain",
                "label": "Red Clay Basin",
                "type": "flavor",
                "x": 75,
                "y": 50,
                "description": "The stone fountain's flowerbeds are filled with distinctive imported Georgia red clay, churned up by rapid footfalls.",
                "icon": "droplet"
            },
            {
                "id": "hs_colonnade",
                "label": "Covered Colonnade",
                "type": "flavor",
                "x": 20,
                "y": 40,
                "description": "Arched stone walkway offering shelter from the deluge, overlooking the dark manor grounds.",
                "icon": "columns"
            }
        ]
    }
}

MOTIVES = [
    {
        "id": "embezzlement",
        "label": "Corporate Embezzlement & Imminent Arrest",
        "desc": "To prevent $1.4M fraudulent offshore transactions from being turned over to federal prosecutors tomorrow morning."
    },
    {
        "id": "inheritance",
        "label": "Estate Disinheritance & Will Dispute",
        "desc": "In rage over being stripped of all hereditary inheritance in Arthur's revised will draft."
    },
    {
        "id": "burglary",
        "label": "Panic Over Prior Criminal Record",
        "desc": "A terrified confrontation when caught loitering near the study safe."
    },
    {
        "id": "silencing",
        "label": "Silencing a Whistleblower",
        "desc": "A preemptive strike to bury audit documents prepared for the board."
    }
]

# Ground Truth Solution definition
SOLUTION = {
    "killerId": "daniel",
    "motiveId": "embezzlement",
    "smokingGunClueIds": ["bloodstained_handkerchief", "muddy_footprint", "audit_dossier", "pocket_watch"]
}


def get_public_suspects():
    """Returns safe suspect representations with no spoiler fields."""
    return [
        {
            "id": s["id"],
            "name": s["name"],
            "role": s["role"],
            "age": s["age"],
            "locationId": s["locationId"],
            "personality": s["personality"],
            "traits": s["traits"],
            "publicAlibi": s["publicAlibi"],
            "stressBase": s["stressBase"],
            "portraitSvg": s.get("portraitSvg", s["id"])
        }
        for s in SUSPECTS.values()
    ]


def calculate_stress_state(stress: int) -> str:
    """Classifies numerical stress into psychological posture."""
    if stress < 30:
        return "composed"
    if stress < 60:
        return "guarded"
    if stress < 85:
        return "defensive"
    return "cracking"


def evaluate_question_tension(question: str, presented_clue_id: str | None = None, suspect_id: str | None = None) -> tuple[int, bool]:
    """Calculates stress delta and checks if presented clue contradicts suspect."""
    q = (question or "").lower()
    delta = 5
    contradiction = False

    suspect = SUSPECTS.get(suspect_id) if suspect_id else None
    presented_clue = CLUES.get(presented_clue_id) if presented_clue_id else None

    if presented_clue:
        delta += 15
        if presented_clue.get("contradictsSuspectId") == suspect_id:
            delta += 10
            contradiction = True

    high_stress_keywords = [
        "blood", "murder", "kill", "handkerchief", "footprint", "clay", "safe",
        "audit", "embezzle", "embezzlement", "fraud", "10:22", "watch", "lie",
        "liar", "confess", "arrest", "stole", "weapon", "cut", "wound"
    ]
    medium_stress_keywords = [
        "where were you", "alibi", "terrace", "garden", "argument", "will", "money",
        "debt", "foyer", "witness", "alone", "time", "clock", "police", "knife", "statue"
    ]
    calming_keywords = [
        "sorry", "condolences", "calm down", "breathe", "water", "tea", "help me understand",
        "take your time", "no rush"
    ]

    if any(kw in q for kw in high_stress_keywords):
        delta += 12
    elif any(kw in q for kw in medium_stress_keywords):
        delta += 7
    elif any(kw in q for kw in calming_keywords):
        delta -= 8

    return delta, contradiction


def get_fallback_script(suspect_id: str, question: str, stress: int, presented_clue_id: str | None = None) -> str:
    """Rich atmospheric noir dialogue fallback engine when AI is unavailable."""
    q = (question or "").lower()
    clue = CLUES.get(presented_clue_id) if presented_clue_id else None

    if clue:
        if suspect_id == "daniel":
            if clue["id"] == "bloodstained_handkerchief":
                if stress > 70:
                    return "That... that handkerchief?! Where did you find that?! Anyone could have stolen a monogrammed napkin from my coat pocket! You're trying to frame me, Detective!"
                return "A white handkerchief with 'D.S.'? Hundreds of gentlemen in high society carry similar monograms. How it ended up among thorny rosebushes in Arthur's rain-soaked garden is frankly a mystery to me."
            if clue["id"] == "muddy_footprint":
                if stress > 65:
                    return "Bespoke Italian brogues aren't unique to me! Half the board members at the Exchange buy from the same shoemaker on Savile Row! It proves nothing!"
                return "Red clay? I assure you, Detective, my shoes have not touched garden soil tonight. Inspect my trousers if you must—I've remained indoors by the fire."
            if clue["id"] == "audit_dossier":
                return "An internal audit? Arthur and I had routine corporate reconciliations underway. Those numbers were a dispute between accountants, not a blood vendetta. Business is tough, Detective, but murder is absurd."
            if clue["id"] == "pocket_watch":
                return "Frozen at 10:22 PM? Fascinating. And as I've stated before, at 10:22 PM I was seated in the drawing room nursing twenty-year-old scotch. You have no witness to place me in that room."

        if suspect_id == "sarah":
            if clue["id"] == "torn_will":
                return "Fine! Yes, Father threatened to disinherit me! We had a screaming row at nine o'clock and I shredded his draft! But I went straight upstairs to my room afterward. I hated his arrogance, but he was still my father... I didn't lay a finger on him!"
            return "I don't know what that object has to do with me. Check Father's business cronies if you want someone with blood on their hands."

        if suspect_id == "michael":
            if clue["id"] == "caretaker_log":
                return "I... I wrote that log, yes sir. The terrace light died around 10:18. When I stepped outside to reset the breaker, I swear on my mother's grave I saw someone in a dark bespoke suit rush through the rose garden! It wasn't me, Detective, please!"
            return "I'm just the caretaker here, sir. I mind the stoves and the boilers. I don't touch Mr. Vance's fine things."

        if suspect_id == "victoria":
            if clue["id"] == "audit_dossier":
                return "You found it in the safe. Good. I prepared that audit for Mr. Vance. Daniel Sterling had siphoned $1.4 million into offshore accounts. Mr. Vance was going to have Daniel arrested tomorrow morning. Daniel knew it."
            return "A significant piece of evidence, Detective. If you analyze the timeline, you will see who had the motive and the panic to strike tonight."

    # General topical fallback queries
    if suspect_id == "daniel":
        if any(w in q for w in ["where", "alibi", "10", "time"]):
            if stress > 70:
                return "I've told you three times already! I was in the living room! Why are you badgering me when Arthur's deadbeat daughter was threatening him over the will all afternoon?!"
            return "As I told the officer upon arrival: Arthur and I finished our business review before 9:50 PM. I left the study, poured a bourbon, and read the evening papers by the hearth."
        if any(w in q for w in ["relationship", "arthur", "partner"]):
            return "Arthur and I built Sterling-Vance into an empire over twelve years. We had disagreements on portfolio management, naturally, but we were brothers in commerce."
        if any(w in q for w in ["kill", "murder", "struck", "weapon"]):
            if stress > 80:
                return "Watch your tone, Detective! I have the finest defense attorneys in the state on retainer. You dare insinuate I had anything to do with Arthur's tragic demise?!"
            return "A grotesque act of violence. Arthur was a stubborn man who made enemies in city zoning and banking. You should look outside these walls, not at his grieving partner."
        if any(w in q for w in ["michael", "caretaker"]):
            return "The old groundskeeper? Hayes has a criminal record, you know. Arthur hired him out of charity. If you ask me, a former burglar in the house is your most obvious culprit."
        if any(w in q for w in ["sarah", "daughter"]):
            return "Sarah has had astronomical debts from gambling in Monaco. Arthur told me tonight he was cutting her out of his estate. She was furious when she arrived."
        if stress > 75:
            return "This line of questioning is becoming tedious. Present your accusations formally or let me call my solicitors."
        return "I am cooperating fully with the constabulary, Detective. Ask your questions, but pray don't waste time on wild corporate conspiracies."

    if suspect_id == "sarah":
        if any(w in q for w in ["argument", "will", "money", "father"]):
            return "Father never understood my life! He used his money like a leash. Yes, we shouted at 9:00 PM, but I slammed the door and stayed in my room. You can check my telephone records—I called a friend until half past ten."
        if "daniel" in q:
            return "Daniel Sterling is a venomous snake in a silk tie. Father was suspicious of him all week. If anyone had everything to lose tonight, it was Daniel."
        if any(w in q for w in ["where", "alibi", "10"]):
            return "Upstairs in the guest wing bedroom, crying my eyes out into a pillow. You think I wanted him dead? He was cold, but he was my only family left."
        return "I feel numb, Detective. Vance Manor has always felt like a tomb, and now Father has made it official."

    if suspect_id == "michael":
        if any(w in q for w in ["see", "saw", "terrace", "garden", "silhouette"]):
            return "I... I shouldn't say, but I saw a man in a dark tailored suit crossing from the study terrace into the rain toward the front drive around 10:20 PM! He had something white wrapped around his knuckles!"
        if any(w in q for w in ["where", "alibi"]):
            return "Down by the boiler, sir! Then up to check the garden breaker when the terrace floodlight popped. I never went inside the study until I brought up the silver tea tray."
        return "Please don't lock me up, Detective. I turned my life around twenty years ago. Mr. Vance gave me honest bread and a roof. I wouldn't harm him!"

    if suspect_id == "victoria":
        if any(w in q for w in ["safe", "audit", "document", "embezzle"]):
            return "The audit report in the wall safe holds the key to this entire tragedy. Daniel Sterling was laundering company capital. Mr. Vance was going to ruin him in the morning press."
        if "daniel" in q:
            return "Watch Mr. Sterling's hands when you press him about the terrace garden. His composure is an act. He arrived in bespoke Italian shoes—notice the red clay stains on the manor rugs."
        return "I keep Mr. Vance's appointments and his ledgers, Detective. If you want the truth, examine the numbers and the timeline. Facts do not lie."

    return "I've told you what I know, Detective. Look closely at the evidence left in the manor."


def evaluate_accusation_verdict(suspect_id: str, motive_id: str | None = None, evidence_id: str | None = None) -> dict:
    """Predefined ground truth solution validation for final accusation."""
    suspect = SUSPECTS.get(suspect_id)
    if not suspect:
        return {
            "correct": False,
            "title": "Invalid Suspect",
            "headline": "UNKNOWN PERSON ACCUSED",
            "summary": "No such person exists within Vance Manor.",
            "verdict": "The indictment could not be processed.",
            "rating": "Disqualified"
        }

    if suspect.get("isKiller"):
        return {
            "correct": True,
            "suspect": suspect["name"],
            "title": "CASE SOLVED — THE LAST ALIBI SHATTERED",
            "headline": "TYCOON'S PARTNER ARRESTED IN MIDNIGHT STUDY MURDER",
            "summary": (
                "You cornered Daniel Sterling with undeniable physical and documentary evidence. Faced with the red-clay "
                "brogue impression matching his bespoke Italian shoes, his bloodstained monogrammed handkerchief discarded in "
                "the rosebushes, and the $1.4 million forensic audit in Arthur's safe, Sterling's aristocratic smirk dissolved."
            ),
            "confession": (
                '"Arthur was going to ruin me! Over a petty accounting dispute! Thirty years of reputation in the dust by '
                'nine o\'clock tomorrow morning! I went to his study to reason with him... but he reached for the phone. '
                'I picked up the bronze statue... it was self-preservation!"'
            ),
            "verdict": (
                "Daniel Sterling was escorted from Vance Manor in handcuffs as the morning sun broke through the storm clouds. "
                "Sarah Vance was cleared of all suspicion, while caretaker Michael Hayes and assistant Victoria Cross provided "
                "sworn testimony ensuring a swift conviction. Justice was served at Vance Manor."
            ),
            "rating": "Master Detective (Rank S)"
        }
    else:
        if suspect_id == "sarah":
            wrong_explanation = (
                "You had Sarah Vance handcuffed based on her heated argument and the torn draft will. However, telephone "
                "exchange logs proved Sarah was sobbing on an unbroken trunk call with her confidante from 10:05 PM to 10:35 PM. "
                "Meanwhile, Daniel Sterling slipped out of the manor before dawn, boarding a steamer for South America with "
                "$1.4 million in embezzled wealth. An innocent grieving daughter was framed, while the true killer escaped into the night."
            )
        elif suspect_id == "michael":
            wrong_explanation = (
                "You arrested Michael Hayes, the frightened groundskeeper, pointing to his prior criminal history and proximity "
                "to the terrace. But forensic analysis of Michael's heavy rubber mud-boots completely mismatched the size 11 "
                "diamond-tread dress brogues imprinted in red clay behind Arthur's desk. Daniel Sterling vanished into the morning fog, "
                "leaving a ruined estate and an innocent working man wrongfully imprisoned."
            )
        elif suspect_id == "victoria":
            wrong_explanation = (
                "You accused Victoria Cross, Arthur's analytical assistant. But Victoria was the whistleblower who risked her "
                "career to compile the forensic audit against Daniel Sterling. She had zero financial motive and no marks of struggle. "
                "With your investigation diverted onto the innocent secretary, Daniel Sterling destroyed the paper trail and escaped justice."
            )
        else:
            wrong_explanation = "The evidence against the accused party failed under judicial examination."

        return {
            "correct": False,
            "suspect": suspect["name"],
            "title": "WRONG ACCUSATION — THE KILLER WALKS FREE",
            "headline": "WRONGFUL ARREST AT VANCE MANOR AS REAL KILLER SLIPS AWAY",
            "summary": wrong_explanation,
            "verdict": (
                f"The evidence against {suspect['name']} crumbled under legal scrutiny. The real murderer had an airtight motive, "
                "matching shoe prints, and bloody silk left on the estate grounds—all overlooked by your deduction."
            ),
            "rating": "Case Unsolved"
        }
