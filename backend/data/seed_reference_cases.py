"""
Curated Reference Dataset Builder for The Last Alibi.
Contains 52 structured, public-record criminal investigation records:
- Dataset A: 32 concluded/solved/acquitted/overturned murder & homicide trials
- Dataset B: 20 unresolved or inconclusive documented investigations

Editorial safeguards:
- Strictly non-graphic, factual, neutral legal descriptions.
- Unconvicted, acquitted, or overturned individuals are NEVER labeled as murderers.
- Verified findings are separated from reported claims/allegations.
- Every record marked verified=True carries a real public Wikipedia/archive URL
  for provenance. Records without a directly checked URL carry verified=False.
- Used strictly as structural inspiration for fictional mysteries.
"""

import json
import sys
from pathlib import Path

BACKEND_DIR = Path(__file__).resolve().parent.parent
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

from pipeline.validate_dataset import validate_dataset

PROCESSED_FILE = BACKEND_DIR / "data" / "processed" / "reference_cases.json"
RAW_SAMPLE_DIR = BACKEND_DIR / "data" / "raw"

NOTE_VERIFIED = (
    "Structural metadata summarized from public legal/historical reference; "
    "source URL recorded for provenance. Used strictly as inspiration for fictional mysteries."
)
NOTE_UNVERIFIED = (
    "Structural summary from general historical legal knowledge; "
    "source_url pending direct verification. Used strictly as inspiration for fictional mysteries."
)


def _rec(
    case_id: str,
    dataset_category: str,
    title: str,
    source_type: str,
    case_status: str,
    documented_outcome: str,
    jurisdiction: str,
    year: int,
    setting: str,
    relationship_category: str,
    motive_category: str,
    evidence_categories: list,
    investigation_patterns: list,
    summary: str,
    structural_lessons: str,
    source_url: str = "",
    verified: bool = False,
    verified_findings: list | None = None,
    reported_claims: list | None = None,
    contradictions: list | None = None,
    missing_evidence: list | None = None,
    alternative_explanations: list | None = None,
    unresolved_questions: list | None = None,
    timeline: list | None = None,
    witness_accounts: list | None = None,
    discoveries: list | None = None,
    challenges: list | None = None,
):
    is_v = bool(verified and source_url.startswith("https://"))
    return {
        "case_id": case_id,
        "dataset_category": dataset_category,
        "title": title,
        "source_type": source_type,
        "case_status": case_status,
        "documented_outcome": documented_outcome,
        "jurisdiction": jurisdiction,
        "year": year,
        "setting": setting,
        "relationship_category": relationship_category,
        "motive_category": motive_category,
        "victim_info": {"role_or_background": "Public-record victim profile (redacted/generalized for fictional adaptation)", "discovery_context": setting},
        "verified_findings": verified_findings or [],
        "reported_claims_or_allegations": reported_claims or [],
        "investigation_timeline": timeline or [],
        "evidence_categories": evidence_categories,
        "witness_accounts": witness_accounts or [],
        "contradictions": contradictions or [],
        "investigative_discoveries": discoveries or [],
        "investigative_challenges": challenges or [],
        "missing_evidence": missing_evidence or [],
        "alternative_explanations": alternative_explanations or [],
        "unresolved_questions": unresolved_questions or [],
        "investigation_patterns": investigation_patterns,
        "structural_lessons_for_fiction": structural_lessons,
        "source_name": "Wikipedia / Public Historical Record" if source_url else "Curated Historical Summary (Unverified URL)",
        "source_url": source_url,
        "verified": is_v,
        "provenance_note": NOTE_VERIFIED if is_v else NOTE_UNVERIFIED,
        "summary": summary,
    }


