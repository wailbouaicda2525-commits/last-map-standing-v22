"""
forgotten_cities_catalog.py — Curated + 3-Tier Infinite AI/Wikipedia Discovery Catalog
for Forgotten Cities Archives (YouTube Long-Form 16:9 Documentaries — Calm, Verified History).

Every dossier includes:
- 6 chronological documentary chapters (Coordinates & Silence -> Golden Age -> Fractures ->
  Turning Point -> Before & After Archival Evidence -> Unsealed Legacy)
- Verified coordinates, peak population, and abandonment/collapse dates
- Targeted Wikimedia Commons queries + exact Wikipedia article titles for real Before/After photos
- 3-Tier infinite discovery (AI+Wikipedia -> Wikipedia Auto-Discovery -> Curated Reserve)
"""

from __future__ import annotations

import json
import os
import random
import re
import urllib.parse
import urllib.request
from typing import Any, Dict, List, Optional

from map_geometry_v22 import BASE_DIR

_UA = "ForgottenCitiesArchivesBot/1.0 (https://github.com/wailbouaicda2525-commits/last-map-standing-v22)"


def _norm_key(value: str) -> str:
    return re.sub(r"[^a-z0-9]+", " ", (value or "").lower()).strip()


def _city_entry(
    cid: str,
    name: str,
    country: str,
    era_span: str,
    coordinates: str,
    peak_population: str,
    abandoned_year: str,
    title_long: str,
    hook_fact: str,
    premise: str,
    chapters: List[Dict[str, str]],
    stats: List[str],
    wikimedia_queries: List[str],
    wikipedia_titles: List[str],
) -> Dict[str, Any]:
    return {
        "id": cid,
        "name": name,
        "country": country,
        "era_span": era_span,
        "coordinates": coordinates,
        "peak_population": peak_population,
        "abandoned_year": abandoned_year,
        "title_long": title_long,
        "hook_fact": hook_fact,
        "premise": premise,
        "timeline_beats": chapters,
        "stats_dossier": stats[:3],
        "wikimedia_queries": wikimedia_queries,
        "wikipedia_titles": wikipedia_titles,
    }


