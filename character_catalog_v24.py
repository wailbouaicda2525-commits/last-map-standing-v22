"""
character_catalog_v24.py — Historical Figures Dossier Catalog, 5-Tier Scriptwriter & TikTok SEO Engine.
Designed for Behance-inspired Swiss Editorial / Dark Brutalist Noir 65s+ TikTok Documentaries.

Editorial Policy:
  - Strictly objective, analytical, non-glorifying historical documentary storytelling.
  - Examines rise to power, geopolitical mechanics, fatal strategic miscalculations, and historical collapse.
  - 100% TikTok Creator Rewards compliant (>=64s runtime) and platform-policy safe.
"""
from __future__ import annotations

import hashlib
import json
import os
import re
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional

from map_geometry_v22 import BASE_DIR
from scriptwriter_v22 import _llm_generate, _clean_narration

HISTORY_PATH = os.path.join(BASE_DIR, "published_history.json")

# Bespoke Behance Noir Accent Palettes (Crimson Vermilion, Imperial Gold, Cobalt Blueprint, Bone Ochre, Copper Rust)
ACCENT_CRIMSON = (225, 45, 39)
ACCENT_GOLD = (223, 180, 86)
ACCENT_COBALT = (68, 138, 255)
ACCENT_AMBER = (232, 134, 48)
ACCENT_SILVER = (206, 212, 220)

