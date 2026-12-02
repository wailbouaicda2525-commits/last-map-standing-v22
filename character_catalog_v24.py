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

import requests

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


RESERVE_HISTORICAL_SEED_POOL = [
    ("Khalid ibn al-Walid", "592 — 642", "MECCA -> SYRIA", "The undefeated field commander who outmaneuvered two superpowers across desert routes.", "EARLY ISLAMIC DOSSIER", "Khalid_ibn_al-Walid"),
    ("Harun al-Rashid", "763 — 809", "BAGHDAD -> RAQQA", "The Abbasid caliph whose House of Wisdom turned Baghdad into the world's scientific capital.", "ABBASID DOSSIER", "Harun_al-Rashid"),
    ("Ibn Khaldun", "1332 — 1406", "TUNIS -> CAIRO", "The North African scholar who founded sociology and explained why empires rise and decay.", "SCHOLAR DOSSIER", "Ibn_Khaldun"),
    ("Tariq ibn Ziyad", "670 — 720", "TANGIER -> GIBRALTAR", "The commander who crossed the strait bearing his name and reshaped Iberian history.", "MEDIEVAL CONQUEST DOSSIER", "Tariq_ibn_Ziyad"),
    ("Socrates", "470 BCE — 399 BCE", "ATHENS -> TRIAL", "A barefoot philosopher whose relentless questions shook Athenian power and earned a death sentence.", "CLASSICAL PHILOSOPHY DOSSIER", "Socrates"),
    ("Albert Einstein", "1879 — 1955", "BERN -> PRINCETON", "A patent clerk whose thought experiments rewrote gravity, time, and nuclear physics.", "SCIENCE DOSSIER", "Albert_Einstein"),
    ("Isaac Newton", "1643 — 1727", "CAMBRIDGE -> LONDON", "During a plague quarantine, one isolated thinker invented calculus and mapped planetary motion.", "SCIENTIFIC REVOLUTION DOSSIER", "Isaac_Newton"),
    ("Galileo Galilei", "1564 — 1642", "PADUA -> FLORENCE", "Turning a brass spyglass toward Jupiter sparked a collision between observation and dogma.", "RENAISSANCE SCIENCE DOSSIER", "Galileo_Galilei"),
    ("Ramesses II", "1303 BCE — 1213 BCE", "MEMPHIS -> QADESH", "Egypt's longest-reigning pharaoh who fought the Hittites to history's first peace treaty.", "ANCIENT EGYPT DOSSIER", "Ramesses_II"),
    ("Hatshepsut", "1507 BCE — 1458 BCE", "THEBES -> PUNT", "The female pharaoh who replaced foreign wars with maritime trade — until rivals erased her name.", "ANCIENT EGYPT DOSSIER", "Hatshepsut"),
    ("Scipio Africanus", "236 BCE — 183 BCE", "ROME -> ZAMA", "The Roman general who studied Hannibal's own tactics and defeated him on African soil.", "ROMAN REPUBLIC DOSSIER", "Scipio_Africanus"),
    ("Attila", "406 — 453", "PANNONIA -> ROME'S GATES", "The Hunnic ruler who extracted gold from both halves of Rome before vanishing overnight.", "LATE ANTIQUITY DOSSIER", "Attila"),
    ("Leonidas I", "540 BCE — 480 BCE", "SPARTA -> THERMOPYLAE", "Three days in a narrow mountain pass turned a tactical defeat into a strategic turning point.", "ANCIENT GREECE DOSSIER", "Leonidas_I"),
    ("Pericles", "495 BCE — 429 BCE", "ATHENS -> DELIAN LEAGUE", "The statesman who built the Parthenon and Athenian democracy before plague broke his city.", "CLASSICAL ATHENS DOSSIER", "Pericles"),
    ("Aristotle", "384 BCE — 322 BCE", "STAGIRA -> ATHENS", "Tutor to Alexander the Great whose logic and biology dominated scholarship for two millennia.", "PHILOSOPHY DOSSIER", "Aristotle"),
    ("Archimedes", "287 BCE — 212 BCE", "SYRACUSE -> ROME", "A mathematician whose war machines held off the Roman navy for three years.", "ANCIENT SCIENCE DOSSIER", "Archimedes"),
    ("Confucius", "551 BCE — 479 BCE", "LU -> CHINA", "A wandering official whose ideas on ethics and merit shaped East Asian governance for 2,500 years.", "PHILOSOPHY DOSSIER", "Confucius"),
    ("Al-Khwarizmi", "780 — 850", "KHWARAZM -> BAGHDAD", "The mathematician whose treatise gave the world algebra and the very word algorithm.", "GOLDEN AGE SCIENCE DOSSIER", "Al-Khwarizmi"),
    ("Avicenna", "980 — 1037", "BUKHARA -> HAMADAN", "His Canon of Medicine served as Europe and the Islamic world's standard textbook for 600 years.", "GOLDEN AGE SCIENCE DOSSIER", "Avicenna"),
    ("Baibars", "1223 — 1277", "STEPPE -> CAIRO", "Sold as a slave, he rose to halt the Mongol advance at Ain Jalut and rebuild Egypt.", "MAMLUK DOSSIER", "Baibars"),
    ("Sundiata Keita", "1217 — 1255", "KANGABA -> NIANI", "An exiled prince who united West African kingdoms into the wealthy Mali Empire.", "WEST AFRICA DOSSIER", "Sundiata_Keita"),
    ("Boudica", "30 — 61", "ICENI -> LONDINIUM", "A Celtic queen whose uprising burned three Roman cities before discipline crushed her host.", "ROMAN BRITAIN DOSSIER", "Boudica"),
    ("William the Conqueror", "1028 — 1087", "NORMANDY -> HASTINGS", "One gamble across the English Channel transformed England's crown, language, and land.", "MEDIEVAL EUROPE DOSSIER", "William_the_Conqueror"),
    ("Richard I of England", "1157 — 1199", "AQUITANE -> ACRE", "A tactically brilliant crusader king who spent barely six months in the kingdom he ruled.", "CRUSADES DOSSIER", "Richard_I_of_England"),
    ("Ferdinand Magellan", "1480 — 1521", "SEVILLE -> CEBU", "His expedition proved the globe was far wider than Europe calculated, at the cost of his life.", "AGE OF EXPLORATION DOSSIER", "Ferdinand_Magellan"),
    ("Vasco da Gama", "1460 — 1524", "LISBON -> CALICUT", "Rounding Africa's cape broke Mediterranean trade monopolies and opened oceanic empires.", "AGE OF EXPLORATION DOSSIER", "Vasco_da_Gama"),
    ("Frederick the Great", "1712 — 1786", "POTSDAM -> SILESIA", "A flute-playing prince who turned small, poor Prussia into a feared European great power.", "ENLIGHTENMENT WARFARE DOSSIER", "Frederick_the_Great"),
    ("Horatio Nelson", "1758 — 1805", "NORFOLK -> TRAFALGAR", "Breaking naval formation rules sealed British sea supremacy for a century as he fell.", "NAVAL STRATEGY DOSSIER", "Horatio_Nelson"),
    ("Ulysses S. Grant", "1822 — 1885", "GALENA -> APPOMATTOX", "A struggling clerk who mastered industrial logistics to win the American Civil War.", "CIVIL WAR DOSSIER", "Ulysses_S._Grant"),
    ("Mahatma Gandhi", "1869 — 1948", "PORBANDAR -> DELHI", "Turning salt, homespun cloth, and nonviolent discipline into leverage against an empire.", "INDEPENDENCE DOSSIER", "Mahatma_Gandhi"),
    ("Charles de Gaulle", "1890 — 1970", "LONDON -> PARIS", "An exiled brigadier general with no army who rebuilt France's sovereignty and Fifth Republic.", "20TH CENTURY DOSSIER", "Charles_de_Gaulle"),
    ("Deng Xiaoping", "1904 — 1997", "SICHUAN -> SHENZHEN", "Purged three times, he returned to open special economic zones and transform global trade.", "MODERN STATECRAFT DOSSIER", "Deng_Xiaoping"),
    ("Lee Kuan Yew", "1923 — 2015", "SINGAPORE -> GLOBAL HUB", "Expelled into independence with no resources, his policies turned a port into a financial powerhouse.", "MODERN STATECRAFT DOSSIER", "Lee_Kuan_Yew"),
    ("Charles Darwin", "1809 — 1882", "SHREWSBURY -> GALAPAGOS", "A five-year voyage aboard HMS Beagle overturned centuries of assumptions about life on Earth.", "SCIENCE DOSSIER", "Charles_Darwin"),
    ("Ada Lovelace", "1815 — 1852", "LONDON -> ANALYTICAL ENGINE", "A nineteenth-century mathematician who foresaw software and general computing a century early.", "COMPUTING PIONEER DOSSIER", "Ada_Lovelace"),
    ("Ernest Shackleton", "1874 — 1922", "WEDDELL SEA -> SOUTH GEORGIA", "When pack ice crushed his ship Endurance, leadership alone brought every crewman home alive.", "POLAR SURVIVAL DOSSIER", "Ernest_Shackleton"),
    ("Roald Amundsen", "1872 — 1928", "OSLO -> SOUTH POLE", "Studying Inuit survival and dog sledding won the deadly race to the South Pole.", "POLAR EXPEDITION DOSSIER", "Roald_Amundsen"),
    ("Hammurabi", "1810 BCE — 1750 BCE", "BABYLON -> MESOPOTAMIA", "Carving 282 laws in basalt stone turned royal justice into a permanent public record.", "ANCIENT MESOPOTAMIA DOSSIER", "Hammurabi"),
    ("Xerxes I", "518 BCE — 465 BCE", "PERSEPOLIS -> SALAMIS", "Bridging the Hellespont moved an empire's army to Europe before narrow straits trapped his fleet.", "PERSIAN EMPIRE DOSSIER", "Xerxes_I"),
    ("Themistocles", "524 BCE — 459 BCE", "ATHENS -> MAGNESIA", "He convinced Athens to build warships with silver windfall — saving Greece before exile.", "ANCIENT GREECE DOSSIER", "Themistocles"),
]