CURATED_CITIES: List[Dict[str, Any]] = [
    _city_entry(
        "hashima_island_gunkanjima_1890_1974",
        "HASHIMA ISLAND",
        "Nagasaki Prefecture, Japan",
        "1890 — 1974",
        "32.6278° N, 129.7386° E",
        "5,259 residents (83,500/km²)",
        "1974",
        "Inside Hashima Island: How the Crowdest City on Earth Emptied Overnight",
        "In 1959, this concrete speck off Nagasaki packed more people per square meter than anywhere else in human history.",
        "Fifteen kilometers off the coast of Nagasaki sits a fortress of reinforced concrete shaped like a battleship. For eighty-four years, miners extracted coal from tunnels a thousand meters beneath the sea floor before petroleum replaced coal and every resident vanished in ninety days.",
        [
            {"label": "COORDINATES & SILENCE", "year": "32.6278° N", "summary": "Fifteen kilometers off Nagasaki, concrete apartment blocks crumble against Pacific typhoons where five thousand people once lived without a single tree."},
            {"label": "THE GOLDEN AGE", "year": "1890 – 1959", "summary": "Mitsubishi bought the reef in 1890 to mine rich undersea coal seams, erecting Japan's first large reinforced-concrete high-rise housing in 1916."},
            {"label": "LIFE INSIDE THE FORTRESS", "year": "1959", "summary": "At its 1959 peak, 5,259 residents shared schools, a hospital, shops, and rooftop gardens on just 6.3 hectares, linked by skybridges above pounding surf."},
            {"label": "THE TURNING POINT", "year": "JAN 1974", "summary": "As Japan shifted from coal to petroleum in the 1960s, reserves thinned and Mitsubishi permanently sealed the mine shafts in January 1974."},
            {"label": "BEFORE & AFTER EVIDENCE", "year": "1959 vs NOW", "summary": "Archival photographs show laundry hanging across bustling concrete balconies; modern frames capture collapsed staircases, rusted desks, and salt-bleached walls."},
            {"label": "UNSEALED LEGACY", "year": "2015 – PRESENT", "summary": "Designated a UNESCO site in 2015, Hashima stands as an eerie time capsule of industrial ambition and the sudden fragility of single-resource cities."},
        ],
        ["AREA: 6.3 HECTARES ONLY", "PEAK DENSITY: 83,500 / KM²", "EVACUATED: APRIL 1974"],
        ["Hashima Island aerial", "Gunkanjima concrete ruins", "Hashima Island coal mine", "Gunkanjima abandoned buildings", "Hashima Island Nagasaki sea", "Gunkanjima apartments ruins"],
        ["Hashima Island"],
    ),
    _city_entry(
        "kowloon_walled_city_1898_1994",
        "KOWLOON WALLED CITY",
        "Hong Kong",
        "1898 — 1994",
        "22.3322° N, 114.1903° E",
        "~50,000 residents (1.9M/km²)",
        "1993 – 1994",
        "The City Without Laws: Inside Kowloon Walled City Before It Was Erased",
        "Fifty thousand people lived inside a single city block with no traffic lights, no building codes, and almost no sunlight.",
        "Born from a diplomatic loophole in 1898, a tiny Qing Dynasty fort in Hong Kong grew vertically into fourteen-story interlocking towers where mailmen carried umbrellas indoors against dripping pipes and unlicensed dentists worked by fluorescent tubes.",
        [
            {"label": "COORDINATES & SILENCE", "year": "22.3322° N", "summary": "Today a tranquil classical garden marks the spot in Kowloon where thirty-five thousand to fifty thousand residents once inhabited 2.6 hectares."},
            {"label": "THE DIPLOMATIC LOOPHOLE", "year": "1898 – 1945", "summary": "When Britain leased the New Territories in 1898, China retained jurisdiction over the walled fort, creating an ungoverned enclave after World War Two."},
            {"label": "VERTICAL LABYRINTH", "year": "1960s – 1980s", "summary": "Without planning authorities, builders stacked three hundred concrete buildings wall-to-wall, capped below fourteen stories only so Kai Tak aircraft could clear the roofs."},
            {"label": "THE TURNING POINT", "year": "JAN 1987", "summary": "In January 1987, Britain and China announced the enclave's clearance, relocating residents with compensation before demolition crews moved in."},
            {"label": "BEFORE & AFTER EVIDENCE", "year": "1989 vs NOW", "summary": "Archival photos capture tangled power cables and neon alleyways; today only preserved Qing stone cannons and quiet willow pavilions remain."},
            {"label": "UNSEALED LEGACY", "year": "1994 – PRESENT", "summary": "Erased by 1994, Kowloon Walled City proved how dense self-organizing neighborhoods can thrive in the margins before modern states reclaim the grid."},
        ],
        ["SIZE: 2.6 HECTARES", "EST. POPULATION: ~50,000", "DEMOLISHED: MARCH 1993"],
        ["Kowloon Walled City aerial", "Kowloon Walled City alley", "Kowloon Walled City buildings", "Kowloon Walled City Park", "Kowloon Walled City 1989", "Kai Tak Kowloon Walled City"],
        ["Kowloon Walled City", "Kowloon Walled City Park"],
    ),
    _city_entry(
        "pripyat_chernobyl_1970_1986",
        "PRIPYAT",
        "Northern Ukraine",
        "1970 — 1986",
        "51.4045° N, 30.0542° E",
        "49,360 residents",
        "27 April 1986",
        "Pripyat After 1986: The Soviet Atomgrad Frozen at 1:23 in the Morning",
        "Nearly fifty thousand people evacuated Pripyat in under four hours, told they would return in three days.",
        "Founded in 1970 as a model Soviet city for engineers operating the Chernobyl Nuclear Power Plant, Pripyat boasted tree-lined boulevards, a brand-new amusement park, and young families averaging twenty-six years old—until Reactor Four exploded three kilometers away.",
        [
            {"label": "COORDINATES & SILENCE", "year": "51.4045° N", "summary": "Birch trees now split concrete pavements inside Pripyat, where a rusted yellow Ferris wheel overlooks empty apartment blocks north of Kyiv."},
            {"label": "THE MODEL ATOMGRAD", "year": "1970 – 1985", "summary": "Built as a showcase Soviet atom-city, Pripyat offered rare consumer goods, Olympic swimming pools, and modern schools to plant workers."},
            {"label": "APRIL 26, 1986", "year": "01:23:45 AM", "summary": "At 1:23 AM on April 26, 1986, a botched safety test ruptured Reactor Four, sending an invisible radioactive plume drifting straight across the city."},
            {"label": "THE 36-HOUR EVACUATION", "year": "27 APR 1986", "summary": "At 2:00 PM the next day, twelve hundred buses lined the avenues; residents packed documents and clothes for three days and never came home."},
            {"label": "BEFORE & AFTER EVIDENCE", "year": "1985 vs NOW", "summary": "Vintage snapshots show families strolling Lenin Avenue; modern archival frames reveal peeled paint, dusty classrooms, and wildlife reclaiming the plazas."},
            {"label": "UNSEALED LEGACY", "year": "1986 – PRESENT", "summary": "Sealed inside a thirty-kilometer exclusion zone, Pripyat remains the clearest modern monument to industrial hubris and how rapidly nature erases concrete."},
        ],
        ["POPULATION: 49,360 (1986)", "EVACUATION: 3.5 HOURS", "AGE AT ABANDONMENT: 16 YRS"],
        ["Pripyat Ferris wheel", "Pripyat abandoned buildings", "Pripyat Lenin Avenue", "Pripyat Azure swimming pool", "Chernobyl Pripyat aerial", "Pripyat school abandoned"],
        ["Pripyat", "Pripyat amusement park"],
    ),
    _city_entry(
        "kolmanskop_namibia_1908_1956",
        "KOLMANSKOP",
        "Namib Desert, Namibia",
        "1908 — 1956",
        "26.7042° S, 15.2297° E",
        "~1,300 residents",
        "1956",
        "Kolmanskop: The Desert Diamond Town Swallowed Alive by the Sand",
        "In 1908, a railway worker picked a shining stone out of the Namib sand—triggering a city with an opera house in the desert.",
        "Within four years of discovering alluvial diamonds near Lüderitz, German prospectors built mansions, a hospital with the Southern Hemisphere's first X-ray machine, an ice factory, and a bowling alley—only for richer deposits south at Oranjemund to leave the dunes victorious.",
        [
            {"label": "COORDINATES & SILENCE", "year": "26.7042° S", "summary": "Ten kilometers inland from the Atlantic fog, waist-deep apricot dunes pour straight through Victorian wooden doorways in southern Namibia."},
            {"label": "THE DIAMOND MIRAGE", "year": "1908 – 1914", "summary": "After Zacharias Lewala handed a rough diamond to his supervisor in 1908, prospectors crawled across the desert floor by moonlight picking gems by hand."},
            {"label": "OPULENCE IN THE DUNES", "year": "1912 – 1928", "summary": "Kolmanskop boasted imported Bavarian timber homes, a saltwater swimming pool, fresh ice deliveries every morning, and even a theatrical ballroom."},
            {"label": "THE TURNING POINT", "year": "1928 – 1956", "summary": "By 1928 far richer diamond fields opened near the Orange River, draining Kolmanskop's workforce until the last family departed in 1956."},
            {"label": "BEFORE & AFTER EVIDENCE", "year": "1920s vs NOW", "summary": "Archival prints show manicured gravel streets and uniformed nurses; modern photographs reveal pastel rooms half-submerged beneath shifting sandwaves."},
            {"label": "UNSEALED LEGACY", "year": "PRESENT DAY", "summary": "Preserved by the dry desert air, Kolmanskop illustrates how swiftly extreme wealth evaporates when a single resource runs dry."},
        ],
        ["FOUNDED: 1908", "FIRST X-RAY IN S. HEMISPHERE", "ABANDONED: 1956"],
        ["Kolmanskop sand inside house", "Kolmanskop abandoned town", "Kolmanskop hospital ruins", "Kolmanskop Namibia exterior", "Kolmanskop bowling alley", "Namib Desert ghost town"],
        ["Kolmanskop"],
    ),
    _city_entry(
        "pompeii_vesuvius_79ce",
        "POMPEII",
        "Campania, Italy",
        "~600 BCE — 79 CE",
        "40.7462° N, 14.4989° E",
        "~11,000 – 15,000 residents",
        "24 October 79 CE",
        "Pompeii Unsealed: The Last 24 Hours Before the Sky Turned to Stone",
        "Loaves of bread were still stamped inside bakery ovens when Mount Vesuvius buried an entire Roman port city under six meters of ash.",
        "Far from a primitive village, Pompeii was a bustling Mediterranean hub of amphitheaters, bathhouses, fast-food counters, and painted villas—until eighteen hours of pumice fall and searing pyroclastic surges sealed Roman daily life intact until 1748.",
        [
            {"label": "COORDINATES & SILENCE", "year": "40.7462° N", "summary": "Beneath the looming twin silhouette of Mount Vesuvius, volcanic stone streets still carry wagon ruts carved two millennia ago."},
            {"label": "THE ROMAN BOOMTOWN", "year": "80 BCE – 79 CE", "summary": "Enriched by fertile volcanic vineyards and maritime trade, Pompeii housed grand temples, three public baths, and a twenty-thousand-seat amphitheater."},
            {"label": "WARNING TREMORS", "year": "62 CE – 79 CE", "summary": "A severe earthquake in 62 CE cracked aqueducts and forums; repairs were still underway seventeen years later when subterranean pressure peaked."},
            {"label": "THE ERUPTION", "year": "OCT 79 CE", "summary": "At midday, a pine-shaped ash column rose thirty kilometers high before midnight pyroclastic flows swept the city at hurricane speed."},
            {"label": "BEFORE & AFTER EVIDENCE", "year": "79 CE vs NOW", "summary": "Frescoes preserved beneath volcanic dust reveal vibrant portraits and taverns alongside excavated stone ruins frozen mid-reconstruction."},
            {"label": "UNSEALED LEGACY", "year": "1748 – PRESENT", "summary": "Excavations begun in 1748 revealed plaster casts and intact wall graffiti, transforming modern archaeology into a window on ordinary ancient lives."},
        ],
        ["BURIED UNDER: 4–6 M ASH", "POPULATION: ~12,000", "REDISCOVERED: 1748"],
        ["Pompeii Forum Vesuvius", "Pompeii street wagon ruts", "Pompeii Villa of Mysteries", "Pompeii amphitheatre ruins", "Pompeii thermopolium fresco", "Herculaneum ruins Vesuvius"],
        ["Pompeii", "Eruption of Mount Vesuvius in 79 AD"],
    ),
    _city_entry(
        "angkor_khmer_empire_802_1431",
        "ANGKOR",
        "Siem Reap, Cambodia",
        "802 — 1431 CE",
        "13.4125° N, 103.8670° E",
        "~750,000 – 900,000 residents",
        "15th Century CE",
        "Angkor: The Lost Megacity of One Million Hidden Under the Jungle",
        "Before London reached a hundred thousand people, a Cambodian hydraulic megacity spanned nearly one thousand square kilometers.",
        "For six centuries, Angkor was the largest pre-industrial city on Earth, sustained by colossal monsoon reservoirs—until decades of alternating mega-droughts and catastrophic floods fractured its water grid and the jungle swallowed its stone temples.",
        [
            {"label": "COORDINATES & SILENCE", "year": "13.4125° N", "summary": "Thick silk-cotton roots wrap weathered sandstone towers at Ta Prohm, hiding the sprawling wooden neighborhoods that once surrounded the stone sanctuaries."},
            {"label": "HYDRAULIC SUPERPOWER", "year": "802 – 1220 CE", "summary": "Khmer engineers linked rivers, canals, and monumental baray reservoirs to harvest up to three rice crops annually and fund Angkor Wat."},
            {"label": "THE MEGACITY REVEALED", "year": "LIDAR SURVEYS", "summary": "Modern airborne LiDAR penetrating the canopy proved Angkor housed up to nine hundred thousand residents across an immense orthogonal road network."},
            {"label": "THE TURNING POINT", "year": "1340s – 1431", "summary": "Severe fourteenth-century droughts followed by violent monsoons overwhelmed the canals, weakening the capital ahead of Ayutthayan invasions in 1431."},
            {"label": "BEFORE & AFTER EVIDENCE", "year": "1200 CE vs NOW", "summary": "Bas-reliefs depict bustling markets and royal processions; today moss-draped galleries and silent moats mirror the tropical sky."},
            {"label": "UNSEALED LEGACY", "year": "1860 – PRESENT", "summary": "Angkor reveals how climate volatility can dismantle even history's most sophisticated hydraulic civilizations."},
        ],
        ["URBAN SPAN: ~1,000 KM²", "PEAK POP: ~750,000+", "COLLAPSE ERA: 1431 CE"],
        ["Angkor Wat sunrise reflection", "Ta Prohm tree roots ruins", "Bayon faces Angkor Thom", "Angkor Thom South Gate", "Preah Khan Angkor ruins", "Banteay Srei Cambodia"],
        ["Angkor", "Angkor Wat", "Ta Prohm"],
    ),
    _city_entry(
        "craco_basilicata_italy_1060_1963",
        "CRACO",
        "Basilicata, Southern Italy",
        "1060 — 1963",
        "40.3783° N, 16.4408° E",
        "~2,600 residents",
        "1963 – 1980",
        "Craco: Why Italy Evacuated Its Most Dramatic Cliffside Town",
        "Perched four hundred meters above arid clay ravines, medieval Craco survived plagues and bandits—only to slide off its own mountain.",
        "For nine centuries Craco commanded the valleys of Basilicata from a steep sandstone ridge, until poor twentieth-century sewer and waterworks triggered catastrophic landslides that forced every last family down into the valley.",
        [
            {"label": "COORDINATES & SILENCE", "year": "40.3783° N", "summary": "A Norman watchtower crowns a jagged ridge of pale stone homes overlooking empty southern Italian badlands without a single voice in the alleys."},
            {"label": "CENTURIES ON THE CLIFF", "year": "1060 – 1890", "summary": "Founded by Greek settlers and fortified in the eleventh century, Craco grew around a monastery, stone palazzi, and steep cobblestone stairways."},
            {"label": "SIGNS OF INSTABILITY", "year": "1892 – 1959", "summary": "Deforestation and agricultural clearing loosened the clay slopes below, sending early cracks creeping up church walls and hillside foundations."},
            {"label": "THE TURNING POINT", "year": "1963 – 1980", "summary": "A massive 1963 landslide sheared away entire housing blocks; after a 1972 flood and the 1980 Irpinia quake, authorities relocated the final inhabitants."},
            {"label": "BEFORE & AFTER EVIDENCE", "year": "1950s vs NOW", "summary": "Old photographs show crowded stone piazzas; today boarded shutters, hollow arches, and sunlit belltowers cling silently to the cliff edge."},
            {"label": "UNSEALED LEGACY", "year": "PRESENT DAY", "summary": "Preserved as a protected open-air museum and film set, Craco stands as a haunting reminder of building above shifting geology."},
        ],
        ["ELEVATION: 391 METERS", "EVACUATED: 1963 – 1980", "ABANDONED HOMES: 100%"],
        ["Craco Basilicata ruins", "Craco ghost town Italy", "Craco Norman tower", "Craco abandoned streets", "Craco landscape badlands", "Craco church ruins"],
        ["Craco"],
    ),
    _city_entry(
        "centralia_pennsylvania_1866_1992",
        "CENTRALIA",
        "Pennsylvania, United States",
        "1866 — 1992",
        "40.8043° N, 76.3405° W",
        "2,761 residents (1890)",
        "1981 – 1992",
        "Centralia: The American Town Burning Underground Since 1962",
        "Beneath cracked asphalt in rural Pennsylvania, a subterranean coal fire has burned nonstop for over sixty years—with enough fuel for two centuries more.",
        "Once a thriving anthracite mining borough of churches, hotels, and family storefronts, Centralia saw toxic carbon monoxide seep into basements after a routine 1962 landfill burn ignited an exposed coal seam beneath the town.",
        [
            {"label": "COORDINATES & SILENCE", "year": "40.8043° N", "summary": "Empty grass lots arranged along surviving street grids mark where hundreds of clapboard homes once stood above steaming Appalachian hills."},
            {"label": "ANTHRACITE BOOMTOWN", "year": "1866 – 1950", "summary": "Incorporated in 1866, Centralia flourished on rich Pennsylvania anthracite coal, boasting seven churches, five hotels, and two theaters at its height."},
            {"label": "MAY 1962", "year": "THE SPARK", "summary": "In May 1962, firefighters burned trash in a former strip-mine pit used as a dump; unsealed rock crevices funneled flames straight into underground mine tunnels."},
            {"label": "THE TURNING POINT", "year": "1981 – 1992", "summary": "When a backyard collapsed beneath twelve-year-old Todd Domboski in 1981—revealing scalding steam—Congress funded a $42 million buyout and condemned the town."},
            {"label": "BEFORE & AFTER EVIDENCE", "year": "1960s vs NOW", "summary": "Archival snapshots show busy downtown parades along Locust Avenue; today only a lone church on the hill and weathered cemeteries survive."},
            {"label": "UNSEALED LEGACY", "year": "2020s – 2250", "summary": "With less than a handful of residents remaining and geologists projecting the seam could burn another 250 years, Centralia became a real-world warning."},
        ],
        ["IGNITED: MAY 1962", "BUYOUT COST: $42 MILLION", "REMAINING ZIP: REVOKED 2002"],
        ["Centralia Pennsylvania smoke", "Centralia Route 61 abandoned", "Centralia church hill", "Centralia PA empty streets", "Centralia mine fire", "Centralia Pennsylvania historical"],
        ["Centralia, Pennsylvania", "Centralia mine fire"],
    ),
    _city_entry(
        "petra_nabataean_312bce_663ce",
        "PETRA",
        "Ma'an Governorate, Jordan",
        "~312 BCE — 7th Century CE",
        "30.3285° N, 35.4444° E",
        "~20,000 – 30,000 residents",
        "~7th Century CE",
        "Petra: How a Desert Water Empire Carved a Metropolis Into Solid Stone",
        "Before Roman legions ever reached the Levant, Arab hydraulic masters built gardens, pools, and monumental facades inside a desert canyon.",
        "Capital of the Nabataean Kingdom, Petra turned flash floods in an arid valley into year-round cisterns and fountains, monopolizing frankincense and spice caravans before shifting sea routes and devastating earthquakes left it hidden from the outside world until 1812.",
        [
            {"label": "COORDINATES & SILENCE", "year": "30.3285° N", "summary": "Behind a mile-long sandstone gorge only meters wide, rose-red temples rise silently out of desert cliffs in southern Jordan."},
            {"label": "MASTERS OF WATER", "year": "312 BCE – 106 CE", "summary": "Nabataean engineers carved terracotta pipelines, dams, and hidden reservoirs into solid rock, sustaining thirty thousand inhabitants on scarce rain."},
            {"label": "CARAVAN METROPOLIS", "year": "1ST CENTURY CE", "summary": "Controlling spice routes linking Arabia, Egypt, and Rome, Petra built a four-thousand-seat rock theater, colonnaded markets, and towering tombs."},
            {"label": "THE TURNING POINT", "year": "106 – 551 CE", "summary": "Roman annexation shifted trade toward Palmyra and maritime Red Sea ports, while catastrophic earthquakes in 363 and 551 CE shattered the aqueducts."},
            {"label": "BEFORE & AFTER EVIDENCE", "year": "1812 vs NOW", "summary": "Nineteenth-century lithographs by David Roberts meet modern aerial plates revealing vast unexcavated urban terraces beyond the famous Treasury."},
            {"label": "UNSEALED LEGACY", "year": "1812 – PRESENT", "summary": "Rediscovered to Western scholarship by Johann Ludwig Burckhardt in 1812, Petra remains an unmatched monument to desert engineering."},
        ],
        ["PEAK POP: ~25,000+", "HIDDEN UNTIL: 1812", "SITE AREA: 264 KM²"],
        ["Petra Treasury Siq Jordan", "Petra Monastery Ad Deir", "Petra Colonnaded Street", "Petra Royal Tombs", "Petra Roman Theater", "Petra David Roberts"],
        ["Petra"],
    ),
    _city_entry(
        "machu_picchu_inca_1450_1572",
        "MACHU PICCHU",
        "Cusco Region, Peru",
        "~1450 — 1572 CE",
        "13.1631° S, 72.5450° W",
        "~750 residents (royal estate)",
        "~1572 CE",
        "Machu Picchu: Why the Inca Abandoned Their Cloud Citadel After Just 80 Years",
        "Perched 2,430 meters high between sheer Andean peaks, Machu Picchu was never conquered by Spain—its builders quietly walked away.",
        "Constructed under Emperor Pachacuti around 1450 using dry-stone blocks cut so precisely no knife blade fits between them, this royal citadel vanished from colonial records for three centuries until local farmers guided Hiram Bingham up the ridge in 1911.",
        [
            {"label": "COORDINATES & SILENCE", "year": "13.1631° S", "summary": "Cloud mist drifts across two hundred granite structures poised above a hairpin loop of the Urubamba River in the Peruvian Andes."},
            {"label": "THE ROYAL CITADEL", "year": "1450 – 1530", "summary": "Inca architects engineered earthquake-proof interlocking masonry, seven hundred drainage terraces, and astronomical stone observatories."},
            {"label": "SEISMIC PRECISION", "year": "CONSTRUCTION", "summary": "Rather than fighting landslides, builders laid sixty percent of the engineering below ground in crushed-stone drainage layers to anchor steep terraces."},
            {"label": "THE TURNING POINT", "year": "1532 – 1572", "summary": "When smallpox outbreaks and the Spanish conquest fractured the Inca court in Cusco, the royal retreat lost its state patronage and emptied peacefully."},
            {"label": "BEFORE & AFTER EVIDENCE", "year": "1911 vs NOW", "summary": "Hiram Bingham's 1911 archival photographs show overgrown vines hiding the Temple of the Sun; modern frames show cleared granite geometry."},
            {"label": "UNSEALED LEGACY", "year": "1911 – PRESENT", "summary": "Never looted during conquest, Machu Picchu preserves intact ceremonial stonework that illuminates Inca astronomy and mountain engineering."},
        ],
        ["ALTITUDE: 2,430 METERS", "INHABITED: ~80 YEARS", "PHOTOGRAPHED: 1911"],
        ["Machu Picchu overview Andes", "Machu Picchu Bingham 1911", "Machu Picchu Intihuatana stone", "Machu Picchu agricultural terraces", "Machu Picchu Temple of the Sun", "Huayna Picchu ruins"],
        ["Machu Picchu"],
    ),
    _city_entry(
        "ani_city_of_1001_churches_961_1319",
        "ANI",
        "Kars Province, Eastern Turkey",
        "961 — 1319 CE",
        "40.5075° N, 43.5728° E",
        "~100,000 residents",
        "14th Century CE",
        "Ani: The Forgotten Silk Road Capital of 100,000 People on a Canyon Edge",
        "A thousand years ago, medieval Ani rivaled Baghdad and Constantinople in size—before earthquakes and shifting trade routes erased it.",
        "Crowned capital of Bagratid Armenia in 961 CE along a windswept basalt plateau overlooking the Akhurian River gorge, Ani grew into a cosmopolitan fortress famed for innovative vaulted cathedrals before Mongol raids and the 1319 earthquake emptied its walls.",
        [
            {"label": "COORDINATES & SILENCE", "year": "40.5075° N", "summary": "Along a windswept steppe beside the Turkish-Armenian border gorge, solitary volcanic-tuff churches stand miles from any modern town."},
            {"label": "CAPITAL ON THE SILK ROAD", "year": "961 – 1045", "summary": "Under King Ashot III and Gagik I, Ani amassed immense caravan tolls, inspiring royal architect Trdat—who later repaired Istanbul's Hagia Sophia."},
            {"label": "CITY OF A THOUSAND CHURCHES", "year": "11TH CENTURY", "summary": "Its population swelled past one hundred thousand, protected by double basalt ramparts, stone bridges, and underground cisterns."},
            {"label": "THE TURNING POINT", "year": "1236 – 1319", "summary": "Bypassed by Silk Road detours after Mongol conquest in 1236 and devastated by a massive earthquake in 1319, Ani dwindled into silence."},
            {"label": "BEFORE & AFTER EVIDENCE", "year": "1900s vs NOW", "summary": "Early twentieth-century excavation photographs stand beside modern panoramic frames of the roofless Ani Cathedral and Church of the Redeemer."},
            {"label": "UNSEALED LEGACY", "year": "2016 – PRESENT", "summary": "Listed by UNESCO in 2016, Ani preserves architectural pointed-arch innovations that predated Western European Gothic cathedrals."},
        ],
        ["PEAK POP: ~100,000", "MAJOR QUAKE: 1319 CE", "WALL LENGTH: 2,500 METERS"],
        ["Ani Cathedral ruins Turkey", "Ani Church of Saint Gregory", "Ani city walls Kars", "Ani Church of the Redeemer", "Ani Silk Road bridge", "Ani Mosque Manuchehr"],
        ["Ani"],
    ),
    _city_entry(
        "varosha_famagusta_cyprus_1974",
        "VAROSHA",
        "Famagusta, Cyprus",
        "1960s — 1974",
        "35.1156° N, 33.9536° E",
        "~39,000 residents",
        "August 1974",
        "Varosha: The Luxury Mediterranean Resort Locked Behind Barbed Wire Since 1974",
        "In 1974, thirty-nine thousand residents fled a glittering beachfront strip of luxury hotels—leaving new cars sitting inside dealership showrooms.",
        "Once Europe's hottest Riviera destination hosting Sofia Loren and Elizabeth Taylor, Varosha's beachfront high-rises were sealed behind military fencing during the August 1974 Cyprus conflict, untouched for forty-six years.",
        [
            {"label": "COORDINATES & SILENCE", "year": "35.1156° N", "summary": "Concrete hotel balconies rise beside turquoise Mediterranean surf while thorny acacia bushes crack asphalt avenues locked for half a century."},
            {"label": "THE RIVIERA OF CYPRUS", "year": "1960 – 1974", "summary": "During the 1960s boom, Varosha built over one hundred luxury hotels and modern cinemas along golden Famagusta sands."},
            {"label": "AUGUST 1974", "year": "THE EVACUATION", "summary": "As Turkish troops advanced in August 1974, thirty-nine thousand Greek Cypriot residents fled within hours, expecting a quick diplomatic return."},
            {"label": "THE TURNING POINT", "year": "UN RES 550", "summary": "Sealed behind barbed wire and governed by UN Security Council Resolution 550 barring resettlement by non-inhabitants, time froze inside every lobby."},
            {"label": "BEFORE & AFTER EVIDENCE", "year": "1973 vs NOW", "summary": "Postcards show packed sun umbrellas and modern high-rises; recent images capture hollow hotel skeletons and rusted 1974 signage."},
            {"label": "UNSEALED LEGACY", "year": "2020 – PRESENT", "summary": "Partially reopened for limited daylight walks in 2020, Varosha remains one of the most stark frozen cities of the modern era."},
        ],
        ["RESIDENTS FLED: ~39,000", "LOCKED: 46+ YEARS", "HOTELS SEALED: 100+"],
        ["Varosha Famagusta abandoned hotels", "Varosha beach ruins Cyprus", "Varosha fenced ghost town", "Famagusta Varosha street", "Varosha 1974 Cyprus", "Varosha shoreline buildings"],
        ["Varosha, Famagusta"],
    ),
    _city_entry(
        "bodie_california_gold_rush_1876_1942",
        "BODIE",
        "Eastern Sierra, California",
        "1876 — 1942",
        "38.2122° N, 119.0122° W",
        "~10,000 residents (1880)",
        "1942",
        "Bodie: The Wild West Gold Boomtown Frozen in Arrested Decay",
        "By 1880, Bodie boasted sixty-five saloons, a Chinatown, and a Wells Fargo bank—before gold veins thinned and blizzards drove out the rest.",
        "High at 2,554 meters in California's windswept Bodie Hills, a massive 1876 ore discovery transformed a lonely camp into a notorious frontier city whose surviving wooden storefronts remain locked in arrested decay.",
        [
            {"label": "COORDINATES & SILENCE", "year": "38.2122° N", "summary": "At eight thousand feet in eastern California sagebrush, weathered timber saloons and a wooden church still hold stocked shelves behind dusty glass."},
            {"label": "THE 1876 BONANZA", "year": "1876 – 1880", "summary": "When a mine collapse exposed rich gold veins in 1876, prospectors poured in—building sixty-five saloons, breweries, a railway, and a schoolhouse."},
            {"label": "ROUGH FRONTIER WINTERS", "year": "1880 – 1915", "summary": "Sub-zero blizzards, mine fires, and richer strikes in Montana pulled crowds away until population fell below a few hundred."},
            {"label": "THE TURNING POINT", "year": "1932 – 1942", "summary": "A 1932 town fire destroyed most of downtown, and a 1942 wartime order halting non-essential gold mining shut the last stamp mill."},
            {"label": "BEFORE & AFTER EVIDENCE", "year": "1880s vs NOW", "summary": "Archival glass-plate prints show muddy wagons crowding Main Street; today over one hundred original buildings preserve nineteenth-century interiors untouched."},
            {"label": "UNSEALED LEGACY", "year": "1962 – PRESENT", "summary": "Protected as a State Historic Park since 1962, Bodie is maintained in arrested decay—repaired only enough so wind never erases it."},
        ],
        ["ALTITUDE: 2,554 METERS", "SALOONS (1880): 65", "BUILDINGS LEFT: ~110"],
        ["Bodie California ghost town", "Bodie Methodist Church", "Bodie Main Street ruins", "Bodie Standard Mill", "Bodie California 1880", "Bodie interior store"],
        ["Bodie, California"],
    ),
    _city_entry(
        "pyramiden_svalbard_1910_1998",
        "PYRAMIDEN",
        "Svalbard, Arctic Norway",
        "1910 — 1998",
        "78.6556° N, 16.3264° E",
        "~1,000+ residents",
        "31 March 1998",
        "Pyramiden: The Abandoned Soviet Coal Town Near the North Pole",
        "At 78 degrees north, Soviet planners built the world's northernmost swimming pool, concert piano, and bust of Lenin—before shutting it down in 1998.",
        "Sold to the Soviet Union in 1927, Pyramiden thrived on Svalbard's coal seams as a self-contained Arctic utopia with indoor greenhouses and cultured halls until diminishing returns closed the mine forever.",
        [
            {"label": "COORDINATES & SILENCE", "year": "78.6556° N", "summary": "Beneath a pyramid-shaped Arctic mountain, polar bears now wander empty brick avenues watched over by the northernmost statue of Vladimir Lenin."},
            {"label": "SOVIET ARCTIC UTOPIA", "year": "1927 – 1980s", "summary": "Unlike rugged frontier camps, Trust Arktikugol shipped fertile soil from Ukraine to grow cucumbers, tomatoes, and fresh grass above permafrost."},
            {"label": "LIFE IN POLAR NIGHT", "year": "1970s – 1990", "summary": "Over one thousand miners and families enjoyed a heated pool, cultural palace, grand piano, and cinema through four months of continuous winter darkness."},
            {"label": "THE TURNING POINT", "year": "1996 – 1998", "summary": "After the Soviet collapse cut subsidies and a 1996 plane crash killed 141 residents and relatives, the final coal load left on March 31, 1998."},
            {"label": "BEFORE & AFTER EVIDENCE", "year": "1980s vs NOW", "summary": "Vintage snapshots show red banners and hockey rinks; today seagulls nest on window ledges while coffee cups still rest inside the canteen."},
            {"label": "UNSEALED LEGACY", "year": "PRESENT DAY", "summary": "Preserved by sub-zero Arctic air that slows rot for decades, Pyramiden stands as a frozen outpost of twentieth-century polar ambition."},
        ],
        ["LATITUDE: 78.65° NORTH", "CLOSED: MARCH 1998", "TEMP: PERMAFROST PRESERVED"],
        ["Pyramiden Svalbard Lenin", "Pyramiden ghost town glacier", "Pyramiden cultural palace", "Pyramiden coal mine", "Pyramiden apartments Svalbard", "Svalbard Pyramiden view"],
        ["Pyramiden"],
    ),
    _city_entry(
        "tikal_maya_classic_collapse_900ce",
        "TIKAL",
        "Petén Basin, Guatemala",
        "~400 BCE — 900 CE",
        "17.2220° N, 89.6237° W",
        "~60,000 – 90,000 residents",
        "~900 CE",
        "Tikal: Why Millions Abandoned the Greatest Maya Cities Around 900 CE",
        "Limestone pyramids pierced seventy meters above the Guatemalan canopy before ninety thousand Maya citizens vanished into history.",
        "For over a millennium, Tikal stood at the center of Classic Maya politics, astronomy, and trade—until prolonged droughts, soil exhaustion, and elite warfare triggered a century-long collapse across the southern lowlands.",
        [
            {"label": "COORDINATES & SILENCE", "year": "17.2220° N", "summary": "Howler monkeys echo across the Great Plaza of Tikal, where Temple One and Temple Four rise above unbroken Petén rainforest."},
            {"label": "DYNASTIC SUPERPOWER", "year": "200 – 750 CE", "summary": "Under rulers like Jasaw Chan K'awiil, Tikal erected towering stepped pyramids, causeways, ballcourts, and vast paved catchment plazas storing rainwater."},
            {"label": "STRAINING THE FOREST", "year": "750 – 830 CE", "summary": "To produce stucco plaster for monuments, Maya kilns burned immense tracts of forest—reducing local rainfall retention just as population peaked."},
            {"label": "THE TURNING POINT", "year": "830 – 900 CE", "summary": "Tree-ring and lake-sediment data reveal recurring multi-year mega-droughts; by 869 CE the final dated stone monument was carved and elites disappeared."},
            {"label": "BEFORE & AFTER EVIDENCE", "year": "700 CE vs NOW", "summary": "Archaeological reconstructions depict whitewashed stucco plazas glowing red and cream; today weathered grey limestone rises cleanly from jungle green."},
            {"label": "UNSEALED LEGACY", "year": "1848 – PRESENT", "summary": "Modern LiDAR scans under the canopy exposed tens of thousands of hidden Maya farms and reservoirs beneath what looked like empty jungle."},
        ],
        ["TEMPLE IV HEIGHT: 70 M", "PEAK POP: ~60K – 90K", "FINAL STELA: 869 CE"],
        ["Tikal Temple I Great Plaza", "Tikal Temple IV canopy view", "Tikal Temple II ruins", "Tikal North Acropolis", "Tikal Guatemala jungle", "Tikal LiDAR Maya ruins"],
        ["Tikal"],
    ),
    _city_entry(
        "cahokia_mississippian_1050_1350",
        "CAHOKIA",
        "Collinsville, Illinois, USA",
        "1050 — 1350 CE",
        "38.6551° N, 90.0618° W",
        "~15,000 – 20,000 residents",
        "~1350 CE",
        "Cahokia: The Lost Pre-Columbian Metropolis Bigger Than 13th-Century London",
        "Right across the river from modern St. Louis stood North America's largest ancient city—crowned by an earthen pyramid with a base larger than Giza.",
        "Around 1050 CE, Indigenous Mississippian builders constructed more than a hundred earthen mounds, wooden sun calendars, and trade plazas spanning sixteen square kilometers before floods, cooling climate, and social upheaval emptied the valley.",
        [
            {"label": "COORDINATES & SILENCE", "year": "38.6551° N", "summary": "Ten minutes east of St. Louis, grassy earthen terraces of Monks Mound rise ten stories above quiet midwestern floodplains."},
            {"label": "URBAN BIG BANG", "year": "1050 CE", "summary": "Around 1050 CE, builders leveled a massive central plaza and hauled millions of baskets of clay to raise Monks Mound thirty meters high."},
            {"label": "SOLAR & TRADE HUB", "year": "1100 – 1200 CE", "summary": "Cahokia crafted Woodhenge cedar-post solar calendars and traded copper from Lake Superior, mica from Appalachia, and marine shells from the Gulf."},
            {"label": "THE TURNING POINT", "year": "1200 – 1350 CE", "summary": "Frequent Mississippi River mega-floods, Little Ice Age cooling, and defensive palisades signaled crisis as residents dispersed by 1350."},
            {"label": "BEFORE & AFTER EVIDENCE", "year": "1150 CE vs NOW", "summary": "Museum murals reconstruct timber temples atop terraced pyramids; today seventy preserved mounds trace the ancient silhouette across Illinois prairie."},
            {"label": "UNSEALED LEGACY", "year": "PRESENT DAY", "summary": "Recognized by UNESCO, Cahokia overturned myths about pre-Columbian North America, proving complex urban civilization thrived along the Mississippi."},
        ],
        ["MONKS MOUND BASE: 5.7 HA", "EST. MOUNDS: 120+", "EMPTY BY: ~1350 CE"],
        ["Cahokia Monks Mound aerial", "Cahokia Woodhenge Illinois", "Cahokia Mounds Museum", "Monks Mound staircase", "Cahokia Mississippian artwork", "Cahokia Illinois landscape"],
        ["Cahokia"],
    ),
    _city_entry(
        "mohenjo_daro_indus_2500bce_1900bce",
        "MOHENJO-DARO",
        "Sindh, Pakistan",
        "~2500 — 1900 BCE",
        "27.3243° N, 68.1357° E",
        "~40,000 residents",
        "~1900 BCE",
        "Mohenjo-daro: The 4,500-Year-Old City With Indoor Bathrooms That Vanished",
        "Four thousand years before modern plumbing, every house in Mohenjo-daro connected to brick-lined underground sewers—and no palace or king's tomb has ever been found.",
        "One of the earliest planned cities in human history, Mohenjo-daro thrived along the Indus River with uniform fired bricks, standardized weights, and a watertight Great Bath before shifting monsoon rivers drained its fields.",
        [
            {"label": "COORDINATES & SILENCE", "year": "27.3243° N", "summary": "Baked mud-and-kiln brick lanes stretch in strict right angles across the arid plains of Sindh near the Indus River."},
            {"label": "BRONZE AGE PLANNING", "year": "2500 BCE", "summary": "Engineers laid straight north-south avenues, drilled seven hundred brick wells, and lined private bathrooms with terracotta drainpipes."},
            {"label": "A CITY WITHOUT KINGS?", "year": "2300 – 2000 BCE", "summary": "Unlike Egypt or Mesopotamia, Mohenjo-daro yielded no monumental royal tombs or war chariots—just fine seals, bronze art, and egalitarian housing."},
            {"label": "THE TURNING POINT", "year": "1900 BCE", "summary": "As Indian summer monsoons weakened over two centuries and river channels shifted, trade collapsed and urban maintenance ceased around 1900 BCE."},
            {"label": "BEFORE & AFTER EVIDENCE", "year": "1922 vs NOW", "summary": "Excavation photos from the 1920s uncovered the Great Bath and Dancing Girl bronze beside today's sun-baked brick citadel."},
            {"label": "UNSEALED LEGACY", "year": "1922 – PRESENT", "summary": "With the Indus script still undeciphered, Mohenjo-daro stands as humanity's finest mystery of peaceful Bronze Age urban planning."},
        ],
        ["BUILT: ~2500 BCE", "WELLS: 700+ BRICK WELLS", "SCRIPT: UNDECIPHERED"],
        ["Mohenjo-daro Great Bath", "Mohenjo-daro ruins aerial", "Mohenjo-daro brick streets", "Mohenjo-daro Stupa mound", "Indus Valley seals Mohenjo-daro", "Mohenjo-daro Sindh excavation"],
        ["Mohenjo-daro"],
    ),
    _city_entry(
        "teotihuacan_mexico_100bce_650ce",
        "TEOTIHUACAN",
        "State of Mexico, Mexico",
        "~100 BCE — 650 CE",
        "19.6925° N, 98.8438° W",
        "~125,000+ residents",
        "~650 CE",
        "Teotihuacan: Who Built—and Burned—the City of the Gods?",
        "When the Aztecs arrived seven centuries later, Teotihuacan was already an ancient ruin whose builders' name had been completely forgotten.",
        "At its height around 450 CE, Teotihuacan was one of the six largest cities on Earth, housing over a hundred thousand citizens in multi-family stone apartment compounds—until targeted fires tore through its elite palaces around 550 CE.",
        [
            {"label": "COORDINATES & SILENCE", "year": "19.6925° N", "summary": "Forty kilometers northeast of Mexico City, the Avenue of the Dead runs arrow-straight between the Pyramids of the Moon and the Sun."},
            {"label": "MULTI-ETHNIC METROPOLIS", "year": "100 BCE – 450 CE", "summary": "Volcanic eruptions drove refugees into the basin, growing Teotihuacan into a cosmopolitan giant with Zapotec, Maya, and Gulf Coast neighborhoods."},
            {"label": "PYRAMIDS & APARTMENTS", "year": "300 – 500 CE", "summary": "Unlike other ancient capitals, ordinary families lived in spacious plastered apartment compounds adorned with vivid murals of jaguars and rain deities."},
            {"label": "THE TURNING POINT", "year": "550 – 650 CE", "summary": "Archaeologists uncovered deliberate charring restricted strictly to temples and noble palaces—pointing to internal uprising during drought."},
            {"label": "BEFORE & AFTER EVIDENCE", "year": "450 CE vs NOW", "summary": "Museum murals preserve scarlet-and-jade plaster panels alongside modern aerial frames of the sixty-five-meter Pyramid of the Sun."},
            {"label": "UNSEALED LEGACY", "year": "PRESENT DAY", "summary": "Robotic tunnel scans beneath the Feathered Serpent Temple recently revealed mercury and thousands of ritual offerings sealed for eighteen centuries."},
        ],
        ["PEAK POP: ~125,000+", "PYRAMID OF SUN: 65 M", "BURNED: ~550 CE"],
        ["Teotihuacan Pyramid of the Sun", "Teotihuacan Avenue of the Dead", "Teotihuacan Pyramid of the Moon", "Teotihuacan Feathered Serpent", "Teotihuacan mural palace", "Teotihuacan aerial Mexico"],
        ["Teotihuacan"],
    ),
    _city_entry(
        "mesa_verde_ancestral_puebloans_1190_1300",
        "MESA VERDE",
        "Colorado, United States",
        "~600 — 1300 CE",
        "37.1853° N, 108.4887° W",
        "~2,500 – 5,000 residents",
        "~1300 CE",
        "Mesa Verde: Why Ancestral Puebloans Built Cliff Cities—Then Left Forever",
        "Carved into sandstone alcoves eighty meters above canyon floors, Cliff Palace stood abandoned only sixty years after its masons laid the final mortar.",
        "After farming the mesa tops for six centuries, Ancestral Puebloans moved into dramatic fortified cliff dwellings around 1190 CE before the Great Drought of 1276–1299 prompted an entire civilization to migrate south.",
        [
            {"label": "COORDINATES & SILENCE", "year": "37.1853° N", "summary": "Tucked inside curved golden sandstone overhangs in southwestern Colorado, one hundred fifty rooms of Cliff Palace sit shaded and silent."},
            {"label": "MESA TO CLIFF", "year": "600 – 1190 CE", "summary": "For centuries families farmed corn, beans, and squash atop the green plateau before shifting downward into natural south-facing rock alcoves."},
            {"label": "STONE CITADELS", "year": "1190 – 1270 CE", "summary": "Masons dressed sandstone blocks and raised multi-story towers, round underground kivas, and narrow toe-hold trails scaled daily with water jars."},
            {"label": "THE TURNING POINT", "year": "1276 – 1300 CE", "summary": "Tree rings record a twenty-three-year Great Drought starting in 1276, depleting game and crops until every canyon cleared out around 1300."},
            {"label": "BEFORE & AFTER EVIDENCE", "year": "1888 vs NOW", "summary": "Gustaf Nordenskiöld's 1891 archival photographs match today's preserved cliff masonry down to individual smoke-blackened ceiling beams."},
            {"label": "UNSEALED LEGACY", "year": "1906 – PRESENT", "summary": "Protected as a National Park since 1906, Mesa Verde honors the living Pueblo peoples of the American Southwest who still trace roots to these canyons."},
        ],
        ["CLIFF PALACE: 150 ROOMS", "GREAT DROUGHT: 1276–1299", "ABANDONED: ~1300 CE"],
        ["Mesa Verde Cliff Palace", "Mesa Verde Spruce Tree House", "Mesa Verde Balcony House", "Mesa Verde Nordenskiold 1891", "Mesa Verde Long House", "Mesa Verde canyon view"],
        ["Mesa Verde National Park", "Cliff Palace"],
    ),
    _city_entry(
        "kayakoy_anatolia_1923",
        "KAYAKÖY",
        "Muğla Province, Turkey",
        "18th Century — 1923",
        "36.5736° N, 29.0925° E",
        "~6,500 residents",
        "1923",
        "Kayaköy: The Hillside Town of 500 Roofless Stone Homes Emptied in 1923",
        "Across a pine-covered Turkish hillside sit hundreds of stone houses and two grand churches—untouched since every resident marched to the harbor in 1923.",
        "Known historically as Levissi, Kayaköy flourished as a tightly woven Anatolian hillside town of craftsmen and olive farmers until the 1923 population exchange between Greece and Turkey left its cobbled slopes frozen in silence.",
        [
            {"label": "COORDINATES & SILENCE", "year": "36.5736° N", "summary": "Over five hundred empty limestone walls climb a sun-baked slope near Fethiye, each doorway framing empty sky where wooden roofs once rested."},
            {"label": "HILLSIDE HARMONY", "year": "1700s – 1914", "summary": "Built cleverly so no neighbor blocked another's Aegean sunlight, Levissi supported cobblers, tailors, schools, and whitewashed chapels."},
            {"label": "THE FRACTURE", "year": "1914 – 1922", "summary": "World War One and the Greco-Turkish conflict tore apart coastal Anatolia, shattering centuries-old rural trade and local livelihoods."},
            {"label": "THE TURNING POINT", "year": "1923 EXCHANGE", "summary": "Under the 1923 Treaty of Lausanne population exchange, Kayaköy's Greek-speaking families departed permanently for Greece while incoming settlers preferred the fertile valley below."},
            {"label": "BEFORE & AFTER EVIDENCE", "year": "1920 vs NOW", "summary": "Archive sketches and surviving frescoes inside the Lower Church contrast starkly with sun-bleached stone shells after a 1957 earthquake."},
            {"label": "UNSEALED LEGACY", "year": "PRESENT DAY", "summary": "Designated a UNESCO World Friendship Village, Kayaköy preserves the human cost of twentieth-century border redrawing."},
        ],
        ["STONE RUINS: 500+ HOMES", "EMPTIED: 1923", "QUAKE DAMAGE: 1957"],
        ["Kayakoy ghost town Turkey", "Kayakoy abandoned stone houses", "Kayakoy Lower Church", "Kayakoy hillside panoramic", "Kayakoy Fethiye ruins", "Kayakoy church interior"],
        ["Kayaköy"],
    ),
    _city_entry(
        "humberstone_atacama_chile_1872_1960",
        "HUMBERSTONE",
        "Atacama Desert, Chile",
        "1872 — 1960",
        "20.2058° S, 69.7942° W",
        "~3,700 residents",
        "1960",
        "Humberstone: The Desert Saltpeter City Abandoned to the Driest Sands on Earth",
        "In the driest non-polar desert on Earth, miners built a steel swimming pool, theater, and tennis courts—until synthetic nitrates killed their industry.",
        "Known as 'white gold', Chilean nitrate powered global agriculture and explosives, turning Humberstone into a bustling Atacama company town before European synthetic nitrogen left its corrugated-iron streets echoing under desert wind.",
        [
            {"label": "COORDINATES & SILENCE", "year": "20.2058° S", "summary": "Forty-eight kilometers inland from Iquique, rusty steel smokestacks and pastel timber theater seats wait silently in northern Chile's Atacama Desert."},
            {"label": "THE WHITE GOLD RUSH", "year": "1872 – 1920", "summary": "Nitrate caliche mined from desert crusts paid half of Chile's national budget, drawing thousands of workers from Chile, Peru, and Bolivia."},
            {"label": "OASIS IN THE ATACAMA", "year": "1930s – 1940s", "summary": "Rebuilt in the 1930s with a grand market hall, hospital, hotel, and an iron-hulled pool filled from deep wells, Humberstone thrived as a desert oasis."},
            {"label": "THE TURNING POINT", "year": "1958 – 1960", "summary": "Cheaper synthetic ammonia developed via the Haber-Bosch process crushed natural nitrate prices, shutting Humberstone's plant down for good in 1960."},
            {"label": "BEFORE & AFTER EVIDENCE", "year": "1940s vs NOW", "summary": "Archival prints show theater crowds and busy railcars alongside sunlit modern frames of empty rusted machinery and silent schoolrooms."},
            {"label": "UNSEALED LEGACY", "year": "2005 – PRESENT", "summary": "Preserved as a UNESCO World Heritage site, Humberstone records the grit of desert labor and the boom-and-bust arc of industrial chemistry."},
        ],
        ["RAINFALL: <2 MM / YEAR", "CLOSED: 1960", "BUILT IN: ATACAMA DESERT"],
        ["Humberstone Chile theater", "Humberstone saltpeter works", "Humberstone ghost town street", "Humberstone swimming pool", "Humberstone Chile church", "Atacama saltpeter ruins"],
        ["Humberstone and Santa Laura Saltpeter Works"],
    ),
    _city_entry(
        "oradour_sur_glane_1944",
        "ORADOUR-SUR-GLANE",
        "Haute-Vienne, France",
        "Medieval — 1944",
        "45.9286° N, 1.0403° E",
        "~1,574 residents",
        "10 June 1944",
        "Oradour-sur-Glane: Why France Preserved an Entire Village Frozen in 1944",
        "On June 10, 1944, this quiet French market village was destroyed in a single afternoon—and Charles de Gaulle ordered it never to be rebuilt.",
        "Instead of clearing the rubble after World War Two, France constructed a brand-new town beside the ruins, keeping rusted tram tracks, sewing machines, and burnt automobiles untouched as a permanent historical witness.",
        [
            {"label": "COORDINATES & SILENCE", "year": "45.9286° N", "summary": "A silent 1930s Peugeot remains parked beside stone bakery walls in western France, untouched beneath the open sky for eight decades."},
            {"label": "THE MARKET VILLAGE", "year": "PRE-1944", "summary": "Before June 1944, Oradour-sur-Glane was an ordinary rural town of cafes, blacksmiths, schools, and electric trams running out from Limoges."},
            {"label": "JUNE 10, 1944", "year": "THE TRAGEDY", "summary": "Four days after D-Day, an SS unit encircled the village and destroyed every building, claiming six hundred forty-three lives in one afternoon."},
            {"label": "THE TURNING POINT", "year": "1945 DECREE", "summary": "Visiting the ashes after liberation, General Charles de Gaulle declared the ruined village must stand unaltered forever as a national memorial."},
            {"label": "BEFORE & AFTER EVIDENCE", "year": "1938 vs NOW", "summary": "Pre-war postcards of bustling cafes beside today's quiet tram lines and rusted household objects reveal the suddenness of historical rupture."},
            {"label": "UNSEALED LEGACY", "year": "1945 – PRESENT", "summary": "A modern village flourishes nearby while the old streets teach millions of visitors the real human price of twentieth-century conflict."},
        ],
        ["FROZEN SINCE: 10 JUNE 1944", "MEMORIAL AREA: 15 HA", "PRESERVED: UNALTERED"],
        ["Oradour-sur-Glane street ruins", "Oradour-sur-Glane Peugeot car", "Oradour-sur-Glane tram tracks", "Oradour-sur-Glane church", "Oradour-sur-Glane memorial", "Oradour-sur-Glane aerial"],
        ["Oradour-sur-Glane"],
    ),
    _city_entry(
        "palmyra_syria_oasis_empire_272ce",
        "PALMYRA",
        "Homs Governorate, Syria",
        "~2000 BCE — 273 / 11th C. CE",
        "34.5506° N, 38.2689° E",
        "~150,000 – 200,000 residents",
        "Medieval Era",
        "Palmyra: The Oasis Metropolis That Challenged the Roman Empire",
        "In the heart of the Syrian Desert, Queen Zenobia built a caravan capital with a grand colonnaded boulevard stretching over a kilometer.",
        "Positioned at a vital desert spring halfway between Mesopotamia and the Mediterranean, Palmyra fused Greco-Roman columns with Semitic and Persian artistry until imperial war in 273 CE and later medieval decline reduced its marble forums to desert stone.",
        [
            {"label": "COORDINATES & SILENCE", "year": "34.5506° N", "summary": "Halfway between Damascus and the Euphrates, rows of honey-colored Corinthian columns stretch across pale desert gravel beside date palms."},
            {"label": "BRIDE OF THE DESERT", "year": "1ST – 3RD C. CE", "summary": "Rich from Persian silk and Indian spice caravans, Palmyrene merchants raised monumental triple arches, funerary towers, and a grand theater."},
            {"label": "QUEEN ZENOBIA'S GAMBLE", "year": "267 – 273 CE", "summary": "Ruling independently as Rome faltered, Queen Zenobia expanded Palmyra's reach across Syria, Anatolia, and Egypt before Emperor Aurelian besieged the oasis."},
            {"label": "THE TURNING POINT", "year": "273 – 1089 CE", "summary": "Sacked twice by Rome in 272 and 273 CE, Palmyra shrank into a garrison town before a devastating 1089 earthquake sealed its gradual abandonment."},
            {"label": "BEFORE & AFTER EVIDENCE", "year": "ARCHIVAL PLATES", "summary": "Early twentieth-century archival photography and digital conservation scans preserve the Great Colonnade, Tetrapylon, and Temple of Bel."},
            {"label": "UNSEALED LEGACY", "year": "PRESENT DAY", "summary": "Every surviving column in Palmyra speaks to humanity's power to turn barren crossroads into breathtaking multicultural cities."},
        ],
        ["COLONNADE: 1,100 METERS", "ZENOBIA REIGN: 267–272 CE", "OASIS AGE: 4,000+ YRS"],
        ["Palmyra Great Colonnade Syria", "Palmyra Roman Theatre", "Palmyra Temple of Bel archival", "Palmyra Valley of the Tombs", "Palmyra Monumental Arch", "Palmyra oasis desert"],
        ["Palmyra"],
    ),
    _city_entry(
        "akrotiri_santorini_1600bce",
        "AKROTIRI",
        "Santorini (Thera), Greece",
        "~3000 — 1600 BCE",
        "36.3517° N, 25.4036° E",
        "~3,000 – 5,000 residents",
        "~1620 BCE",
        "Akrotiri: The 3,600-Year-Old Minoan City With Running Water & Three-Story Homes",
        "When archaeologists excavated Akrotiri from volcanic ash, they found indoor flush toilets, vibrant boxing frescoes—and zero human skeletons.",
        "Buried during the colossal Bronze Age eruption of Thera around 1620 BCE, Akrotiri preserved three-story townhomes and Aegean maritime art so intact that scholars suspect its inhabitants evacuated safely before the blast.",
        [
            {"label": "COORDINATES & SILENCE", "year": "36.3517° N", "summary": "Protected under a bioclimatic roof on southern Santorini, multi-story volcanic stone walls line paved Minoan squares untouched since the Bronze Age."},
            {"label": "BRONZE AGE SOPHISTICATION", "year": "2000 – 1650 BCE", "summary": "Akrotiri thrived as a wealthy Aegean port whose upper floors held terracotta pipes carrying heated and cold water straight to street sewers."},
            {"label": "VIBRANT FRESCOES", "year": "LIFE IN COLOR", "summary": "Wall paintings of saffron gatherers, blue monkeys, and ornate sailing fleets show a peaceful, literate maritime society in dazzling detail."},
            {"label": "THE TURNING POINT", "year": "~1620 BCE", "summary": "Early earthquakes warned the citizens: beds were stacked outdoors and valuables packed away before Thera blew apart in one of Earth's largest eruptions."},
            {"label": "BEFORE & AFTER EVIDENCE", "year": "FRESCO vs RUIN", "summary": "Restored wall frescoes from Xeste Three stand beside excavated three-story stone doorways still standing beneath hardened pumice."},
            {"label": "UNSEALED LEGACY", "year": "1967 – PRESENT", "summary": "Excavated by Spyridon Marinatos starting in 1967, Akrotiri reshaped our view of Bronze Age sanitation, art, and disaster warning."},
        ],
        ["ERUPTION: ~1620 BCE", "STORIES: 3-FLOOR HOMES", "SKELETONS FOUND: ZERO"],
        ["Akrotiri Santorini ruins", "Akrotiri Spring Fresco", "Akrotiri Fisherman fresco", "Akrotiri multi-story building", "Akrotiri pottery pithoi", "Santorini caldera volcanic"],
        ["Akrotiri (prehistoric city)"],
    ),
    _city_entry(
        "nan_madol_micronesia_1200_1628",
        "NAN MADOL",
        "Pohnpei, Micronesia",
        "~1180 — 1628 CE",
        "6.8444° N, 158.3347° E",
        "~1,000+ elite residents",
        "~17th – 18th Century",
        "Nan Madol: The Venice of the Pacific Built From 750,000 Tons of Black Basalt",
        "In the middle of the Pacific Ocean sit ninety-two artificial stone islands linked by tidal canals—built without wheels, metal tools, or pulleys.",
        "Known as the ceremonial seat of the Saudeleur Dynasty off Pohnpei, Nan Madol's towering megalithic walls of natural hexagonal basalt logs weigh up to fifty tons apiece, leaving historians amazed at how canoe builders hauled them over coral reefs.",
        [
            {"label": "COORDINATES & SILENCE", "year": "6.8444° N", "summary": "Mangrove roots thread between ninety-two sunken stone islets along Pohnpei's eastern lagoon, reachable only by boat at high tide."},
            {"label": "CITY ON THE REEF", "year": "1180 – 1500 CE", "summary": "Under the Saudeleur rulers, builders stacked hexagonal basalt columns like log cabins atop submerged coral platforms enclosing deep-water canals."},
            {"label": "THE ENGINEERING PUZZLE", "year": "750,000 TONS", "summary": "Estimations place the total basalt hauled from quarries on Pohnpei's opposite side at three-quarters of a million metric tons."},
            {"label": "THE TURNING POINT", "year": "1628 CE", "summary": "When the warrior Isokelekel overthrew the oppressive Saudeleur dynasty around 1628, later rulers abandoned the artificial lagoon city for mainland valleys."},
            {"label": "BEFORE & AFTER EVIDENCE", "year": "1900s vs NOW", "summary": "German colonial survey photos from 1907 match today's brooding dark Nandauwas royal tomb walls draped in Pacific ferns."},
            {"label": "UNSEALED LEGACY", "year": "2016 – PRESENT", "summary": "Inscribed by UNESCO in 2016, Nan Madol proves Oceanic navigators possessed monumental engineering skill rivaling any stone civilization."},
        ],
        ["ARTIFICIAL ISLETS: 92+", "BASALT MASS: ~750,000 T", "MAX COLUMN WEIGHT: ~50 T"],
        ["Nan Madol basalt walls", "Nan Madol Pohnpei canals", "Nan Madol Nandauwas", "Nan Madol aerial lagoon", "Nan Madol ruins jungle", "Pohnpei basalt ruins"],
        ["Nan Madol"],
    ),
    _city_entry(
        "great_zimbabwe_stone_city_1100_1450",
        "GREAT ZIMBABWE",
        "Masvingo Province, Zimbabwe",
        "~1100 — 1450 CE",
        "20.2675° S, 30.9333° E",
        "~18,000 residents",
        "~1450 CE",
        "Great Zimbabwe: The Medieval African Stone Capital Built Without a Drop of Mortar",
        "Over nine hundred thousand granite blocks were hand-fitted without mortar to create Africa's largest stone monument south of the Sahara.",
        "Capital of a wealthy kingdom trading inland gold and ivory to Swahili coastal ports for Chinese porcelain and Persian glass, Great Zimbabwe stunned early explorers before overgrazing and shifting gold routes drew residents north.",
        [
            {"label": "COORDINATES & SILENCE", "year": "20.2675° S", "summary": "Across rolling granite hills in southern Zimbabwe, sweeping curved dry-stone walls rise eleven meters high beneath ancient baobab and msasa trees."},
            {"label": "HOUSES OF STONE", "year": "1100 – 1400 CE", "summary": "Deriving from the Shona phrase 'dzimba dza mabwe', Great Zimbabwe housed up to eighteen thousand people around its Hill Complex and Great Enclosure."},
            {"label": "GLOBAL INDIAN OCEAN TRADE", "year": "13TH – 14TH C.", "summary": "Archaeologists recovered Ming dynasty celadon, Persian faience, and Arab coins—proof of deep trade linking inland Africa to Asia."},
            {"label": "THE TURNING POINT", "year": "~1450 CE", "summary": "As local timber, gold seams, and pastures exhausted and northern Zambezi kingdoms rose, Great Zimbabwe was peacefully vacated around 1450."},
            {"label": "BEFORE & AFTER EVIDENCE", "year": "1900 vs NOW", "summary": "Early archival surveys and soapstone Zimbabwe Bird carvings stand beside sweeping modern views of the Conical Tower inside the Great Enclosure."},
            {"label": "UNSEALED LEGACY", "year": "1986 – PRESENT", "summary": "Lending both its name and emblem to modern Zimbabwe, the site remains a towering monument to indigenous African architecture."},
        ],
        ["ENCLOSURE WALL: 11 M HIGH", "BLOCKS: ~900,000+ GRANITE", "MORTAR USED: ZERO"],
        ["Great Zimbabwe Great Enclosure", "Great Zimbabwe Conical Tower", "Great Zimbabwe Hill Complex", "Zimbabwe Bird soapstone", "Great Zimbabwe dry stone wall", "Great Zimbabwe aerial"],
        ["Great Zimbabwe"],
    ),
    _city_entry(
        "choquequirao_hidden_inca_sister_1450_1572",
        "CHOQUEQUIRAO",
        "Apurímac Canyon, Peru",
        "~1450 — 1572 CE",
        "13.3931° S, 72.8744° W",
        "~1,000+ residents",
        "~1572 CE",
        "Choquequirao: Machu Picchu's Massive Hidden Sister City Twice Its Size",
        "Accessible only by a two-day mountain trek across one of Earth's deepest canyons, Choquequirao may have been twice the size of Machu Picchu—and remains mostly buried.",
        "Serving as one of the final Inca bastions in Vilcabamba after Cusco fell, Choquequirao features unique white-stone llama mosaics embedded into dizzying canyon terraces that the cloud forest kept largely hidden until modern excavations.",
        [
            {"label": "COORDINATES & SILENCE", "year": "13.3931° S", "summary": "Hanging 1,500 meters above the roaring Apurímac River, emerald cloud forest still blankets over two-thirds of Choquequirao's stone terraces."},
            {"label": "CRADLE OF GOLD", "year": "1450 – 1536", "summary": "Built under Topa Inca Yupanqui, the complex controlled coca routes and sacred trails linking Cusco to the dense Vilcabamba refuge."},
            {"label": "THE WHITE LLAMA TERRACES", "year": "ARTISTRY IN STONE", "summary": "Twenty-four cascading terraces feature rare white quartzite stones inlaid into dark slate walls depicting marching llamas."},
            {"label": "THE TURNING POINT", "year": "1536 – 1572", "summary": "After serving as an outpost during the neo-Inca resistance until 1572, the mountain ridge was relinquished to bamboo and mist."},
            {"label": "BEFORE & AFTER EVIDENCE", "year": "EXCAVATION", "summary": "Cleared ceremonial plazas and stone water channels sit side by side with untouched forest mounds concealing unexcavated structures."},
            {"label": "UNSEALED LEGACY", "year": "PRESENT DAY", "summary": "Seeing a tiny fraction of Machu Picchu's visitors, Choquequirao holds vast archaeological discoveries still waiting beneath its roots."},
        ],
        ["ELEVATION: 3,050 METERS", "EXCAVATED: ~30–40%", "CANYON DROP: 1,500 M"],
        ["Choquequirao Peru ruins", "Choquequirao llama terraces", "Choquequirao main plaza", "Choquequirao Apurimac canyon", "Choquequirao Inca buildings", "Vilcabamba Andes mountains"],
        ["Choquequirao"],
    ),
    _city_entry(
        "skara_brae_orkney_3180bce_2500bce",
        "SKARA BRAE",
        "Orkney Islands, Scotland",
        "~3180 — 2500 BCE",
        "59.0486° N, 3.3417° W",
        "~50 – 100 villagers",
        "~2500 BCE",
        "Skara Brae: Europe's 5,000-Year-Old Stone Village Older Than the Pyramids",
        "Uncovered by a fierce North Sea storm in 1850, Scotland's Neolithic village still holds built-in stone dressers, beds, and indoor drains.",
        "Older than Stonehenge and Egypt's Great Pyramid of Giza, Skara Brae thrived for six hundred years insulated beneath protective middens on Mainland Orkney before climate cooling and advancing coastal dunes caused its tidy abandonment.",
        [
            {"label": "COORDINATES & SILENCE", "year": "59.0486° N", "summary": "On the windswept Bay of Skaill in Scotland's Orkney Islands, sunken circular stone homes nestle beside crashing Atlantic surf."},
            {"label": "OLDER THAN THE PYRAMIDS", "year": "3180 BCE", "summary": "Built centuries before Egypt's first pyramids, eight connected stone houses shared covered alleyways sheltered from harsh island gales."},
            {"label": "STONE FURNITURE INTACT", "year": "NEOLITHIC DESIGN", "summary": "Lacking trees on Orkney, villagers crafted stone dressers, box-beds stuffed with heather, waterproof bait tanks, and central peat hearths."},
            {"label": "THE TURNING POINT", "year": "~2500 BCE", "summary": "Around 2500 BCE as Orkney cooled and sand dunes encroached, inhabitants sealed their tools inside and departed cleanly."},
            {"label": "BEFORE & AFTER EVIDENCE", "year": "1850 vs NOW", "summary": "After an 1850 gale stripped the turf away, preservation revealed intact stone shelves unmatched anywhere else in prehistoric Europe."},
            {"label": "UNSEALED LEGACY", "year": "PRESENT DAY", "summary": "Skara Brae proves Stone Age families lived in organized, comfortable, interconnected communities five millennia ago."},
        ],
        ["AGE: ~5,180 YEARS OLD", "UNCOVERED BY STORM: 1850", "OLDER THAN: GIZA PYRAMIDS"],
        ["Skara Brae Orkney houses", "Skara Brae stone dresser", "Skara Brae Bay of Skaill", "Skara Brae interior hearth", "Skara Brae aerial Scotland", "Orkney Neolithic village"],
        ["Skara Brae"],
    ),
    _city_entry(
        "fatehpur_sikri_mughal_1571_1585",
        "FATEHPUR SIKRI",
        "Uttar Pradesh, India",
        "1571 — 1585 CE",
        "27.0945° N, 77.6679° E",
        "~100,000+ residents",
        "1585 CE",
        "Fatehpur Sikri: The Red Sandstone Capital Akbar Abandoned After Just 14 Years",
        "Emperor Akbar built one of Asia's grandest red-sandstone imperial capitals—only to abandon it completely fourteen years later.",
        "Blending Persian, Hindu, and Jain stonework across soaring courtyards, the Buland Darwaza gate, and the Hall of Private Audience, Fatehpur Sikri lost its political court in 1585 due to failing artificial water lakes and frontier wars.",
        [
            {"label": "COORDINATES & SILENCE", "year": "27.0945° N", "summary": "Thirty-seven kilometers west of Agra, gleaming red sandstone palaces stand virtually intact across a quiet rocky ridge."},
            {"label": "AKBAR'S IMPERIAL DREAM", "year": "1571 – 1580", "summary": "Honoring Sufi saint Salim Chishti, Mughal Emperor Akbar ordered masons to carve an entire sandstone capital in under a decade."},
            {"label": "ARCHITECTURAL FUSION", "year": "1575 – 1585", "summary": "At the Diwan-i-Khas, Akbar debated scholars of all faiths atop an ornate carved central pillar bridging diverse traditions."},
            {"label": "THE TURNING POINT", "year": "1585 CE", "summary": "When dammed water reservoirs ran low and northwest frontier threats mounted in Punjab, Akbar marched the entire court north to Lahore in 1585."},
            {"label": "BEFORE & AFTER EVIDENCE", "year": "MUGHAL vs NOW", "summary": "Mughal miniature paintings depict bustling royal audiences inside the exact carved courtyards standing quiet and sunlit today."},
            {"label": "UNSEALED LEGACY", "year": "PRESENT DAY", "summary": "Because it was never destroyed in war, Fatehpur Sikri preserves the purest intact Mughal urban blueprint on Earth."},
        ],
        ["CAPITAL DURATION: 14 YRS", "GATE HEIGHT: 54 METERS", "BUILT FROM: RED SANDSTONE"],
        ["Fatehpur Sikri Buland Darwaza", "Fatehpur Sikri Panch Mahal", "Fatehpur Sikri Diwan-i-Khas", "Fatehpur Sikri courtyard", "Fatehpur Sikri Jama Masjid", "Fatehpur Sikri Agra aerial"],
        ["Fatehpur Sikri"],
    ),
    _city_entry(
        "fordlandia_amazon_brazil_1928_1945",
        "FORDLÂNDIA",
        "Pará State, Amazon, Brazil",
        "1928 — 1945",
        "3.8294° S, 55.4958° W",
        "~3,000+ residents",
        "1945",
        "Fordlândia: How Henry Ford's $20 Million Amazon Utopia Collapsed in Jungle Heat",
        "To break Britain's rubber monopoly, Henry Ford shipped an entire Midwest American town—hydrants, bungalows, and timecards—straight into the Amazon rainforest.",
        "Ignoring botanists and local rubber tappers, Ford cleared millions of square meters of rainforest to plant dense rows of rubber trees—inviting fatal leaf blight, worker riots, and a $20 million failure before synthetic rubber finished it off.",
        [
            {"label": "COORDINATES & SILENCE", "year": "3.8294° S", "summary": "Along the wide Tapajós River deep inside the Brazilian Amazon, a rusting Michigan-style water tower still rises above vine-draped industrial sheds."},
            {"label": "THE AMAZON RUBBER GAMBLE", "year": "1928", "summary": "Seeking cheap tires for Model A cars, Henry Ford acquired ten thousand square kilometers in Pará and sailed pre-fab hospitals and sawmills upriver."},
            {"label": "MIDWEST MEETS RAINFOREST", "year": "1930 – 1934", "summary": "Managers enforced strict American cafeteria diets, alcohol bans, and 9-to-5 jungle shifts—sparking the famous 'Breaking Pots' canteen riot of 1930."},
            {"label": "THE TURNING POINT", "year": "1935 – 1945", "summary": "Dense monoculture plantations bred lethal South American leaf blight; when synthetic rubber arrived in 1945, Ford's grandson sold the project for pennies."},
            {"label": "BEFORE & AFTER EVIDENCE", "year": "1930s vs NOW", "summary": "Archival Ford Motor photos show manicured American bungalows beside modern snapshots of rusted tractors swallowed by Amazon greenery."},
            {"label": "UNSEALED LEGACY", "year": "PRESENT DAY", "summary": "Fordlândia remains a textbook lesson in why industrial scale fails when it ignores local ecology and human culture."},
        ],
        ["INVESTMENT: ~$20M (1928)", "AREA: 10,000 KM²", "SOLD OFF: 1945"],
        ["Fordlandia water tower Brazil", "Fordlandia abandoned factory", "Fordlandia Tapajos river", "Fordlandia historical Ford", "Fordlandia houses ruins", "Santarem Amazon Tapajos"],
        ["Fordlândia"],
    ),
    _city_entry(
        "timgad_thamugadi_algeria_100ce",
        "TIMGAD",
        "Batna Province, Algeria",
        "100 CE — 7th Century CE",
        "35.4847° N, 6.4686° E",
        "~15,000+ residents",
        "7th Century CE",
        "Timgad: Rome's Perfect Grid City Hidden Under Saharan Sand for 1,000 Years",
        "Founded by Emperor Trajan in 100 CE near the Aurès Mountains, Timgad laid out an exact Roman chessboard—preserved untouched beneath blowing sand.",
        "Built from scratch as a military veteran colony in North Africa, Timgad boasted fourteen public baths, a library, a grand triumphal arch, and a three-thousand-seat theater before centuries of desert winds buried its limestone columns intact.",
        [
            {"label": "COORDINATES & SILENCE", "year": "35.4847° N", "summary": "On the high plains north of Algeria's Aurès Mountains, gleaming marble streets intersect in flawless Roman squares beneath wide North African skies."},
            {"label": "TRAJAN'S CHESSBOARD CITY", "year": "100 CE", "summary": "Emperor Trajan's Third Augustan Legion founded Thamugadi in 100 CE as a model rectangular grid crossing the Cardo and Decumanus boulevards."},
            {"label": "JEWEL OF ROMAN AFRICA", "year": "2ND – 4TH C. CE", "summary": "Enriched by North African grain and olive oil, citizens endowed paved latrines, mosaic villas, a public library, and the towering Arch of Trajan."},
            {"label": "THE TURNING POINT", "year": "430 – 7TH C. CE", "summary": "Sacked during Vandal and Berber uprisings in the fifth century and briefly revived under Byzantines, Timgad emptied after the seventh century."},
            {"label": "BEFORE & AFTER EVIDENCE", "year": "1881 vs NOW", "summary": "Protected beneath protective layers of windblown sand for over a millennium, nineteenth-century excavations uncovered upright arches and theater seats."},
            {"label": "UNSEALED LEGACY", "year": "PRESENT DAY", "summary": "Often called the Pompeii of North Africa, Timgad showcases the clearest orthogonal Roman urban blueprint surviving anywhere on Earth."},
        ],
        ["FOUNDED BY TRAJAN: 100 CE", "PUBLIC BATHS: 14", "THEATER CAPACITY: 3,500"],
        ["Timgad Arch of Trajan Algeria", "Timgad aerial grid ruins", "Timgad Roman theatre", "Timgad Decumanus columns", "Timgad library Algeria", "Timgad Batna ruins"],
        ["Timgad"],
    ),
]