CURATED_CHARACTERS: List[Dict[str, Any]] = [
    {
        "id": "hitler_rise_collapse_1933_1945",
        "name": "ADOLF HITLER",
        "monogram": "AH",
        "era_span": "1889 — 1945",
        "dossier_code": "CASE // 001-DE",
        "location_tag": "WEIMAR -> BERLIN",
        "title_short": "How Propaganda Built a Dictatorship — And How One Blunder Ended It",
        "subtitle": "ANATOMY OF A TOTALITARIAN COLLAPSE",
        "category_tag": "20TH CENTURY DOSSIER",
        "accent_rgb": ACCENT_CRIMSON,
        "secondary_rgb": ACCENT_GOLD,
        "stats_dossier": [
            {"label": "CHANCELLOR", "value": "1933"},
            {"label": "TWO-FRONT WAR", "value": "1941"},
            {"label": "TOTAL COLLAPSE", "value": "1945"},
        ],
        "timeline_beats": [
            {"year": 1929, "phase": "CRISIS EXPLOITATION", "headline": "ECONOMIC COLLAPSE OPENS THE DOOR", "metric": "UNEMPLOYMENT", "pct": 30},
            {"year": 1933, "phase": "LEGAL SEIZURE", "headline": "REICHSTAG FIRE & EMERGENCY DECREES", "metric": "STATE CONTROL", "pct": 72},
            {"year": 1939, "phase": "WAR MACHINE", "headline": "BLITZKRIEG SHATTERS EUROPEAN BORDERS", "metric": "AXIS EXPANSION", "pct": 88},
            {"year": 1941, "phase": "FATAL OVERREACH", "headline": "INVADING TWO FRONTS BREAKS LOGISTICS", "metric": "SUPPLY STRAIN", "pct": 94},
            {"year": 1945, "phase": "BUNKER ENDGAME", "headline": "TWELVE-YEAR REICH REDUCED TO ASH", "metric": "TERRITORY HELD", "pct": 2},
        ],
        "portrait_query": "Bundesarchiv Bild 183-S33882 Adolf Hitler cropped",
        "wikipedia_title": "Adolf_Hitler",
        "wikimedia_queries": [
            "Great Depression Germany Berlin unemployment 1930s",
            "Reichstag fire Berlin 1933 historical photo",
            "World War II 1940 tank France historical photo",
            "Operation Barbarossa 1941 Eastern Front winter soldiers",
            "Brandenburg Gate Berlin ruins 1945 historical photo",
        ],
        "hook_fact": "In 1932, almost nobody predicted a failed Vienna art student would dismantle Europe's strongest republic within fifty-three days of taking office.",
        "rise_mechanics": "Exploiting Great Depression panic and mass unemployment, the regime turned radio broadcasts, choreographed rallies, and the 1933 Reichstag fire decree into a legal demolition of democracy.",
        "turning_point": "By 1940, rapid mechanized encirclements across Western Europe convinced the Berlin command that its war machine was invincible — blinding it to basic industrial math.",
        "fatal_blunder": "In June 1941, launching a massive eastern invasion while Britain still held the West locked Germany into an unwinnable two-front war against overwhelming Allied production and brutal Russian winters.",
        "collapse_verdict": "Within four years of that miscalculation, supply lines snapped, cities burned, and the self-proclaimed thousand-year empire ended inside a flooded concrete bunker in Berlin in April 1945.",
        "cta_question": "Which historical miscalculation changed the twentieth century the most?",
    },
    {
        "id": "napoleon_rise_waterloo_1799_1815",
        "name": "NAPOLEON BONAPARTE",
        "monogram": "NB",
        "era_span": "1769 — 1821",
        "dossier_code": "CASE // 002-FR",
        "location_tag": "CORSICA -> PARIS -> ST. HELENA",
        "title_short": "From Unknown Artillery Officer to Emperor of Europe — And His Fatal Mistake",
        "subtitle": "THE ARCHITECTURE OF IMPERIAL OVERREACH",
        "category_tag": "NAPOLEONIC DOSSIER",
        "accent_rgb": ACCENT_GOLD,
        "secondary_rgb": ACCENT_CRIMSON,
        "stats_dossier": [
            {"label": "EMPEROR", "value": "1804"},
            {"label": "AUSTERLITZ", "value": "1805"},
            {"label": "WATERLOO", "value": "1815"},
        ],
        "timeline_beats": [
            {"year": 1793, "phase": "TOULON BREAKTHROUGH", "headline": "ARTILLERY PRODIGY REWRITES SIEGE WARFARE", "metric": "RANK VELOCITY", "pct": 38},
            {"year": 1804, "phase": "CORONATION", "headline": "REPUBLICAN GENERAL CROWNS HIMSELF EMPEROR", "metric": "EUROPE CONTROL", "pct": 66},
            {"year": 1805, "phase": "AUSTERLITZ MASTERCLASS", "headline": "DECOY FLANK TRAPS TWO EMPERORS", "metric": "PEAK DOMINANCE", "pct": 92},
            {"year": 1812, "phase": "RUSSIAN WINTER", "headline": "SIX HUNDRED THOUSAND MARCH INTO SCORCHED EARTH", "metric": "ARMY LOSS RATE", "pct": 90},
            {"year": 1815, "phase": "FINAL EXILE", "headline": "WATERLOO ENDS TWENTY YEARS OF CAMPAIGNS", "metric": "EMPIRE REMAINING", "pct": 0},
        ],
        "portrait_query": "Napoleon Bonaparte Jacques-Louis David portrait",
        "wikipedia_title": "Napoleon",
        "wikimedia_queries": [
            "Siege of Toulon 1793 Napoleon painting",
            "Coronation of Napoleon Jacques-Louis David",
            "Battle of Austerlitz painting Francois Gerard",
            "Napoleon retreat from Moscow painting",
            "Battle of Waterloo historical painting",
        ],
        "hook_fact": "He fought over sixty battles across Europe and lost only a handful — yet one catastrophic campaign erased his entire empire in six months.",
        "rise_mechanics": "Born to minor Corsican nobility, Napoleon mastered rapid artillery concentration and merit-based promotion, seizing power in 1799 and crowning himself Emperor of the French five years later.",
        "turning_point": "At Austerlitz in 1805, he deliberately weakened his own right flank as bait, shattering the combined Austrian and Russian armies and redrawing the map of continental Europe.",
        "fatal_blunder": "Then came 1812. Marching more than half a million troops into Russia, he captured an empty, burning Moscow while freezing supply lines and Cossack raids annihilated over eighty percent of the Grande Armee.",
        "collapse_verdict": "Exiled to Elba, escaping for a final hundred days, and defeated at Waterloo in 1815, the master of battlefield speed died six years later on a remote Atlantic rock.",
        "cta_question": "Was Napoleon history's sharpest tactician or blinded by his own ambition?",
    },
    {
        "id": "julius_caesar_rubicon_ides_49bce_44bce",
        "name": "JULIUS CAESAR",
        "monogram": "JC",
        "era_span": "100 BCE — 44 BCE",
        "dossier_code": "CASE // 003-RM",
        "location_tag": "GAUL -> ROME",
        "title_short": "One River Crossing Killed a 500-Year Republic — The Rise & Assassination of Caesar",
        "subtitle": "THE RUBICON TO THE IDES OF MARCH",
        "category_tag": "ROMAN REPUBLIC DOSSIER",
        "accent_rgb": ACCENT_CRIMSON,
        "secondary_rgb": ACCENT_GOLD,
        "stats_dossier": [
            {"label": "RUBICON", "value": "49 BCE"},
            {"label": "DICTATOR", "value": "44 BCE"},
            {"label": "BLADES", "value": "23"},
        ],
        "timeline_beats": [
            {"year": -58, "phase": "GALLIC CAMPAIGNS", "headline": "TEN YEARS OF WAR BUILD UNMATCHED LOYALTY", "metric": "LEGION LOYALTY", "pct": 78},
            {"year": -52, "phase": "ALESIA SIEGE", "headline": "DOUBLE FORTIFICATION CRUSHES GAUL'S COALITION", "metric": "ROME PRESTIGE", "pct": 89},
            {"year": -49, "phase": "THE RUBICON", "headline": "CROSSING ONE STREAM IGNITES CIVIL WAR", "metric": "SENATE POWER", "pct": 24},
            {"year": -45, "phase": "SOLE DICTATOR", "headline": "CALENDAR, DEBT & POWER CENTRALIZED IN ONE MAN", "metric": "AUTOCRACY", "pct": 96},
            {"year": -44, "phase": "IDES OF MARCH", "headline": "TWENTY-THREE STAB WOUNDS IN POMPEY'S THEATRE", "metric": "REPUBLIC SURVIVAL", "pct": 8},
        ],
        "portrait_query": "Julius Caesar Tusculum portrait bust",
        "wikipedia_title": "Julius_Caesar",
        "wikimedia_queries": [
            "Roman legionary sculpture marble",
            "Vercingetorix Alesia painting Lionel Royer",
            "Julius Caesar crossing Rubicon painting",
            "Roman Forum ruins Rome historical",
            "Death of Julius Caesar Vincenzo Camuccini",
        ],
        "hook_fact": "With a single step across a shallow Italian stream, one Roman general shattered five centuries of republican rule — and sealed his own murder.",
        "rise_mechanics": "Buried in debt as a young politician, Julius Caesar forged an unstoppable military base during eight brutal years in Gaul, winning the fierce personal loyalty of hardened legions.",
        "turning_point": "When the Senate ordered him to disband his army in 49 BCE, Caesar chose treason over surrender, crossing the Rubicon River and chasing rival Pompey across the Mediterranean.",
        "fatal_blunder": "Crowned Dictator in Perpetuity in 44 BCE, he pardoned former enemies and seated them in the Senate — mistaking aristocratic flattery for genuine submission.",
        "collapse_verdict": "On the Ides of March, sixty conspirators surrounded him at a Senate meeting, yet his assassination backfired instantly, plunging Rome into civil war and birthing the Roman Empire.",
        "cta_question": "Did Caesar's death save the Republic — or guarantee the Empire?",
    },
    {
        "id": "genghis_khan_steppe_empire_1206_1227",
        "name": "GENGHIS KHAN",
        "monogram": "GK",
        "era_span": "1162 — 1227",
        "dossier_code": "CASE // 004-MN",
        "location_tag": "ONON STEPPE -> EURASIA",
        "title_short": "From Outcast Prisoner to Architect of History's Largest Land Empire",
        "subtitle": "LOGISTICS OF THE MONGOL STORM",
        "category_tag": "EURASIAN EMPIRE DOSSIER",
        "accent_rgb": ACCENT_AMBER,
        "secondary_rgb": ACCENT_GOLD,
        "stats_dossier": [
            {"label": "UNIFIED", "value": "1206"},
            {"label": "CONTIGUOUS", "value": "24M KM²"},
            {"label": "POSTAL NET", "value": "YAM"},
        ],
        "timeline_beats": [
            {"year": 1171, "phase": "EXILE & SURVIVAL", "headline": "ABANDONED ON THE STEPPE AFTER FATHER'S MURDER", "metric": "TRIBAL ALLIES", "pct": 12},
            {"year": 1206, "phase": "KHURALTAI OATH", "headline": "FRACTURED CLANS MERGE UNDER MERITOCRACY", "metric": "STEPPE UNITY", "pct": 74},
            {"year": 1215, "phase": "SIEGE ADAPTATION", "headline": "CHINESE ENGINEERS TURN HORSEMEN INTO SIEGE MASTERS", "metric": "CITY BREACHES", "pct": 86},
            {"year": 1221, "phase": "KHWAREZMIAN STORM", "headline": "PSYCHOLOGICAL WARFARE TOPPLES CENTRAL ASIA", "metric": "TRADE CORRIDOR", "pct": 95},
            {"year": 1227, "phase": "HIDDEN BURIAL", "headline": "EMPIRE SPLITS YET OUTLIVES ITS FOUNDER", "metric": "EURASIA REACH", "pct": 98},
        ],
        "portrait_query": "Genghis Khan portrait National Palace Museum",
        "wikipedia_title": "Genghis_Khan",
        "wikimedia_queries": [
            "Mongolian steppe horseback rider landscape",
            "Genghis Khan Mongol khuraltai illustration",
            "Mongol siege engine medieval illustration",
            "Mongol Empire map historical Eurasia",
            "Karakorum Mongolia ruins historical",
        ],
        "hook_fact": "As a boy he survived by eating field mice and roots after his own clan abandoned him — yet he built the largest contiguous land empire in human history.",
        "rise_mechanics": "Born Temujin, he abolished aristocratic bloodlines in his army, promoted commanders purely on battlefield merit, and organized riders into decimal units that communicated via relay riders across continents.",
        "turning_point": "Instead of fighting walled cities with cavalry alone, Genghis Khan recruited captured siege engineers, turning catapults, gunpowder, and psychological terror into an irresistible assault system.",
        "fatal_blunder": "When a neighboring Shah executed his trade envoys in 1218, the Khan unleashed a multi-pronged winter crossing across deserts nobody thought an army could survive.",
        "collapse_verdict": "By 1227 his territory stretched from the Pacific coast toward the Caspian Sea, rewriting trade, borders, and demographics across Eurasia while his own tomb remains hidden to this day.",
        "cta_question": "Was meritocracy or psychological warfare the real secret behind the Mongol Empire?",
    },
    {
        "id": "stalin_iron_curtain_1924_1953",
        "name": "JOSEPH STALIN",
        "monogram": "JS",
        "era_span": "1878 — 1953",
        "dossier_code": "CASE // 005-SU",
        "location_tag": "GORI -> MOSCOW",
        "title_short": "How a Quiet Party Clerk Outmaneuvered Every Rival & Ruled Through Fear",
        "subtitle": "THE BUREAUCRACY OF ABSOLUTE POWER",
        "category_tag": "SOVIET ARCHIVE DOSSIER",
        "accent_rgb": ACCENT_CRIMSON,
        "secondary_rgb": ACCENT_SILVER,
        "stats_dossier": [
            {"label": "CONSOLIDATION", "value": "1928"},
            {"label": "STALINGRAD", "value": "1943"},
            {"label": "ATOMIC ERA", "value": "1949"},
        ],
        "timeline_beats": [
            {"year": 1922, "phase": "THE PAPER DESK", "headline": "GENERAL SECRETARY CONTROLS EVERY APPOINTMENT", "metric": "PARTY FILES", "pct": 52},
            {"year": 1929, "phase": "FIVE-YEAR PUSH", "headline": "FORCED INDUSTRIALIZATION AT IMMENSE HUMAN COST", "metric": "HEAVY OUTPUT", "pct": 79},
            {"year": 1937, "phase": "GREAT PURGE", "headline": "SHOW TRIALS ERASE OLD REVOLUTIONARIES & GENERALS", "metric": "OFFICER PURGE", "pct": 85},
            {"year": 1943, "phase": "STALINGRAD PIVOT", "headline": "TOTAL WAR MOBILIZATION TURNS EASTERN FRONT", "metric": "WAR PRODUCTION", "pct": 94},
            {"year": 1953, "phase": "KUNTSEVO SILENCE", "headline": "GUARDS FEARED ENTERING HIS LOCKED ROOM FOR HOURS", "metric": "FEAR PARALYSIS", "pct": 100},
        ],
        "portrait_query": "Joseph Stalin historical portrait archive",
        "wikipedia_title": "Joseph_Stalin",
        "wikimedia_queries": [
            "Moscow Kremlin historical photograph 1930s",
            "Soviet industrialization 1930s historical photo",
            "Red Square Moscow historical photograph 1930s",
            "Battle of Stalingrad ruins 1943 historical photo",
            "Yalta Conference 1945 Churchill Roosevelt Stalin",
        ],
        "hook_fact": "His rivals mocked him as a dull office clerk who only handled paperwork — until that paperwork gave him total power over life and death.",
        "rise_mechanics": "As General Secretary in 1922, Joseph Stalin quietly placed loyalists into every regional committee while flashier theorists debated ideology in public.",
        "turning_point": "Through forced collectivization and the 1937 purges, he transformed an agrarian nation into an industrial superpower while eliminating senior military officers right before World War II.",
        "fatal_blunder": "Dismissing repeated intelligence warnings of an imminent 1941 invasion left Soviet airfields exposed, yet sheer industrial relocation beyond the Urals eventually ground the Axis offensive to a halt at Stalingrad.",
        "collapse_verdict": "In March 1953, after suffering a stroke alone in his dacha, terror ran so deep that his own aides waited hours before daring to open the door.",
        "cta_question": "How did bureaucracy become a deadlier political weapon than charisma?",
    },
    {
        "id": "alexander_the_great_macedon_336bce_323bce",
        "name": "ALEXANDER THE GREAT",
        "monogram": "AG",
        "era_span": "356 BCE — 323 BCE",
        "dossier_code": "CASE // 006-MK",
        "location_tag": "PELLA -> PERSIA -> BABYLON",
        "title_short": "Undefeated in Battle by Age 30 — Why His Empire Shattered in Days",
        "subtitle": "SPEED WITHOUT SUCCESSION",
        "category_tag": "HELLENISTIC DOSSIER",
        "accent_rgb": ACCENT_COBALT,
        "secondary_rgb": ACCENT_GOLD,
        "stats_dossier": [
            {"label": "KING AT", "value": "20 YRS"},
            {"label": "GAUGAMELA", "value": "331 BCE"},
            {"label": "DIED AT", "value": "32 YRS"},
        ],
        "timeline_beats": [
            {"year": -336, "phase": "THRONE AT TWENTY", "headline": "INHERITS PHILIP'S SARISSA PHALANX MACHINE", "metric": "PHALANX FORCE", "pct": 64},
            {"year": -333, "phase": "ISSUS BREAKTHROUGH", "headline": "COMPANION CAVALRY SHATTERS PERSIAN CENTER", "metric": "PERSIA CONTROL", "pct": 76},
            {"year": -331, "phase": "GAUGAMELA GAMBIT", "headline": "DIAGONAL MARCH BREAKS OUTNUMBERED ODDS", "metric": "EMPIRE SCALE", "pct": 92},
            {"year": -326, "phase": "MUTINY AT HYPHASIS", "headline": "EXHAUSTED VETERANS REFUSE TO MARCH FURTHER", "metric": "ARMY MORALE", "pct": 34},
            {"year": -323, "phase": "BABYLON FEVER", "headline": "NO NAMED HEIR IGNITES FORTY YEARS OF WAR", "metric": "SUCCESSION", "pct": 0},
        ],
        "portrait_query": "Alexander the Great bust British Museum",
        "wikipedia_title": "Alexander_the_Great",
        "wikimedia_queries": [
            "Macedonian phalanx ancient relief",
            "Alexander the Great Alexander Mosaic Pompeii",
            "Battle of Gaugamela historical painting",
            "Persepolis ruins Iran historical",
            "Babylon Ishtar Gate ruins archaeological",
        ],
        "hook_fact": "He conquered the Persian Empire before turning thirty and never lost a single pitched battle — yet his empire began tearing itself apart before his body cooled.",
        "rise_mechanics": "Tutored by Aristotle and hardened alongside his father's Macedonian phalanx, Alexander crossed the Hellespont at twenty-two with audacious speed and personal front-line charges.",
        "turning_point": "At Gaugamela in 331 BCE, massively outnumbered on open plains, he dragged the Persian cavalry sideways until a microscopic gap opened — and drove straight at Darius III.",
        "fatal_blunder": "Pushing eastward into monsoon-soaked India without establishing stable succession or administrative roots pushed his exhausted veterans into open mutiny at the Hyphasis River.",
        "collapse_verdict": "Dead in Babylon at thirty-two after a sudden fever, he reportedly left his kingdom to the strongest — sparking decades of civil war among his own generals.",
        "cta_question": "Does a conquest count as greatness if it cannot outlive its founder?",
    },
    {
        "id": "cleopatra_vii_alexandria_51bce_30bce",
        "name": "CLEOPATRA VII",
        "monogram": "CV",
        "era_span": "69 BCE — 30 BCE",
        "dossier_code": "CASE // 007-EG",
        "location_tag": "ALEXANDRIA -> ACTIUM",
        "title_short": "She Spoke Nine Languages and Outsmarted Rome — Until One Naval Battle",
        "subtitle": "DIPLOMACY AT THE EDGE OF EMPIRE",
        "category_tag": "PTOLEMAIC DOSSIER",
        "accent_rgb": ACCENT_GOLD,
        "secondary_rgb": ACCENT_COBALT,
        "stats_dossier": [
            {"label": "LANGUAGES", "value": "9"},
            {"label": "REIGN", "value": "21 YRS"},
            {"label": "ACTIUM", "value": "31 BCE"},
        ],
        "timeline_beats": [
            {"year": -51, "phase": "BANKRUPT THRONE", "headline": "EGYPT DEBT & ROME SHADOW THREATEN SOVEREIGNTY", "metric": "TREASURY HEALTH", "pct": 28},
            {"year": -48, "phase": "ALEXANDRIA GAMBIT", "headline": "DIPLOMATIC ALLIANCE WITH CAESAR SECURES CROWN", "metric": "AUTONOMY", "pct": 75},
            {"year": -41, "phase": "EASTERN COALITION", "headline": "MARK ANTONY PARTNERSHIP REBUILDS MEDITERRANEAN", "metric": "NAVAL FLEET", "pct": 82},
            {"year": -31, "phase": "BATTLE OF ACTIUM", "headline": "OCTAVIAN'S LIGHT SHIPS BLOCKADE THE FLEET", "metric": "FLEET SURVIVAL", "pct": 22},
            {"year": -30, "phase": "END OF PHARAOHS", "headline": "THREE THOUSAND YEARS OF DYNASTIC RULE CLOSES", "metric": "INDEPENDENCE", "pct": 0},
        ],
        "portrait_query": "Cleopatra VII Altes Museum Berlin bust",
        "wikipedia_title": "Cleopatra",
        "wikimedia_queries": [
            "Alexandria Egypt ancient ruins",
            "Julius Caesar Cleopatra historical painting",
            "Temple of Dendera Cleopatra relief",
            "Battle of Actium historical painting",
            "Ancient Roman coin Cleopatra",
        ],
        "hook_fact": "Hollywood turned her into a romantic myth, yet Cleopatra was an economist and linguist who kept Egypt independent against Rome for twenty-one years.",
        "rise_mechanics": "As the first ruler in her dynasty to actually learn the native Egyptian language, she stabilized grain exports, reformed currency, and forged direct diplomatic leverage with Rome's strongest generals.",
        "turning_point": "Allying first with Julius Caesar and later Mark Antony, she financed eastern fleets and reclaimed historic coastal territories, briefly threatening Octavian's hold over the western Mediterranean.",
        "fatal_blunder": "Octavian weaponized Roman propaganda against a foreign queen, trapping Antony and Cleopatra's heavy fleet inside the narrow Gulf of Actium in 31 BCE.",
        "collapse_verdict": "Refusing to be paraded in chains through Rome's streets, she died in Alexandria in 30 BCE, ending three millennia of pharaonic independence overnight.",
        "cta_question": "Why did Roman historians rewrite a strategist into a legend?",
    },
    {
        "id": "otto_von_bismarck_blood_iron_1862_1890",
        "name": "OTTO VON BISMARCK",
        "monogram": "OB",
        "era_span": "1815 — 1898",
        "dossier_code": "CASE // 008-PR",
        "location_tag": "PRUSSIA -> VERSAILLES",
        "title_short": "He Engineered Three Wars to Unite Germany — And Predicted World War I",
        "subtitle": "THE REALPOLITIK CHESSMASTER",
        "category_tag": "DIPLOMACY DOSSIER",
        "accent_rgb": ACCENT_SILVER,
        "secondary_rgb": ACCENT_CRIMSON,
        "stats_dossier": [
            {"label": "WARS", "value": "3"},
            {"label": "UNIFIED", "value": "1871"},
            {"label": "DISMISSED", "value": "1890"},
        ],
        "timeline_beats": [
            {"year": 1862, "phase": "BLOOD & IRON", "headline": "BYPASSES PARLIAMENT TO MODERNIZE PRUSSIAN ARMY", "metric": "MILITARY REFORM", "pct": 70},
            {"year": 1866, "phase": "KÖNIGGRÄTZ", "headline": "RAILROADS & RIFLES DEFEAT AUSTRIA IN SEVEN WEEKS", "metric": "NORTH UNITY", "pct": 80},
            {"year": 1871, "phase": "HALL OF MIRRORS", "headline": "GERMAN EMPIRE PROCLAIMED INSIDE VERSAILLES", "metric": "ALLIANCE WEB", "pct": 94},
            {"year": 1883, "phase": "WELFARE STRATEGY", "headline": "PENSIONS & HEALTHCARE NEUTRALIZE REVOLUTION", "metric": "DOMESTIC CALM", "pct": 85},
            {"year": 1890, "phase": "DROPPING THE PILOT", "headline": "KAISER DISMISSES HIM — ALLIANCES UNRAVEL", "metric": "PEACE MARGIN", "pct": 18},
        ],
        "portrait_query": "Otto von Bismarck portrait Franz von Lenbach",
        "wikipedia_title": "Otto_von_Bismarck",
        "wikimedia_queries": [
            "Prussian army 1870 historical photograph",
            "Battle of Koniggratz 1866 painting",
            "Proclamation of the German Empire Anton von Werner",
            "Berlin Congress 1878 painting",
            "Reichstag Berlin 1900 historical photograph",
        ],
        "hook_fact": "Twenty years before World War One began, one retired statesman predicted the exact region where the spark would ignite — down to the Balkans.",
        "rise_mechanics": "Otto von Bismarck rejected rigid ideology for cold calculation, using rail logistics, telegraph diplomacy, and three short, isolated wars against Denmark, Austria, and France to forge Germany in 1871.",
        "turning_point": "Once unified, the Iron Chancellor abruptly pivoted to restraint, building overlapping treaties that kept France isolated and prevented Russia and Austria from colliding.",
        "fatal_blunder": "His ruthless seizure of Alsace-Lorraine planted permanent French resentment — a flaw only his personal diplomatic balancing act could contain.",
        "collapse_verdict": "When young Kaiser Wilhelm II forced Bismarck out in 1890, Germany abandoned his treaties, driving France and Russia together into the exact two-front trap Bismarck spent decades preventing.",
        "cta_question": "Can ruthless realism preserve peace better than idealism?",
    },
    {
        "id": "winston_churchill_finest_hour_1940_1945",
        "name": "WINSTON CHURCHILL",
        "monogram": "WC",
        "era_span": "1874 — 1965",
        "dossier_code": "CASE // 009-UK",
        "location_tag": "GALLIPOLI -> WHITEHALL",
        "title_short": "Fired After Disasters, Mocked for Warnings — Then Stood Alone in 1940",
        "subtitle": "RESILIENCE AGAINST THE ODDS",
        "category_tag": "20TH CENTURY DOSSIER",
        "accent_rgb": ACCENT_COBALT,
        "secondary_rgb": ACCENT_SILVER,
        "stats_dossier": [
            {"label": "GALLIPOLI", "value": "1915"},
            {"label": "PRIME MIN.", "value": "1940"},
            {"label": "VOTED OUT", "value": "1945"},
        ],
        "timeline_beats": [
            {"year": 1915, "phase": "GALLIPOLI RUIN", "headline": "CAMPAIGN COLLAPSE NEARLY ENDS HIS CAREER", "metric": "POLITICAL TRUST", "pct": 18},
            {"year": 1934, "phase": "WILDERNESS YEARS", "headline": "WARNED PARLIAMENT OF REARMAMENT WHILE IGNORED", "metric": "SUPPORT SHARE", "pct": 22},
            {"year": 1940, "phase": "MAY CRISIS", "headline": "REFUSES NEGOTIATED PEACE AS EUROPE FALLS", "metric": "RADAR DEFENSE", "pct": 88},
            {"year": 1941, "phase": "GRAND ALLIANCE", "headline": "ATLANTIC CHARTER & LEND-LEASE TURN PRODUCTION", "metric": "ALLIED OUTPUT", "pct": 95},
            {"year": 1945, "phase": "SHOCK DEFEAT", "headline": "VOTERS OUST HIM WEEKS AFTER VICTORY IN EUROPE", "metric": "ELECTION RESULT", "pct": 36},
        ],
        "portrait_query": "Winston Churchill Yousuf Karsh portrait",
        "wikipedia_title": "Winston_Churchill",
        "wikimedia_queries": [
            "Gallipoli campaign 1915 historical photograph",
            "Houses of Parliament London historical photograph",
            "London Blitz 1940 historical photograph",
            "Battle of Britain Spitfire historical photo",
            "Cabinet War Rooms London historical",
        ],
        "hook_fact": "By 1938 his career looked finished — mocked as a washed-up alarmist after the Gallipoli disaster. Two years later, he was the only barrier left.",
        "rise_mechanics": "Born inside Blenheim Palace, Churchill spent decades switching parties and surviving military scandals, quietly mastering naval logistics, radar advocacy, and radio rhetoric.",
        "turning_point": "In May 1940, while cabinet rivals pushed to negotiate terms after France fell, Churchill gambled everything on Fighter Command, coastal radar, and relentless defiance.",
        "fatal_blunder": "Even as wartime leader, he pushed costly peripheral campaigns and misread domestic hunger for postwar reform, focusing on empire while Britain demanded reconstruction.",
        "collapse_verdict": "Months after celebrating victory in Europe in 1945, British voters stunned the world by voting him out in a landslide — proving democracies thank wartime giants differently than empires do.",
        "cta_question": "Why do societies reject warning voices until the crisis arrives?",
    },
    {
        "id": "hannibal_barca_alps_canna_218bce_183bce",
        "name": "HANNIBAL BARCA",
        "monogram": "HB",
        "era_span": "247 BCE — 183 BCE",
        "dossier_code": "CASE // 010-CT",
        "location_tag": "CARTHAGE -> ALPS -> CANNAE",
        "title_short": "He Crossed the Alps With Elephants & Trapped Rome — Yet Lost the War",
        "subtitle": "TACTICAL GENIUS VS STRATEGIC EXHAUSTION",
        "category_tag": "ANCIENT WARFARE DOSSIER",
        "accent_rgb": ACCENT_AMBER,
        "secondary_rgb": ACCENT_CRIMSON,
        "stats_dossier": [
            {"label": "ALPS CROSSING", "value": "218 BCE"},
            {"label": "CANNAE", "value": "216 BCE"},
            {"label": "IN ITALY", "value": "15 YRS"},
        ],
        "timeline_beats": [
            {"year": -218, "phase": "FROZEN ALPS", "headline": "CROSSES WINTER PASSES TO SHOCK ROME'S BACKDOOR", "metric": "SURPRISE INDEX", "pct": 94},
            {"year": -217, "phase": "LAKE TRASIMENE", "headline": "LARGEST AMBUSH IN ANCIENT MILITARY HISTORY", "metric": "ROMAN LOSSES", "pct": 82},
            {"year": -216, "phase": "CANNAE ENCIRCLEMENT", "headline": "OUTNUMBERED FORCE SWALLOWS EIGHT LEGIONS", "metric": "TACTICAL PEAK", "pct": 99},
            {"year": -209, "phase": "FABIAN ATTRITION", "headline": "ROME REFUSES BATTLE & STARVES HIS SUPPLY LINES", "metric": "REINFORCEMENTS", "pct": 16},
            {"year": -202, "phase": "ZAMA DEFEAT", "headline": "SCIPIO COPIES HIS TACTICS ON CARTHAGE'S DOORSTEP", "metric": "CARTHAGE FATE", "pct": 10},
        ],
        "portrait_query": "Hannibal Barca marble bust Capua",
        "wikipedia_title": "Hannibal",
        "wikimedia_queries": [
            "Hannibal crossing the Alps painting Turner",
            "Lake Trasimene historical battle",
            "Battle of Cannae historical diagram",
            "Roman Republic map Second Punic War",
            "Carthage Tunisia ancient ruins",
        ],
        "hook_fact": "He annihilated an army twice his size in a single afternoon — then spent fifteen undefeated years trapped in Italy watching Rome win anyway.",
        "rise_mechanics": "In 218 BCE, Carthaginian general Hannibal Barca bypassed Rome's navy completely by marching cavalry, infantry, and war elephants over snowbound Alpine peaks.",
        "turning_point": "At Cannae in 216 BCE, his curving center gave ground on purpose until over fifty thousand Roman soldiers walked straight into a double envelopment still taught in military academies.",
        "fatal_blunder": "Without siege equipment or steady naval reinforcements from Carthage, he declined to storm Rome itself — giving the Senate time to shift to Fabian attrition.",
        "collapse_verdict": "Recalled to defend Africa, Hannibal fell at Zama in 202 BCE to Scipio — the Roman commander who simply studied his enemy's masterpieces and turned them back on him.",
        "cta_question": "Should Hannibal have marched on Rome the morning after Cannae?",
    },
    {
        "id": "saladin_hattin_jerusalem_1137_1193",
        "name": "SALADIN",
        "monogram": "SL",
        "era_span": "1137 — 1193",
        "dossier_code": "CASE // 011-AY",
        "location_tag": "TIKRIT -> CAIRO -> JERUSALEM",
        "title_short": "How a Scholar-General Unified Fractured Rivals & Redefined Medieval War",
        "subtitle": "DISCIPLINE OVER VENGEANCE",
        "category_tag": "MEDIEVAL DOSSIER",
        "accent_rgb": ACCENT_GOLD,
        "secondary_rgb": ACCENT_COBALT,
        "stats_dossier": [
            {"label": "EGYPT VIZIER", "value": "1169"},
            {"label": "HATTIN", "value": "1187"},
            {"label": "PERSONAL COIN", "value": "1 DIRHAM"},
        ],
        "timeline_beats": [
            {"year": 1169, "phase": "CAIRO CONSOLIDATION", "headline": "REBUILDS EGYPT'S TREASURY & NAVAL BASE", "metric": "COALITION UNITY", "pct": 64},
            {"year": 1183, "phase": "SYRIAN MERGER", "headline": "DIPLOMACY BINDS DAMASCUS, ALEPPO & CAIRO", "metric": "FRONT ENCIRCLE", "pct": 82},
            {"year": 1187, "phase": "HORNS OF HATTIN", "headline": "CUTS WATER ACCESS BEFORE STRIKING IN JULY HEAT", "metric": "VICTORY MARGIN", "pct": 95},
            {"year": 1191, "phase": "THIRD CRUSADE", "headline": "STALEMATES RICHARD THE LIONHEART TO TREATY", "metric": "DIPLOMATIC HOLD", "pct": 88},
            {"year": 1193, "phase": "EMPTY TREASURY", "headline": "GAVE HIS WEALTH AWAY — LEFT NO BURIAL GOLD", "metric": "PERSONAL ESTATE", "pct": 1},
        ],
        "portrait_query": "Saladin Citadel of Cairo Egypt historical",
        "wikipedia_title": "Saladin",
        "wikimedia_queries": [
            "Medieval Ayyubid architecture Cairo",
            "Damascus Citadel Syria historical",
            "Horns of Hattin Galilee landscape",
            "Jerusalem Old City historical photograph",
            "Mausoleum of Saladin Damascus",
        ],
        "hook_fact": "He commanded empires from Egypt to Mesopotamia, yet when he died his family had to borrow money just to pay for his funeral.",
        "rise_mechanics": "Originally preferring religious scholarship to soldiering, Salah ad-Din rose in Egypt in 1169, stabilizing its economy and spending a decade uniting fractured Syrian cities into one disciplined front.",
        "turning_point": "At the Horns of Hattin in 1187, he lured armored knights across sun-baked hills without water, burning dry scrub upwind until thirst broke their formation.",
        "fatal_blunder": "Allowing defeated garrisons to retreat into coastal Tyre preserved a vital bridgehead — letting European fleets land reinforcements during the Third Crusade.",
        "collapse_verdict": "Still, his 1192 truce with Richard the Lionheart preserved Jerusalem while his chivalry and empty personal treasury earned rare respect even from bitter adversaries.",
        "cta_question": "Why does strategic restraint often outlast pure brutality?",
    },
    {
        "id": "oda_nobunaga_honnoji_1534_1582",
        "name": "ODA NOBUNAGA",
        "monogram": "ON",
        "era_span": "1534 — 1582",
        "dossier_code": "CASE // 012-JP",
        "location_tag": "OWARI -> KYOTO",
        "title_short": "The Samurai Warlord Who Replaced Honor Codes With Gunpowder — Then Fell to Betrayal",
        "subtitle": "SENGOKU DISRUPTION & HONNO-JI",
        "category_tag": "SENGOKU DOSSIER",
        "accent_rgb": ACCENT_CRIMSON,
        "secondary_rgb": ACCENT_AMBER,
        "stats_dossier": [
            {"label": "OKEHAZAMA", "value": "1560"},
            {"label": "NAGASHINO", "value": "1575"},
            {"label": "HONNO-JI", "value": "1582"},
        ],
        "timeline_beats": [
            {"year": 1560, "phase": "THUNDERSTORM RAID", "headline": "TWO THOUSAND ROUT TWENTY-FIVE THOUSAND AT OKEHAZAMA", "metric": "CLAN MOMENTUM", "pct": 58},
            {"year": 1568, "phase": "FREE MARKETS", "headline": "ABOLISHES GUILD TOLLS TO FUND MODERN ARMIES", "metric": "TAX REVENUE", "pct": 76},
            {"year": 1575, "phase": "ROTATING VOLLEYS", "headline": "MATCHLOCK LINES SHATTER LEGENDARY CAVALRY", "metric": "FIREPOWER TECH", "pct": 94},
            {"year": 1580, "phase": "CENTRAL UNIFICATION", "headline": "BREAKING FEUDAL MONOPOLIES ACROSS HONSHU", "metric": "JAPAN UNIFIED", "pct": 72},
            {"year": 1582, "phase": "TEMPLE IN FLAMES", "headline": "OWN GENERAL ENCIRCLES HIM WITH THIRTEEN THOUSAND", "metric": "SURVIVAL CHANCE", "pct": 0},
        ],
        "portrait_query": "Oda Nobunaga historical portrait painting",
        "wikipedia_title": "Oda_Nobunaga",
        "wikimedia_queries": [
            "Battle of Okehazama Japanese painting",
            "Azuchi Castle illustration Japan",
            "Battle of Nagashino screen painting",
            "Samurai armor Edo museum photograph",
            "Kyoto Honno-ji temple Japan",
        ],
        "hook_fact": "Samurai rivals called him the Fool of Owari — until he shattered centuries of cavalry tradition in a single afternoon of rotating gunfire.",
        "rise_mechanics": "Born during Japan's fractured Warring States era, Oda Nobunaga abolished medieval guild monopolies, opened free trade markets, and turned peasant pikemen and imported matchlocks into a professional army.",
        "turning_point": "At Nagashino in 1575, behind wooden palisades, his three thousand gunners fired in continuous rotating volleys, cutting down the feared Takeda cavalry charge before it reached contact.",
        "fatal_blunder": "Relying on relentless humiliation and harsh discipline with top lieutenants alienated Akechi Mitsuhide at the exact moment Nobunaga rested lightly guarded in Kyoto.",
        "collapse_verdict": "At dawn in June 1582, Mitsuhide surrounded Honno-ji Temple, forcing Nobunaga's death in the flames just steps from unifying all of Japan.",
        "cta_question": "Did gunpowder or free-market reform matter more to Japan's unification?",
    },
]