def _norm_key(text: str) -> str:
    return re.sub(r"[^a-z0-9]+", " ", str(text or "").lower()).strip()


def _extract_covered_names(published_ids: set[str], published_titles: list[str] | None = None) -> set[str]:
    covered: set[str] = set()
    for ch in CURATED_CHARACTERS:
        covered.add(_norm_key(ch["name"]))
        covered.add(ch["id"].strip().lower())
    for pid in published_ids:
        clean = re.sub(r"^(tiktok|character|fb_reel_65s):", "", str(pid).strip().lower())
        covered.add(clean)
        base = re.sub(r"_hx_(?:c\d+_)?\d+$", "", clean)
        covered.add(_norm_key(base))
    for t in (published_titles or []):
        head = str(t).split(":")[0].split("—")[0].strip()
        if head and len(head) <= 42:
            covered.add(_norm_key(head))
    return covered


def _verify_wikipedia_figure(wiki_title: str) -> tuple[str, bool]:
    """Verify live Wikipedia article exists when online; return (canonical_title, ok)."""
    title = str(wiki_title or "").strip().replace(" ", "_")
    if not title:
        return "", False
    try:
        r = requests.get(
            "https://en.wikipedia.org/w/api.php",
            params={"action": "query", "titles": title, "redirects": 1, "prop": "pageimages|info", "format": "json"},
            headers={"User-Agent": "HistoryUnsealedArchives/1.0"},
            timeout=6,
        )
        if r.status_code != 200:
            return title, True
        pages = (r.json().get("query") or {}).get("pages") or {}
        for _, pg in pages.items():
            if "missing" in pg:
                return title, False
            canon = str(pg.get("title") or title).replace(" ", "_")
            return canon, True
    except Exception:
        # Offline / restricted sandbox egress -> allow pre-validated title cleanly
        return title, True
    return title, True