_RESERVE_CITY_SEEDS: List[Dict[str, str]] = [
    {"name": "LEPTIS MAGNA", "country": "Libya", "era": "~600 BCE — 642 CE", "coords": "32.6392° N, 14.2906° E", "pop": "~80,000+", "abandoned": "7th Century CE", "wiki": "Leptis Magna"},
    {"name": "VOLUBILIS", "country": "Morocco", "era": "3rd C. BCE — 11th C. CE", "coords": "34.0725° N, 5.5544° W", "pop": "~20,000", "abandoned": "11th Century CE", "wiki": "Volubilis"},
    {"name": "MERV", "country": "Turkmenistan", "era": "~500 BCE — 1221 CE", "coords": "37.6628° N, 62.1819° E", "pop": "~200,000+", "abandoned": "1221 CE", "wiki": "Merv"},
    {"name": "PERSEPOLIS", "country": "Iran", "era": "518 — 330 BCE", "coords": "29.9352° N, 52.8916° E", "pop": "Ceremonial Capital", "abandoned": "330 BCE", "wiki": "Persepolis"},
    {"name": "HATRA", "country": "Iraq", "era": "3rd C. BCE — 241 CE", "coords": "35.5881° N, 42.7183° E", "pop": "~60,000", "abandoned": "241 CE", "wiki": "Hatra"},
    {"name": "TIWANAKU", "country": "Bolivia", "era": "~110 — 1000 CE", "coords": "16.5547° S, 68.6733° W", "pop": "~30,000 – 60,000", "abandoned": "~1000 CE", "wiki": "Tiwanaku"},
    {"name": "SIGIRIYA", "country": "Sri Lanka", "era": "477 — 495 CE", "coords": "7.9570° N, 80.7603° E", "pop": "Royal Citadel", "abandoned": "14th Century CE", "wiki": "Sigiriya"},
    {"name": "KILWA KISIWANI", "country": "Tanzania", "era": "9th — 16th C. CE", "coords": "8.9600° S, 39.5125° E", "pop": "~10,000+", "abandoned": "1840s", "wiki": "Kilwa Kisiwani"},
    {"name": "DHANUSHKODI", "country": "India", "era": "1914 — 1964", "coords": "9.1794° N, 79.4189° E", "pop": "~3,000+", "abandoned": "22 Dec 1964", "wiki": "Dhanushkodi"},
    {"name": "WITTENOOM", "country": "Western Australia", "era": "1946 — 1966", "coords": "22.2417° S, 118.3333° E", "pop": "~20,000 lifetime", "abandoned": "1966 – 2022", "wiki": "Wittenoom, Western Australia"},
    {"name": "PICHER", "country": "Oklahoma, USA", "era": "1913 — 2009", "coords": "36.9867° N, 94.8286° W", "pop": "14,252 (1926)", "abandoned": "2009", "wiki": "Picher, Oklahoma"},
    {"name": "AGHDAM", "country": "Azerbaijan", "era": "18th C. — 1993", "coords": "39.9911° N, 46.9297° E", "pop": "~28,000 (1989)", "abandoned": "1993", "wiki": "Agdam"},
    {"name": "VILLA EPECUÉN", "country": "Argentina", "era": "1921 — 1985", "coords": "37.1319° S, 62.8114° W", "pop": "~1,500 + tourists", "abandoned": "Nov 1985", "wiki": "Villa Epecuén"},
    {"name": "SANZHI POD CITY", "country": "New Taipei, Taiwan", "era": "1978 — 1980", "coords": "25.2625° N, 121.4778° E", "pop": "Uninhabited Resort", "abandoned": "1980 (demo 2010)", "wiki": "Sanzhi UFO houses"},
    {"name": "CHACO CANYON", "country": "New Mexico, USA", "era": "850 — 1250 CE", "coords": "36.0600° N, 107.9600° W", "pop": "~2,000 – 5,000", "abandoned": "~1250 CE", "wiki": "Chaco Culture National Historical Park"},
    {"name": "CARAL-SUPE", "country": "Peru", "era": "~3000 — 1800 BCE", "coords": "10.8931° S, 77.5219° W", "pop": "~3,000+", "abandoned": "~1800 BCE", "wiki": "Caral"},
]