from character_catalog_extra_v24 import EXTRA_CURATED_CHARACTERS

CURATED_CHARACTERS.extend(EXTRA_CURATED_CHARACTERS)


def _load_history() -> Dict[str, Any]:
    if os.path.exists(HISTORY_PATH):
        try:
            with open(HISTORY_PATH, "r", encoding="utf-8") as fh:
                return json.load(fh)
        except Exception:
            pass
    return {"published_ids": [], "published_titles": [], "count": 0}


def _synthesize_infinite_character(published_ids: set[str]) -> Dict[str, Any]:
    """Fallback infinite generator if all curated historical characters are published."""
    seed_pool = [
        ("Suleiman the Magnificent", "1494 — 1566", "ISTANBUL -> VIENNA", "Lawgiver, poet, and sultan who pushed Ottoman borders to Vienna's gates.", "OTTOMAN DOSSIER"),
        ("Catherine the Great", "1729 — 1796", "STETTIN -> ST. PETERSBURG", "A German princess who seized Russia's throne and expanded an empire.", "IMPERIAL RUSSIA DOSSIER"),
        ("Sun Tzu", "544 BCE — 496 BCE", "QI -> WU", "The strategist who argued the highest victory wins without fighting.", "CLASSICAL STRATEGY DOSSIER"),
        ("Marcus Aurelius", "121 — 180 CE", "ROME -> DANUBE FRONTIER", "An emperor ruling plague, war, and betrayal while writing private philosophy.", "ROMAN EMPIRE DOSSIER"),
        ("Tokugawa Ieyasu", "1543 — 1616", "MIKAWA -> EDO", "The patient survivor who turned defeat into 260 years of peace.", "SHOGUNATE DOSSIER"),
        ("Tamerlane", "1336 — 1405", "SAMARKAND -> ANATOLIA", "The nomadic conqueror who built architectural wonders from shattered rivals.", "CENTRAL ASIA DOSSIER"),
    ]
    idx = len(published_ids) % len(seed_pool)
    name, span, loc, premise, cat = seed_pool[idx]
    slug = re.sub(r"[^a-z0-9]+", "_", name.lower()).strip("_")
    cycle = len(published_ids) // len(seed_pool) + 1
    cid = f"{slug}_dossier_c{cycle}"
    parts = [p[0].upper() for p in name.split()[:2]]
    mono = "".join(parts) if len(parts) == 2 else name[:2].upper()
    return {
        "id": cid,
        "name": name.upper(),
        "monogram": mono,
        "era_span": span,
        "dossier_code": f"CASE // {len(published_ids) + 1:03d}-HX",
        "location_tag": loc,
        "title_short": f"{name}: The Decision That Changed History",
        "subtitle": premise.upper(),
        "category_tag": cat,
        "accent_rgb": ACCENT_GOLD if idx % 2 == 0 else ACCENT_CRIMSON,
        "secondary_rgb": ACCENT_COBALT,
        "stats_dossier": [
            {"label": "ERA", "value": span.split("—")[0].strip()},
            {"label": "TURNING PT", "value": loc.split("->")[-1].strip()[:10]},
            {"label": "LEGACY", "value": "ARCHIVE"},
        ],
        "timeline_beats": [
            {"year": 1, "phase": "ORIGINS", "headline": f"{name.upper()} ENTERS A FRACTURED ERA", "metric": "INFLUENCE", "pct": 32},
            {"year": 2, "phase": "ASCENT", "headline": "STRATEGIC REFORMS REBUILD STATE POWER", "metric": "MOMENTUM", "pct": 66},
            {"year": 3, "phase": "APEX", "headline": "DECISIVE CAMPAIGN RESHAPES BORDERS", "metric": "PEAK REACH", "pct": 92},
            {"year": 4, "phase": "CRISIS", "headline": "OVERSTRETCH TESTS THE CORE SYSTEM", "metric": "PRESSURE", "pct": 78},
            {"year": 5, "phase": "LEGACY", "headline": "HISTORY MEASURES THE LONG AFTERMATH", "metric": "IMPACT", "pct": 96},
        ],
        "portrait_query": f"{name} historical portrait",
        "wikipedia_title": name.replace(" ", "_"),
        "wikimedia_queries": [
            f"{name} historical portrait",
            f"{name} painting engraving",
            f"{name} battle map historical",
            f"{name} monument architecture",
            f"{name} historical statue museum",
        ],
        "hook_fact": f"History remembers {name} as a giant — yet one overlooked turning point explains everything.",
        "rise_mechanics": f"{premise} Operating in an unstable political landscape, {name} consolidated institutions and loyal coalitions faster than established rivals expected.",
        "turning_point": f"At the decisive moment in {loc}, disciplined logistics and bold timing shifted the balance of power permanently.",
        "fatal_blunder": f"Yet concentrated power always carries hidden fragility, testing alliances and long-term succession under mounting pressure.",
        "collapse_verdict": f"Long after {span}, the strategic lessons of {name}'s rise and strain still shape modern geopolitics.",
        "cta_question": f"What is the biggest lesson from {name}'s era?",
    }