def _parse_ai_character_json(raw: str, covered: set[str], case_num: int) -> Optional[Dict[str, Any]]:
    txt = str(raw or "").strip()
    if "```" in txt:
        txt = re.sub(r"^```(?:json)?\s*|\s*```$", "", txt, flags=re.I | re.S).strip()
    m = re.search(r"\{.*\}", txt, flags=re.S)
    if not m:
        return None
    try:
        data = json.loads(m.group(0))
    except Exception:
        return None
    if not isinstance(data, dict):
        return None

    name = re.sub(r"\s+", " ", str(data.get("name") or "").strip())
    if not name or len(name) < 3 or len(name) > 42:
        return None
    slug = re.sub(r"[^a-z0-9]+", "_", name.lower()).strip("_")
    if _norm_key(name) in covered or slug in covered:
        return None

    beats = list(data.get("timeline_beats") or [])
    stats = list(data.get("stats_dossier") or [])
    queries = list(data.get("wikimedia_queries") or [])
    if len(beats) != 5 or len(stats) != 3 or len(queries) < 5:
        return None

    req_text = ("era_span", "location_tag", "title_short", "subtitle", "category_tag",
                "hook_fact", "rise_mechanics", "turning_point", "fatal_blunder", "collapse_verdict", "cta_question")
    if any(not str(data.get(k) or "").strip() for k in req_text):
        return None

    wiki_title = str(data.get("wikipedia_title") or name.replace(" ", "_")).strip().replace(" ", "_")
    canon_wiki, wiki_ok = _verify_wikipedia_figure(wiki_title)
    if not wiki_ok:
        return None

    palettes = [
        (ACCENT_GOLD, ACCENT_CRIMSON),
        (ACCENT_CRIMSON, ACCENT_GOLD),
        (ACCENT_COBALT, ACCENT_GOLD),
        (ACCENT_AMBER, ACCENT_SILVER),
    ]
    accent, sec = palettes[case_num % len(palettes)]
    parts = [p[0].upper() for p in name.split()[:2] if p]
    mono = "".join(parts) if len(parts) == 2 else name[:2].upper()

    norm_beats = []
    for idx, b in enumerate(beats):
        if not isinstance(b, dict):
            return None
        norm_beats.append({
            "year": int(b.get("year") or (idx + 1)),
            "phase": str(b.get("phase") or f"PHASE {idx + 1}").upper()[:26],
            "headline": str(b.get("headline") or "").upper()[:58],
            "metric": str(b.get("metric") or "IMPACT").upper()[:16],
            "pct": max(2, min(99, int(b.get("pct") or (25 + idx * 16)))),
        })
    if any(not b["headline"] for b in norm_beats):
        return None

    norm_stats = [
        {"label": str(s.get("label") or "ERA").upper()[:16], "value": str(s.get("value") or "—").upper()[:14]}
        for s in stats if isinstance(s, dict)
    ]
    if len(norm_stats) != 3:
        return None

    return {
        "id": f"{slug}_hx_{case_num:03d}",
        "name": name.upper(),
        "monogram": mono,
        "era_span": str(data["era_span"]).strip(),
        "dossier_code": f"CASE // {case_num:03d}-AI",
        "location_tag": str(data["location_tag"]).upper().strip(),
        "title_short": str(data["title_short"]).strip(),
        "subtitle": str(data["subtitle"]).upper().strip(),
        "category_tag": str(data["category_tag"]).upper().strip(),
        "accent_rgb": accent,
        "secondary_rgb": sec,
        "stats_dossier": norm_stats,
        "timeline_beats": norm_beats,
        "portrait_query": str(data.get("portrait_query") or f"{name} historical portrait").strip(),
        "wikipedia_title": canon_wiki or wiki_title,
        "wikimedia_queries": [str(q).strip() for q in queries[:5]],
        "hook_fact": str(data["hook_fact"]).strip(),
        "rise_mechanics": str(data["rise_mechanics"]).strip(),
        "turning_point": str(data["turning_point"]).strip(),
        "fatal_blunder": str(data["fatal_blunder"]).strip(),
        "collapse_verdict": str(data["collapse_verdict"]).strip(),
        "cta_question": str(data["cta_question"]).strip(),
    }