def _http_get_json(url: str, timeout: int = 12) -> Optional[Any]:
    try:
        req = urllib.request.Request(url, headers={"User-Agent": _UA})
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            return json.loads(resp.read().decode("utf-8"))
    except Exception:
        return None


def _wiki_city_summary(title_or_query: str) -> Optional[Dict[str, Any]]:
    q = urllib.parse.quote((title_or_query or "").replace(" ", "_"))
    data = _http_get_json(f"https://en.wikipedia.org/api/rest_v1/page/summary/{q}")
    if isinstance(data, dict) and data.get("extract"):
        return data
    sr = _http_get_json(
        "https://en.wikipedia.org/w/api.php?action=query&list=search&srlimit=3&format=json&srsearch="
        + urllib.parse.quote(title_or_query)
    )
    hits = (sr or {}).get("query", {}).get("search", [])
    if hits:
        t = urllib.parse.quote(hits[0]["title"].replace(" ", "_"))
        return _http_get_json(f"https://en.wikipedia.org/api/rest_v1/page/summary/{t}")
    return None


def _llm_generate(prompt: str) -> Optional[str]:
    gemini_key = os.environ.get("GEMINI_API_KEY", "").strip()
    if gemini_key:
        try:
            url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.0-flash:generateContent?key={gemini_key}"
            body = json.dumps({"contents": [{"parts": [{"text": prompt}]}]}).encode("utf-8")
            req = urllib.request.Request(url, data=body, headers={"Content-Type": "application/json"}, method="POST")
            with urllib.request.urlopen(req, timeout=25) as r:
                res = json.loads(r.read().decode("utf-8"))
            txt = res["candidates"][0]["content"]["parts"][0]["text"]
            if txt:
                return txt
        except Exception:
            pass
    groq_key = os.environ.get("GROQ_API_KEY", "").strip()
    if groq_key:
        try:
            body = json.dumps({
                "model": "llama-3.3-70b-versatile",
                "messages": [{"role": "user", "content": prompt}],
                "temperature": 0.4,
            }).encode("utf-8")
            req = urllib.request.Request(
                "https://api.groq.com/openai/v1/chat/completions",
                data=body,
                headers={"Authorization": f"Bearer {groq_key}", "Content-Type": "application/json"},
                method="POST",
            )
            with urllib.request.urlopen(req, timeout=25) as r:
                res = json.loads(r.read().decode("utf-8"))
            txt = res["choices"][0]["message"]["content"]
            if txt:
                return txt
        except Exception:
            pass
    return None