def pick_next_character(force_id: Optional[str] = None, mode: str = "tiktok") -> Dict[str, Any]:
    hist = _load_history()
    published = set(hist.get("published_ids") or [])
    if force_id:
        for ch in CURATED_CHARACTERS:
            if ch["id"] == force_id or force_id.lower() in ch["name"].lower():
                return ch
        raise ValueError(f"Unknown character force_id: {force_id}")

    for ch in CURATED_CHARACTERS:
        k1 = f"{mode}:{ch['id']}"
        k2 = f"character:{ch['id']}"
        if k1 not in published and k2 not in published:
            return ch

    return _synthesize_infinite_character(published)


def generate_character_65s_script(char: Dict[str, Any]) -> str:
    """
    Generate a crisp 165-190 word (~65-72s @ +2% rate) objective documentary script
    for Behance-style TikTok Creator Rewards (>=60s guaranteed).
    Uses the 5-tier LLM chain (Groq -> Gemini -> Offline high-craft fallback).
    """
    prompt = (
        f"Write a gripping, strictly objective historical documentary TikTok narration (172 to 188 words, ~66 seconds spoken).\n"
        f"Subject: {char['name']} ({char['era_span']}) — {char['title_short']}\n"
        f"Focus beats:\n"
        f"1) Hook (first sentence, zero throat-clearing): {char['hook_fact']}\n"
        f"2) Rise mechanics: {char['rise_mechanics']}\n"
        f"3) Peak / Turning point: {char['turning_point']}\n"
        f"4) Fatal blunder / Crisis: {char['fatal_blunder']}\n"
        f"5) Collapse & historical verdict: {char['collapse_verdict']}\n"
        f"6) Final open-loop question + follow CTA: {char['cta_question']} Follow for tomorrow's historical dossier.\n\n"
        "HARD RULES:\n"
        "- Objective, analytical BBC/Wendover/Vox documentary tone. NEVER glorify dictatorships, violence, or hate ideology.\n"
        "- Output ONLY clean spoken narration words. Zero brackets, zero timestamps, zero markdown, zero emojis.\n"
        "- Target 175-185 words exactly so voice duration exceeds 64 seconds."
    )
    out = _llm_generate(prompt, min_words=150, max_tokens=700)
    if out:
        wc = len(out.split())
        if 150 <= wc <= 215:
            return _clean_narration(out)

    # 100% offline-proof deterministic documentary script (~172-190 words = 65-72s spoken)
    fallback = (
        f"{char['hook_fact']} "
        f"Across {char['era_span']}, the trajectory from {char['location_tag'].replace('->', 'to')} reveals how concentrated authority rises and breaks under pressure. "
        f"{char['rise_mechanics']} "
        f"{char['turning_point']} "
        f"On paper, that momentum looked unstoppable, yet every unchecked expansion compounds its own hidden vulnerabilities. "
        f"{char['fatal_blunder']} "
        f"{char['collapse_verdict']} "
        f"{char['cta_question']} Drop your take in the comments, and follow for tomorrow's historical dossier."
    )
    return _clean_narration(fallback)