def _discover_from_wikipedia_onthisday(covered: set[str], case_num: int) -> Optional[Dict[str, Any]]:
    """Last-resort live Wikipedia On-This-Day historical figure discovery."""
    try:
        now = datetime.now(timezone.utc)
        url = f"https://en.wikipedia.org/api/rest_v1/feed/onthisday/births/{now:%m/%d}"
        r = requests.get(url, headers={"User-Agent": "HistoryUnsealedArchives/1.0"}, timeout=8)
        if r.status_code != 200:
            return None
        births = list(r.json().get("births") or [])
        for item in births:
            yr = int(item.get("year") or 0)
            if yr > 1955 or yr == 0:
                continue
            pages = list(item.get("pages") or [])
            if not pages:
                continue
            pg = pages[0]
            name = re.sub(r"\s*\([^)]*\)", "", str(pg.get("normalizedtitle") or pg.get("title") or "")).strip()
            slug = re.sub(r"[^a-z0-9]+", "_", name.lower()).strip("_")
            if not name or len(name) < 4 or _norm_key(name) in covered or slug in covered:
                continue
            extract = str(pg.get("extract") or item.get("text") or "").strip()
            if len(extract) < 40:
                continue
            wiki_title = str(pg.get("title") or name).replace(" ", "_")
            return _build_dossier_from_seed(
                name=name,
                span=f"{yr} — HISTORY",
                loc="ARCHIVAL RECORD",
                premise=extract[:160],
                cat="WIKIPEDIA ARCHIVE DOSSIER",
                wiki_title=wiki_title,
                case_num=case_num,
                cid=f"{slug}_hx_{case_num:03d}",
            )
    except Exception:
        return None
    return None