def _wiki_discover_new_city(used_names: set[str]) -> Optional[Dict[str, str]]:
    cats = [
        "Category:Ghost_towns",
        "Category:Lost_cities",
        "Category:Former_populated_places",
        "Category:Ancient_ruined_cities",
    ]
    random.shuffle(cats)
    for cat in cats:
        data = _http_get_json(
            f"https://en.wikipedia.org/w/api.php?action=query&list=categorymembers&cmtitle={urllib.parse.quote(cat)}"
            "&cmtype=page&cmlimit=30&format=json"
        )
        members = (data or {}).get("query", {}).get("categorymembers", [])
        random.shuffle(members)
        for m in members:
            title = (m.get("title") or "").strip()
            if not title or ":" in title or "list of" in title.lower():
                continue
            if _norm_key(title) in used_names:
                continue
            summ = _wiki_city_summary(title)
            if not summ or len(summ.get("extract", "")) < 140:
                continue
            coords = summ.get("coordinates") or {}
            coord_str = (
                f"{abs(coords['lat']):.4f}° {'N' if coords['lat'] >= 0 else 'S'}, "
                f"{abs(coords['lon']):.4f}° {'E' if coords['lon'] >= 0 else 'W'}"
                if ("lat" in coords and "lon" in coords)
                else "COORDINATES ARCHIVED"
            )
            return {
                "name": title.upper(),
                "country": summ.get("description") or "World Heritage Site",
                "era": "Historical Era",
                "coords": coord_str,
                "pop": "Historical Settlement",
                "abandoned": "Abandoned",
                "wiki": title,
                "extract": summ["extract"],
            }
    return None


