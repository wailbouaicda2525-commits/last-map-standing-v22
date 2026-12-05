"""
dog_catalog.py — Curated + Infinite Discovery Catalog for FACTS ABOUT DOGS
(YouTube Long-Form 16:9 — "Dog Breed 101" evergreen guides).

This is the dog equivalent of the proven cat-channel formula visible in the
reference screenshot (top earners were all long-form breed guides):

    "Maine Coon Cat 101 - Watch This ..."            ->  "Labrador 101 - Watch This BEFORE ..."
    "Must Watch BEFORE Getting a BE[NGAL]"           ->  "Must Watch BEFORE Getting a German Shepherd"
    "Ragdoll Cat 101 - Learn EVERYTHI[NG]"           ->  "Golden Retriever 101 - Learn EVERYTHING ..."
    "Siamese Cat 101 - Learn EVERYTHI[NG]"           ->  "French Bulldog 101 - Learn EVERYTHING ..."
    "Maine Coon Cat Vs Normal Cat"                   ->  "Labrador Vs Golden Retriever"

Every episode dossier includes:
- Verified breed facts: origin, group, size, weight, height, lifespan, coat
- 1-5 scores: energy, shedding, trainability, kids, strangers, barking,
  drooling, prey drive, apartment suitability, first-time-owner suitability
- Temperament traits, honest health issues, grooming / exercise / cost data
- 6 core chapters (Origins -> Appearance -> Temperament -> Health ->
  Care & Cost -> Verdict) expanded to a 12-chapter long-form script
- Targeted Wikimedia queries + exact Wikipedia titles for real photos/clips
- Title formulas copied 1:1 from the winning cat videos, plus Versus videos
- 3-Tier infinite discovery (AI+Wikipedia -> Wikipedia -> Curated Reserve)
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

_UA = "FactsAboutDogsBot/1.0 (https://github.com/wailbouaicda2525-commits/last-map-standing-v22)"

CHANNEL_NAME = "Facts about Dogs"
CHANNEL_HANDLE = "@FactsAboutDogsVideos"
LOGO_TEXT = "woof!"


def _norm_key(value: str) -> str:
    return re.sub(r"[^a-z0-9]+", " ", (value or "").lower()).strip()


_SIZE_ANNUAL_COST = {
    "Toy": "$700-$1,500 / year",
    "Small": "$800-$1,800 / year",
    "Medium": "$1,100-$2,400 / year",
    "Large": "$1,500-$3,200 / year",
    "Giant": "$2,200-$4,500 / year",
}


def _dog_entry(
    did: str,
    name: str,
    short_name: str,
    origin: str,
    group: str,
    size_label: str,
    weight: str,
    height: str,
    lifespan: str,
    coat: str,
    puppy_price: str,
    hook_fact: str,
    premise: str,
    history: str,
    traits: List[str],
    health_issues: List[str],
    best_for: str,
    watch_out: str,
    scores: Dict[str, int],
    wikipedia_titles: List[str],
    title_long: str = "",
    versus_id: str = "",
    annual_cost: str = "",
    grooming_note: str = "",
    exercise_note: str = "",
    training_note: str = "",
) -> Dict[str, Any]:
    """Build one complete breed dossier (6 chapters auto-derived from facts)."""
    s = {k: int(scores.get(k, 3)) for k in (
        "energy", "shedding", "trainability", "kids", "strangers",
        "barking", "drooling", "prey_drive", "apartment", "first_time",
    )}
    traits_txt = ", ".join(traits)
    health_txt = "; ".join(health_issues)
    chapters = [
        {"label": "ORIGINS & HISTORY", "year": origin.upper(),
         "summary": f"The {name} began in {origin}. {history}"},
        {"label": "APPEARANCE & SIZE", "year": f"{weight} • {height}",
         "summary": f"A {size_label.lower()}-sized {group.lower()} breed standing {height} and weighing {weight}, "
                    f"with a {coat.lower()} coat. {premise}"},
        {"label": "TEMPERAMENT & PERSONALITY", "year": traits[0].upper() if traits else "TEMPERAMENT",
         "summary": f"Owners describe the {short_name} as {traits_txt}. {best_for}"},
        {"label": "HEALTH & LIFESPAN", "year": f"LIFESPAN {lifespan}",
         "summary": f"Expect a lifespan of roughly {lifespan}. The honest health list every buyer must know: {health_txt}. {watch_out}"},
        {"label": "CARE, TRAINING & COST", "year": annual_cost or _SIZE_ANNUAL_COST.get(size_label, "$1,200-$2,500 / year"),
         "summary": f"Exercise need scores {s['energy']}/5 and trainability {s['trainability']}/5. "
                    f"{grooming_note or 'Regular grooming keeps the coat and skin healthy.'} "
                    f"{exercise_note or 'Daily exercise is non-negotiable for this breed.'} "
                    f"{training_note or 'Early socialization and reward-based training make a dramatic difference.'} "
                    f"Budget {annual_cost or _SIZE_ANNUAL_COST.get(size_label, '$1,200-$2,500 / year')} after purchase."},
        {"label": "VERDICT — SHOULD YOU GET ONE?", "year": "THE HONEST VERDICT",
         "summary": f"Best for: {best_for} Watch out: {watch_out} "
                    f"First-time owner score: {s['first_time']}/5. Apartment score: {s['apartment']}/5."},
    ]
    stats = [
        f"WEIGHT: {weight}",
        f"LIFESPAN: {lifespan}",
        f"ENERGY: {s['energy']}/5 • SHEDDING: {s['shedding']}/5",
    ]
    queries = [
        f"{name} dog portrait",
        f"{name} puppy",
        f"{name} playing outdoors",
        f"{short_name} dog running",
        f"{name} family home",
        f"{short_name} dog close up",
    ]
    return {
        "id": did,
        "name": name,
        "short_name": short_name,
        "origin": origin,
        "group": group,
        "size_label": size_label,
        "weight": weight,
        "height": height,
        "lifespan": lifespan,
        "coat": coat,
        "puppy_price": puppy_price,
        "annual_cost": annual_cost or _SIZE_ANNUAL_COST.get(size_label, "$1,200-$2,500 / year"),
        "hook_fact": hook_fact,
        "premise": premise,
        "history": history,
        "traits": traits,
        "health_issues": health_issues,
        "best_for": best_for,
        "watch_out": watch_out,
        "scores": s,
        "grooming_note": grooming_note,
        "exercise_note": exercise_note,
        "training_note": training_note,
        "title_long": title_long or f"{short_name} 101 - Watch This BEFORE Getting a {short_name}",
        "versus_id": versus_id,
        "timeline_beats": chapters,
        "stats_dossier": stats[:3],
        "wikimedia_queries": queries,
        "video_queries": [f"{name} dog playing", f"{name} puppy training", f"{short_name} dog running field"],
        "wikipedia_titles": wikipedia_titles,
    }


CURATED_DOGS: List[Dict[str, Any]] = [
    _dog_entry(
        "labrador_retriever", "Labrador Retriever", "Labrador",
        "Newfoundland, Canada", "Sporting", "Large",
        "55-80 lb", "22-24.5 inches", "10-12 years", "Short, dense, weather-resistant double coat",
        "$800-$2,500 from a breeder",
        "The Labrador has been America's most registered dog breed for decades — and the world's favorite family dog for a reason.",
        "Bred to haul fishing nets in icy Atlantic water, the Labrador became the ultimate all-rounder: swimming partner, hunting retriever, service dog, and family companion rolled into one famously friendly package.",
        "Fishermen off Newfoundland developed these water dogs in the 1800s to retrieve nets and fish from freezing seas. British nobles imported them, refined the breed, and gave us today's Labrador — a dog literally engineered to work all day and then come home and be gentle with the kids.",
        ["Friendly", "Outgoing", "Active", "Gentle with children"],
        ["Hip and elbow dysplasia", "Obesity — Labs famously never feel full", "Exercise-induced collapse (EIC)", "Chronic ear infections from swimming"],
        "active families, first-time owners, runners, and anyone who wants a trainable, forgiving companion.",
        "Labs will eat everything, shed constantly, and need real exercise every single day — a bored Labrador redecorates your house.",
        {"energy": 5, "shedding": 4, "trainability": 5, "kids": 5, "strangers": 5, "barking": 2, "drooling": 3, "prey_drive": 3, "apartment": 3, "first_time": 5},
        ["Labrador Retriever"],
        title_long="Labrador Retriever 101 - Watch This Before Getting One (Full Guide)",
        versus_id="labrador_vs_golden",
        grooming_note="Brush weekly, more during the twice-yearly coat blow-out. Check ears after every swim.",
        exercise_note="A young Lab needs 1.5-2 hours of activity daily — walks alone are not enough; swimming and retrieving are perfect.",
        training_note="Extremely food-motivated and eager to please, Labs learn fast — but that appetite makes counter-surfing the #1 training battle.",
    ),
    _dog_entry(
        "german_shepherd", "German Shepherd Dog", "German Shepherd",
        "Germany", "Herding", "Large",
        "50-90 lb", "22-26 inches", "9-13 years", "Double coat, medium to long",
        "$1,000-$3,000 from a breeder",
        "The German Shepherd is the dog armies and police forces call when the job absolutely cannot fail.",
        "Developed by Max von Stephanitz to herd sheep, the German Shepherd became the world's benchmark for intelligence, courage, and loyalty — a working dog first, and a family guardian second.",
        "In 1899 Captain Max von Stephanitz standardized the breed from German herding dogs, breeding for utility above all: intelligence, nerve, and trainability. Two world wars made the breed famous worldwide as a service, police, and military dog.",
        ["Confident", "Courageous", "Loyal", "Highly intelligent"],
        ["Hip and elbow dysplasia — screen parents carefully", "Degenerative myelopathy", "Bloat (gastric torsion)", "Skin allergies and perianal fistulas"],
        "experienced owners who want a dog with a real job, training time, and structure.",
        "A Shepherd without training and exercise becomes anxious and destructive — and a poorly socialized one can be genuinely difficult to manage. This is not a low-maintenance breed.",
        {"energy": 5, "shedding": 5, "trainability": 5, "kids": 4, "strangers": 2, "barking": 4, "drooling": 2, "prey_drive": 4, "apartment": 2, "first_time": 3},
        ["German Shepherd"],
        title_long="Must Watch BEFORE Getting a GERMAN SHEPHERD | German Shepherd 101",
        versus_id="german_shepherd_vs_belgian_malinois",
        grooming_note="Heavy shedding year-round. Brush several times a week; expect a full coat blow-out twice a year.",
        exercise_note="Needs 1.5-2+ hours daily including mental work — training, scent games, and structured jobs prevent boredom destruction.",
        training_note="Brilliant but demanding: consistent rules, early socialization, and ongoing training are mandatory, not optional.",
    ),
    _dog_entry(
        "golden_retriever", "Golden Retriever", "Golden Retriever",
        "Scottish Highlands", "Sporting", "Large",
        "55-75 lb", "21.5-24 inches", "10-12 years", "Long, water-repellent double coat",
        "$1,000-$2,500 from a breeder",
        "Golden Retrievers love literally everyone — which is wonderful for families and terrible for guard dogs.",
        "Born in the rainy Scottish Highlands to retrieve game from bogs and lochs, the Golden became the world's symbol of the gentle family dog: soft-mouthed, eager, and famously forgiving.",
        "Lord Tweedmouth developed the breed at Guisachan in the 1860s, crossing wavy-coated retrievers with Tweed Water Spaniels to create a dog that could retrieve shot waterfowl in harsh Highland conditions without damaging it.",
        ["Gentle", "Intelligent", "Friendly", "Eager to please"],
        ["Cancer — the breed's #1 killer, especially hemangiosarcoma and lymphoma", "Hip and elbow dysplasia", "Skin allergies and hot spots", "Eye diseases including cataracts"],
        "families with children, first-time owners, and anyone wanting a forgiving, people-loving dog.",
        "Goldens shed enormous amounts of golden hair, need constant company, and carry a higher-than-average cancer risk you must budget and plan for honestly.",
        {"energy": 4, "shedding": 5, "trainability": 5, "kids": 5, "strangers": 5, "barking": 2, "drooling": 3, "prey_drive": 3, "apartment": 3, "first_time": 5},
        ["Golden Retriever"],
        title_long="Golden Retriever 101 - Learn EVERYTHING About Them!",
        versus_id="labrador_vs_golden",
        grooming_note="Brush 2-3 times weekly and never shave the double coat. Expect hair on every piece of clothing you own.",
        exercise_note="About 1-1.5 hours daily plus social time. Goldens suffer badly when left alone all day.",
        training_note="One of the easiest breeds to train thanks to its people-pleasing nature — but adolescent energy lasts longer than expected.",
    ),
    _dog_entry(
        "french_bulldog", "French Bulldog", "French Bulldog",
        "France (from English Bulldogs)", "Non-Sporting", "Small",
        "20-28 lb", "11-13 inches", "10-12 years", "Short, smooth coat",
        "$3,000-$8,000+ from a breeder",
        "The French Bulldog went from factory worker's companion in 1800s Paris to the most popular dog breed in America.",
        "Tiny lace workers brought miniature Bulldogs to Paris, where they crossed with local terriers and became the bat-eared clown of city apartments everywhere — the ultimate low-exercise companion dog.",
        "When Nottingham lace workers emigrated to France in the mid-1800s, they brought their small Bulldogs. Crossed with Parisian ratters, the result was the French Bulldog: compact, bat-eared, and built for apartment life.",
        ["Playful", "Adaptable", "Comical", "Affectionate"],
        ["Brachycephalic airway syndrome — noisy breathing and heat danger", "Intervertebral disc disease (IVDD)", "Skin fold infections and allergies", "Heatstroke risk — never over-exercise in summer"],
        "apartment dwellers, office workers, and owners who want a charming shadow who needs short walks, not marathons.",
        "Frenchies cannot swim, overheat dangerously fast, snore loudly, and come with real medical costs — the purchase price is only the beginning.",
        {"energy": 2, "shedding": 2, "trainability": 3, "kids": 4, "strangers": 4, "barking": 2, "drooling": 4, "prey_drive": 1, "apartment": 5, "first_time": 4},
        ["French Bulldog"],
        title_long="French Bulldog 101 - Learn EVERYTHING About Them!",
        versus_id="french_bulldog_vs_english_bulldog",
        grooming_note="Low grooming, but clean face folds weekly and monitor breathing and overheating constantly.",
        exercise_note="Only 30-60 minutes of gentle daily activity. Short walks in cool hours; never vigorous exercise in heat.",
        training_note="Charming and stubborn in equal measure. Short, fun, reward-based sessions work; drilling does not.",
    ),
    _dog_entry(
        "english_bulldog", "Bulldog", "Bulldog",
        "England", "Non-Sporting", "Medium",
        "40-50 lb", "14-15 inches", "8-10 years", "Short, smooth coat with facial folds",
        "$1,500-$4,000 from a breeder",
        "No dog on Earth looks like the Bulldog — and almost no dog needs its owner to understand its body better.",
        "Shaped from medieval bull-baiting dogs into a gentle, wrinkled comedian, the Bulldog is calm, courageous, and famously stubborn — a low-energy dog with a high-maintenance body.",
        "Bred in England for bull-baiting centuries ago, the Bulldog's tenacity was bred for sport. When baiting was outlawed in 1835, breeders kept the look and bred for temperament, producing today's gentle, clownish companion.",
        ["Calm", "Courageous", "Friendly", "Stubborn"],
        ["Brachycephalic breathing problems", "Hip dysplasia", "Skin fold dermatitis", "Cherry eye and other eye problems"],
        "calm households wanting a low-exercise, affectionate, apartment-friendly companion.",
        "Bulldogs snore, drool, overheat easily, and typically need help with mating and birth — buy only from health-testing breeders and budget for vet care.",
        {"energy": 2, "shedding": 3, "trainability": 2, "kids": 4, "strangers": 4, "barking": 2, "drooling": 5, "prey_drive": 1, "apartment": 5, "first_time": 3},
        ["Bulldog"],
        versus_id="french_bulldog_vs_english_bulldog",
        grooming_note="Weekly fold cleaning is essential. Wipe the rope fold and tail pocket to prevent infections.",
        exercise_note="Short, gentle walks only. Bulldogs overheat fast and should never be exercised hard in warm weather.",
        training_note="Expect a philosopher, not a student. Patience, treats, and very short lessons beat repetition every time.",
    ),
    _dog_entry(
        "poodle", "Poodle", "Poodle",
        "Germany / France", "Sporting (Standard)", "Large",
        "40-70 lb", "Over 15 inches (Standard)", "10-18 years", "Dense, curly, continuously growing coat",
        "$1,200-$3,000 from a breeder",
        "The Poodle is not a foo-foo lapdog — it is one of the world's oldest water retrievers, and one of its smartest dogs.",
        "France's national dog was built to retrieve ducks from cold water, then clipped into a working style that protected joints while swimming. Behind the elegant coat sits a serious athlete with a very long lifespan.",
        "Originally German water retrievers (from puddeln, 'to splash'), Poodles were refined in France into the famous Continental Clip. The Standard was a working gundog long before smaller varieties existed.",
        ["Intelligent", "Active", "Proud", "Water-loving"],
        ["Addison's disease", "Bloat", "Hip dysplasia", "Progressive retinal atrophy (eye disease)"],
        "active owners who want a smart, low-shedding, long-lived dog and will keep up with coat care.",
        "The coat never sheds — which means it mats. Without brushing and professional clipping every 4-6 weeks, it becomes a welfare problem.",
        {"energy": 4, "shedding": 1, "trainability": 5, "kids": 4, "strangers": 3, "barking": 3, "drooling": 1, "prey_drive": 3, "apartment": 3, "first_time": 4},
        ["Poodle"],
        grooming_note="Professional clipping every 4-6 weeks plus brushing several times weekly. Budget for grooming — it is the price of a non-shedding coat.",
        exercise_note="1-1.5 hours daily. Standards are athletes who love swimming, hiking, and learning new tasks.",
        training_note="Among the most trainable breeds alive. They learn fast and get bored faster — vary the work.",
    ),
    _dog_entry(
        "beagle", "Beagle", "Beagle",
        "England", "Hound", "Medium",
        "20-30 lb", "13-15 inches", "12-15 years", "Short, hard double coat",
        "$600-$1,500 from a breeder",
        "A Beagle's nose knows a thousand times more than yours — and following it is the Beagle's full-time job.",
        "Bred in packs to hunt rabbits by scent, the merry little Beagle became one of the world's most beloved family hounds: cheerful, nosey, vocal, and impossible to rush.",
        "Developed in England by the 1800s from older scent hounds, Beagles were bred small enough to hunt on foot with the pack following — giving us a merry, sturdy hound built for companionship as much as hunting.",
        ["Merry", "Friendly", "Curious", "Determined"],
        ["Obesity — the Beagle disease owners cause", "Epilepsy", "Cherry eye", "Hypothyroidism"],
        "families with secure yards who love a cheerful, food-driven hound and can handle baying.",
        "Beagles bay loudly, escape cleverly, and obey their nose before your voice. Off-leash freedom only in truly safe, fenced areas.",
        {"energy": 4, "shedding": 4, "trainability": 2, "kids": 5, "strangers": 5, "barking": 5, "drooling": 2, "prey_drive": 5, "apartment": 3, "first_time": 3},
        ["Beagle"],
        grooming_note="Easy weekly brushing. The real grooming task is weight control — a fat Beagle is an unhealthy Beagle.",
        exercise_note="1+ hour daily including sniffing time. A Beagle that cannot follow its nose is a frustrated Beagle.",
        training_note="Train with food, always on leash or fenced. Recall takes months of practice because scent always outranks you.",
    ),
    _dog_entry(
        "rottweiler", "Rottweiler", "Rottweiler",
        "Rottweil, Germany", "Working", "Large",
        "80-135 lb", "22-27 inches", "9-10 years", "Short, coarse double coat",
        "$1,000-$2,500 from a breeder",
        "Behind the intimidating look is one of history's great all-purpose working dogs — drover, guardian, and devoted family dog.",
        "Roman legion dogs evolved into German cattle drovers and butchers' guardians, then modern police and family dogs. The Rottweiler's loyalty is total — which is exactly why training and socialization decide everything.",
        "Mastiff-type dogs drove cattle with Roman armies across Europe; around the town of Rottweil they became butchers' dogs guarding money and stock. Modern breeders rebuilt the breed after near-extinction into today's calm, powerful guardian.",
        ["Calm", "Confident", "Loyal", "Courageous"],
        ["Hip and elbow dysplasia", "Osteosarcoma (bone cancer)", "Aortic stenosis (heart)", "Bloat"],
        "experienced, structured owners who will train and socialize a powerful guardian breed properly.",
        "Size plus strength plus guarding instinct means mistakes are expensive. Insurance and housing rules may also restrict this breed — check before you buy.",
        {"energy": 4, "shedding": 4, "trainability": 4, "kids": 4, "strangers": 2, "barking": 3, "drooling": 4, "prey_drive": 3, "apartment": 2, "first_time": 2},
        ["Rottweiler"],
        versus_id="rottweiler_vs_doberman",
        grooming_note="Brush weekly; heavy seasonal shedding. Check ears and keep nails short — this is a 100-pound dog on your feet.",
        exercise_note="1.5 hours daily with training built in. A fit, worked Rottweiler is calm at home; an underworked one is not.",
        training_note="Intelligent and sensitive. Clear, fair, consistent training from puppyhood is non-negotiable.",
    ),
    _dog_entry(
        "dachshund", "Dachshund", "Dachshund",
        "Germany", "Hound", "Small",
        "11-32 lb", "8-9 inches", "12-16 years", "Smooth, wirehaired, or longhaired",
        "$800-$2,500 from a breeder",
        "Half a dog high and a whole dog long — bred to tunnel into badger dens, the Dachshund believes it is ten times bigger than it is.",
        "Germany's badger dog was engineered long for burrows and brave enough for its prey. The result is a comedic, loyal, surprisingly tough little hound with a very fragile back.",
        "Developed in 17th-century Germany by crossing terriers and hounds, Dachshunds were bred to track, corner, and fight badgers underground. Two sizes served different quarry: Standard for badger, Miniature for rabbit.",
        ["Brave", "Loyal", "Clever", "Comical"],
        ["Intervertebral disc disease (IVDD) — #1 risk, jumping and stairs", "Obesity worsening back risk", "Progressive retinal atrophy", "Skin problems in wirehaired varieties"],
        "apartment-friendly owners who will protect their dog's back and accept a determined little hunting personality.",
        "One bad jump can cost thousands in back surgery. Ramps, weight control, and no stair marathons are lifelong rules.",
        {"energy": 3, "shedding": 3, "trainability": 2, "kids": 3, "strangers": 3, "barking": 4, "drooling": 2, "prey_drive": 4, "apartment": 4, "first_time": 3},
        ["Dachshund"],
        grooming_note="Smooth coats need little care; wirehaired coats need hand-stripping or clipping. All varieties need nail and ear care.",
        exercise_note="30-60 minutes daily plus play. Keep them lean — every extra pound loads a long spine.",
        training_note="Independent hound brain: short sessions, big food rewards, and housetraining patience measured in months.",
    ),
    _dog_entry(
        "siberian_husky", "Siberian Husky", "Siberian Husky",
        "Siberia, Russia", "Working", "Medium",
        "35-60 lb", "20-23.5 inches", "12-14 years", "Thick double coat built for Arctic cold",
        "$800-$2,000 from a breeder",
        "The Husky was bred to pull sleds through Siberian blizzards — then became famous for escaping your yard like it was a suggestion.",
        "Chukchi sled dogs built for endurance, cold, and teamwork. Beautiful, dramatic, and completely unbothered by your rules: the Husky is a lifestyle, not a pet for beginners.",
        "The Chukchi people of Siberia developed these dogs for sled racing and survival in extreme cold. They starred in the 1925 serum run to Nome, Alaska, and later in American sled racing — bred for efficient endurance, not obedience.",
        ["Outgoing", "Athletic", "Independent", "Dramatic"],
        ["Eye diseases (cataracts, corneal dystrophy, PRA)", "Hip dysplasia", "Zinc-responsive dermatosis", "Hypothyroidism"],
        "very active owners with secure fencing, cool climates, and a sense of humor about fur everywhere.",
        "Huskies escape, dig, howl, shed a blizzard twice a year, and chase small animals. Unfenced off-leash freedom is a fantasy with this breed.",
        {"energy": 5, "shedding": 5, "trainability": 2, "kids": 4, "strangers": 5, "barking": 2, "drooling": 1, "prey_drive": 5, "apartment": 2, "first_time": 2},
        ["Siberian Husky"],
        versus_id="siberian_husky_vs_alaskan_malamute",
        grooming_note="Never shave the double coat. Brush constantly during blow-out season and accept fur as a food group.",
        exercise_note="1.5-2 hours daily minimum — running, hiking, pulling sports. A tired Husky is a quiet Husky; there is no other kind.",
        training_note="Smart but negotiable. Train for management (fencing, leash skills, recall in safe areas) rather than perfect obedience.",
    ),
    _dog_entry(
        "border_collie", "Border Collie", "Border Collie",
        "Anglo-Scottish Border", "Herding", "Medium",
        "30-55 lb", "18-22 inches", "12-15 years", "Rough or smooth double coat",
        "$800-$2,000 from a breeder",
        "Sheepdogs were timed running 400 meters: the Border Collie won in under four minutes. That is the energy level you are adopting.",
        "The world's finest herding dog, famous for the intense 'eye' that controls sheep at a distance. Genius-level intelligence that becomes a superpower — or a full-time job.",
        "Developed on the England-Scotland border for hill sheep farming, Border Collies were selected purely for working ability: intelligence, stamina, and the hypnotic herding eye. Sheepdog trials still showcase the breed at its best.",
        ["Intelligent", "Intense", "Athletic", "Sensitive"],
        ["Collie eye anomaly", "Hip dysplasia", "Epilepsy", "Trapped neutrophil syndrome (TNS)"],
        "sport and farm owners who will give this genius dog a job — herding, agility, obedience, or all three.",
        "A bored Border Collie invents jobs: herding children, chasing cars, redecorating. Without work and training, brilliance becomes anxiety.",
        {"energy": 5, "shedding": 4, "trainability": 5, "kids": 4, "strangers": 3, "barking": 3, "drooling": 2, "prey_drive": 4, "apartment": 2, "first_time": 2},
        ["Border Collie"],
        versus_id="border_collie_vs_australian_shepherd",
        grooming_note="Brush weekly, daily during shedding season. The coat is weatherproof — keep it that way.",
        exercise_note="1.5-2+ hours of physical AND mental exercise daily. Training sessions count double.",
        training_note="Learns astonishingly fast — including bad habits. Channel the brain with structured training every day.",
    ),
    _dog_entry(
        "australian_shepherd", "Australian Shepherd", "Australian Shepherd",
        "United States (developed)", "Herding", "Medium",
        "40-65 lb", "18-23 inches", "12-15 years", "Medium-length double coat, often merle",
        "$900-$2,200 from a breeder",
        "Despite the name, the Australian Shepherd is American-made — a ranch dog built for herding, tricks, and relentless activity.",
        "Basque herders brought sheep and dogs to the American West, where the Aussie was refined into a versatile ranch dog. The result: a smart, colorful, velcro herding dog that wants to be wherever you are.",
        "Developed in the western United States from Basque herding dogs (often arriving via Australia, hence the name), Aussies became all-round ranch dogs: herding, guarding, and competing in every dog sport available.",
        ["Smart", "Active", "Loyal", "Versatile"],
        ["MDR1 drug sensitivity — can be life-threatening with some medicines", "Hip dysplasia", "Eye defects (iris coloboma, cataracts)", "Epilepsy"],
        "active families who will train, exercise, and include this velcro herding dog in daily life.",
        "Aussies herd by nipping heels, shed heavily, and bond intensely — separation anxiety and boredom behavior are common without training.",
        {"energy": 5, "shedding": 4, "trainability": 5, "kids": 4, "strangers": 3, "barking": 4, "drooling": 2, "prey_drive": 3, "apartment": 3, "first_time": 3},
        ["Australian Shepherd"],
        versus_id="border_collie_vs_australian_shepherd",
        grooming_note="Brush 2-3 times weekly; feathering on legs and tail needs attention. Expect serious shedding seasons.",
        exercise_note="1.5-2 hours daily. Aussies are made for hiking, swimming, disc, and agility — not dog-park-only exercise.",
        training_note="Highly trainable and eager, but sensitive. Positive, consistent training brings out the best of this breed.",
    ),
    _dog_entry(
        "cavalier_king_charles_spaniel", "Cavalier King Charles Spaniel", "Cavalier",
        "England", "Toy", "Small",
        "12-18 lb", "12-13 inches", "12-15 years", "Silky, medium-length coat with feathering",
        "$1,500-$3,500 from a breeder",
        "The Cavalier is a spaniel bred purely for companionship — and it shows in every tail-wagging second of its day.",
        "King Charles's comforter spaniels were recreated in the 1920s for the gentle, long-eared companion look. Cavaliers are among the sweetest, most adaptable small dogs alive — with one serious heart condition every buyer must know.",
        "Toy spaniels appear in paintings from the 1500s onward, beloved by royalty as lap warmers. In the 1920s breeders deliberately recreated the older, longer-muzzled spaniel type as the Cavalier King Charles Spaniel.",
        ["Gentle", "Affectionate", "Adaptable", "Sweet-natured"],
        ["Mitral valve heart disease — the breed's #1 killer, screen with heart scans", "Syringomyelia (brain/skull condition)", "Patellar luxation", "Eye problems including dry eye"],
        "families and apartment owners wanting a gentle, adaptable shadow-dog who loves laps, walks, and people.",
        "Heart disease is extremely common in this breed. Buy only from breeders who heart-scan and MRI-screen parents — price should never outrank health testing.",
        {"energy": 3, "shedding": 3, "trainability": 4, "kids": 5, "strangers": 5, "barking": 2, "drooling": 2, "prey_drive": 2, "apartment": 5, "first_time": 5},
        ["Cavalier King Charles Spaniel"],
        grooming_note="Brush the silky coat and feathering several times weekly; trim paw fur and clean ears regularly.",
        exercise_note="30-60 minutes daily. Cavaliers love gentle walks and play but are happy with moderate activity.",
        training_note="Eager and food-motivated — among the easiest toy breeds to train and housetrain.",
    ),
    _dog_entry(
        "shih_tzu", "Shih Tzu", "Shih Tzu",
        "China / Tibet", "Toy", "Small",
        "9-16 lb", "9-10.5 inches", "10-16 years", "Long, flowing double coat (or puppy cut)",
        "$1,000-$2,500 from a breeder",
        "Bred for Chinese emperors to live in palaces, the Shih Tzu still expects a life of comfort — ideally on your lap.",
        "The imperial palace dog of China: sturdy little companion with a huge personality, a royal coat, and a famously friendly, adaptable nature suited to almost any home.",
        "Developed from Tibetan temple dogs crossed with Pekingese in imperial China, Shih Tzus were palace companions for centuries, valued as lucky, affectionate, and proudly independent little lions.",
        ["Affectionate", "Friendly", "Confident", "Adaptable"],
        ["Brachycephalic airway issues (mild-moderate)", "Kidney dysplasia", "Dry eye and other eye problems", "Dental disease"],
        "apartment owners, seniors, and families wanting a friendly, sturdy small dog who thrives indoors.",
        "The long coat needs daily brushing or a short puppy cut. Shih Tzus are also famously stubborn housetrainers — patience is mandatory.",
        {"energy": 3, "shedding": 2, "trainability": 3, "kids": 4, "strangers": 5, "barking": 3, "drooling": 2, "prey_drive": 1, "apartment": 5, "first_time": 5},
        ["Shih Tzu"],
        grooming_note="Daily brushing for the long coat, or a low-maintenance puppy cut. Face folds and ears need regular cleaning.",
        exercise_note="30-45 minutes daily. Short walks and indoor play suit this palace-bred companion perfectly.",
        training_note="Independent and royal. Reward-based training works; Shih Tzus simply refuse to be rushed.",
    ),
    _dog_entry(
        "boxer", "Boxer", "Boxer",
        "Germany", "Working", "Large",
        "50-80 lb", "21-25 inches", "10-12 years", "Short, smooth coat",
        "$1,000-$2,500 from a breeder",
        "The Boxer is a clown in an athlete's body — all bounce, kidney-bean wiggles, and devotion.",
        "Germany's energetic guardian became famous for its playful, bouncy personality and intense loyalty. A medium-energy working dog whose joy is genuinely difficult to live with — in the best way.",
        "Developed in 19th-century Germany from Bullenbeisser and Bulldog crosses, Boxers worked as estate guards, military dogs, and police dogs before becoming beloved family companions known for their playful 'kidney bean' happy dance.",
        ["Playful", "Energetic", "Loyal", "Brave"],
        ["Cancer — mast cell tumors and hemangiosarcoma are major risks", "Arrhythmogenic right ventricular cardiomyopathy (ARVC)", "Hip dysplasia", "Bloat"],
        "active families who want a playful, loyal, athletic dog and can manage exuberance indoors.",
        "Boxers are bouncy, drooly, flat-faced heat-sensitive dogs with above-average cancer rates. Puppy manners training is essential — 70 pounds of joy knocks toddlers flat.",
        {"energy": 5, "shedding": 3, "trainability": 3, "kids": 5, "strangers": 3, "barking": 3, "drooling": 4, "prey_drive": 3, "apartment": 3, "first_time": 3},
        ["Boxer"],
        grooming_note="Low coat maintenance: weekly brushing and drool management. Watch skin lumps — get new bumps checked promptly.",
        exercise_note="1-1.5 hours daily. Boxers need play, training, and exercise, but avoid hard exercise in heat due to the short muzzle.",
        training_note="Smart and funny, but easily distracted. Short, upbeat sessions with high-value rewards work best.",
    ),
    _dog_entry(
        "doberman_pinscher", "Doberman Pinscher", "Doberman",
        "Apolda, Germany", "Working", "Large",
        "60-100 lb", "24-28 inches", "10-13 years", "Short, smooth, glossy coat",
        "$1,200-$2,800 from a breeder",
        "The Doberman was designed by a tax collector who needed a fearless bodyguard — and got one of the most intelligent dogs alive.",
        "Louis Dobermann bred the ultimate personal protection dog in the 1880s: fast, loyal, intimidating, and brilliant. Modern Dobermans are sensitive family dogs — when bred and raised correctly.",
        "Tax collector Louis Dobermann needed a dog that could protect him on his rounds through rough areas. Crossing Rottweilers, German Pinschers, and Greyhound-type dogs, he created a sleek, fearless guardian later refined into today's athletic Doberman.",
        ["Loyal", "Intelligent", "Alert", "Energetic"],
        ["Dilated cardiomyopathy (DCM) — the breed's leading killer, requires heart screening", "Von Willebrand disease (bleeding disorder)", "Hip dysplasia", "Wobbler syndrome (neck/spine)"],
        "experienced owners wanting an athletic, devoted guardian who will train and exercise daily.",
        "DCM can strike young, apparently healthy Dobermans. Annual heart screening (echo + Holter) is a lifelong cost — only buy from breeders who test parents.",
        {"energy": 4, "shedding": 3, "trainability": 5, "kids": 4, "strangers": 2, "barking": 3, "drooling": 2, "prey_drive": 3, "apartment": 3, "first_time": 3},
        ["Doberman Pinscher"],
        versus_id="rottweiler_vs_doberman",
        grooming_note="Minimal coat care — weekly brushing suffices. Dobermans are 'velcro' dogs who hate being cold and left alone.",
        exercise_note="1.5 hours daily. This is a running-breed athlete: jogs, hikes, training, and play all count.",
        training_note="Exceptionally trainable and people-focused. Early socialization prevents overprotectiveness.",
    ),
    _dog_entry(
        "great_dane", "Great Dane", "Great Dane",
        "Germany", "Working", "Giant",
        "110-175 lb", "28-34 inches", "7-10 years", "Short, smooth coat",
        "$1,200-$3,000 from a breeder",
        "The Great Dane is called a gentle giant because it has no idea it is the size of a small horse.",
        "Bred to hunt wild boar, the Dane became famous for the opposite: a calm, couch-loving giant whose head outweighs most small dogs. Majestic, drooly, and heartbreakingly short-lived.",
        "German noblemen developed Dane-type dogs in the 1500s-1600s to hunt wild boar — powerful enough for the job, refined enough for the castle. The breed's calm indoor temperament made it a beloved family giant worldwide.",
        ["Gentle", "Friendly", "Calm", "Majestic"],
        ["Bloat (GDV) — the #1 killer, preventive gastropexy is strongly advised", "Hip dysplasia", "Cardiomyopathy", "Wobbler syndrome"],
        "owners with space, experience, and a realistic budget for a giant breed's food, vet, and furniture costs.",
        "Danes grow fast, eat enormously, drool spectacularly, and live only 7-10 years. If that lifespan surprises you, this is not your breed — yet.",
        {"energy": 3, "shedding": 3, "trainability": 3, "kids": 4, "strangers": 3, "barking": 2, "drooling": 5, "prey_drive": 2, "apartment": 2, "first_time": 2},
        ["Great Dane"],
        versus_id="great_dane_vs_cane_corso",
        grooming_note="Easy coat, hard everything else: drool towels by the door and nail trims on a 175-pound dog are real chores.",
        exercise_note="Moderate daily exercise — growing puppies must never be over-exercised. Adults enjoy walks and play, then the couch.",
        training_note="Gentle and eager but physically overwhelming if untrained. Leash manners from puppyhood are survival skills.",
    ),
    _dog_entry(
        "cane_corso", "Cane Corso", "Cane Corso",
        "Italy", "Working", "Large",
        "90-120 lb", "23.5-27.5 inches", "9-12 years", "Short, dense coat",
        "$1,500-$3,500 from a breeder",
        "The Cane Corso is an ancient Roman war dog reborn as a modern guardian — powerful, devoted, and absolutely not a starter dog.",
        "Descended from Roman molosser war dogs, the Corso guarded farms and estates in southern Italy for centuries. Near extinction by the 1970s, it was rebuilt into today's muscular, loyal guardian.",
        "Roman legions used massive molosser dogs in war; their descendants settled in Italy as farm guardians and hunters of wild boar. The breed nearly vanished in the 20th century before Italian enthusiasts revived it in the 1970s-80s.",
        ["Powerful", "Loyal", "Confident", "Protective"],
        ["Hip dysplasia — screen parents", "Bloat", "Cherry eye", "Epilepsy and cardiac issues in some lines"],
        "experienced large-guardian owners with property, structure, and time for serious socialization.",
        "A 110-pound guardian breed with strong instincts: early, extensive socialization and training are not optional, and local breed rules must be checked first.",
        {"energy": 4, "shedding": 3, "trainability": 3, "kids": 3, "strangers": 2, "barking": 3, "drooling": 5, "prey_drive": 3, "apartment": 2, "first_time": 2},
        ["Cane Corso"],
        versus_id="great_dane_vs_cane_corso",
        grooming_note="Weekly brushing; drooling is significant. Short coat, serious dog — equipment and handling must match the strength.",
        exercise_note="1-1.5 hours daily including training. Corsos need a job-like routine or they invent one.",
        training_note="Intelligent and dominant-leaning: fair, firm, consistent training from an experienced handler is essential.",
    ),
    _dog_entry(
        "bernese_mountain_dog", "Bernese Mountain Dog", "Bernese",
        "Bernese Oberland, Switzerland", "Working", "Large",
        "70-115 lb", "23-27.5 inches", "7-10 years", "Long, silky double coat",
        "$1,200-$2,800 from a breeder",
        "Swiss farm dogs with teddy-bear hearts — the Bernese Mountain Dog loves its people more than anything, including cool weather.",
        "Built to pull carts and guard Swiss farms in the Alps, the Bernese became one of the world's most beloved gentle giants — with a tragically short lifespan owners must face honestly.",
        "Descended from Roman mastiff-type dogs crossed with Swiss farm dogs in the Bernese Oberland, Berners pulled milk carts, guarded farms, and worked cattle. The breed nearly disappeared before Swiss farmers revived it in the early 1900s.",
        ["Gentle", "Good-natured", "Loyal", "Calm"],
        ["Cancer — histiocytic sarcoma makes Berners one of the highest-risk breeds", "Hip and elbow dysplasia", "Bloat", "Degenerative myelopathy in some lines"],
        "families with space in cooler climates who understand the breed's short lifespan and will cherish every year.",
        "Expect 7-10 years, heavy shedding, and a dog that wants to be with you constantly. Research longevity-focused breeders — years of companionship are at stake.",
        {"energy": 3, "shedding": 5, "trainability": 4, "kids": 5, "strangers": 3, "barking": 2, "drooling": 3, "prey_drive": 2, "apartment": 2, "first_time": 3},
        ["Bernese Mountain Dog"],
        grooming_note="Brush several times weekly; the long coat mats behind ears and legs. Berners overheat easily — summer management matters.",
        exercise_note="About an hour daily plus companionship. Berners prefer being with you to marathon exercise.",
        training_note="Eager and gentle, generally easy to train — but sensitive. Harsh methods damage trust quickly.",
    ),
    _dog_entry(
        "american_cocker_spaniel", "American Cocker Spaniel", "Cocker Spaniel",
        "United States", "Sporting", "Medium",
        "20-30 lb", "13.5-15.5 inches", "12-15 years", "Long, silky coat with heavy feathering",
        "$800-$2,000 from a breeder",
        "America's smallest sporting dog — a merry bird-hunter whose flowing ears and coat need as much care as its happy heart.",
        "Developed in America from English Cocker Spaniels to hunt woodcock, the Cocker became a beloved family dog famous for its merry temperament and glamorous coat.",
        "Spaniels arrived with English settlers; American breeders refined a smaller spaniel specializing in woodcock (hence 'Cocker'). Separate from the English Cocker by the 1930s, the American Cocker became one of the most popular U.S. breeds.",
        ["Merry", "Gentle", "Playful", "Affectionate"],
        ["Chronic ear infections — the breed's #1 issue, long ears trap moisture", "Progressive retinal atrophy (eye)", "Patellar luxation", "Hip dysplasia"],
        "families wanting a merry, medium-small sporting companion who will maintain ears and coat.",
        "Those beautiful ears are infection magnets, and the coat mats fast. Weekly ear checks and coat care are lifelong commitments, not show-ring extras.",
        {"energy": 4, "shedding": 3, "trainability": 4, "kids": 4, "strangers": 4, "barking": 4, "drooling": 2, "prey_drive": 3, "apartment": 4, "first_time": 4},
        ["American Cocker Spaniel"],
        versus_id="cocker_spaniel_vs_cavalier",
        grooming_note="Brush and comb the feathering several times weekly; professional trimming every 6-8 weeks. Clean ears weekly.",
        exercise_note="45-60 minutes daily. Cockers are sturdy little sporting dogs who love walks, games, and swimming.",
        training_note="Eager and sensitive. Positive training works beautifully; Cockers shut down under harsh correction.",
    ),
    _dog_entry(
        "chihuahua", "Chihuahua", "Chihuahua",
        "Chihuahua, Mexico", "Toy", "Small",
        "Up to 6 lb", "5-8 inches", "14-16 years", "Smooth or long coat",
        "$500-$1,500 from a breeder",
        "The world's smallest dog breed — with the confidence of a dog ten times its size and a lifespan to match its fame.",
        "Descended from ancient Techichi dogs of Mexico, the Chihuahua is a tiny, long-lived, big-hearted companion whose fragility and fierceness both demand respect.",
        "Archaeological evidence shows small dogs kept by the Toltec civilization in Mexico over a thousand years ago. Rediscovered in the state of Chihuahua in the 1800s, the breed became the world's smallest recognized dog breed.",
        ["Loyal", "Alert", "Confident", "Spunky"],
        ["Patellar luxation (kneecaps)", "Hypoglycemia in puppies", "Heart murmurs / mitral valve disease", "Dental disease — tiny mouth, full set of teeth"],
        "owners who want a portable, long-lived companion and will protect a fragile tiny dog from rough handling.",
        "Chihuahuas are easily injured by falls, roughhousing, and being stepped on. Small children must be taught gentle handling — or wait for a sturdier breed.",
        {"energy": 3, "shedding": 2, "trainability": 3, "kids": 2, "strangers": 2, "barking": 5, "drooling": 1, "prey_drive": 2, "apartment": 5, "first_time": 3},
        ["Chihuahua"],
        versus_id="chihuahua_vs_pomeranian",
        grooming_note="Minimal grooming; warmth matters more. Tiny dogs chill fast — sweaters in cold weather are functional, not fashion.",
        exercise_note="20-30 minutes daily. Indoor play counts a lot for a 4-pound athlete.",
        training_note="Train like a big dog: same rules, same respect. Spoiled Chihuahuas become fearful, snappy adults.",
    ),
    _dog_entry(
        "pug", "Pug", "Pug",
        "China", "Toy", "Small",
        "14-18 lb", "10-13 inches", "13-15 years", "Short, smooth double coat",
        "$1,000-$3,000 from a breeder",
        "Ancient Chinese emperors treasured Pugs — and modern owners understand why: no dog works harder at being adorable.",
        "Bred as a royal companion in China, the Pug is a sturdy little comedian built for laps and laughs. Its flat face brings breathing and heat caveats every buyer must understand.",
        "Pugs were pampered in Chinese imperial courts for centuries, guarding palaces and warming emperors' laps. Dutch traders brought them to Europe in the 1500s-1600s, where they became beloved by royalty across the continent.",
        ["Charming", "Playful", "Sturdy", "Affectionate"],
        ["Brachycephalic airway syndrome — breathing and heat risk", "Pug dog encephalitis (PDE)", "Hip dysplasia", "Eye ulcers and obesity"],
        "apartment owners and families wanting a sturdy, comical, low-exercise shadow dog.",
        "Pugs cannot tolerate heat or hard exercise, snore heroically, and shed constantly despite the short coat. Choose breeders who health-test for breathing and PDE.",
        {"energy": 2, "shedding": 4, "trainability": 3, "kids": 5, "strangers": 5, "barking": 2, "drooling": 3, "prey_drive": 1, "apartment": 5, "first_time": 4},
        ["Pug"],
        versus_id="pug_vs_french_bulldog",
        grooming_note="Weekly brushing (they shed a shocking amount), fold cleaning, and constant weight control.",
        exercise_note="30-45 minutes of gentle daily activity in cool hours. Never vigorous exercise in heat.",
        training_note="Food-motivated and eager, but with a clown's attention span. Keep lessons short, fun, and tasty.",
    ),
    _dog_entry(
        "pomeranian", "Pomeranian", "Pomeranian",
        "Pomerania (Germany/Poland)", "Toy", "Small",
        "3-7 lb", "6-7 inches", "12-16 years", "Thick double coat with lion-like mane",
        "$1,000-$3,000 from a breeder",
        "Queen Victoria downsized the Pomeranian from a 30-pound sled dog to a 5-pound lapdog — and created a global superstar.",
        "Once a medium-sized herding and sled dog from Pomerania, the Pom was bred miniaturized in England into today's tiny, fox-faced dynamo with a giant-dog attitude.",
        "Named for Pomerania on the Baltic coast, larger Spitz-type Pomeranians worked as herders and sled dogs. Queen Victoria fell for the breed in the 1880s and promoted smaller dogs, shrinking the Pom to its modern toy size within decades.",
        ["Lively", "Alert", "Confident", "Affectionate"],
        ["Patellar luxation", "Tracheal collapse — sensitive throat, use a harness not a collar", "Alopecia X (coat loss)", "Dental disease"],
        "owners wanting a tiny, lively, long-lived companion who will train and protect a fragile small dog.",
        "Poms are barky, fragile, and prone to believing they rule the house. Early training and careful handling with children are essential.",
        {"energy": 3, "shedding": 4, "trainability": 3, "kids": 3, "strangers": 3, "barking": 5, "drooling": 1, "prey_drive": 2, "apartment": 5, "first_time": 4},
        ["Pomeranian"],
        versus_id="chihuahua_vs_pomeranian",
        grooming_note="Brush the double coat 2-3 times weekly; never shave it. Harnesses protect the delicate trachea on walks.",
        exercise_note="30 minutes daily of walks and play. Small body, real stamina — Poms enjoy being active.",
        training_note="Smart and stubborn. Positive training from puppyhood prevents the yappy, reactive adult stereotype.",
    ),
    _dog_entry(
        "alaskan_malamute", "Alaskan Malamute", "Alaskan Malamute",
        "Alaska, United States", "Working", "Large",
        "75-100 lb", "23-25 inches", "10-14 years", "Thick, woolly double coat",
        "$1,000-$2,500 from a breeder",
        "The Malamute is freight-hauling royalty of the Arctic — bigger, stronger, and more independent than its Husky cousin.",
        "The Mahlemut people's heavyweight sled dog, bred to haul enormous loads across Alaska. A powerful, dignified, cat-loving giant that needs cold weather, space, and a job.",
        "Developed by the Mahlemut Inuit of western Alaska over centuries, Malamutes hauled heavy sleds across brutal terrain. Their size and strength made them freight dogs first — built for power, not racing speed.",
        ["Powerful", "Dignified", "Friendly", "Independent"],
        ["Hip dysplasia", "Polyneuropathy", "Chondrodysplasia (dwarfism in some lines)", "Bloat and hypothyroidism"],
        "experienced cold-climate owners with space who want a powerful working companion and outdoor lifestyle.",
        "Malamutes dig craters, howl, escape, overheat in warm climates, and can be dog-selective. This breed needs fencing, work, and honesty about climate.",
        {"energy": 5, "shedding": 5, "trainability": 2, "kids": 4, "strangers": 4, "barking": 2, "drooling": 2, "prey_drive": 5, "apartment": 1, "first_time": 1},
        ["Alaskan Malamute"],
        versus_id="siberian_husky_vs_alaskan_malamute",
        grooming_note="Blow-out season is a blizzard of fur. Never shave the double coat; brush constantly in spring and fall.",
        exercise_note="1.5-2 hours daily including weight-pulling, hiking, or sled work. Malamutes are built to haul.",
        training_note="Intelligent but not obedient for obedience's sake. Management, exercise, and mutual respect outperform drilling.",
    ),
    _dog_entry(
        "belgian_malinois", "Belgian Malinois", "Belgian Malinois",
        "Belgium", "Herding", "Large",
        "40-80 lb", "22-26 inches", "12-14 years", "Short, dense double coat",
        "$1,000-$2,500 from a breeder",
        "The Malinois is the special-forces dog of the dog world — military, police, and sport champions share one trait: they never, ever turn off.",
        "Belgium's shepherd became the world's elite working dog: explosive speed, fearless drive, and intelligence that demands a professional-level outlet every single day.",
        "Developed near Mechelen, Belgium in the late 1800s from local shepherds, the Malinois became a premier police and military dog worldwide, prized for its speed, drive, and responsiveness under expert handlers.",
        ["Intense", "Fearless", "Intelligent", "Driven"],
        ["Hip and elbow dysplasia", "Eye disorders including cataracts", "Hypothyroidism", "Overheating and injuries from intensity itself"],
        "professional-level owners, sport competitors, and working-dog handlers — realistically, very few pet homes.",
        "A pet-home Malinois without a job is one of the most common rehoming stories in dogs. Be brutally honest about your time before considering this breed.",
        {"energy": 5, "shedding": 4, "trainability": 5, "kids": 3, "strangers": 2, "barking": 4, "drooling": 2, "prey_drive": 5, "apartment": 2, "first_time": 1},
        ["Belgian Malinois"],
        versus_id="german_shepherd_vs_belgian_malinois",
        grooming_note="Weekly brushing; heavy seasonal shedding. The dog's intensity, not its coat, is the grooming-equivalent workload.",
        exercise_note="2+ hours daily of structured physical and mental work. Walks are warm-ups, not exercise, for a Malinois.",
        training_note="World-class trainability under expert, consistent handling — and a liability without it.",
    ),
    _dog_entry(
        "american_pit_bull_terrier", "American Pit Bull Terrier", "Pit Bull",
        "United States (from England)", "Terrier", "Medium",
        "30-60 lb", "17-21 inches", "12-14 years", "Short, glossy coat",
        "$500-$2,000 from a breeder (adoption often far less)",
        "The Pit Bull's defining trait is not aggression — it is an almost comical devotion to its people, plus a very strong opinion about squirrels.",
        "Built in America from English bull-and-terrier crosses, the APBT is a muscular, athletic, people-loving terrier whose reputation says more about humans than about the dogs themselves.",
        "19th-century breeders in America refined bull-and-terrier crosses into a balanced, athletic dog prized for gameness and devotion. Today's APBT is primarily a companion and athlete — with notable dog-to-dog selectivity in some individuals.",
        ["Affectionate", "Athletic", "Confident", "Loyal"],
        ["Hip dysplasia", "Allergies and skin disease", "Heart disease (aortic stenosis)", "Cataracts"],
        "committed owners who will train, socialize, manage dog interactions responsibly, and check local regulations first.",
        "Breed-specific laws and insurance restrictions exist in many places — check yours before falling in love. Also plan for strong-dog training and responsible management around unfamiliar dogs.",
        {"energy": 4, "shedding": 2, "trainability": 4, "kids": 5, "strangers": 3, "barking": 3, "drooling": 2, "prey_drive": 4, "apartment": 3, "first_time": 3},
        ["American Pit Bull Terrier"],
        grooming_note="Minimal coat care. Weekly brushing, nail trims, and skin checks (this breed shows allergies on the skin first).",
        exercise_note="1-1.5 hours daily. Athletic and people-focused: fetch, tug, training games, and swimming suit them well.",
        training_note="Eager to please people, strong-willed with other dogs. Positive training plus lifelong responsible management is the formula.",
    ),
    _dog_entry(
        "pembroke_welsh_corgi", "Pembroke Welsh Corgi", "Corgi",
        "Pembrokeshire, Wales", "Herding", "Medium",
        "22-28 lb", "10-12 inches", "12-15 years", "Medium-length double coat",
        "$1,000-$2,500 from a breeder",
        "Queen Elizabeth II owned more than 30 Corgis — and every one of them herded something, usually people.",
        "Wales' cattle-herding dwarf dog: a big herding brain on short legs, famous for splooting, smiling, shedding like a husky, and herding heels.",
        "Pembroke Corgis herded cattle in Wales for centuries, ducking under kicks and nipping heels to move stock. Flemish weavers brought the ancestors in the 1100s; today the breed's royal fame and internet sploot fame compete.",
        ["Intelligent", "Affectionate", "Bold", "Athletic"],
        ["Degenerative myelopathy (DM) — testable, ask breeders for DM status", "Hip dysplasia", "Progressive retinal atrophy", "Obesity — a fat Corgi is a disabled Corgi"],
        "active families who love herding personality, short legs, and will manage shedding and weight seriously.",
        "Corgis shed enormously, bark readily, and herd by nipping. That famous sploot means a long back: weight control protects the spine.",
        {"energy": 4, "shedding": 5, "trainability": 4, "kids": 4, "strangers": 3, "barking": 5, "drooling": 1, "prey_drive": 3, "apartment": 3, "first_time": 3},
        ["Pembroke Welsh Corgi"],
        grooming_note="Brush 2-3 times weekly; blow-out seasons produce a second Corgi in fur. Keep the waistline visible.",
        exercise_note="1-1.5 hours daily. Small legs, serious engine: Corgis hike, swim, and play with big-dog enthusiasm.",
        training_note="Smart, opinionated herding brain. Consistent, fun training channels the heel-nipping instinct.",
    ),
    _dog_entry(
        "samoyed", "Samoyed", "Samoyed",
        "Siberia, Russia", "Working", "Large",
        "35-65 lb", "19-23.5 inches", "12-14 years", "Thick, fluffy double coat",
        "$1,500-$3,000 from a breeder",
        "The Samoyed smile is real — Sammy dogs literally smile to regulate their breathing in the Arctic. It just happens to melt human hearts.",
        "Siberia's sled and reindeer-herding dog, kept inside tents by the Samoyed people for warmth and companionship. A smiling, shedding, people-obsessed cloud of a dog.",
        "Developed by the Samoyedic peoples of Siberia for sledding, herding reindeer, and warming families in their tents, Samoyeds are ancient dogs selected for gentleness, endurance, and that famous upturned mouth.",
        ["Gentle", "Friendly", "Playful", "Smiling"],
        ["Hip dysplasia", "Diabetes mellitus", "Progressive retinal atrophy", "Hereditary glomerulopathy (kidney disease)"],
        "families in cooler climates who want a friendly, active, always-underfoot companion and can handle fur.",
        "Samoyeds shed clouds, howl cheerfully, and demand constant companionship. Warm climates are a welfare consideration, not just a preference.",
        {"energy": 4, "shedding": 5, "trainability": 3, "kids": 5, "strangers": 5, "barking": 4, "drooling": 2, "prey_drive": 3, "apartment": 2, "first_time": 3},
        ["Samoyed"],
        grooming_note="Brush several times weekly; full coat blow-outs twice a year are industrial events. Never shave the double coat.",
        exercise_note="1-1.5 hours daily. Sammies love hiking, snow play, and being included in everything.",
        training_note="Friendly but independent. Positive training and management (recall work, fencing) suit this ancient sled dog.",
    ),
    _dog_entry(
        "basset_hound", "Basset Hound", "Basset Hound",
        "France", "Hound", "Large",
        "40-80 lb", "11-15 inches", "12-13 years", "Short, smooth, dense coat",
        "$800-$1,800 from a breeder",
        "The Basset Hound has the best nose in dogdom, the saddest eyes — and a bay that can be heard half a mile away.",
        "France's low-and-slow scent hound, bred for hunters on foot. Mellow, droopy, and comically stubborn, with ears long enough to sweep the floor.",
        "Developed in France from dwarfed versions of Norman hounds, Bassets were bred low so hunters on foot could follow the pack. Their scenting ability ranks among the very best of all breeds.",
        ["Mellow", "Good-natured", "Stubborn", "Gentle"],
        ["Bloat", "Ear infections — long ears, constant moisture", "Hip and elbow dysplasia", "Disc disease and glaucoma"],
        "patient owners who accept baying, drool, and a nose-first philosophy of life.",
        "Bassets drool rivers, bay at sirens, and obey scent before instructions. Apartments with thin walls and off-leash hopes need serious reconsideration.",
        {"energy": 2, "shedding": 4, "trainability": 2, "kids": 5, "strangers": 5, "barking": 5, "drooling": 5, "prey_drive": 4, "apartment": 3, "first_time": 3},
        ["Basset Hound"],
        grooming_note="Weekly ear cleaning is essential medical care, not cosmetics. Brush weekly; expect drool on walls and ceilings.",
        exercise_note="45-60 minutes daily including sniff walks. Bassets are scent athletes at walking pace.",
        training_note="Motivate with food and scent games. Basset 'stubbornness' is really a hound brain following priorities you did not set.",
    ),
    _dog_entry(
        "jack_russell_terrier", "Jack Russell Terrier", "Jack Russell",
        "Devon, England", "Terrier", "Small",
        "12-18 lb", "10-15 inches", "12-16 years", "Short, rough, or broken coat",
        "$800-$1,800 from a breeder",
        "Bred to bolt foxes from earths, the Jack Russell is a big dog's brain and energy in a 15-pound package with zero off switch.",
        "Reverend John Russell's fox-working terrier: fearless, athletic, and intensely busy. A brilliant little dog for active owners — and a tornado for sedentary ones.",
        "In the early 1800s, Reverend John 'Jack' Russell of Devon developed white terriers to work alongside foxhounds: fast enough to keep up, brave enough to bolt foxes from underground dens.",
        ["Fearless", "Energetic", "Intelligent", "Busy"],
        ["Primary lens luxation — eye emergency risk", "Legg-Calve-Perthes disease (hip)", "Congenital deafness in white dogs", "Patellar luxation"],
        "very active owners who will train, exercise, and give this terrier real work and play daily.",
        "Under-exercised Jack Russells dig, bark, chew, and escape with professional skill. This is a working terrier, not a calm lapdog.",
        {"energy": 5, "shedding": 3, "trainability": 3, "kids": 3, "strangers": 3, "barking": 5, "drooling": 1, "prey_drive": 5, "apartment": 3, "first_time": 2},
        ["Jack Russell Terrier"],
        grooming_note="Easy coat care; the workload is exercise and training, not grooming. Keep nails short for a digging athlete.",
        exercise_note="1-1.5 hours daily minimum. Jack Russells were built for a full day's hunting — act accordingly.",
        training_note="Brilliant and willful. Short, exciting training sessions with rewards; boring repetition is ignored.",
    ),
]

_DOGS_BY_ID: Dict[str, Dict[str, Any]] = {d["id"]: d for d in CURATED_DOGS}

# Rotate the four proven @FactsaboutCatsVideos title formulas across breeds
# without an explicit flagship title (Labrador/German Shepherd/Golden/Frenchie above).
_EXPLICIT_TITLE_IDS = {"labrador_retriever", "german_shepherd", "golden_retriever", "french_bulldog"}
_TITLE_FORMULAS = [
    "{short} 101 - Learn EVERYTHING About Them!",
    "Must Watch BEFORE Getting {article} {upper} | {short} 101",
    "{upper} 101 - EVERYTHING You NEED To Know! | Dog Breeds 101",
    "WATCH THIS If You Want {article} {upper} PUPPY! (Full Guide)",
]
for _idx, _breed in enumerate(CURATED_DOGS):
    if _breed["id"] not in _EXPLICIT_TITLE_IDS:
        _upper = _breed["short_name"].upper()
        _article = "an" if _upper[:1] in {"A", "E", "I", "O", "U"} else "a"
        _breed["title_long"] = _TITLE_FORMULAS[_idx % len(_TITLE_FORMULAS)].format(
            short=_breed["short_name"], upper=_upper, article=_article
        )


# Versus formula (cat-channel winner #5: "Maine Coon Cat Vs Normal Cat")
COMPARISONS: List[Dict[str, Any]] = [
    {"id": "labrador_vs_golden", "a": "labrador_retriever", "b": "golden_retriever",
     "title_long": "Labrador Vs Golden Retriever - How To Tell Them Apart",
     "hook_fact": "America's two favorite family dogs look alike, act alike — and differ in exactly the ways that matter at 2 a.m. with a muddy puppy."},
    {"id": "german_shepherd_vs_belgian_malinois", "a": "german_shepherd", "b": "belgian_malinois",
     "title_long": "German Shepherd Vs Belgian Malinois - Not Even Close?",
     "hook_fact": "Both dogs guard nations. Only one of them belongs in a normal living room."},
    {"id": "french_bulldog_vs_english_bulldog", "a": "french_bulldog", "b": "english_bulldog",
     "title_long": "French Bulldog Vs English Bulldog - Which Is Better?",
     "hook_fact": "Two flat-faced comedians, two very different vet bills."},
    {"id": "siberian_husky_vs_alaskan_malamute", "a": "siberian_husky", "b": "alaskan_malamute",
     "title_long": "Siberian Husky Vs Alaskan Malamute - What's The Difference?",
     "hook_fact": "They look like cousins. One is a marathon runner, the other is a freight truck."},
    {"id": "border_collie_vs_australian_shepherd", "a": "border_collie", "b": "australian_shepherd",
     "title_long": "Border Collie Vs Australian Shepherd - Genius Vs Versatile",
     "hook_fact": "The world's smartest herding dog meets America's ranch multitasker."},
    {"id": "pug_vs_french_bulldog", "a": "pug", "b": "french_bulldog",
     "title_long": "Pug Vs French Bulldog - Which Apartment Dog Wins?",
     "hook_fact": "Two snoring apartment clowns. One bill at the vet tells the real story."},
    {"id": "great_dane_vs_cane_corso", "a": "great_dane", "b": "cane_corso",
     "title_long": "Great Dane Vs Cane Corso - Gentle Giant Vs Roman Guardian",
     "hook_fact": "Both outweigh their owners. Only one of them is bred to fight boar."},
    {"id": "rottweiler_vs_doberman", "a": "rottweiler", "b": "doberman_pinscher",
     "title_long": "Rottweiler Vs Doberman - Which Guardian Is Better?",
     "hook_fact": "The tank versus the athlete: two legendary guardians, two very different daily lives."},
    {"id": "chihuahua_vs_pomeranian", "a": "chihuahua", "b": "pomeranian",
     "title_long": "Chihuahua Vs Pomeranian - Tiny Dog, Huge Attitude?",
     "hook_fact": "Five pounds each. Zero humility between them."},
    {"id": "cocker_spaniel_vs_cavalier", "a": "american_cocker_spaniel", "b": "cavalier_king_charles_spaniel",
     "title_long": "Cocker Spaniel Vs Cavalier - Sweetest Small Spaniel?",
     "hook_fact": "Two silky-eared sweethearts with completely different health and grooming realities."},
]

# Reserve breeds for Tier-3 infinite discovery (name, Wikipedia title).
_RESERVE_DOG_SEEDS: List[Dict[str, str]] = [
    {"name": "Dalmatian", "wiki": "Dalmatian dog"},
    {"name": "Samoyed Reserve", "wiki": "Samoyed dog"},
    {"name": "Akita", "wiki": "Akita (dog)"},
    {"name": "Shiba Inu", "wiki": "Shiba Inu"},
    {"name": "Bull Terrier", "wiki": "Bull Terrier"},
    {"name": "Staffordshire Bull Terrier", "wiki": "Staffordshire Bull Terrier"},
    {"name": "Irish Setter", "wiki": "Irish Setter"},
    {"name": "English Setter", "wiki": "English Setter"},
    {"name": "Weimaraner", "wiki": "Weimaraner"},
    {"name": "Vizsla", "wiki": "Vizsla"},
    {"name": "Rhodesian Ridgeback", "wiki": "Rhodesian Ridgeback"},
    {"name": "Basenji", "wiki": "Basenji"},
    {"name": "Whippet", "wiki": "Whippet"},
    {"name": "Greyhound", "wiki": "Greyhound"},
    {"name": "Italian Greyhound", "wiki": "Italian Greyhound"},
    {"name": "Maltese", "wiki": "Maltese dog"},
    {"name": "Bichon Frise", "wiki": "Bichon Frise"},
    {"name": "Havanese", "wiki": "Havanese dog"},
    {"name": "Tibetan Mastiff", "wiki": "Tibetan Mastiff"},
    {"name": "Leonberger", "wiki": "Leonberger"},
    {"name": "Newfoundland", "wiki": "Newfoundland dog"},
    {"name": "Saint Bernard", "wiki": "Saint Bernard (dog)"},
    {"name": "Bloodhound", "wiki": "Bloodhound"},
    {"name": "Norwegian Elkhound", "wiki": "Norwegian Elkhound"},
    {"name": "Keeshond", "wiki": "Keeshond"},
    {"name": "Finnish Spitz", "wiki": "Finnish Spitz"},
    {"name": "Cardigan Welsh Corgi", "wiki": "Cardigan Welsh Corgi"},
    {"name": "Soft Coated Wheaten Terrier", "wiki": "Soft Coated Wheaten Terrier"},
    {"name": "West Highland White Terrier", "wiki": "West Highland White Terrier"},
    {"name": "Yorkshire Terrier", "wiki": "Yorkshire Terrier"},
    {"name": "Miniature Schnauzer", "wiki": "Miniature Schnauzer"},
    {"name": "Giant Schnauzer", "wiki": "Giant Schnauzer"},
    {"name": "Airedale Terrier", "wiki": "Airedale Terrier"},
    {"name": "English Springer Spaniel", "wiki": "English Springer Spaniel"},
    {"name": "Brittany Dog", "wiki": "Brittany dog"},
    {"name": "German Shorthaired Pointer", "wiki": "German Shorthaired Pointer"},
    {"name": "Chesapeake Bay Retriever", "wiki": "Chesapeake Bay Retriever"},
    {"name": "Curly-Coated Retriever", "wiki": "Curly-coated Retriever"},
    {"name": "Flat-Coated Retriever", "wiki": "Flat-coated Retriever"},
    {"name": "Nova Scotia Duck Tolling Retriever", "wiki": "Nova Scotia Duck Tolling Retriever"},
]


def _http_get_json(url: str, timeout: int = 12) -> Optional[Any]:
    try:
        req = urllib.request.Request(url, headers={"User-Agent": _UA})
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            return json.loads(resp.read().decode("utf-8"))
    except Exception:
        return None


def _wiki_dog_summary(title_or_query: str) -> Optional[Dict[str, Any]]:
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


def _wiki_discover_new_dog(used_names: set[str]) -> Optional[Dict[str, str]]:
    cats = [
        "Category:Dog_breeds",
        "Category:FCI breeds",
        "Category:AKC breeds",
        "Category:Terriers",
        "Category:Retrievers",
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
            summ = _wiki_dog_summary(title)
            if not summ or len(summ.get("extract", "")) < 140:
                continue
            return {
                "name": title,
                "wiki": title,
                "extract": summ["extract"],
                "description": summ.get("description") or "Dog breed",
            }
    return None


def _build_dog_from_seed(seed: Dict[str, str], extract_text: str = "") -> Dict[str, Any]:
    """Tier-2/3 fallback dossier from a Wikipedia seed (honest generic fields)."""
    wiki_t = seed.get("wiki") or seed["name"]
    name = seed["name"].replace(" Reserve", "").strip()
    slug = re.sub(r"[^a-z0-9]+", "_", name.lower()).strip("_")
    summary = extract_text or seed.get("extract") or ""
    sentences = [s.strip() for s in re.split(r"(?<=[.!?])\s+", summary) if len(s.strip()) > 20]
    s1 = sentences[0] if sentences else f"The {name} is a recognized dog breed with a documented history and devoted owners."
    s2 = sentences[1] if len(sentences) > 1 else f"Owners prize the {name} for its distinctive appearance, temperament, and suitability as a companion and working dog."
    desc = (seed.get("description") or "").strip()
    return _dog_entry(
        f"dog_{slug}",
        name.title(),
        name.title(),
        desc or "See breed history",
        "Dog breed",
        "Medium",
        "Varies by individual",
        "Varies by individual",
        "Typically 10-14 years",
        "Varies by breed standard",
        "Varies — research reputable breeders",
        s1,
        f"{s1} {s2}",
        s2,
        ["Distinctive", "Loyal companion"],
        ["Ask the breeder for breed-specific health screening results for both parents"],
        "owners who research the breed standard and health testing carefully.",
        "Always verify size, energy, grooming, and breed-specific health screening before committing — every breed is a 10-plus-year decision.",
        {"energy": 3, "shedding": 3, "trainability": 3, "kids": 3, "strangers": 3, "barking": 3, "drooling": 2, "prey_drive": 3, "apartment": 3, "first_time": 3},
        [wiki_t],
        title_long=f"{name.title()} 101 - Watch This BEFORE Getting a {name.title()}",
    )


def _synthesize_infinite_dog(published_ids: set[str]) -> Dict[str, Any]:
    """
    3-Tier Infinite Dog Breed Discovery:
      Tier 1: AI (Gemini/Groq) + Wikipedia verification
      Tier 2: Pure Wikipedia Category Auto-Discovery
      Tier 3: Curated reserve pool
    """
    used_names = {_norm_key(d["name"]) for d in CURATED_DOGS}
    for pid in published_ids:
        raw = pid.split(":", 1)[-1]
        used_names.add(_norm_key(raw.replace("_", " ")))

    avoid_list = ", ".join(sorted(list(used_names))[:45])
    prompt = (
        "Select ONE real, recognized dog breed NOT in this used list: "
        f"[{avoid_list}]. Return strict JSON ONLY (no markdown) with keys: "
        '{"name":"Breed Name","wiki":"Exact English Wikipedia article title",'
        '"origin":"Country/region of origin","group":"AKC group",'
        '"hook_fact":"1 dramatic verified sentence about this breed"}.'
    )
    ai_raw = _llm_generate(prompt)
    if ai_raw:
        try:
            m = re.search(r"\{.*\}", ai_raw, re.S)
            if m:
                obj = json.loads(m.group(0))
                bname = (obj.get("name") or "").strip()
                wiki_t = (obj.get("wiki") or bname).strip()
                if bname and _norm_key(bname) not in used_names and wiki_t:
                    summ = _wiki_dog_summary(wiki_t)
                    if summ and len(summ.get("extract", "")) > 140:
                        d = _build_dog_from_seed(
                            {"name": bname, "wiki": wiki_t, "description": obj.get("origin") or summ.get("description") or ""},
                            extract_text=summ["extract"],
                        )
                        if obj.get("hook_fact"):
                            d["hook_fact"] = str(obj["hook_fact"]).strip()
                        return _episode_for_breed(d)
        except Exception:
            pass

    seed = _wiki_discover_new_dog(used_names)
    if seed:
        return _episode_for_breed(_build_dog_from_seed(seed, extract_text=seed.get("extract", "")))

    for rseed in _RESERVE_DOG_SEEDS:
        nm = rseed["name"].replace(" Reserve", "")
        if _norm_key(nm) not in used_names and f"dog_{re.sub(r'[^a-z0-9]+', '_', nm.lower()).strip('_')}" not in published_ids:
            return _episode_for_breed(_build_dog_from_seed(rseed))
    # Last resort: first curated breed with a new episode suffix (never expected in practice)
    return _episode_for_breed(CURATED_DOGS[0])


def _episode_for_breed(breed: Dict[str, Any], kind: str = "breed_101", rival: Optional[Dict[str, Any]] = None,
                       episode_id: str = "", title_long: str = "") -> Dict[str, Any]:
    ep = dict(breed)
    ep["episode_kind"] = kind
    ep["episode_id"] = episode_id or breed["id"]
    ep["rival"] = rival
    if title_long:
        ep["title_long"] = title_long
    if kind == "versus" and rival:
        ep["name"] = f"{breed['short_name']} Vs {rival['short_name']}"
    return ep


def _episode_for_comparison(comp: Dict[str, Any]) -> Dict[str, Any]:
    a = _DOGS_BY_ID.get(comp["a"]) or _build_dog_from_seed({"name": comp["a"], "wiki": comp["a"]})
    b = _DOGS_BY_ID.get(comp["b"]) or _build_dog_from_seed({"name": comp["b"], "wiki": comp["b"]})
    ep = _episode_for_breed(a, kind="versus", rival=b, episode_id=comp["id"], title_long=comp["title_long"])
    ep["hook_fact"] = comp.get("hook_fact", ep["hook_fact"])
    return ep


def _launch_queue() -> List[Dict[str, Any]]:
    """Deterministic launch order: 3 Breed-101 videos, then 1 Versus, repeat."""
    queue: List[Dict[str, Any]] = []
    comp_i = 0
    for i, breed in enumerate(CURATED_DOGS):
        queue.append(_episode_for_breed(breed))
        if (i + 1) % 3 == 0 and comp_i < len(COMPARISONS):
            queue.append(_episode_for_comparison(COMPARISONS[comp_i]))
            comp_i += 1
    for comp in COMPARISONS[comp_i:]:
        queue.append(_episode_for_comparison(comp))
    return queue


def _published_longform_ids(mode: str = "longform") -> set[str]:
    published: set[str] = set()
    hist_path = os.path.join(BASE_DIR, "published_history.json")
    if os.path.exists(hist_path):
        try:
            with open(hist_path, "r", encoding="utf-8") as fh:
                h = json.load(fh)
            for item in h.get("longform", []):
                published.add(f"{mode}:{item}")
                published.add(str(item))
            for k in h.get("published_keys", []):
                published.add(str(k))
            for item in h.get("published_ids", []):
                published.add(str(item))
        except Exception:
            pass
    return published


def pick_next_dog(
    force_id: Optional[str] = None,
    mode: str = "longform",
    published_ids: Optional[set[str]] = None,
) -> Dict[str, Any]:
    """
    Pick the next unpublished dog episode in launch order.
    force_id accepts a breed id/name ("labrador_retriever", "Labrador Retriever")
    or a comparison id ("labrador_vs_golden").
    """
    if force_id:
        for comp in COMPARISONS:
            if comp["id"] == force_id or _norm_key(comp["id"]) == _norm_key(force_id):
                return _episode_for_comparison(comp)
        for breed in CURATED_DOGS:
            if breed["id"] == force_id or _norm_key(breed["name"]) == _norm_key(force_id) or _norm_key(breed["short_name"]) == _norm_key(force_id):
                return _episode_for_breed(breed)
        for seed in _RESERVE_DOG_SEEDS:
            if _norm_key(seed["name"].replace(" Reserve", "")) == _norm_key(force_id):
                return _episode_for_breed(_build_dog_from_seed(seed))
    published = set(published_ids) if published_ids is not None else _published_longform_ids(mode)
    for ep in _launch_queue():
        eid = ep["episode_id"]
        if f"{mode}:{eid}" not in published and eid not in published:
            return ep
    return _synthesize_infinite_dog(published)


def _clean_spoken(text: str) -> str:
    txt = re.sub(r"\[[^\]]*\]|\([^\)]*\)", "", text or "")
    txt = re.sub(r"\s+", " ", txt).strip()
    return txt


def _score_word(score: int) -> str:
    return {1: "very low", 2: "low", 3: "moderate", 4: "high", 5: "very high"}.get(int(score), "moderate")


def _breed_chapters(ep: Dict[str, Any]) -> List[Dict[str, Any]]:
    """12-chapter offline script for a single-breed 101 episode."""
    breed = ep
    rival = ep.get("rival")
    name = breed["name"]
    short = breed["short_name"]
    s = breed["scores"]
    traits = ", ".join(breed.get("traits") or [])
    health = "; ".join(breed.get("health_issues") or [])
    stats_line = "; ".join(breed.get("stats_dossier") or [])
    beats = breed["timeline_beats"]
    base = [
        (
            f"Stop. Before you fall for a single puppy photo, watch this. {breed['hook_fact']} "
            f"{breed['premise']} In the next chapter-by-chapter guide we cover the complete, honest truth about living with a {short}: "
            f"where the breed comes from, what it really looks like day to day, how it behaves at home, the health problems nobody puts on the brochure, "
            f"what it will actually cost you every year, and the mistakes new owners make most. {breed['hook_fact']}"
        ),
        (
            f"Every breed is an answer to a job, and the {name} was designed in {breed['origin']}. {breed['history']} "
            f"Understanding that original job explains almost everything you will live with: the energy level, the instincts, the intelligence, and the stubbornness are not personality flaws — they are the breed doing exactly what it was built to do. "
            f"When people buy the look without respecting the job, the dog still does the job — in your living room, at 3 a.m., at full volume."
        ),
        (
            f"Let us put real numbers on the dog in front of you. The {short} is a {breed['size_label'].lower()} {breed['group'].lower()} breed standing {breed['height']} and weighing {breed['weight']}. "
            f"The coat is {breed['coat'].lower()} — and coat type decides your grooming budget more than any other single fact. "
            f"Vital statistics to remember: {stats_line}. Lifespan is roughly {breed['lifespan']}, which means this decision covers a decade or more of your life. "
            f"Look at photos of puppies all you like, but buy the adult dog described by these numbers, because that is who will live in your home for the next ten-plus years."
        ),
        (
            f"So what is it actually like to live with? Owners describe the {short} as {traits}. {beats[2]['summary']} "
            f"Temperament scores tell the story in numbers: friendliness with children scores {s['kids']} out of 5, friendliness with strangers scores {s['strangers']} out of 5, and barking tendency scores {s['barking']} out of 5. "
            f"Those three numbers predict your daily life better than any breeder's adjective. A high-stranger-score dog greets the world like a friend; a low one needs careful socialization and management. "
            f"Neither is better — but they demand completely different owners."
        ),
        (
            f"Energy is where dream dogs become returned dogs, so be brutally honest here. Exercise need scores {s['energy']} out of 5 for the {short}. "
            f"{breed.get('exercise_note') or 'Daily exercise is non-negotiable for this breed.'} "
            f"Under-exercised dogs do not become calm — they become creative: chewing, digging, barking, and redecorating. "
            f"Prey drive scores {s['prey_drive']} out of 5, which tells you how seriously to take off-leash freedom around squirrels, cats, and small animals. "
            f"If your honest daily reality is a desk, traffic, and exhaustion, choose the dog your life can actually serve."
        ),
        (
            f"Training this breed is a partnership, not a battle. Trainability scores {s['trainability']} out of 5. {breed.get('training_note') or 'Early socialization and reward-based training make a dramatic difference.'} "
            f"Intelligent breeds learn good habits fast — and bad habits just as fast, from whichever lesson life teaches first. "
            f"Socialization in the first months, housetraining patience, leash manners, and a rock-solid recall built gradually in safe places will save you years of frustration. "
            f"Whatever the score, every dog benefits from a few minutes of training daily: it tires the brain, builds trust, and prevents the behaviors that send dogs to shelters."
        ),
        (
            f"Now the chapter too many buyers skip: health. A {short} typically lives {breed['lifespan']}. The honest health list is: {health}. "
            f"{breed['watch_out']} "
            f"Notice the pattern — most serious breed problems are hereditary, which means parent health testing is your best protection. "
            f"Ask any breeder for documented screening results for the parents, expect to pay for a well-tested puppy, and budget for pet insurance or a serious emergency fund. "
            f"Love is not a substitute for screening; it is the reason you insist on it."
        ),
        (
            f"Grooming sounds minor until it is your every-week reality. Shedding scores {s['shedding']} out of 5 and drooling scores {s['drooling']} out of 5 for the {short}. "
            f"{breed.get('grooming_note') or 'Regular grooming keeps the coat and skin healthy.'} "
            f"High-shedding coats mean fur on clothes, furniture, and food, forever. Low-shedding coats mean grooming bills and matting risks instead. "
            f"There is no zero-maintenance coat — there is only the maintenance you choose. Add nail trims, ear checks, and teeth care, and you have the true weekly routine."
        ),
        (
            f"Let us talk money without flinching. A well-bred {short} puppy typically costs {breed['puppy_price']}, and that is the smallest check you will write. "
            f"Realistic annual costs — food, vet care, insurance, training, grooming, and supplies — run {breed['annual_cost']}. "
            f"Giant and brachycephalic breeds sit at the expensive end; emergencies can exceed a year of normal costs in a single night. "
            f"Pet shops and bargain listings hide the lifetime cost inside a cute photo. The honest breeder or rescue conversation about money is a sign of professionalism, not rudeness."
        ),
        (
            f"Can this dog actually fit your home? Apartment suitability scores {s['apartment']} out of 5, and kids score {s['kids']} out of 5. {breed['best_for']} "
            f"Consider noise (barking {s['barking']}/5) for neighbors, size for stairs and cars, climate for coat and muzzle, and alone-time tolerance for your work schedule. "
            f"Apartment suitability is never just about square meters — it is exercise, noise, heat, and how the dog copes when you leave. "
            f"Match the dog to the life you live on your worst tired Tuesday, not your best vacation Sunday."
        ),
        (
            f"Here are the five mistakes new {short} owners make most. One: buying the look and ignoring the job the breed was built for. "
            f"Two: skipping socialization because the puppy is cute at ten weeks and assuming it will stay that way. "
            f"Three: under-exercising a high-energy dog and then punishing the predictable boredom behavior. "
            f"Four: choosing the cheapest puppy and skipping parent health testing — the savings evaporate at the first specialist visit. "
            f"Five: no training plan, no budget, no backup plan for travel, illness, or life changes. Avoid these five and you are already ahead of most owners."
        ),
        (
            f"Final verdict on the {short}. Get one if: {breed['best_for']} "
            f"Think twice if: {breed['watch_out']} "
            f"First-time owner score: {s['first_time']} out of 5. {beats[5]['summary']} "
            f"The right dog at the right time is a decade of loyalty, laughter, and muddy paw prints. The wrong match is heartbreak for you and a kennel for the dog. "
            f"So tell us in the comments — is the {short} your dream dog, or did this guide just save you from the wrong one? "
            f"Subscribe to {CHANNEL_NAME} for a new full Breed 101 guide every day, and tell us which breed we should cover next."
        ),
    ]
    if rival:
        base = _versus_chapters(ep, base)
    extra_threads = [
        f"Veterinarians repeat one sentence about the {short} more than any other: the best money in dog ownership is spent before the dog comes home — on health-tested parents, honest breeder questions, and a first-year budget that assumes surprises. Prevention is cheaper than treatment in every currency that matters.",
        f"Compare the {short} to any photograph from thirty years ago and the breed standard is remarkably stable — which is exactly why reading the standard matters. Height {breed['height']}, weight {breed['weight']}, lifespan {breed['lifespan']}: deviations from the standard are where health problems and exaggerations creep in.",
        f"Experienced owners of the {short} will tell you the same secret: the first year is the investment, the following years are the dividend. Housetraining, socialization, and manners taught early pay interest for a decade. Skipped lessons charge interest just as reliably.",
        f"Ask a room of {short} owners what surprised them most and the answers converge: how much time companionship takes, how clever the dog is at getting its own way, and how completely the breed rearranges daily routines. None of that is a reason not to buy — it is the reason to buy with open eyes.",
        f"Daily life with a {short} is built from small repetitions: feeding measured for that {breed['weight']} frame, exercise matched to a {s['energy']}/5 energy engine, grooming matched to a {s['shedding']}/5 shedding coat. Get the repetitions right and the breed's famous traits shine; neglect them and the same traits become complaints.",
        f"Rescue organizations see the {short} for predictable reasons — owners who bought the puppy photo without the adult reality. If your heart is set on this breed, adopting an adult lets you meet the finished dog: its energy, its manners, its health. There is no more honest preview than that.",
    ]
    return base, extra_threads


def _versus_chapters(ep: Dict[str, Any], breed_base: List[str]) -> List[str]:
    """Rewrite the 12 chapters as a head-to-head comparison when a rival exists."""
    a, b = ep, ep["rival"]
    sa, sb = a["scores"], b["scores"]
    def cmp_line(label: str, ka: Any, kb: Any) -> str:
        return f"{label}: the {a['short_name']} ({ka}) versus the {b['short_name']} ({kb})."
    return [
        (
            f"{a['short_name']} versus {b['short_name']}. Two breeds, thousands of arguments online, one honest answer: it depends on your life. {ep.get('hook_fact', '')} "
            f"{a['premise']} Meanwhile, the {b['short_name']}: {b['premise']} "
            f"In this head-to-head guide we compare origins, size, temperament, energy, training, health, grooming, cost, and apartment life — chapter by chapter, with a clear winner in each round and an overall verdict at the end."
        ),
        (
            f"Round one: origins. The {a['short_name']} comes from {a['origin']}. {a['history']} "
            f"The {b['short_name']} comes from {b['origin']}. {b['history']} "
            f"Origins are not trivia — they predict instincts. A breed built for one job will keep offering to do that job in your home, whether or not you ordered it."
        ),
        (
            f"Round two: size and appearance. {cmp_line('Height', a['height'], b['height'])} {cmp_line('Weight', a['weight'], b['weight'])} "
            f"Lifespan: {a['lifespan']} versus {b['lifespan']}. Coat: the {a['short_name']} wears a {a['coat'].lower()}; the {b['short_name']} wears a {b['coat'].lower()}. "
            f"Size decides food bills, car space, vet drug doses, and whether your sofa survives. Always compare the adult numbers — puppies are temporary, 100-pound decisions are not."
        ),
        (
            f"Round three: temperament. The {a['short_name']} is known as {', '.join(a['traits'])}. The {b['short_name']} is known as {', '.join(b['traits'])}. "
            f"{cmp_line('Good with children, out of 5', sa['kids'], sb['kids'])} {cmp_line('Friendly with strangers, out of 5', sa['strangers'], sb['strangers'])} {cmp_line('Barking tendency, out of 5', sa['barking'], sb['barking'])}. "
            f"This round decides your daily peace. The friendlier breed is easier for visitors and vets; the more reserved breed often bonds deeper with its own family but needs expert socialization."
        ),
        (
            f"Round four: energy and exercise. {cmp_line('Energy need, out of 5', sa['energy'], sb['energy'])} {cmp_line('Prey drive, out of 5', sa['prey_drive'], sb['prey_drive'])}. "
            f"{a.get('exercise_note') or ''} By contrast, {b.get('exercise_note') or ''} "
            f"The lower-energy dog wins for busy owners; the higher-energy dog wins for active lifestyles. There is no universal winner — only the honest match to your calendar."
        ),
        (
            f"Round five: training and intelligence. {cmp_line('Trainability, out of 5', sa['trainability'], sb['trainability'])}. "
            f"{a.get('training_note') or ''} {b.get('training_note') or ''} "
            f"First-time owner scores: {a['short_name']} {sa['first_time']}/5, {b['short_name']} {sb['first_time']}/5. If this is your first dog, this round usually decides the entire comparison."
        ),
        (
            f"Round six: health — the round that matters most. The {a['short_name']} lives roughly {a['lifespan']} with known risks: {'; '.join(a['health_issues'])}. "
            f"The {b['short_name']} lives roughly {b['lifespan']} with known risks: {'; '.join(b['health_issues'])}. "
            f"Whichever breed you choose, parent health testing is non-negotiable. A longer-lived, lower-risk breed saves money and heartbreak; a higher-risk breed demands insurance and screening budgets from day one."
        ),
        (
            f"Round seven: grooming and daily mess. {cmp_line('Shedding, out of 5', sa['shedding'], sb['shedding'])} {cmp_line('Drooling, out of 5', sa['drooling'], sb['drooling'])}. "
            f"{a.get('grooming_note') or ''} {b.get('grooming_note') or ''} "
            f"Ask yourself honestly: will you still enjoy this routine in year seven? Grooming you resent becomes grooming you skip, and skipped grooming becomes skin and ear problems."
        ),
        (
            f"Round eight: money. A well-bred {a['short_name']} puppy costs {a['puppy_price']}, then roughly {a['annual_cost']} per year. "
            f"A well-bred {b['short_name']} puppy costs {b['puppy_price']}, then roughly {b['annual_cost']} per year. "
            f"Add insurance or an emergency fund either way. The cheaper purchase is frequently the more expensive dog over a lifetime — health risk, size, and lifespan decide the real total."
        ),
        (
            f"Round nine: home fit. {cmp_line('Apartment suitability, out of 5', sa['apartment'], sb['apartment'])}. "
            f"The {a['short_name']} suits: {a['best_for']} The {b['short_name']} suits: {b['best_for']} "
            f"Climate, stairs, noise rules, alone-time, and your work schedule all vote in this round. Choose for your actual week, not your ideal one."
        ),
        (
            f"Round ten: mistakes. With the {a['short_name']}: {a['watch_out']} With the {b['short_name']}: {b['watch_out']} "
            f"Notice that both lists are manageable with research, training, and budget — and miserable without them. The best breed is the one whose watch-out list your lifestyle can genuinely absorb."
        ),
        (
            f"Final verdict: {a['short_name']} versus {b['short_name']}. Choose the {a['short_name']} if {a['best_for']} "
            f"Choose the {b['short_name']} if {b['best_for']} "
            f"There is no loser here — only wrong matches. Tell us in the comments which side you are on, and which versus battle we should stage next. "
            f"Subscribe to {CHANNEL_NAME} for a new dog breed guide or versus battle every day."
        ),
    ]


def generate_dog_longform_acts(
    episode: Dict[str, Any],
    demo_fast: bool = False,
    target_minutes: Optional[float] = None,
) -> List[Dict[str, Any]]:
    """
    Generate a 12-chapter Breed-101 (or Versus) long-form script.
    - Demo fast: compact 6-chapter showcase from the breed beats (tests/QA).
    - Full: ~12-18 min default (hashed variation), scalable to 30+ min via
      target_minutes, mirroring the Forgotten Cities scaling pattern.
    """
    beats = episode["timeline_beats"]
    if demo_fast:
        return [
            {
                "act_id": i,
                "label": beats[i]["label"],
                "year": beats[i].get("year", ""),
                "scene_type": "split_before_after" if i == 4 else ("hero_portrait" if i == 0 else "editorial_dossier"),
                "text": _clean_spoken(beats[i]["summary"]),
            }
            for i in range(len(beats))
        ]

    if target_minutes is None:
        h = sum(ord(c) * (i + 3) for i, c in enumerate(episode.get("episode_id") or episode["id"]))
        target_minutes = 10.0 + (h % 3)  # 10..12 min — mirrors the cat 101 guides (9:26-11:48)
    target_minutes = max(5.0, min(35.0, float(target_minutes)))
    target_words = int(target_minutes * 135)

    rival = episode.get("rival")
    chapter_specs = [
        ("01 // WATCH BEFORE YOU BUY", "COLD OPEN", "hero_portrait"),
        ("02 // ORIGINS & HISTORY", episode.get("origin", "").upper(), "editorial_dossier"),
        ("03 // SIZE, LOOKS & COAT", episode.get("weight", ""), "museum_passepartout"),
        ("04 // TEMPERAMENT & PERSONALITY", (episode.get("traits") or ["TEMPERAMENT"])[0].upper(), "cinema_widescreen"),
        ("05 // ENERGY & EXERCISE", f"ENERGY {episode['scores']['energy']}/5", "dual_archive_strip"),
        ("06 // TRAINING & INTELLIGENCE", f"TRAINING {episode['scores']['trainability']}/5", "editorial_dossier"),
        ("07 // HEALTH & LIFESPAN", f"LIFESPAN {episode.get('lifespan', '')}", "cinema_widescreen"),
        ("08 // GROOMING & SHEDDING", f"SHEDDING {episode['scores']['shedding']}/5", "dual_archive_strip"),
        ("09 // THE REAL COST", episode.get("annual_cost", ""), "brutalist_wide_banner"),
        ("10 // APARTMENT, KIDS & HOME FIT", f"APARTMENT {episode['scores']['apartment']}/5", "editorial_dossier"),
        ("11 // 5 MISTAKES TO AVOID", "BEFORE YOU BUY", "museum_passepartout"),
        ("12 // VERDICT — SHOULD YOU GET ONE?", "THE HONEST VERDICT", "hero_portrait"),
    ]
    if rival:
        chapter_specs = [(lbl, yr, sc) for (lbl, yr, sc) in chapter_specs]
        chapter_specs[0] = ("01 // THE ULTIMATE COMPARISON", "HEAD TO HEAD", "hero_portrait")
        chapter_specs[11] = ("12 // FINAL VERDICT — WHICH WINS?", "YOUR LIFE DECIDES", "hero_portrait")

    # LLM tier (optional): two clean halves are unnecessary at dog length; one pass.
    words_per_ch = max(150, min(340, target_words // 12))
    rival_txt = f" versus the {rival['name']}" if rival else ""
    prompt = (
        f"Write a friendly, honest, deeply researched English YouTube script for {CHANNEL_NAME} "
        f"about the {episode['name']}{rival_txt}. Key facts: origin {episode.get('origin')}, "
        f"weight {episode.get('weight')}, height {episode.get('height')}, lifespan {episode.get('lifespan')}, "
        f"traits {episode.get('traits')}, health issues {episode.get('health_issues')}, annual cost {episode.get('annual_cost')}. "
        f"Hook: {episode.get('hook_fact')} Produce a JSON array of 12 chapters with labels {[c[0] for c in chapter_specs]}. "
        f"Each chapter MUST be {words_per_ch} to {words_per_ch + 40} words of warm, specific, honest prose "
        f"(NO markdown, NO brackets, NO stage directions). "
        'Format: [{"act_id":0,"label":"...","text":"..."}, ...]'
    )
    ai_txt = _llm_generate(prompt)
    if ai_txt:
        try:
            m = re.search(r"\[.*\]", ai_txt, re.S)
            if m:
                arr = json.loads(m.group(0))
                min_words = int(target_words * 0.72)
                if isinstance(arr, list) and len(arr) == 12 and sum(len((x.get("text") or "").split()) for x in arr) >= min_words:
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

    base_chapters, extra_threads = _breed_chapters(episode)
    # Dog-101 sweet spot is ~14-19 spoken minutes: base (~1,350w) + threads scale to target.
    add_one = target_minutes >= 12.0
    add_two = target_minutes >= 16.0
    add_three = target_minutes >= 22.0
    add_four = target_minutes >= 28.0
    out: List[Dict[str, Any]] = []
    for i, txt in enumerate(base_chapters):
        parts = [txt]
        if add_one:
            parts.append(extra_threads[i % len(extra_threads)])
        if add_two:
            parts.append(extra_threads[(i + 2) % len(extra_threads)])
        if add_three:
            parts.append(extra_threads[(i + 4) % len(extra_threads)])
        if add_four:
            parts.append(extra_threads[(i + 1) % len(extra_threads)])
        out.append({
            "act_id": i,
            "label": chapter_specs[i][0],
            "year": chapter_specs[i][1],
            "scene_type": chapter_specs[i][2],
            "text": _clean_spoken(" ".join(parts)),
        })
    return out


def build_dog_youtube_metadata(
    episode: Dict[str, Any],
    act_spans: List[Dict[str, Any]],
    footer: str = "",
    hashtags: str = "",
) -> Dict[str, Any]:
    raw_t = (episode.get("title_long") or f"{episode['short_name']} 101 - Watch This BEFORE Getting a {episode['short_name']}").strip()
    title = raw_t[:76].rsplit(" ", 1)[0].rstrip(":,-— ") if len(raw_t) > 76 else raw_t
    title = re.sub(r"\s+(?:that|the|a|an|of|in|to|for|with|and|or|on|at|by|from|into)$", "", title, flags=re.I).rstrip(":,-— ")

    chap_lines = ["0:00 " + act_spans[0]["label"].title()]
    for sp in act_spans[1:]:
        mm = int(sp["start"] // 60)
        ss = int(sp["start"] % 60)
        chap_lines.append(f"{mm}:{ss:02d} {sp['label'].title()}")
    chapters_str = "\n".join(chap_lines)

    s = episode["scores"]
    rival = episode.get("rival")
    rival_block = ""
    tags = [
        episode["name"].lower(),
        f"{episode['short_name'].lower()} 101",
        f"must watch before getting a {episode['short_name'].lower()}",
        "facts about dogs",
        f"{episode['short_name'].lower()} breed guide",
        f"{episode['short_name'].lower()} health problems",
        f"{episode['short_name'].lower()} temperament",
        f"{episode['short_name'].lower()} cost",
        "dog breeds 101",
        "before you buy a dog",
    ]
    if rival:
        rival_block = (
            f"\n\nHEAD-TO-HEAD DOSSIER:\n"
            f"• {episode['short_name']}: {episode['weight']}, lifespan {episode['lifespan']}, energy {s['energy']}/5, cost {episode['annual_cost']}\n"
            f"• {rival['short_name']}: {rival['weight']}, lifespan {rival['lifespan']}, energy {rival['scores']['energy']}/5, cost {rival['annual_cost']}\n"
        )
        tags += [
            f"{episode['short_name'].lower()} vs {rival['short_name'].lower()}",
            f"{rival['short_name'].lower()} 101",
            f"must watch before getting a {rival['short_name'].lower()}",
        ]

    stats_block = "\n".join(f"• {x}" for x in episode.get("stats_dossier", []))
    # Opening + closing mirror the @FactsaboutCatsVideos description structure:
    # question hook -> dossier -> chapters -> watch-next binge loop -> subscribe -> disclaimer.
    short = episode["short_name"]
    opening_qs = (
        f"Are {short}s expensive? How long do {short}s live? Do {short}s get along with kids and other pets? "
        f"We answer all these questions and more in our {short} 101 video."
        if episode.get("episode_kind") != "versus"
        else f"{episode['short_name']} or {rival['short_name']} — which one fits your life? We compare size, temperament, health, cost, and home fit in this head-to-head guide."
    )
    watch_next = "\n".join(
        f"✅ {c['title_long']}" for c in COMPARISONS[:3] + [{"title_long": d["title_long"]} for d in CURATED_DOGS[:3]]
    )
    desc = (
        f"{opening_qs}\n\n"
        f"{episode['name']} — {episode.get('origin', '')} ({episode.get('group', '')} group)\n\n"
        f"{episode['premise']}\n\n"
        f"BREED DOSSIER:\n"
        f"• Size: {episode['size_label']} — {episode['weight']}, {episode['height']}\n"
        f"• Lifespan: {episode['lifespan']}  •  Coat: {episode['coat']}\n"
        f"• Energy {s['energy']}/5 • Shedding {s['shedding']}/5 • Trainability {s['trainability']}/5\n"
        f"• Kids {s['kids']}/5 • Apartment {s['apartment']}/5 • First-time owners {s['first_time']}/5\n"
        f"• Puppy price: {episode['puppy_price']}  •  Annual cost: {episode['annual_cost']}\n"
        f"{stats_block}"
        f"{rival_block}\n\n"
        f"CHAPTERS:\n{chapters_str}\n\n"
        f"🚩 Watch this also:\n{watch_next}\n\n"
        f"🔔 Subscribe for more videos: Facts About Dogs — a new Dog Breed 101 guide every day.\n\n"
        f"✅ What's this channel all about?\n"
        f"Dogs, dogs, and even more dogs! Our goal is to become a resource for all dog lovers and dog owners out there — honest breed guides to help new owners choose the right dog, and care for it for life.\n\n"
        f"{footer or 'Welcome to Facts About Dogs (woof!) — honest, complete Dog Breed 101 guides before you buy: temperament, health, cost, training, and who should (and should not) get each breed.'}\n\n"
        f"🚩 Disclaimer: This video is made for entertainment purposes only. It is not medical, veterinary, or breeder advice. Always consult a licensed veterinarian for medical decisions about your dog.\n\n"
        f"🐾 Don't shop blindly — adopt when you can, and always choose health-tested parents.\n\n"
        f"{hashtags or '#Dogs101 #DogBreeds #FactsAboutDogs #DogCare #BeforeYouBuyADog'}"
    )
    return {"title": title, "description": desc, "tags": tags}