def _build_dossier_from_seed(
    name: str,
    span: str,
    loc: str,
    premise: str,
    cat: str,
    wiki_title: str,
    case_num: int,
    cid: str,
) -> Dict[str, Any]:
    palettes = [(ACCENT_GOLD, ACCENT_CRIMSON), (ACCENT_CRIMSON, ACCENT_GOLD), (ACCENT_COBALT, ACCENT_GOLD), (ACCENT_AMBER, ACCENT_SILVER)]
    accent, sec = palettes[case_num % len(palettes)]
    parts = [p[0].upper() for p in name.split()[:2] if p]
    mono = "".join(parts) if len(parts) == 2 else name[:2].upper()
    return {
        "id": cid,
        "name": name.upper(),
        "monogram": mono,
        "era_span": span,
        "dossier_code": f"CASE // {case_num:03d}-HX",
        "location_tag": loc,
        "title_short": f"{name}: The Turning Point That Changed History",
        "subtitle": premise.upper()[:95],
        "category_tag": cat,
        "accent_rgb": accent,
        "secondary_rgb": sec,
        "stats_dossier": [
            {"label": "ERA", "value": span.split("—")[0].strip()[:12]},
            {"label": "ARENA", "value": loc.split("->")[-1].strip()[:12]},
            {"label": "LEGACY", "value": "ARCHIVE"},
        ],
        "timeline_beats": [
            {"year": 1, "phase": "ORIGINS", "headline": f"{name.upper()} ENTERS A FRACTURED ERA", "metric": "INFLUENCE", "pct": 32},
            {"year": 2, "phase": "ASCENT", "headline": "STRATEGIC REFORMS REBUILD INSTITUTIONAL POWER", "metric": "MOMENTUM", "pct": 66},
            {"year": 3, "phase": "APEX", "headline": "DECISIVE BREAKTHROUGH RESHAPES THE ERA", "metric": "PEAK REACH", "pct": 92},
            {"year": 4, "phase": "CRISIS", "headline": "MOUNTING PRESSURE TESTS THE CORE SYSTEM", "metric": "PRESSURE", "pct": 78},
            {"year": 5, "phase": "LEGACY", "headline": "HISTORY MEASURES THE LONG AFTERMATH", "metric": "IMPACT", "pct": 96},
        ],
        "portrait_query": f"{name} historical portrait",
        "wikipedia_title": wiki_title or name.replace(" ", "_"),
        "wikimedia_queries": [
            f"{name} historical portrait",
            f"{name} painting engraving",
            f"{name} historical map battle",
            f"{name} monument architecture",
            f"{name} museum statue archive",
        ],
        "hook_fact": f"History remembers {name} as a giant — yet one overlooked turning point explains everything.",
        "rise_mechanics": f"{premise} Operating in a volatile era, {name} reorganized key institutions and loyal networks faster than established rivals expected.",
        "turning_point": f"At the decisive moment between {loc.replace('->', 'and')}, disciplined execution and timing shifted the course of history permanently.",
        "fatal_blunder": "Yet every breakthrough carries hidden structural strain, testing alliances, resources, and succession under relentless pressure.",
        "collapse_verdict": f"Long after {span}, the strategic lessons of {name}'s decisions continue to echo across modern politics and culture.",
        "cta_question": f"What is the defining lesson from {name}'s era?",
    }