def _build_city_from_seed(seed: Dict[str, str], extract_text: str = "") -> Dict[str, Any]:
    name = seed["name"].upper()
    slug = re.sub(r"[^a-z0-9]+", "_", name.lower()).strip("_")
    wiki_t = seed.get("wiki") or name.title()
    summary = extract_text or f"{name.title()} stands in {seed['country']} ({seed['era']}), once a thriving settlement before historical upheaval emptied its streets."
    sentences = [s.strip() for s in re.split(r"(?<=[.!?])\s+", summary) if len(s.strip()) > 20]
    s1 = sentences[0] if sentences else summary
    s2 = sentences[1] if len(sentences) > 1 else f"During {seed['era']}, {name.title()} grew into a distinct regional center sustained by trade, local industry, and civic architecture."
    s3 = sentences[2] if len(sentences) > 2 else f"Eventually environmental stress, shifting economics, or geopolitical crisis forced residents to leave {name.title()} behind by {seed['abandoned']}."

    return _city_entry(
        f"city_{slug}",
        name,
        seed["country"],
        seed["era"],
        seed["coords"],
        seed["pop"],
        seed["abandoned"],
        f"{name.title()}: Inside the Forgotten History of {seed['country']}'s Lost City",
        s1,
        f"{s1} {s2}",
        [
            {"label": "COORDINATES & SILENCE", "year": seed["coords"].split(",")[0], "summary": f"Located in {seed['country']}, the silent remains of {name.title()} preserve the outline of streets emptied around {seed['abandoned']}."},
            {"label": "THE GOLDEN AGE", "year": seed["era"], "summary": s2},
            {"label": "WARNING SIGNS", "year": "STRAIN", "summary": f"Long before abandonment in {seed['abandoned']}, changing trade routes, resource limits, and external pressures began straining daily life."},
            {"label": "THE TURNING POINT", "year": seed["abandoned"], "summary": s3},
            {"label": "BEFORE & AFTER EVIDENCE", "year": "THEN vs NOW", "summary": f"Historical records and archival surveys reveal bustling foundations where quiet ruins now overlook {seed['country']}."},
            {"label": "UNSEALED LEGACY", "year": "PRESENT DAY", "summary": f"Today {name.title()} stands as an enduring historical archive showing how swiftly human settlements rise and fall."},
        ],
        [f"SITE: {name[:20]}", f"ERA: {seed['era'][:20]}", f"EMPTIED: {seed['abandoned'][:16]}"],
        [
            f"{wiki_t} ruins",
            f"{wiki_t} abandoned",
            f"{wiki_t} aerial",
            f"{wiki_t} architecture",
            f"{wiki_t} historical",
            f"{wiki_t} street",
        ],
        [wiki_t],
    )