def build_records():
    records = [
        # ---- DATASET A: Solved / Concluded Homicide Trials (32 records) ----
        _rec(
            "RC001", "solved_murder", "Hawley Harvey Crippen Trial", "historical_legal_record",
            "concluded", "conviction", "United Kingdom", 1910, "private_residence",
            "marital_spouse", "domestic_conflict",
            ["toxicology", "communications", "physical_trace", "witness_testimony"],
            ["communications_analysis", "timeline_reconstruction", "identity_verification", "statement_comparison"],
            "1910 London investigation notable for the early use of wireless telegraphy to locate a fleeing suspect traveling under an alias.",
            "Combining a sudden disappearance with conflicting cover stories and an intercepted communication creates a classic escalating timeline.",
            "https://en.wikipedia.org/wiki/Hawley_Harvey_Crippen", True,
            verified_findings=["Convicted of murder in 1910 at the Old Bailey.", "Wireless telegram led to detention aboard a transatlantic ship."],
            contradictions=["Inconsistent explanations given to acquaintances regarding the victim's absence."],
            discoveries=["Early transatlantic telegraph identification."]
        ),
        _rec(
            "RC002", "solved_murder", "Lindbergh Kidnapping Trial", "court_judgment",
            "concluded", "conviction", "United States (New Jersey)", 1932, "private_estate",
            "stranger_opportunist", "financial_dispute",
            ["handwriting_document", "physical_trace", "financial_records", "timeline"],
            ["physical_scene_analysis", "financial_audit", "evidence_chain_analysis"],
            "1932–1935 investigation combining traced ransom banknotes, forensic wood-grain matching on a homemade ladder, and handwriting comparisons.",
            "Linking physical craft trace evidence with serial-numbered financial paper trails anchors a fair-play mystery.",
            "https://en.wikipedia.org/wiki/Lindbergh_kidnapping", True,
            verified_findings=["Bruno Richard Hauptmann convicted in 1935.", "Serial-tracked ransom bills entered circulation and led to arrest."],
            discoveries=["Forensic comparison of ladder wood grain and marked currency."]
        ),
        _rec(
            "RC003", "solved_murder", "George Joseph Smith (Brides in the Bath)", "court_judgment",
            "concluded", "conviction", "United Kingdom", 1915, "private_residence",
            "marital_spouse", "financial_dispute",
            ["financial_records", "autopsy_medical", "circumstantial", "timeline"],
            ["financial_audit", "motive_corroboration", "alternative_theory_testing", "timeline_reconstruction"],
            "1915 English murder trial that established the legal doctrine of chances by linking three suspiciously similar deaths tied to life insurance policies.",
            "Pattern repetition across multiple incidents paired with sudden financial beneficiaries exposes staged accidents.",
            "https://en.wikipedia.org/wiki/George_Joseph_Smith", True,
            verified_findings=["Convicted in 1915 of murder.", "Each victim had recently executed financial or insurance arrangements."],
            discoveries=["Cross-case comparison demonstrated improbability of coincidental accidents."]
        ),
        _rec(
            "RC004", "solved_murder", "People v. Scott Peterson", "court_judgment",
            "concluded", "conviction", "United States (California)", 2004, "private_residence",
            "marital_spouse", "domestic_conflict",
            ["circumstantial", "timeline", "witness_testimony", "digital_records"],
            ["timeline_reconstruction", "alibi_verification", "statement_comparison", "motive_corroboration"],
            "2002–2004 California prosecution relying on circumstantial timeline checks, witness statements, and inconsistencies in claimed movements.",
            "An unusually specific alibi that conflicts with weather, travel duration, or independent sightings draws intense investigative scrutiny.",
            "https://en.wikipedia.org/wiki/Scott_Peterson", True,
            verified_findings=["Convicted of murder in 2004; death sentence later overturned while guilt verdict remained upheld."],
            contradictions=["Discrepancies between stated outing plans and contemporaneous observations."]
        ),
        _rec(
            "RC005", "solved_murder", "Murder of Meredith Kercher (Final Appeals)", "appellate_opinion",
            "concluded", "acquittal", "Italy", 2007, "shared_residence",
            "roommates_acquaintances", "unknown_or_undetermined",
            ["forensic_dna", "physical_trace", "witness_testimony", "timeline"],
            ["forensic_reexamination", "evidence_chain_analysis", "witness_credibility_review", "alternative_theory_testing"],
            "Complex multi-trial Italian case where Rudy Guede was convicted while Amanda Knox and Raffaele Sollecito were definitively acquitted by Italy's Supreme Court in 2015 due to flawed forensic handling.",
            "Illustrates how contaminated trace evidence and competing timelines can produce wrongful early conclusions—great for red herrings.",
            "https://en.wikipedia.org/wiki/Murder_of_Meredith_Kercher", True,
            verified_findings=["Rudy Guede convicted in fast-track proceedings.", "Knox and Sollecito definitively acquitted in 2015 by the Supreme Court of Cassation."],
            challenges=["Concerns over evidence contamination and investigative tunnel vision."]
        ),
        _rec(
            "RC006", "solved_murder", "People v. O.J. Simpson (Criminal Acquittal)", "court_judgment",
            "concluded", "acquittal", "United States (California)", 1995, "private_residence",
            "former_spouse", "domestic_conflict",
            ["forensic_dna", "physical_trace", "timeline", "witness_testimony"],
            ["evidence_chain_analysis", "timeline_reconstruction", "witness_credibility_review"],
            "1995 criminal trial resulting in acquittal amid intense scrutiny of DNA chain-of-custody protocols, collection procedures, and timeline gaps.",
            "Even seemingly strong physical evidence loses credibility if collection procedures, timestamps, or chain of custody are questioned.",
            "https://en.wikipedia.org/wiki/Murder_trial_of_O._J._Simpson", True,
            verified_findings=["Acquitted in 1995 criminal trial.", "Found liable in a separate 1997 civil trial with a lower burden of proof."],
            challenges=["Disputed chain of custody and cross-contamination arguments."]
        ),
        _rec(
            "RC007", "solved_murder", "Oscar Pistorius Trial and Appeal", "appellate_opinion",
            "concluded", "conviction", "South Africa", 2014, "private_estate",
            "romantic_partners", "domestic_conflict",
            ["ballistics", "witness_testimony", "physical_scene_analysis", "timeline"],
            ["timeline_reconstruction", "physical_scene_analysis", "alternative_theory_testing", "statement_comparison"],
            "2014 South African trial evaluating self-defense claims against acoustic witness timing, ballistics trajectory, and restricted-room layout; upgraded to murder on appeal.",
            "A closed-door room with competing accounts of sound timing creates a compelling forensic reconstruction puzzle.",
            "https://en.wikipedia.org/wiki/Trial_of_Oscar_Pistorius", True,
            verified_findings=["Initial culpable homicide verdict upgraded to murder by the Supreme Court of Appeal in 2015."],
            contradictions=["Disputed sequence of sounds and timing relative to neighbors' calls."]
        ),
        _rec(
            "RC008", "solved_murder", "Trial of Alex Murdaugh (Overturned 2026)", "appellate_opinion",
            "overturned", "conviction_overturned", "United States (South Carolina)", 2023, "private_estate",
            "family_members", "financial_dispute",
            ["digital_records", "financial_records", "timeline", "communications"],
            ["digital_forensics", "timeline_reconstruction", "financial_audit", "statement_comparison"],
            "2023 South Carolina murder trial centered heavily on smartphone video timestamps, vehicle telemetry, and financial misconduct allegations. Convictions were overturned in May 2026 due to jury interference.",
            "Timestamped ambient audio or phone activity metadata can silently break a claimed timeline alibi.",
            "https://en.wikipedia.org/wiki/Trial_of_Alex_Murdaugh", True,
            verified_findings=["Convicted in 2023 on state murder charges.", "Convictions overturned by the South Carolina Supreme Court in May 2026 due to jury interference."],
            discoveries=["Smartphone media timestamps conflicted with initial statements about presence at the scene."],
            challenges=["Procedural jury interference nullified the initial conviction."]
        ),
        _rec(
            "RC009", "solved_murder", "Sam Sheppard Trial and Retrial", "appellate_opinion",
            "concluded", "acquittal", "United States (Ohio)", 1954, "private_residence",
            "marital_spouse", "domestic_conflict",
            ["physical_trace", "witness_testimony", "autopsy_medical", "circumstantial"],
            ["forensic_reexamination", "alternative_theory_testing", "witness_credibility_review"],
            "1954 Ohio trial whose conviction was overturned in Sheppard v. Maxwell due to prejudicial publicity; acquitted on retrial in 1966.",
            "Demonstrates the danger of jumping to the obvious domestic suspect without testing alternative entry theories.",
            "https://en.wikipedia.org/wiki/Sam_Sheppard", True,
            verified_findings=["1954 conviction overturned by U.S. Supreme Court in 1966.", "Acquitted on retrial in 1966."],
            alternative_explanations=["Alternative intruder theory raised at original trial and retrial."]
        ),
        _rec(
            "RC010", "solved_murder", "Lizzie Borden Trial", "historical_legal_record",
            "concluded", "acquittal", "United States (Massachusetts)", 1893, "private_residence",
            "family_members", "financial_dispute",
            ["timeline", "physical_trace", "witness_testimony", "circumstantial"],
            ["restricted_access_analysis", "timeline_reconstruction", "alibi_verification", "statement_comparison"],
            "1893 Massachusetts trial involving a tight household timeline, inheritance tensions, and conflicting testimony about movements inside an enclosed home.",
            "The archetypal locked-house family mystery where opportunity, motive, and missing physical proof pull in different directions.",
            "https://en.wikipedia.org/wiki/Lizzie_Borden", True,
            verified_findings=["Acquitted by jury in June 1893."],
            contradictions=["Inconsistent remarks regarding presence inside the house and barn."],
            missing_evidence=["Definitive physical link tying any weapon cleanly to a single suspect."]
        ),
        _rec(
            "RC011", "solved_murder", "Death of Caylee Anthony Trial", "court_judgment",
            "concluded", "acquittal", "United States (Florida)", 2011, "private_residence",
            "family_members", "unknown_or_undetermined",
            ["digital_records", "circumstantial", "autopsy_medical", "witness_testimony"],
            ["statement_comparison", "missing_evidence_analysis", "digital_forensics"],
            "2011 Florida trial ending in acquittal of first-degree murder because cause and manner of death could not be conclusively established despite false statements.",
            "Distinguishes proving deceptive behavior from proving the actual act—a key nuance for misleading suspects.",
            "https://en.wikipedia.org/wiki/Death_of_Caylee_Anthony", True,
            verified_findings=["Acquitted of first-degree murder in 2011; convicted on separate counts of providing false information to law enforcement."],
            missing_evidence=["Inconclusive forensic determination of exact cause of death."]
        ),
        _rec(
            "RC012", "solved_murder", "Dennis Rader (BTK) Investigation", "court_judgment",
            "concluded", "conviction", "United States (Kansas)", 2005, "private_residence",
            "stranger_opportunist", "unknown_or_undetermined",
            ["digital_records", "communications", "forensic_dna", "handwriting_document"],
            ["digital_forensics", "communications_analysis", "identity_verification"],
            "Long-running Kansas investigation resolved in 2005 after document metadata on a floppy disk sent to media traced back to a specific organization and user.",
            "Careless embedded metadata (initials, stamps, document properties) creates a sharp, earned 'aha' breakthrough.",
            "https://en.wikipedia.org/wiki/Dennis_Rader", True,
            verified_findings=["Pleaded guilty to ten counts of murder in 2005."],
            discoveries=["Embedded file metadata led directly to identification, confirmed via DNA."]
        ),
        _rec(
            "RC013", "solved_murder", "Joseph James DeAngelo (Golden State Killer)", "court_judgment",
            "concluded", "conviction", "United States (California)", 2018, "private_residence",
            "stranger_opportunist", "unknown_or_undetermined",
            ["forensic_dna", "timeline", "physical_trace"],
            ["forensic_reexamination", "identity_verification", "relationship_mapping"],
            "Decades-old California cold case series solved in 2018 using investigative genetic genealogy to narrow family trees before confirming with a direct sample.",
            "Family-tree and hidden-relationship mapping can uncover an overlooked suspect hiding in plain sight.",
            "https://en.wikipedia.org/wiki/Joseph_James_DeAngelo", True,
            verified_findings=["Pleaded guilty in 2020 to 13 murders and related charges."],
            discoveries=["Familial genealogy link bridged a 40-year evidence gap."]
        ),
        _rec(
            "RC014", "solved_murder", "Murder of Michelle Martinko", "court_judgment",
            "concluded", "conviction", "United States (Iowa)", 1979, "public_parking_lot",
            "stranger_opportunist", "unknown_or_undetermined",
            ["forensic_dna", "physical_trace", "timeline"],
            ["forensic_reexamination", "identity_verification", "evidence_chain_analysis"],
            "1979 Iowa cold case resolved nearly four decades later through preserved scene trace DNA and genetic genealogy leading to a 2020 conviction.",
            "Preserving seemingly secondary physical clues pays off once cross-referenced with new analytical methods.",
            "https://en.wikipedia.org/wiki/Murder_of_Michelle_Martinko", True,
            verified_findings=["Jerry Lynn Burns convicted of first-degree murder in 2020."]
        ),
        _rec(
            "RC015", "solved_murder", "Red Barn Murder (Maria Marten)", "historical_legal_record",
            "concluded", "conviction", "United Kingdom", 1827, "rural_property",
            "romantic_partners", "concealment_coverup",
            ["communications", "witness_testimony", "physical_scene_analysis"],
            ["statement_comparison", "contradiction_detection", "missing_evidence_analysis"],
            "1827 English murder case where forged/misleading correspondence claimed the victim was alive elsewhere, raising suspicion until the scene was searched.",
            "Fabricated letters meant to stall an investigation frequently contain small factual errors that unravel the story.",
            "https://en.wikipedia.org/wiki/Red_Barn_Murder", True,
            verified_findings=["William Corder convicted of murder in 1828."],
            contradictions=["Letters claiming the victim had relocated conflicted with known dates and handwriting."]
        ),
        _rec(
            "RC016", "solved_murder", "Murder of Sharon Tate Investigation", "court_judgment",
            "concluded", "conviction", "United States (California)", 1969, "private_estate",
            "stranger_opportunist", "revenge_retaliation",
            ["physical_trace", "witness_testimony", "ballistics", "timeline"],
            ["witness_credibility_review", "relationship_mapping", "timeline_reconstruction"],
            "1969 Los Angeles investigation initially slowed by misleading staged messages at the scene before witness cooperation linked a group conspiracy.",
            "Staged scene markings can act as deliberate misdirection meant to cast blame onto the wrong motive or faction.",
            "https://en.wikipedia.org/wiki/Murder_of_Sharon_Tate", True,
            verified_findings=["Multiple conspirators convicted in 1971."]
        ),
        _rec(
            "RC017", "solved_murder", "William Herbert Wallace Case (Overturned)", "appellate_opinion",
            "overturned", "conviction_overturned", "United Kingdom", 1931, "private_residence",
            "marital_spouse", "unknown_or_undetermined",
            ["communications", "timeline", "witness_testimony", "physical_scene_analysis"],
            ["alibi_verification", "timeline_reconstruction", "restricted_access_analysis", "alternative_theory_testing"],
            "1931 Liverpool mystery where the husband was lured away to a nonexistent address by a phone message while his wife was killed; conviction famously quashed on appeal for insufficient evidence.",
            "The textbook false-errand / decoy phone call plot—ideal inspiration for locked-room and tight-alibi mysteries.",
            "https://en.wikipedia.org/wiki/William_Herbert_Wallace", True,
            verified_findings=["Conviction quashed by the Court of Criminal Appeal in 1931."],
            unresolved_questions=["True identity of the caller who sent the decoy message remains disputed."]
        ),
        _rec(
            "RC018", "solved_murder", "Sacco and Vanzetti Trial", "historical_legal_record",
            "concluded", "conviction", "United States (Massachusetts)", 1920, "commercial_street",
            "stranger_opportunist", "financial_dispute",
            ["ballistics", "witness_testimony", "circumstantial"],
            ["witness_credibility_review", "evidence_chain_analysis", "alternative_theory_testing"],
            "1920 robbery-murder conviction widely studied for contested eyewitness reliability, disputed ballistics comparisons, and institutional bias.",
            "Reminds mystery designers to separate genuine forensic certainty from biased assumptions about a suspect's background.",
            "https://en.wikipedia.org/wiki/Sacco_and_Vanzetti", True,
            verified_findings=["Convicted in 1921; executed in 1927; 1977 proclamation acknowledged unfairness of the original trial."],
            challenges=["Concerns over biased proceedings and unreliable witness identifications."]
        ),
        _rec(
            "RC019", "solved_murder", "Rubin 'Hurricane' Carter (Exoneration)", "appellate_opinion",
            "overturned", "conviction_overturned", "United States (New Jersey)", 1966, "public_venue",
            "stranger_opportunist", "unknown_or_undetermined",
            ["witness_testimony", "timeline", "physical_trace"],
            ["witness_credibility_review", "forensic_reexamination", "statement_comparison"],
            "1966 triple-homicide convictions overturned in federal court in 1985 after suppressed evidence and recanted eyewitness accounts undermined the prosecution.",
            "Recanted testimony and withheld notes show why detectives must verify every witness claim independently.",
            "https://en.wikipedia.org/wiki/Rubin_Carter", True,
            verified_findings=["Federal court set aside convictions in 1985 due to constitutional violations including withheld exculpatory evidence."],
            contradictions=["Shifting witness accounts over multiple years."]
        ),
        _rec(
            "RC020", "solved_murder", "Central Park Jogger Case (Vacated Convictions)", "appellate_opinion",
            "overturned", "conviction_overturned", "United States (New York)", 1989, "public_park",
            "stranger_opportunist", "unknown_or_undetermined",
            ["forensic_dna", "witness_testimony", "timeline"],
            ["forensic_reexamination", "statement_comparison", "evidence_chain_analysis"],
            "1989 assault case where five convictions obtained through contested confessions were vacated in 2002 after DNA exclusively matched an independent confessor.",
            "False confessions under intense pressure can mislead an investigation unless corroborated by independent physical facts.",
            "https://en.wikipedia.org/wiki/Central_Park_jogger_case", True,
            verified_findings=["All five convictions vacated in December 2002 after DNA matched Matias Reyes."]
        ),
        _rec(
            "RC021", "solved_murder", "Murder of Hae Min Lee (Legal Proceedings)", "appellate_opinion",
            "concluded", "conviction", "United States (Maryland)", 1999, "public_school_area",
            "former_partners", "domestic_conflict",
            ["digital_records", "witness_testimony", "timeline", "communications"],
            ["digital_forensics", "timeline_reconstruction", "witness_credibility_review", "alibi_verification"],
            "1999 Baltimore homicide investigation that drew intense attention to cell-tower location reliability, witness timeline inconsistencies, and alibi verification.",
            "Illustrates how digital call logs must be interpreted carefully against technical caveats and corroborated by human timing.",
            "https://en.wikipedia.org/wiki/Murder_of_Hae_Min_Lee", True,
            verified_findings=["Adnan Syed convicted in 2000; subsequent appeals and vacatur proceedings generated extensive appellate litigation."]
        ),
        _rec(
            "RC022", "solved_murder", "Murder of Martha Moxley", "court_judgment",
            "concluded", "conviction", "United States (Connecticut)", 1975, "private_estate",
            "neighbors_acquaintances", "domestic_conflict",
            ["witness_testimony", "physical_trace", "timeline", "circumstantial"],
            ["timeline_reconstruction", "statement_comparison", "relationship_mapping"],
            "1975 Connecticut neighborhood homicide revisited decades later with shifting witness statements and family alibi conflicts; initial conviction later vacated on appeal due to ineffective counsel before plea resolution.",
            "Affluent enclosed communities where neighbors shelter competing alibis create rich multi-suspect dynamics.",
            "https://en.wikipedia.org/wiki/Murder_of_Martha_Moxley", True,
            verified_findings=["Michael Skakel convicted in 2002; conviction later vacated in 2013/2018 appellate rulings."],
            challenges=["Passage of decades clouded witness memories and neighborhood accounts."]
        ),
        _rec(
            "RC023", "solved_murder", "People v. Scott & Laci — Maritime Search Pattern", "public_archive",
            "concluded", "conviction", "United States (California)", 2003, "coastal_area",
            "marital_spouse", "domestic_conflict",
            ["timeline", "surveillance", "circumstantial"],
            ["timeline_reconstruction", "alibi_verification", "motive_corroboration"],
            "Public investigative record highlighting receipt verification, marine drift analysis, and scrutiny of claimed solo recreation alibis.",
            "Checking ordinary receipts and travel times often breaks an overly convenient solo alibi.",
            "https://en.wikipedia.org/wiki/Murder_of_Laci_Peterson", True,
            verified_findings=["Laci Peterson's remains recovered in April 2003 in San Francisco Bay."]
        ),
        # Curated general historical records without directly fetched URLs in this session (verified=False!)
        _rec(
            "RC024", "solved_murder", "R v. Rouse (Blazing Car Case)", "historical_legal_record",
            "concluded", "conviction", "United Kingdom", 1930, "rural_road",
            "financial_insurance", "financial_dispute",
            ["physical_trace", "autopsy_medical", "financial_records", "witness_testimony"],
            ["identity_verification", "financial_audit", "physical_scene_analysis"],
            "Classic 1930 English forensic case involving a staged vehicle fire intended to fake the suspect's death and collect insurance proceeds.",
            "Staged death or false identity schemes often collapse when forensic inspection checks body/scene anomalies.",
            "", False,
            verified_findings=["Case widely cited in early 20th-century forensic pathology literature."],
            discoveries=["Mechanical inspection contradicted an accidental fire narrative."]
        ),
        _rec(
            "RC025", "solved_murder", "Buck Ruxton Jigsaw Investigation", "historical_legal_record",
            "concluded", "conviction", "United Kingdom", 1935, "private_residence",
            "marital_spouse", "domestic_conflict",
            ["autopsy_medical", "physical_trace", "handwriting_document", "timeline"],
            ["identity_verification", "forensic_reexamination", "timeline_reconstruction"],
            "1935 Scottish investigation famous for pioneering forensic facial superimposition and dating discarded wrappings (newspaper editions) to localize a crime timeline.",
            "A dated scrap of newspaper or receipt wrapping an item can pinpoint the earliest possible time of a crime.",
            "", False,
            verified_findings=["Pioneered photographic superimposition in British criminal investigation."]
        ),
        _rec(
            "RC026", "solved_murder", "R v. Armstrong (Poisoned Chocolate Box)", "historical_legal_record",
            "concluded", "conviction", "United Kingdom", 1922, "private_estate",
            "professional_rivalry", "financial_dispute",
            ["toxicology", "financial_records", "physical_trace", "witness_testimony"],
            ["motive_corroboration", "financial_audit", "statement_comparison"],
            "1922 Welsh solicitor poisoning case where a second attempted poisoning exposed the pattern behind an earlier death previously ruled natural.",
            "When a quiet poisoning is suspected, tracking who had access to the substance and a recurring motive unlocks the case.",
            "", False
        ),
        _rec(
            "RC027", "solved_murder", "Emile Gourbin Dust Trace Analysis (Locard)", "historical_legal_record",
            "concluded", "conviction", "France", 1912, "private_residence",
            "romantic_partners", "jealousy_betrayal",
            ["physical_trace", "timeline", "alibi_verification"],
            ["physical_scene_analysis", "alibi_verification", "contradiction_detection"],
            "Early Lyon case cited for Edmond Locard's Exchange Principle: microscopic cosmetic dust transferred during contact contradicted a claimed alibi.",
            "Every contact leaves a trace—subtle dust, fiber, wax, or clay quietly proves presence at a restricted location.",
            "", False
        ),
        _rec(
            "RC028", "solved_murder", "R v. Thorne (Chicken Farm Case)", "historical_legal_record",
            "concluded", "conviction", "United Kingdom", 1924, "rural_property",
            "romantic_partners", "concealment_coverup",
            ["autopsy_medical", "physical_scene_analysis", "timeline", "witness_testimony"],
            ["contradiction_detection", "statement_comparison", "physical_scene_analysis"],
            "1924 English case centered on distinguishing a staged suicide scene from homicide through medical and physical knot/position evidence.",
            "Staged suicide scenarios unravel when physical geometry contradicts the suspect's version of discovery.",
            "", False
        ),
        _rec(
            "RC029", "solved_murder", "People v. Richard Crafts (Circumstantial Homicide)", "court_judgment",
            "concluded", "conviction", "United States (Connecticut)", 1989, "private_residence",
            "marital_spouse", "domestic_conflict",
            ["financial_records", "witness_testimony", "physical_trace", "timeline"],
            ["financial_audit", "missing_evidence_analysis", "timeline_reconstruction"],
            "Notable no-body murder conviction built through rental receipts, neighbor sightings, and trace physical evidence.",
            "Rental ledgers, purchase receipts, and unexplained equipment use establish a crime even without the primary artifact.",
            "", False
        ),
        _rec(
            "RC030", "solved_murder", "State v. Drew Peterson (Pattern Statement Review)", "court_judgment",
            "concluded", "conviction", "United States (Illinois)", 2012, "private_residence",
            "marital_spouse", "domestic_conflict",
            ["witness_testimony", "circumstantial", "autopsy_medical", "timeline"],
            ["forensic_reexamination", "statement_comparison", "motive_corroboration"],
            "Reopened investigation where a re-examination of an earlier death alongside prior statements and relationships led to conviction.",
            "Re-reading an earlier 'closed' accident file alongside current witness statements exposes hidden continuity.",
            "", False
        ),
        _rec(
            "RC031", "solved_murder", "Case of Marie Besnard (Acquittal After Toxicology Review)", "court_judgment",
            "concluded", "acquittal", "France", 1961, "rural_property",
            "family_members", "financial_dispute",
            ["toxicology", "financial_records", "witness_testimony"],
            ["forensic_reexamination", "alternative_theory_testing", "evidence_chain_analysis"],
            "Multi-year French poisoning trials ending in acquittal after independent experts challenged soil contamination assumptions in early toxicology tests.",
            "Demonstrates why detectives must verify whether a toxic/trace result could stem from environmental contamination rather than guilt.",
            "", False
        ),
        _rec(
            "RC032", "solved_murder", "R v. Podola (Memory Claim Review)", "court_judgment",
            "concluded", "conviction", "United Kingdom", 1959, "hotel",
            "stranger_opportunist", "concealment_coverup",
            ["witness_testimony", "autopsy_medical", "physical_trace"],
            ["witness_credibility_review", "contradiction_detection"],
            "1959 London hotel shooting where medical and investigative review addressed claims of amnesia alongside physical trace linking the suspect.",
            "A suspect feigning amnesia or shock during interrogation forces the detective to rely strictly on corroborating facts.",
            "", False
        ),

        # ---- DATASET B: Unresolved / Inconclusive Documented Investigations (20 records) ----
        _rec(
            "RC033", "other_documented_investigation", "Hinterkaifeck Farmstead Murders", "historical_legal_record",
            "unresolved", "unresolved", "Germany (Bavaria)", 1922, "remote_farmstead",
            "household_neighbors", "unknown_or_undetermined",
            ["physical_trace", "witness_testimony", "timeline"],
            ["restricted_access_analysis", "timeline_reconstruction", "missing_evidence_analysis", "alternative_theory_testing"],
            "1922 unsolved Bavarian farmstead investigation marked by reports of footprints leading into the property without exit tracks, missing keys, and post-crime activity inside the house.",
            "Unexplained entry clues and signs that someone lingered after the crime create immediate claustrophobic tension.",
            "https://en.wikipedia.org/wiki/Hinterkaifeck_murders", True,
            unresolved_questions=["Who occupied the farmstead in the days following the killings?", "What was the origin of the reported attic footsteps?"],
            missing_evidence=["Lost or destroyed original wartime investigation files."]
        ),
        _rec(
            "RC034", "other_documented_investigation", "Somerton Man (Tamam Shud Case)", "public_archive",
            "unresolved", "inconclusive", "Australia (South Australia)", 1948, "coastal_beach",
            "unknown", "unknown_or_undetermined",
            ["handwriting_document", "communications", "physical_trace", "autopsy_medical"],
            ["identity_verification", "communications_analysis", "forensic_reexamination", "missing_evidence_analysis"],
            "1948 Adelaide case of an unidentified man found with removed clothing labels, a torn book phrase ('Tamám Shud'), and a cryptic letter-sequence code.",
            "Removed labels, torn book scraps, and coded notes give a mystery immediate layered intrigue.",
            "https://en.wikipedia.org/wiki/Somerton_Man", True,
            unresolved_questions=["Exact cause of death remains unconfirmed.", "Purpose and decoding of the handwritten cipher remain debated."]
        ),
        _rec(
            "RC035", "other_documented_investigation", "D. B. Cooper Hijacking", "public_archive",
            "cold_case", "unresolved", "United States (Pacific Northwest)", 1971, "aircraft_transit",
            "stranger_opportunist", "financial_dispute",
            ["physical_trace", "financial_records", "witness_testimony", "timeline"],
            ["identity_verification", "missing_evidence_analysis", "alternative_theory_testing", "evidence_chain_analysis"],
            "1971 unsolved aircraft hijacking where an individual used an alias, collected ransom currency, and vanished; a small packet of bills later washed ashore.",
            "Transit-setting mysteries with partial delayed evidence discoveries keep rival theories alive.",
            "https://en.wikipedia.org/wiki/D._B._Cooper", True,
            missing_evidence=["No definitive identification or confirmed fate of the suspect."]
        ),
        _rec(
            "RC036", "other_documented_investigation", "Isabella Stewart Gardner Museum Theft", "public_archive",
            "unresolved", "unresolved", "United States (Massachusetts)", 1990, "museum",
            "unknown", "financial_dispute",
            ["surveillance", "timeline", "witness_testimony", "physical_trace"],
            ["restricted_access_analysis", "timeline_reconstruction", "missing_evidence_analysis", "alternative_theory_testing"],
            "1990 Boston museum burglary by two individuals disguised as police officers; 13 major artworks were removed with security tape intervals scrutinized.",
            "Disguised authority figures gaining voluntary entry to a secure museum is a brilliant blueprint for locked-building mysteries.",
            "https://en.wikipedia.org/wiki/Isabella_Stewart_Gardner_Museum_theft", True,
            unresolved_questions=["Current location of the missing artworks and exact inside-knowledge hypotheses remain unresolved."]
        ),
        _rec(
            "RC037", "other_documented_investigation", "Jack the Ripper (Whitechapel Murders)", "historical_legal_record",
            "unresolved", "unresolved", "United Kingdom (London)", 1888, "urban_district",
            "unknown", "unknown_or_undetermined",
            ["witness_testimony", "communications", "autopsy_medical", "timeline"],
            ["witness_credibility_review", "communications_analysis", "alternative_theory_testing"],
            "1888 London investigation complicated by conflicting nighttime witness descriptions and hundreds of hoax letters sent to police and press.",
            "Separating genuine clues from hoax communications is an essential investigative filter.",
            "https://en.wikipedia.org/wiki/Jack_the_Ripper", True,
            challenges=["Flood of fabricated letters diverted investigative resources."]
        ),
        _rec(
            "RC038", "other_documented_investigation", "Zodiac Killer Investigation", "public_archive",
            "unresolved", "unresolved", "United States (California)", 1968, "urban_and_remote_sites",
            "unknown", "unknown_or_undetermined",
            ["communications", "handwriting_document", "fingerprints", "timeline"],
            ["communications_analysis", "identity_verification", "missing_evidence_analysis"],
            "Late-1960s Northern California case notable for mailed ciphers, contested witness composites, and inconclusive DNA/fingerprint exclusion checks.",
            "False confessions and unverified ciphers show why physical elimination matters more than theatrical clues.",
            "https://en.wikipedia.org/wiki/Zodiac_Killer", True
        ),
        _rec(
            "RC039", "other_documented_investigation", "Black Dahlia (Elizabeth Short)", "public_archive",
            "unresolved", "unresolved", "United States (California)", 1947, "urban_lot",
            "unknown", "unknown_or_undetermined",
            ["witness_testimony", "communications", "timeline", "physical_trace"],
            ["witness_credibility_review", "missing_evidence_analysis", "alternative_theory_testing"],
            "1947 Los Angeles cold case with an unexplained gap in the victim's final timeline and dozens of false voluntary confessions.",
            "Unaccounted 'missing days' in a victim's timeline form the central puzzle spine of classic noir fiction.",
            "https://en.wikipedia.org/wiki/Black_Dahlia", True
        ),
        _rec(
            "RC040", "other_documented_investigation", "Killing of JonBenét Ramsey", "public_archive",
            "unresolved", "unresolved", "United States (Colorado)", 1996, "private_residence",
            "family_or_intruder_disputed", "unknown_or_undetermined",
            ["handwriting_document", "forensic_dna", "physical_trace", "timeline"],
            ["restricted_access_analysis", "alternative_theory_testing", "evidence_chain_analysis", "statement_comparison"],
            "1996 Boulder investigation divided between intruder and insider theories, complicated by an unusual ransom note and early scene-preservation mistakes.",
            "When two mutually exclusive hypotheses both fit partial facts, only one tightly designed discriminating clue resolves fairness.",
            "https://en.wikipedia.org/wiki/Killing_of_JonBen%C3%A9t_Ramsey", True,
            challenges=["Early scene contamination and competing forensic interpretations."],
            alternative_explanations=["External intruder theory vs. household staging hypotheses; neither legally proven."]
        ),
        _rec(
            "RC041", "other_documented_investigation", "Killing of Joseph Augustus Zarelli (Boy in the Box)", "public_archive",
            "unresolved", "unresolved", "United States (Pennsylvania)", 1957, "wooded_edge",
            "unknown", "unknown_or_undetermined",
            ["forensic_dna", "physical_trace", "witness_testimony"],
            ["identity_verification", "forensic_reexamination", "missing_evidence_analysis"],
            "1957 Philadelphia case where the victim was identified 65 years later in 2022 through genetic genealogy, while responsibility for the death remains unresolved.",
            "Solving identity is often a separate milestone from solving culpability.",
            "https://en.wikipedia.org/wiki/Killing_of_Joseph_Zarelli", True
        ),
        _rec(
            "RC042", "other_documented_investigation", "Assassination of Olof Palme", "official_inquiry",
            "unresolved", "closed_without_charge", "Sweden (Stockholm)", 1986, "commercial_street",
            "unknown", "unknown_or_undetermined",
            ["ballistics", "witness_testimony", "timeline"],
            ["witness_credibility_review", "alternative_theory_testing", "missing_evidence_analysis"],
            "1986 Stockholm investigation involving decades of competing theories, an overturned conviction, and closure in 2020 naming a deceased suspect without trial.",
            "Highlights how naming a suspect without a recoverable murder weapon or court verdict leaves enduring evidentiary gaps.",
            "https://en.wikipedia.org/wiki/Assassination_of_Olof_Palme", True
        ),
        _rec(
            "RC043", "other_documented_investigation", "Roberto Calvi (Banco Ambrosiano Investigation)", "official_inquiry",
            "unresolved", "unresolved", "United Kingdom / Italy", 1982, "urban_bridge",
            "business_associates", "financial_dispute",
            ["financial_records", "physical_trace", "autopsy_medical", "timeline"],
            ["financial_audit", "alternative_theory_testing", "relationship_mapping"],
            "1982 London death of an Italian banker amid major bank collapse; initial suicide ruling overturned after further inquiry pointed toward homicide.",
            "Layered corporate embezzlement, multiple intermediaries, and a staged public scene power rich financial conspiracy plots.",
            "https://en.wikipedia.org/wiki/Roberto_Calvi", True
        ),
        _rec(
            "RC044", "other_documented_investigation", "Axeman of New Orleans", "historical_legal_record",
            "unresolved", "unresolved", "United States (Louisiana)", 1918, "private_residence",
            "unknown", "unknown_or_undetermined",
            ["communications", "witness_testimony", "physical_scene_analysis"],
            ["communications_analysis", "restricted_access_analysis", "missing_evidence_analysis"],
            "1918–1919 series of nighttime break-ins using household tools and featuring a public letter to newspapers; perpetrator never identified.",
            "Using an item already present in the victim's residence removes outside-weapon tracking clues.",
            "", False
        ),
        _rec(
            "RC045", "other_documented_investigation", "Isdal Woman Mystery", "police_archive_summary",
            "unresolved", "unresolved", "Norway (Bergen)", 1970, "remote_valley",
            "unknown", "unknown_or_undetermined",
            ["handwriting_document", "physical_trace", "communications", "timeline"],
            ["identity_verification", "communications_analysis", "timeline_reconstruction"],
            "1970 Norwegian case involving multiple hotel aliases, removed garment tags, coded travel notes, and an unidentified woman found in a remote valley.",
            "Hotel registers under mismatched aliases provide classic trail-tracing clues.",
            "", False
        ),
        _rec(
            "RC046", "other_documented_investigation", "Lead Masks Case", "police_archive_summary",
            "unresolved", "inconclusive", "Brazil", 1966, "remote_hillside",
            "associates", "unknown_or_undetermined",
            ["handwriting_document", "physical_trace", "timeline", "toxicology"],
            ["communications_analysis", "missing_evidence_analysis", "alternative_theory_testing"],
            "1966 Brazilian case where two technicians were found dead with cryptic notebook instructions, raincoats, and improvised lead eye masks.",
            "Cryptic handwritten schedules and bizarre props draw players into verifying ordinary explanations before exotic ones.",
            "", False
        ),
        _rec(
            "RC047", "other_documented_investigation", "Dyatlov Pass Incident", "official_inquiry",
            "inconclusive", "inconclusive", "Soviet Union (Ural Mountains)", 1959, "remote_wilderness",
            "expedition_group", "unknown_or_undetermined",
            ["physical_scene_analysis", "autopsy_medical", "timeline", "handwriting_document"],
            ["physical_scene_analysis", "alternative_theory_testing", "forensic_reexamination"],
            "1959 expedition tragedy studied across decades with competing natural-event and investigative hypotheses; reopened inquiry emphasized environmental causes.",
            "Remote isolated settings with weather constraints require checking physical feasibility before blaming malice.",
            "", False
        ),
        _rec(
            "RC048", "other_documented_investigation", "Flannan Isles Lighthouse Disappearance", "official_inquiry",
            "unresolved", "inconclusive", "United Kingdom (Scotland)", 1900, "lighthouse_island",
            "colleagues", "unknown_or_undetermined",
            ["handwriting_document", "physical_scene_analysis", "timeline"],
            ["missing_evidence_analysis", "alternative_theory_testing", "timeline_reconstruction"],
            "1900 disappearance of three lighthouse keepers on an isolated island, accompanied by an uncompleted meal, overturned chair, and weather-related inquiry findings.",
            "Isolated lighthouse settings with stopped clocks and interrupted routines create iconic atmospheric mystery openings.",
            "", False
        ),
        _rec(
            "RC049", "other_documented_investigation", "Wallace Decoy Call Anomaly", "public_archive",
            "unresolved", "unresolved", "United Kingdom (Liverpool)", 1931, "urban_phone_box",
            "unknown", "unknown_or_undetermined",
            ["communications", "timeline", "witness_testimony"],
            ["communications_analysis", "alibi_verification", "contradiction_detection"],
            "Analytical focus record isolating the 1931 Liverpool decoy-call pattern: an anonymous message sent the intended witness away to a fictitious address during the critical time window.",
            "Deliberate misdirection of an alibi-holder via a fake message works cleanly in office, hotel, or manor settings.",
            "https://en.wikipedia.org/wiki/William_Herbert_Wallace", True
        ),
        _rec(
            "RC050", "other_documented_investigation", "Mary Celeste Inquiry", "official_inquiry",
            "inconclusive", "inconclusive", "Atlantic Ocean (Admiralty Court)", 1872, "cruise_ship_vessel",
            "crew_passengers", "unknown_or_undetermined",
            ["physical_scene_analysis", "timeline", "witness_testimony"],
            ["missing_evidence_analysis", "alternative_theory_testing", "restricted_access_analysis"],
            "1872 Admiralty inquiry into an abandoned merchant vessel found seaworthy with intact cargo and missing log pages/lifeboat.",
            "Vessels and ships isolate suspects completely and make logbook discrepancies crucial evidence.",
            "", False
        ),
        _rec(
            "RC051", "other_documented_investigation", "St. Louis Jane Doe Cold Case", "police_archive_summary",
            "unresolved", "unresolved", "United States (Missouri)", 1983, "abandoned_building",
            "unknown", "unknown_or_undetermined",
            ["physical_trace", "forensic_dna", "missing_evidence_analysis" if False else "circumstantial"],
            ["missing_evidence_analysis", "evidence_chain_analysis", "forensic_reexamination"],
            "1983 cold case widely cited for how losing a key piece of mailed physical evidence stalled decades of investigative follow-up.",
            "Chain-of-custody errors and missing exhibits remind players to safeguard and document clues carefully.",
            "", False
        ),
        _rec(
            "RC052", "other_documented_investigation", "Amber-Room / Lost Estate Inventory Mystery", "public_archive",
            "unresolved", "unresolved", "Eastern Europe (Historical Archive)", 1945, "historical_property",
            "institutional", "financial_dispute",
            ["handwriting_document", "witness_testimony", "financial_records"],
            ["missing_evidence_analysis", "financial_audit", "timeline_reconstruction"],
            "Historical provenance mystery tracking crated cultural assets across conflicting witness transit claims and incomplete wartime inventories.",
            "Inventory ledgers with missing crate numbers create clean documentary clue puzzles for museum and manor cases.",
            "", False
        ),
    ]
    return records


def main():
    PROCESSED_FILE.parent.mkdir(parents=True, exist_ok=True)
    RAW_SAMPLE_DIR.mkdir(parents=True, exist_ok=True)

    records = build_records()
    report = validate_dataset(records)

    print(f"Total records: {report['total']}")
    print(f"Valid: {report['valid_count']} | Invalid: {report['invalid_count']}")
    print("Summary:", json.dumps(report["dataset_summary"], indent=2))
    if report["invalid_records"]:
        print("ERRORS:", json.dumps(report["invalid_records"], indent=2))
        sys.exit(1)

    PROCESSED_FILE.write_text(
        json.dumps(
            {
                "metadata": {
                    "schema_version": "1.0",
                    "description": "Curated public-record criminal investigation dataset for structural mystery inspiration.",
                    **report["dataset_summary"],
                },
                "cases": report["valid_records"],
            },
            indent=2,
            ensure_ascii=False,
        ),
        encoding="utf-8",
    )
    print(f"Wrote {len(report['valid_records'])} validated reference cases to {PROCESSED_FILE}")


if __name__ == "__main__":
    main()