def _synthesize_infinite_character(published_ids: set[str], published_titles: list[str] | None = None) -> Dict[str, Any]:
    """
    Infinite AI + Wikipedia Auto-Discovery generator once all 50 curated figures are published.
    Order:
      1) AI Discovery (Groq -> Gemini JSON) excluding all previously covered figures + Wikipedia verification.
      2) Non-overlapping 40-figure verified Reserve Seed Pool.
      3) Live Wikipedia On-This-Day historical births feed.
    """
    covered = _extract_covered_names(published_ids, published_titles)
    case_num = max(len(CURATED_CHARACTERS) + 1, len(published_ids) + 1)
    avoid_sample = sorted(
        {ch["name"] for ch in CURATED_CHARACTERS}
        | {n.upper() for n in covered if len(n) <= 32}
    )[:95]

    prompt = (
        "Select ONE famous real world historical figure (commander, ruler, scientist, explorer, philosopher, or statesperson) "
        "for an objective BBC/Wendover-style 65-second historical documentary.\n"
        f"STRICTLY FORBIDDEN (already published, never pick any of these): {', '.join(avoid_sample)}.\n"
        "Return STRICT VALID JSON ONLY (no markdown, no commentary) matching this exact schema:\n"
        "{\n"
        '  "name": "Full Historical Name",\n'
        '  "era_span": "YYYY — YYYY",\n'
        '  "location_tag": "ORIGIN -> PEAK",\n'
        '  "title_short": "Compelling 10-14 word documentary hook title",\n'
        '  "subtitle": "5-7 WORD EDITORIAL SUBTITLE",\n'
        '  "category_tag": "ERA OR REGION DOSSIER",\n'
        '  "wikipedia_title": "Exact_English_Wikipedia_Article_Title",\n'
        '  "portrait_query": "Wikimedia Commons portrait query",\n'
        '  "wikimedia_queries": ["query1", "query2", "query3", "query4", "query5"],\n'
        '  "stats_dossier": [{"label":"KEY1","value":"VAL1"},{"label":"KEY2","value":"VAL2"},{"label":"KEY3","value":"VAL3"}],\n'
        '  "timeline_beats": [\n'
        '    {"year": 1, "phase": "PHASE1", "headline": "SHORT UPPERCASE HEADLINE", "metric": "METRIC", "pct": 30},\n'
        '    {"year": 2, "phase": "PHASE2", "headline": "SHORT UPPERCASE HEADLINE", "metric": "METRIC", "pct": 58},\n'
        '    {"year": 3, "phase": "PHASE3", "headline": "SHORT UPPERCASE HEADLINE", "metric": "METRIC", "pct": 92},\n'
        '    {"year": 4, "phase": "PHASE4", "headline": "SHORT UPPERCASE HEADLINE", "metric": "METRIC", "pct": 74},\n'
        '    {"year": 5, "phase": "PHASE5", "headline": "SHORT UPPERCASE HEADLINE", "metric": "METRIC", "pct": 96}\n'
        "  ],\n"
        '  "hook_fact": "20-26 word surprising opening hook fact.",\n'
        '  "rise_mechanics": "25-32 word explanation of how they rose.",\n'
        '  "turning_point": "25-32 word decisive turning point.",\n'
        '  "fatal_blunder": "25-32 word flaw, crisis, or miscalculation.",\n'
        '  "collapse_verdict": "22-30 word aftermath and lasting verdict.",\n'
        '  "cta_question": "Short engaging historical debate question?"\n'
        "}"
    )
    raw = _llm_generate(prompt, min_words=70, max_tokens=1300)
    if raw:
        parsed = _parse_ai_character_json(raw, covered, case_num)
        if parsed:
            print(f"[INFINITE AI DISCOVERY] Synthesized new figure: {parsed['name']} ({parsed['wikipedia_title']})", flush=True)
            return parsed

    for idx, (name, span, loc, premise, cat, wiki_title) in enumerate(RESERVE_HISTORICAL_SEED_POOL):
        slug = re.sub(r"[^a-z0-9]+", "_", name.lower()).strip("_")
        if _norm_key(name) not in covered and slug not in covered:
            return _build_dossier_from_seed(
                name=name, span=span, loc=loc, premise=premise, cat=cat,
                wiki_title=wiki_title, case_num=case_num, cid=f"{slug}_hx_{case_num:03d}",
            )

    wiki_live = _discover_from_wikipedia_onthisday(covered, case_num)
    if wiki_live:
        print(f"[WIKIPEDIA ON-THIS-DAY DISCOVERY] Synthesized: {wiki_live['name']}", flush=True)
        return wiki_live

    # Final fallback if all 50 curated + 40 reserve + offline Wikipedia are exhausted
    idx = len(published_ids) % len(RESERVE_HISTORICAL_SEED_POOL)
    name, span, loc, premise, cat, wiki_title = RESERVE_HISTORICAL_SEED_POOL[idx]
    slug = re.sub(r"[^a-z0-9]+", "_", name.lower()).strip("_")
    cycle = len(published_ids) // len(RESERVE_HISTORICAL_SEED_POOL) + 1
    return _build_dossier_from_seed(
        name=name, span=span, loc=loc, premise=premise, cat=cat,
        wiki_title=wiki_title, case_num=case_num, cid=f"{slug}_hx_c{cycle}_{case_num:03d}",
    )


def pick_next_character(force_id: Optional[str] = None, mode: str = "tiktok") -> Dict[str, Any]:
    hist = _load_history()
    published = set(hist.get("published_ids") or [])
    published_titles = list(hist.get("published_titles") or [])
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

    return _synthesize_infinite_character(published, published_titles=published_titles)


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