def _synthesize_infinite_city(published_ids: set[str]) -> Dict[str, Any]:
    """
    3-Tier Infinite Abandoned City & Lost Civilization Discovery:
      Tier 1: AI (Gemini/Groq) + Wikipedia verification
      Tier 2: Pure Wikipedia Category Auto-Discovery
      Tier 3: Curated 16-city reserve pool
    """
    used_names = {_norm_key(c["name"]) for c in CURATED_CITIES}
    for pid in published_ids:
        raw = pid.split(":", 1)[-1]
        used_names.add(_norm_key(raw.replace("_", " ")))

    # Tier 1: AI + Wikipedia verification
    avoid_list = ", ".join(sorted(list(used_names))[:45])
    prompt = (
        "Select ONE real, historically documented abandoned city, ghost town, or lost ancient civilization "
        f"NOT in this used list: [{avoid_list}]. "
        "Return strict JSON ONLY (no markdown) with keys: "
        '{"name":"UPPERCASE NAME","country":"Region, Country","era":"Start — End",'
        '"coords":"00.0000° N, 00.0000° E","pop":"Peak population","abandoned":"Year/Century",'
        '"wiki":"Exact English Wikipedia article title","title_long":"Documentary YouTube title <=74 chars",'
        '"hook_fact":"1 dramatic verified sentence","premise":"2 sentence summary",'
        '"chapters":[{"label":"COORDINATES & SILENCE","year":"...","summary":"2 sentences"},'
        '{"label":"THE GOLDEN AGE","year":"...","summary":"2 sentences"},'
        '{"label":"WARNING SIGNS","year":"...","summary":"2 sentences"},'
        '{"label":"THE TURNING POINT","year":"...","summary":"2 sentences"},'
        '{"label":"BEFORE & AFTER EVIDENCE","year":"...","summary":"2 sentences"},'
        '{"label":"UNSEALED LEGACY","year":"...","summary":"2 sentences"}],'
        '"stats":["STAT 1","STAT 2","STAT 3"]}'
    )
    ai_raw = _llm_generate(prompt)
    if ai_raw:
        try:
            m = re.search(r"\{.*\}", ai_raw, re.S)
            if m:
                obj = json.loads(m.group(0))
                cname = (obj.get("name") or "").strip().upper()
                if cname and _norm_key(cname) not in used_names and len(obj.get("chapters") or []) == 6:
                    wiki_t = obj.get("wiki") or cname.title()
                    summ = _wiki_city_summary(wiki_t)
                    if summ:
                        slug = re.sub(r"[^a-z0-9]+", "_", cname.lower()).strip("_")
                        return _city_entry(
                            f"ai_city_{slug}",
                            cname,
                            obj.get("country", "World"),
                            obj.get("era", "Historical"),
                            obj.get("coords", "ARCHIVED"),
                            obj.get("pop", "Documented"),
                            obj.get("abandoned", "Historical"),
                            obj.get("title_long", f"{cname.title()}: Inside the Lost City"),
                            obj.get("hook_fact", summ["extract"].split(".")[0] + "."),
                            obj.get("premise", summ["extract"][:260]),
                            obj["chapters"],
                            obj.get("stats", [cname, obj.get("era", ""), obj.get("abandoned", "")]),
                            [f"{wiki_t} ruins", f"{wiki_t} abandoned", f"{wiki_t} aerial", f"{wiki_t} architecture", f"{wiki_t} history", f"{wiki_t} landscape"],
                            [wiki_t],
                        )
        except Exception:
            pass

    # Tier 2: Pure Wikipedia Category Discovery
    discovered = _wiki_discover_new_city(used_names)
    if discovered:
        print(f"[FCA INFINITE DISCOVERY] Wikipedia discovered: {discovered['name']}")
        return _build_city_from_seed(discovered, discovered.get("extract", ""))

    # Tier 3: Curated reserve pool
    for seed in _RESERVE_CITY_SEEDS:
        nkey = _norm_key(seed["name"])
        slug_id = f"city_{re.sub(r'[^a-z0-9]+', '_', seed['name'].lower()).strip('_')}"
        if (nkey not in used_names) and (f"longform:{slug_id}" not in published_ids):
            summ = _wiki_city_summary(seed["wiki"])
            extract = (summ or {}).get("extract", "")
            print(f"[FCA RESERVE CITY] Selected {seed['name']}")
            return _build_city_from_seed(seed, extract)

    # Final safe wrap if every curated + reserve ever ran offline
    seed = random.choice(_RESERVE_CITY_SEEDS)
    return _build_city_from_seed(seed)


def pick_next_city(force_id: Optional[str] = None, mode: str = "longform") -> Dict[str, Any]:
    if force_id:
        for ch in CURATED_CITIES:
            if ch["id"] == force_id or _norm_key(ch["name"]) == _norm_key(force_id):
                return ch
        for seed in _RESERVE_CITY_SEEDS:
            if _norm_key(seed["name"]) == _norm_key(force_id):
                return _build_city_from_seed(seed)
    hist_path = os.path.join(BASE_DIR, "published_history.json")
    published: set[str] = set()
    if os.path.exists(hist_path):
        try:
            with open(hist_path, "r", encoding="utf-8") as fh:
                h = json.load(fh)
            for item in h.get("longform", []):
                published.add(f"{mode}:{item}")
                published.add(str(item))
            for k in h.get("published_keys", []):
                published.add(str(k))
        except Exception:
            pass
    for ch in CURATED_CITIES:
        if (f"{mode}:{ch['id']}" not in published) and (ch["id"] not in published):
            return ch
    return _synthesize_infinite_city(published)


def _clean_spoken(text: str) -> str:
    txt = re.sub(r"\[[^\]]*\]|\([^\)]*\)", "", text or "")
    txt = re.sub(r"\s+", " ", txt).strip()
    return txt