def build_character_tiktok_caption(char: Dict[str, Any]) -> str:
    """Organic TikTok documentary caption with rotating hooks/CTAs and <=5 safe hashtags."""
    cid = str(char.get("id") or char.get("name"))
    seed = int(hashlib.sha256(cid.encode("utf-8")).hexdigest()[:8], 16)
    name_title = char["name"].title()

    openers = [
        f"History Unsealed Archives — {char['title_short']}",
        f"History Unsealed Archives // {char['dossier_code']}: {name_title} ({char['era_span']}).",
        f"History Unsealed Archives: How {name_title} rose — and the fatal miscalculation that changed history.",
        f"History Unsealed Archives // {char['subtitle'].capitalize()}: {name_title}.",
        f"History Unsealed Archives — The real historical timeline behind {name_title}.",
    ]
    ctas = [
        char["cta_question"],
        f"Which turning point defined {name_title}'s era most?",
        "Which historical figure should we break down next?",
        "Was this collapse inevitable or preventable? Tell me below.",
    ]

    cat = char.get("category_tag", "").lower()
    if "20th" in cat or "soviet" in cat:
        topic_tags = ["#modernhistory", "#ww2history", "#historyfacts"]
    elif "roman" in cat or "ancient" in cat or "hellenistic" in cat:
        topic_tags = ["#ancienthistory", "#romanhistory", "#historyfacts"]
    else:
        topic_tags = ["#worldhistory", "#historytok", "#historicalfigures"]

    pool_sets = [
        ["#history", "#documentary", "#historytok"],
        ["#historicalfigures", "#documentary", "#learnontiktok"],
        ["#historyfacts", "#storytelling", "#history"],
    ]
    chosen_pool = pool_sets[seed % len(pool_sets)]
    tags = []
    for t in chosen_pool + topic_tags:
        if t not in tags:
            tags.append(t)
    tags = tags[:5]

    opener = openers[seed % len(openers)]
    cta = ctas[(seed // 5) % len(ctas)]
    return f"{opener}\n\n{cta}\n\n{' '.join(tags)}"