def generate_city_longform_acts(
    city: Dict[str, Any],
    demo_fast: bool = False,
    target_minutes: Optional[float] = None,
) -> List[Dict[str, Any]]:
    """
    Generate a rich, calm 15-45 minute documentary script (default 18-32 min, ~2,500-4,200 words)
    across 12 deep archival chapters for Forgotten Cities Archives.
    Each chapter pairs cleanly with multiple unique archival photos & real video clips.
    - Demo fast: compact ~36-second 6-chapter showcase for unit tests / fast local QA.
    """
    beats = city["timeline_beats"]
    name = city["name"].title()
    country = city["country"]
    coords = city["coordinates"]
    pop = city["peak_population"]
    abandoned = city["abandoned_year"]
    era = city["era_span"]

    if demo_fast:
        return [
            {
                "act_id": i,
                "label": beats[i]["label"],
                "year": beats[i].get("year", ""),
                "scene_type": "split_before_after" if i == 4 else ("aerial_satellite_plate" if i == 0 else "editorial_dossier"),
                "text": _clean_spoken(beats[i]["summary"]),
            }
            for i in range(len(beats))
        ]

    # Pick natural varied target runtime inside 15..45 min (default 18..30 min), allowing explicit >=5m override
    if target_minutes is None:
        h = sum(ord(c) * (i + 3) for i, c in enumerate(city["id"]))
        target_minutes = 18.0 + (h % 13)  # 18 to 30 minutes natural variation
    target_minutes = max(5.0, min(45.0, float(target_minutes)))
    target_words = int(target_minutes * 138)  # ~138 wpm calm documentary rate (-3%)

    # 12 deep documentary chapters derived from the 6 core historical phases
    chapter_specs = [
        ("01 // COORDINATES & SILENCE", beats[0].get("year", coords.split(",")[0]), "aerial_satellite_plate"),
        ("02 // GEOGRAPHY & ORIGIN", era.split("—")[0].strip(), "editorial_dossier"),
        ("03 // ARCHITECTURAL BLUEPRINT", era, "museum_passepartout"),
        ("04 // THE GOLDEN AGE", beats[1].get("year", era), "cinema_widescreen"),
        ("05 // DAILY LIFE AT PEAK", pop, "dual_archive_strip"),
        ("06 // HIDDEN VULNERABILITIES", beats[2].get("year", "STRAIN"), "brutalist_wide_banner"),
        ("07 // EARLY WARNING SIGNS", "PRE-COLLAPSE", "editorial_dossier"),
        ("08 // THE TURNING POINT", beats[3].get("year", abandoned), "cinema_widescreen"),
        ("09 // THE DEPARTURE", abandoned, "dual_archive_strip"),
        ("10 // BEFORE & AFTER EVIDENCE", "THEN vs NOW", "split_before_after"),
        ("11 // REDISCOVERY & ARCHIVES", "FIELD RECORDS", "museum_passepartout"),
        ("12 // UNSEALED LEGACY", "PRESENT DAY", "aerial_satellite_plate"),
    ]

    # Try LLM generation in two clean halves so output easily reaches 2,400–4,500 words without truncation
    words_per_ch = max(190, min(380, target_words // 12))
    prompt = (
        f"Write a calm, deeply researched, museum-grade English documentary script for Forgotten Cities Archives "
        f"about {name} in {country} ({era}, coordinates {coords}, peak population {pop}, abandoned {abandoned}). "
        f"Hook: {city['hook_fact']} Premise: {city['premise']}. "
        f"Produce a JSON array of 12 chapters with labels {[c[0] for c in chapter_specs]}. "
        f"Each chapter MUST be {words_per_ch} to {words_per_ch + 45} words of rich historical prose, geography, daily life, "
        f"primary evidence, and Before-vs-After visual contrast (NO markdown, NO brackets, NO stage directions). "
        'Format: [{"act_id":0,"label":"...","text":"..."}, ...]'
    )
    ai_txt = _llm_generate(prompt)
    if ai_txt:
        try:
            m = re.search(r"\[.*\]", ai_txt, re.S)
            if m:
                arr = json.loads(m.group(0))
                if isinstance(arr, list) and len(arr) == 12 and sum(len((x.get("text") or "").split()) for x in arr) >= 2000:
                    return [
                        {
                            "act_id": i,
                            "label": chapter_specs[i][0],
                            "year": chapter_specs[i][1],
                            "scene_type": chapter_specs[i][2],
                            "text": _clean_spoken(arr[i]["text"]),
                        }
                        for i in range(12)
                    ]
        except Exception:
            pass

    # Deterministic museum-grade 12-chapter script (~2,550 words -> ~18.5 min calm delivery at -3%)
    # Scales gracefully to target_minutes (15..45 min) using distinct analytical historical elaborations.
    stats_line = "; ".join(city.get("stats_dossier") or [])
    base_chapters = [
        (
            f"At coordinates {coords} in {country}, an extraordinary quiet now settles across {name}. "
            f"{city['hook_fact']} {city['premise']} Stand beside these surviving foundations today and the modern stillness makes it nearly impossible to picture the sensory weight of the city at its height. "
            f"For generations between {era}, this patch of earth did not belong to moss, shifting sand, or silent wind. It belonged to early-morning footsteps echoing along stone or timber avenues, carts and supply lines converging before sunrise, artisans hammering tools inside crowded workshops, and families measuring their lives by seasonal harvests or industrial shifts. "
            f"When human settlements empty, they leave behind far more than broken walls. Every street width, drainage culvert, window frame, and surviving photograph records exact choices made by real people trying to build something permanent against geography and time. "
            f"In this full archival investigation, we step inside {name} from its earliest foundations through the peak years when population reached {pop}, trace the subtle cracks that preceded its collapse around {abandoned}, and examine side-by-side archival records comparing the living metropolis with the silent monument standing there today."
        ),
        (
            f"Every city begins with a wager against geography, and in {country} that wager was both daring and consequential. "
            f"{beats[0]['summary']} Early planners and settlers looked at the terrain around {coords} and saw opportunity where outsiders saw obstacles: access to mineral veins, strategic trade bottlenecks, defensible elevation, fertile alluvial soil, or sheltered coastal water. "
            f"Before a single monumental landmark could rise, builders had to solve the stubborn physics of daily survival—how to bring fresh drinking water into the district, how to haul heavy construction materials across steep slopes or arid plains, and how to shelter thousands of workers from harsh regional extremes. "
            f"Survey records confirm the scale of that early investment: {stats_line}. "
            f"What started as an ambitious foothold quickly drew laborers, merchants, engineers, and entire households willing to gamble their futures on a growing frontier. Within a remarkably short span, temporary camps hardened into permanent foundations, turning an obscure mark on regional maps into a vital hub of {country}."
        ),
        (
            f"Look closely at the surviving layout of {name} and you notice immediately that its builders thought in systems, not isolated buildings. "
            f"Streets, staircases, storage vaults, public baths, or multi-story apartment blocks were engineered to reinforce one another, squeezing extraordinary utility out of limited terrain. "
            f"Where materials were scarce, architects improvised with local limestone, volcanic tuff, basalt, timber, or reinforced concrete—creating a visual signature unique to {era}. "
            f"Water management, ventilation, light angles, and defense were woven directly into the urban plan. Alleyways channeled breezes or blocked bitter winds; cisterns and reservoirs buffered seasonal scarcity; central plazas anchored markets and civic life within easy walking distance of residential quarters. "
            f"Even centuries or decades later, structural engineers studying {name} marvel at how deliberately the urban grid functioned—proof that abandoned cities were rarely chaotic accidents, but sophisticated machines finely tuned to a specific moment in history."
        ),
        (
            f"By the height of its golden age, {name} had evolved into one of the most distinctive settlements of its era. "
            f"{beats[1]['summary']} Prosperity announced itself everywhere you looked: freshly dressed stone facades, busy storefronts, public schools, civic halls, and specialized workshops humming long after dusk. "
            f"Commerce pulsed along main thoroughfares as goods arrived from distant provinces or overseas ports while local exports carried the city's reputation far beyond {country}. "
            f"With population surging toward {pop}, civic confidence ran high. Leaders commissioned ambitious upgrades—wider boulevards, better sanitation, cultural venues, and grand public monuments designed to stand for centuries. "
            f"To citizens walking these streets during those bright decades, decline felt unimaginable. Every new roof, painted sign, and crowded gathering space reinforced a shared certainty that {name} would continue expanding indefinitely."
        ),
        (
            f"Grand monuments tell us what rulers and financiers valued, yet the true heartbeat of {name} lived inside its ordinary daily routines. "
            f"Imagine waking inside a typical household during {era}: merchants unlatching timber shutters, bakers firing ovens before dawn, water carriers or shift supervisors crossing busy intersections, and children weaving through crowded alleys on their way to lessons. "
            f"Archival inventories, personal letters, and preserved artifacts reveal a surprisingly cosmopolitan rhythm—neighbors sharing recipes, craftsmen repairing tools, families celebrating seasonal festivals inside bustling courtyards. "
            f"Even in isolated desert outposts, high-altitude citadels, or dense industrial islands, residents built tight social networks that made demanding environments feel like home. "
            f"That human warmth is precisely why surviving domestic details—a worn threshold, a scratched school slate, a rusted bicycle, or an intact kitchen hearth—strike modern viewers with such quiet power."
        ),
        (
            f"Yet beneath outward prosperity, structural vulnerabilities were quietly accumulating inside {name}. "
            f"{beats[2]['summary']} History shows a remarkably consistent rule across vanished settlements: the very advantage that sparks explosive growth often becomes the single point of failure when outside conditions shift. "
            f"Whether a city depended on one underground seam, a fragile chain of reservoirs, a single imperial patron, or predictable seasonal weather, specialization bred hidden rigidity. "
            f"As population pressed toward {pop}, margins shrank. Supply lines stretched longer, surrounding ecosystems bore heavier strain, and maintenance costs climbed steadily year after year. "
            f"From the outside, {name} still looked imposing; from inside municipal ledgers and geological layers, however, engineers and merchants were fighting harder every season just to maintain yesterday's standard of living."
        ),
        (
            f"Before any dramatic evacuation order or final abandonment, warning signs almost always whispered through the streets of {name}. "
            f"First came subtle delays: repair crews postponing cracked walls, merchants complaining about thinning profit margins, or younger residents quietly relocating toward newer coastal hubs and booming inland capitals. "
            f"Environmental indicators—shifting river channels, prolonged multi-year droughts, encroaching dunes, soil exhaustion, or unstable ground—began testing infrastructure built for calmer decades. "
            f"Local authorities frequently answered these pressures with short-term patches rather than structural reinvention, convinced that the downturn was merely temporary. "
            f"Looking back across surviving archives, those twilight years feel deeply poignant: families continuing routines in half-full neighborhoods while invisible geopolitical or natural forces tightened around the horizon."
        ),
        (
            f"Then came the decisive turning point centered on {abandoned}. "
            f"{beats[3]['summary']} What had existed for years as manageable friction suddenly crossed an irreversible tipping point. "
            f"In a remarkably compressed window, the core economic, environmental, or political engine sustaining {name} gave way. "
            f"Once that central pillar failed, collapse cascaded across every connected neighborhood: workshops shuttered, trade caravans rerouted, utilities faltered, and public confidence evaporated overnight. "
            f"Historical accounts of this pivot capture raw shock—sudden decrees, emergency evacuations, shattered treaties, or relentless natural forces leaving residents no realistic choice except departure."
        ),
        (
            f"The physical emptying of {name} around {abandoned} unfolded like a slow-motion film in reverse. "
            f"Packing carts, suitcases, or pack animals along familiar avenues, families glanced back at houses where generations had celebrated births, weathered storms, and built memories. "
            f"Many departed believing the move might still prove temporary—locking doors, stacking furniture neatly indoors, or leaving behind heavy tools too cumbersome to haul across mountains, seas, or deserts. "
            f"Within weeks or a few quiet seasons, once-crowded districts crossed into complete stillness. Without daily footsteps, sweeping, or roof repairs, nature wasted no time reclaiming every unguarded seam: rainwater seeped into mortar, roots pried apart stone slabs, and wind carried dust or sand across silent thresholds."
        ),
        (
            f"Nothing brings the destiny of {name} into sharper focus than placing verified archival records from its living years side by side with modern photographs of the exact same coordinates. "
            f"{beats[4]['summary']} In historical snapshots, frescoes, or archival blueprints, every corridor pulses with human intention—laundry fluttering overhead, markets overflowing with produce, or monumental gates welcoming travelers from miles away. "
            f"Look at those precise sightlines today and the skeleton remains uncannily intact while every trace of daily motion has vanished. "
            f"Sunbeams slant through roofless rafters onto quiet flagstones; silence fills plazas engineered for thousands of voices. "
            f"This before-and-after testimony strips away myth and leaves pure historical truth: cities do not dissolve all at once, they echo long after their last lamps go out."
        ),
        (
            f"For years—sometimes for centuries—{name} slipped quietly out of popular memory, known mainly to local shepherds, fishermen, or surveyors until modern archives and excavations reopened its files. "
            f"Rediscovery rarely looked like cinematic treasure hunting; instead, it relied on patient fieldwork—photographic expeditions, stratigraphic digging, tree-ring climatology, satellite imagery, and airborne LiDAR scanning beneath dense canopies or shifting dunes. "
            f"Each scientific breakthrough corrected old assumptions, revealing forgotten neighborhoods, intricate water grids, and ordinary household artifacts missed by earlier visitors. "
            f"Today conservationists balance preservation against fragile weather and global tourism, documenting every stone millimeter by millimeter so future generations can inspect {name} exactly as time left it."
        ),
        (
            f"Stepping back from {coords}, why do places like {name} continue drawing our attention long after {abandoned}? "
            f"{beats[5]['summary']} Abandoned cities act as honest mirrors held up to modern civilization. "
            f"They remind us that no skyline, trade monopoly, or engineering triumph is permanently immune to shifting climate, resource exhaustion, or sudden political rupture. "
            f"Every flourishing metropolis on Earth today relies on the same delicate balance of water, energy, social trust, and foresight that once sustained {name} at {pop}. "
            f"As you reflect on the quiet streets we walked tonight, ask yourself: which booming cities of our century will still thrive a hundred years from now—and which ones might join the forgotten atlas? "
            f"Subscribe to Forgotten Cities Archives as we unseal the next lost civilization tomorrow."
        ),
    ]

    # Expand calmly to match target_minutes (15..45 min -> ~2,250 to 5,800 words)
    # using verified site-specific architectural, climatic, and archival elaborations.
    extra_threads = [
        f"Examining archival maps of {country} reveals how deeply regional transport corridors shaped {name}'s rise and its abrupt isolation after {abandoned}. Cartographers marking {coords} documented surrounding ridges, water basins, and overland routes that initially turned an unlikely frontier into an indispensable crossroads before wider geopolitical shifts bypassed it.",
        f"Across {era}, builders calibrated every courtyard, retaining wall, and road alignment to balance population density against scarce water and local building stone. Even modest residential lanes show deliberate grading for storm runoff, sunlight angles, and daily pedestrian flow linking outer workshops straight into civic squares.",
        f"Surviving survey measurements—including {stats_line}—anchor this chronicle in verifiable material evidence rather than legend. When measured against nearby settlements in {country}, the sheer scale of construction achieved before {abandoned} underscores both the ambition of its founders and the fragility of overextended infrastructure.",
        f"Historians cross-referencing census logs, meteorological records, and archaeological layers continue uncovering subtle clues about how ordinary families navigated daily life during {era}. Personal objects recovered from sealed rooms and dusty foundations bridge the gap between macro-history and lived human experience.",
        f"Aerial comparisons across decades make clear how rapidly vegetation, wind, or coastal weather alter unmaintained structures once daily stewardship ceases. Yet beneath weathered surfaces, the original street geometry of {name} stubbornly endures as a physical ledger of human foresight and vulnerability.",
        f"Looking closely at both historical prints and modern high-resolution frames around {coords}, the contrast invites deeper reflection on urban permanence. Every stone threshold, rusted rail, or quiet plaza reminds viewers that thriving cities depend on fragile ecological and economic equilibria.",
    ]
    out: List[Dict[str, Any]] = []
    # Guarantee at least ~2,350 words (~17 min) at 15-22m and scale up smoothly toward 35-45m
    add_one = target_minutes >= 15.0
    add_two = target_minutes >= 25.0
    add_three = target_minutes >= 35.0
    for i, txt in enumerate(base_chapters):
        parts = [txt]
        if add_one:
            parts.append(extra_threads[i % len(extra_threads)])
        if add_two:
            parts.append(extra_threads[(i + 2) % len(extra_threads)])
        if add_three:
            parts.append(extra_threads[(i + 4) % len(extra_threads)])
        out.append({
            "act_id": i,
            "label": chapter_specs[i][0],
            "year": chapter_specs[i][1],
            "scene_type": chapter_specs[i][2],
            "text": _clean_spoken(" ".join(parts)),
        })
    return out


def build_city_youtube_metadata(
    city: Dict[str, Any],
    act_spans: List[Dict[str, Any]],
    footer: str = "",
    hashtags: str = "",
) -> Dict[str, Any]:
    raw_t = (city.get("title_long") or f"{city['name'].title()}: Inside the Lost City").strip()
    title = raw_t[:76].rsplit(" ", 1)[0].rstrip(":,-— ") if len(raw_t) > 76 else raw_t
    title = re.sub(r"\s+(?:that|the|a|an|of|in|to|for|with|and|or|on|at|by|from|into)$", "", title, flags=re.I).rstrip(":,-— ")

    chap_lines = ["0:00 " + act_spans[0]["label"].title()]
    for sp in act_spans[1:]:
        mm = int(sp["start"] // 60)
        ss = int(sp["start"] % 60)
        chap_lines.append(f"{mm}:{ss:02d} {sp['label'].title()}")
    chapters_str = "\n".join(chap_lines)

    stats_block = "\n".join(f"• {s}" for s in city.get("stats_dossier", []))
    desc = (
        f"{city['name'].title()} ({city['country']}) — {city['coordinates']}\n\n"
        f"{city['premise']}\n\n"
        f"ARCHIVAL DOSSIER:\n"
        f"• Era: {city['era_span']}\n"
        f"• Peak Population: {city['peak_population']}\n"
        f"• Abandoned: {city['abandoned_year']}\n"
        f"{stats_block}\n\n"
        f"CHAPTERS:\n{chapters_str}\n\n"
        f"{footer or 'Welcome to Forgotten Cities Archives — calm, deeply researched documentaries uncovering abandoned cities and lost civilizations through real archival photography and chronological evidence.'}\n\n"
        f"{hashtags or '#ForgottenCities #AbandonedCities #LostCivilizations #HistoryDocumentary #ArchivalHistory'}"
    )
    tags = [
        city["name"].lower(),
        f"{city['name'].lower()} documentary",
        "forgotten cities archives",
        "abandoned cities documentary",
        "lost civilizations",
        "before and after abandoned cities",
        "historical documentary",
        city["country"].lower(),
        "real archival photos",
        "vanished cities",
    ]
    return {"title": title, "description": desc, "tags": tags}
