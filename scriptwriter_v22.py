"""
scriptwriter_v22.py — 5-Tier Resilient Scriptwriter for Last Map Standing (Long-Form 10-14m + Shorts 45-55s).
Fallback Chain (Zero Single Point of Failure for 5+ Years):
  1. Groq: qwen/qwen3.8-27b
  2. Groq: openai/gpt-oss-120b
  3. Groq: llama-3.3-70b-versatile
  4. Gemini: gemini-2.5-flash
  5. Deterministic High-Craft Data-Documentary Generator (100% offline-proof!)
"""
import json
import os
import re
import urllib.request

from v100_living_archive import script_directive


def _clean_narration(text):
    text = re.sub(r"<think>.*?</think>", "", text, flags=re.DOTALL | re.IGNORECASE)
    text = re.sub(r"\[[^\]]+\]", "", text)
    text = re.sub(r"\*\*|\*|#+\s*", "", text)
    text = re.sub(r"\s+", " ", text).strip()
    return text


def _call_groq(prompt, model, max_tokens=3200):
    api_key = os.environ.get("GROQ_API_KEY", "").strip()
    if not api_key:
        return None
    url = "https://api.groq.com/openai/v1/chat/completions"
    payload = json.dumps({
        "model": model,
        "messages": [
            {"role": "system", "content": "You are an elite YouTube documentary scriptwriter in the style of Wendover Productions and RealLifeLore. Output ONLY clean spoken narration text — zero stage directions, zero markdown, zero brackets, zero timestamps."},
            {"role": "user", "content": prompt + _empire_v30_boost()},
        ],
        "temperature": 0.72,
        "max_tokens": max_tokens,
    }).encode("utf-8")
    req = urllib.request.Request(
        url, data=payload,
        headers={
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
            "User-Agent": "LastMapStandingV22/1.0",
        },
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=60) as resp:
        data = json.loads(resp.read().decode("utf-8"))
    txt = data["choices"][0]["message"]["content"]
    return _clean_narration(txt)


def _call_gemini(prompt):
    api_key = os.environ.get("GEMINI_API_KEY", "").strip()
    if not api_key:
        return None
    url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash:generateContent?key={api_key}"
    payload = json.dumps({
        "contents": [{"parts": [{"text": prompt}]}],
        "generationConfig": {"temperature": 0.72, "maxOutputTokens": 3200},
    }).encode("utf-8")
    req = urllib.request.Request(url, data=payload, headers={"Content-Type": "application/json"}, method="POST")
    with urllib.request.urlopen(req, timeout=60) as resp:
        data = json.loads(resp.read().decode("utf-8"))
    txt = data["candidates"][0]["content"]["parts"][0]["text"]
    return _clean_narration(txt)


def _llm_generate(prompt, min_words=80, max_tokens=3200):
    groq_models = [
        "qwen/qwen3.8-27b",
        "openai/gpt-oss-120b",
        "llama-3.3-70b-versatile",
    ]
    for m in groq_models:
        try:
            out = _call_groq(prompt, m, max_tokens=max_tokens)
            if out and len(out.split()) >= min_words:
                print(f"  [SCRIPT OK] Groq {m} ({len(out.split())} words)")
                return out
        except Exception as e:
            print(f"  [GROQ FALLBACK {m}] {e}")
    try:
        out = _call_gemini(prompt)
        if out and len(out.split()) >= min_words:
            print(f"  [SCRIPT OK] Gemini 2.5 Flash ({len(out.split())} words)")
            return out
    except Exception as e:
        print(f"  [GEMINI FALLBACK] {e}")
    return None


def _offline_short_script(sim):
    sc = sim["scenario"]
    total = sim["total"]
    f1 = sim["first_out"][0]["name"].replace("United States of America", "the United States")
    f2 = sim["first_out"][1]["name"].replace("United States of America", "the United States")
    f3 = sim["first_out"][2]["name"].replace("United States of America", "the United States")
    mid_idx = total // 2
    mid_name = sim["entities"][mid_idx]["name"].replace("United States of America", "the United States")
    ru = sim["runner_up"]["name"].replace("United States of America", "the United States")
    win = sim["winner"]["name"].replace("United States of America", "the United States")
    win_m = sim["winner"]["metrics"]
    unit = "states" if sc["arena"] == "us_states" else "countries"
    max_d = sc["max_day"]

    # Rotate 4 high-retention first-second pattern-interrupt hooks!
    h = sum(ord(c) for c in sc.get("id", "lms")) % 4
    if h == 0:
        hook = f"{f1} collapses first — and out of {total} {unit}, only ONE survives to Day {max_d}."
    elif h == 1:
        hook = f"Within hours, {f1} and {f2} go completely dark — watch {total} {unit} shrink down to ONE."
    elif h == 2:
        hook = f"Everyone bets on the richest giants, yet {f1} is eliminated first before the opening wave even ends."
    else:
        hook = f"{total - 1} {unit} are about to disappear from this map — starting immediately with {f1}."

    return (
        f"{hook} {sc['premise']} "
        f"Right behind {f1}, vulnerable regions like {f2} and {f3} cross their breaking point and vanish. "
        f"By the halfway mark, more than half the map has gone dark, dragging down major economies like {mid_name}. "
        f"Only the most resilient territories remain standing as the countdown narrows to the final two: {ru} versus {win}. "
        f"In the final stretch, {ru} hits severe resource bottlenecks while {win} holds an energy score of {win_m['energy']} and a food index of {win_m['food']}. "
        f"At Day {max_d}, only one remains on the map: {win}. Comment whether your home survived — and subscribe so you do not miss tomorrow's map."
    )


def _offline_longform_acts(sim):
    """High-craft deterministic 6-act documentary script (~1,500 words = ~10 minutes) — 100% offline-proof."""
    sc = sim["scenario"]
    total = sim["total"]
    unit = "U.S. states" if sc["arena"] == "us_states" else "nations"
    unit_s = "state" if sc["arena"] == "us_states" else "country"
    ents = sim["entities"]
    w1 = [e["name"].replace("United States of America", "the United States") for e in ents[:6]]
    w2 = [e["name"].replace("United States of America", "the United States") for e in ents[total // 4 : total // 4 + 6]]
    w3 = [e["name"].replace("United States of America", "the United States") for e in ents[total // 2 : total // 2 + 6]]
    top5 = [e["name"].replace("United States of America", "the United States") for e in sim["top5"]]
    ru = sim["runner_up"]
    win = sim["winner"]
    ru_n = ru["name"].replace("United States of America", "the United States")
    win_n = win["name"].replace("United States of America", "the United States")
    c1 = sim["chart1"]
    c2 = sim["chart2"]
    max_d = sc["max_day"]

    acts = [
        {
            "act_id": 0,
            "label": "ACT I — COLD OPEN & SIMULATION START",
            "scene_type": "map",
            "text": (
                f"By Day {max_d}, {total - 1} {unit} are completely erased from the map — starting almost instantly with {w1[0]} — leaving only two unexpected finalists standing face to face. "
                f"Before we reveal which single {unit_s} outlasts everyone else, let us rewind the clock back to Day Zero. "
                f"{sc['premise']} "
                f"We modeled every single {unit_s} using real public data on domestic energy, food output, freshwater reserves, population pressure, and geography. "
                f"Every time a territory crosses its breaking point, it goes offline and drops off the leaderboard. Watch the rankings closely, because some of the wealthiest places on the map are about to fall faster than anyone expects. "
                f"Only one {unit_s} remains standing by Day {max_d}. Let us start the simulation."
            ),
        },
        {
            "act_id": 1,
            "label": "ACT II — FIRST WAVE COLLAPSE",
            "scene_type": "map",
            "text": (
                f"The first shock hits almost immediately. On paper, dense urban centers look unstoppable because they command massive financial output and global trade hubs. "
                f"Yet in a survival simulation, extreme population density becomes a mathematical liability within hours. "
                f"The earliest eliminations strike {w1[0]}, {w1[1]}, and {w1[2]}. Without constant external replenishment, local inventories deplete rapidly and reserve margins drop below critical thresholds. "
                f"Right behind them, {w1[3]}, {w1[4]}, and {w1[5]} cross the red line and drop off the map. "
                f"Look at the pattern spreading across the map: geography punishes territories that rely heavily on distant producers. "
                f"What takes decades to build in modern infrastructure can unravel in just a handful of days once redundancy disappears. "
                f"Already, more than a quarter of our starting {total} {unit} have gone completely offline."
            ),
        },
        {
            "act_id": 2,
            "label": f"ACT III — DATA BREAKDOWN: {c1['title']}",
            "scene_type": "chart1",
            "text": (
                f"To understand why the collapse is accelerating so unevenly, pause the map and look directly at the numbers behind {c1['title'].lower()}. "
                f"At the very top of our chart, {c1['rows'][0]['name']} posts a massive score of {c1['rows'][0]['value']}, closely followed by {c1['rows'][1]['name']} at {c1['rows'][1]['value']} and {c1['rows'][2]['name']} at {c1['rows'][2]['value']}. "
                f"Now drop your eyes to the bottom of the exact same chart. Early casualties like {c1['rows'][-1]['name']} sit all the way down at {c1['rows'][-1]['value']}. "
                f"That gap is not a minor statistical detail — it is the entire difference between lasting a week and lasting an entire year. "
                f"When reserves are thin, every single day multiplies the strain on distribution systems, transport corridors, and essential utilities. "
                f"With the data locked in, let us jump back to the live map as the second major wave sweeps through."
            ),
        },
        {
            "act_id": 3,
            "label": "ACT IV — THE HALFWAY TIPPING POINT",
            "scene_type": "map_and_chart2",
            "text": (
                f"By the midpoint of the simulation, the easy cushions are gone. Second-wave pressure overtakes {w2[0]}, {w2[1]}, and {w2[2]}, turning huge stretches of territory dark charcoal. "
                f"Even medium-sized powerhouses such as {w2[3]}, {w2[4]}, and {w2[5]} begin flashing warning ochre as their backup capacity shrinks week after week. "
                f"Soon after, the third collapse sweeps across {w3[0]}, {w3[1]}, and {w3[2]}, wiping out the middle tier of the board. "
                f"Look closely at our second major indicator: {c2['title'].lower()}. "
                f"Here again, leaders like {c2['rows'][0]['name']} at {c2['rows'][0]['value']} and {c2['rows'][1]['name']} at {c2['rows'][1]['value']} separate cleanly from the pack. "
                f"Whenever a territory carries tens of millions of residents without matching domestic output, the math eventually catches up. "
                f"Three quarters of the entire map is now eliminated, leaving only the toughest geographic fortresses still in Prussian blue."
            ),
        },
        {
            "act_id": 4,
            "label": "ACT V — THE FINAL FIVE STANDING",
            "scene_type": "map",
            "text": (
                f"We have officially entered the endgame. Out of {total} starting {unit}, only five remain standing on the board: "
                f"{top5[4]}, {top5[3]}, {top5[2]}, {top5[1]}, and {top5[0]}. "
                f"Every single one of these five survivors earned its place through rare geographic fortune: abundant local energy, strong domestic agricultural surplus, reliable freshwater basins, and manageable demand. "
                f"Yet as the clock pushes into the final quarter toward Day {max_d}, even elite contenders start to fracture under sustained stress. "
                f"First, {top5[4]} drops out as seasonal swings erode its buffer. Weeks later, {top5[3]} and {top5[2]} hit their structural limits and turn dark. "
                f"Across the entire map, forty-eight or more territories have vanished into silence — leaving only two giants standing head to head: {ru_n} versus {win_n}."
            ),
        },
        {
            "act_id": 5,
            "label": f"ACT VI — FINAL VS SHOWDOWN: {ru_n.upper()} VS {win_n.upper()}",
            "scene_type": "vs_and_winner",
            "text": (
                f"This is the ultimate head-to-head showdown: {ru_n} against {win_n}. "
                f"Let us stack them side by side across all four survival pillars. "
                f"In domestic energy capacity, {ru_n} scores {ru['metrics']['energy']} while {win_n} stands at {win['metrics']['energy']}. "
                f"In food surplus per capita, {ru_n} registers {ru['metrics']['food']} compared to {win_n} at {win['metrics']['food']}. "
                f"In freshwater security, {ru_n} holds {ru['metrics']['water']} while {win_n} commands {win['metrics']['water']}. "
                f"And in overall self-reliance with zero outside help, {ru_n} reaches {ru['metrics']['trade_indep']} against {win_n} at {win['metrics']['trade_indep']}. "
                f"In the final stretch before Day {max_d}, {ru_n} finally bends under cumulative pressure, leaving only one territory left standing across the entire atlas: {win_n}. "
                f"With balanced domestic energy, deep food reserves, and geographic resilience, {win_n} claims the title of Last Map Standing. "
                f"Tell us in the comments where you live, whether it survived this simulation, and which scenario we should run next."
            ),
        },
    ]
    return acts


NARRATIVE_STYLES = [
    (
        "cold_open_fact",
        "Open with a surprising real-world infrastructure or geography fact that makes viewers rethink how fragile modern supply chains are, then smoothly launch the simulation.",
        "Ask viewers which territory surprised them most in the data.",
    ),
    (
        "day_one_dispatch",
        "Open inside the very first 24 hours of the scenario like a calm, gripping logistics analyst tracking cascading failures on a live operations map.",
        "Ask viewers how many days they think their own hometown would last.",
    ),
    (
        "counterintuitive_twist",
        "Open by immediately challenging conventional wisdom — point out that the largest or wealthiest economies are often the first to break under this specific stress test.",
        "Ask viewers whether they agree with the winner or think the runner-up had the stronger real-world edge.",
    ),
    (
        "geographic_paradox",
        "Open by framing the hidden geographic paradox at the heart of the map — why coastlines, elevation, aquifers, or local power grids decide everything before politics ever matters.",
        "Ask viewers what stress test scenario they want mapped next.",
    ),
]


def _pick_narrative_style(scenario):
    sid = scenario.get("id", "lms")
    h = sum(ord(c) * (i + 3) for i, c in enumerate(sid))
    return NARRATIVE_STYLES[h % len(NARRATIVE_STYLES)]


def generate_short_script(sim):
    sc = sim["scenario"]
    f1 = sim["first_out"][0]["name"].replace("United States of America", "USA")
    f3 = ", ".join(e["name"].replace("United States of America", "USA") for e in sim["first_out"][:3])
    top3 = ", ".join(e["name"].replace("United States of America", "USA") for e in sim["top5"][:3])
    win = sim["winner"]["name"].replace("United States of America", "USA")
    ru = sim["runner_up"]["name"].replace("United States of America", "USA")
    style_name, opening_dir, closing_dir = _pick_narrative_style(sc)

    prompt = (
        f"Write a viral, ultra-high-retention 115-to-135-word YouTube Short / Facebook Reel voiceover script for 'Last Map Standing'.\n"
        f"Title: {sc['title_short']}\n"
        f"Premise: {sc['premise']}\n"
        f"Total regions: {sim['total']} | Timeline: Day 0 to Day {sc['max_day']}\n"
        f"First eliminated: {f1} (First 3 out: {f3})\n"
        f"Final 3 standing: {top3}\n"
        f"Runner-up (falls right at the end): {ru}\n"
        f"Last Survivor (Winner): {win}\n"
        f"CRITICAL 1-SECOND VIRAL HOOK RULE: Your VERY FIRST SENTENCE (first 8-12 words) MUST stop people mid-scroll by naming {f1} collapsing first OR the shocking survival stakes immediately. NEVER open with slow filler like 'Right now', 'Imagine if', 'Welcome', or 'In this video'.\n"
        f"Narrative Style ({style_name}): {opening_dir}\n"
        f"Closing Question: {closing_dir} Always end with a tight 1-line open-loop subscribe hook like 'Comment whether your home survived and subscribe for tomorrow's map.'\n"
        f"Rules: 100% factual adult tone (RealLifeLore / Wendover style), zero wars/violence/politics, punchy fast rhythm, "
        f"cover early drop-offs, halfway collapse, final two ({ru} vs {win}), and reveal {win} as the lone survivor. "
        f"Plain spoken words ONLY."
    )
    txt = _llm_generate(prompt, min_words=85, max_tokens=450)
    return txt if txt else _offline_short_script(sim)


def _offline_tiktok_65s_script(sim):
    """
    158-170 word precision-tuned TikTok Creator Rewards script (64-70 seconds at +2% TTS rate).
    Just over the mandatory 60-second Creator Rewards rule -> maximizes BOTH 100% monetization
    AND Completion Rate, timed cleanly with the vertical FINAL 2 VS SHOWDOWN data bars!
    """
    sc = sim["scenario"]
    total = sim["total"]
    ents = sim["entities"]
    clean = lambda n: n.replace("United States of America", "the United States")
    f1 = clean(sim["first_out"][0]["name"])
    f2 = clean(sim["first_out"][1]["name"])
    f3 = clean(sim["first_out"][2]["name"])
    mid_name = clean(ents[total // 2]["name"])
    top5 = [clean(e["name"]) for e in sim["top5"]]
    ru = clean(sim["runner_up"]["name"])
    ru_m = sim["runner_up"]["metrics"]
    win = clean(sim["winner"]["name"])
    win_m = sim["winner"]["metrics"]
    unit = "states" if sc["arena"] == "us_states" else "countries"
    unit_s = "state" if sc["arena"] == "us_states" else "country"
    max_d = sc["max_day"]

    h = sum(ord(c) * (i + 3) for i, c in enumerate(sc.get("id", "lms"))) % 4
    if h == 0:
        hook = f"{f1} collapses first — and out of {total} {unit}, only ONE makes it to Day {max_d}."
    elif h == 1:
        hook = f"{total - 1} {unit} are about to go dark — starting immediately with {f1} and {f2}."
    elif h == 2:
        hook = f"Everyone bets on the richest giants, yet {f1} falls first before the opening wave even ends."
    else:
        hook = f"Watch {total} {unit} vanish when one core system breaks — starting immediately with {f1}."

    return (
        f"{hook} {sc['premise']} "
        f"Right behind {f1}, dense hubs like {f2} and {f3} hit critical reserve shortages and drop off the board almost immediately. "
        f"By the halfway mark, half the map has gone dark, dragging down major economies like {mid_name} whose demand outpaces domestic reserves. "
        f"Past three quarters collapse, only five fortresses remain standing: {top5[4]}, {top5[3]}, {top5[2]}, {top5[1]}, and {top5[0]}. "
        f"One by one, seasonal bottlenecks eliminate three more until just two finalists go head to head: {ru} versus {win}. "
        f"Look at the showdown numbers: {ru} scores {ru_m['energy']} in energy and {ru_m['food']} in food, while {win} commands {win_m['energy']} in energy and {win_m['food']} in food surplus. "
        f"Right before Day {max_d}, {ru} cracks — leaving {win} as Last Map Standing. "
        f"Did your home survive? Comment below and follow for tomorrow's survival map."
    )


def generate_tiktok_65s_script(sim):
    """Generate a precision 64-70s (158-172 word) TikTok Creator Rewards script for Last Map Standing."""
    sc = sim["scenario"]
    clean = lambda n: n.replace("United States of America", "USA")
    f1 = clean(sim["first_out"][0]["name"])
    f3 = ", ".join(clean(e["name"]) for e in sim["first_out"][:3])
    mid_name = clean(sim["entities"][sim["total"] // 2]["name"])
    top5 = ", ".join(clean(e["name"]) for e in sim["top5"][:5])
    ru = clean(sim["runner_up"]["name"])
    win = clean(sim["winner"]["name"])
    win_m = sim["winner"]["metrics"]
    ru_m = sim["runner_up"]["metrics"]
    style_name, opening_dir, closing_dir = _pick_narrative_style(sc)

    prompt = (
        f"Write a viral, high-retention 158-to-172-word TikTok Creator Rewards voiceover script (MUST read at 64 to 70 seconds — NEVER under 62 seconds, NEVER over 75 seconds!) for 'Last Map Standing'.\n"
        f"Title: {sc['title_short']}\n"
        f"Premise: {sc['premise']}\n"
        f"Total territories: {sim['total']} | Timeline: Day 0 to Day {sc['max_day']}\n"
        f"First eliminated: {f1} (First 3 out: {f3})\n"
        f"Midpoint shock casualty: {mid_name}\n"
        f"Final 5 fortresses: {top5}\n"
        f"Final 2 VS Showdown (visual data bars appear on screen here!): {ru} (Energy {ru_m['energy']}, Food {ru_m['food']}) vs {win} (Energy {win_m['energy']}, Food {win_m['food']}, Water {win_m['water']})\n"
        f"Winner (Last Map Standing): {win}\n"
        f"CRITICAL 1-SECOND HOOK RULE: Your VERY FIRST SENTENCE (first 8-12 words) MUST shock viewers mid-scroll by naming {f1} collapsing first or stating '{sim['total'] - 1} fall, only 1 survives'. ZERO slow intros.\n"
        f"Narrative Style ({style_name}): {opening_dir}\n"
        f"Closing CTA: {closing_dir} Always end with a punchy open-loop follow hook like 'Comment your home and follow for tomorrow's survival map.'\n"
        f"Rules: 100% factual adult RealLifeLore tone, zero wars/violence/politics, STRICTLY 158-172 words, plain spoken English ONLY."
    )
    txt = _llm_generate(prompt, min_words=152, max_tokens=560)
    if txt and 152 <= len(txt.split()) <= 185:
        return txt
    return _offline_tiktok_65s_script(sim)


def compute_adaptive_minutes(sim):
    """Pick a natural, topic-matched documentary duration (9–18 min) so every episode fits its exact depth."""
    sc = sim["scenario"]
    arena = sc.get("arena", "us_states")
    mech = sc.get("mechanic", "collapse")
    total_ents = len(sim["entities"])

    # Pure Long-Form RealLifeLore / Wendover epic depth (20–32 minutes for maximum AVD & mid-roll RPM!)
    if arena == "world" or total_ents >= 120:
        base = 26.5
    elif arena == "us_states":
        base = 24.0
    else:
        base = 21.5

    if "dual_" in sc.get("id", "") or sc.get("max_day", 365) >= 730:
        base += 3.0
    elif mech in ("laser_line", "shrinking_zone"):
        base -= 1.0

    # Deterministic per-scenario natural variance (-1.5 to +2.0 min)
    h = sum(ord(c) * (i + 1) for i, c in enumerate(sc.get("id", "lms")))
    jitter = ((h % 15) - 6) * 0.25  # -1.5 .. +2.0 min
    return round(max(20.0, min(32.0, base + jitter)), 1)


def generate_longform_acts(sim, target_minutes=None, v100_plan=None):
    """Generate a long-form episode using a fresh V100 narrative grammar, never a repeated visual script."""
    sc = sim["scenario"]
    if target_minutes is None:
        target_minutes = compute_adaptive_minutes(sim)
    offline = _offline_longform_acts(sim)
    _v100_dir = script_directive(v100_plan) if v100_plan else ""
    if v100_plan:
        # The renderer keeps six technical containers, but their editorial function changes every episode.
        # This prevents the viewer from receiving the same six-act story under a different map.
        architecture = v100_plan["architecture_name"].upper()
        role_names = [
            f"OPENING EVIDENCE — {architecture}",
            "FIRST CAUSAL BREAK",
            "THE HIDDEN VARIABLE",
            "SYSTEM CHAIN REACTION",
            "THE ROBUST SURVIVORS",
            "VERDICT AND UNCERTAINTY",
        ]
        for act, role in zip(offline, role_names):
            act["label"] = role
            act["v100_architecture"] = v100_plan["architecture_id"]
    if not (os.environ.get("GROQ_API_KEY") or os.environ.get("GEMINI_API_KEY")):
        return offline

    style_name, opening_dir, closing_dir = _pick_narrative_style(sc)
    acts = []
    words_per_act = int((target_minutes * 162) / len(offline))
    for base_act in offline:
        extra_dir = ""
        if base_act["act_id"] == 0:
            extra_dir = (
                f"CRITICAL COLD-OPEN HOOK (First 5 seconds): Open immediately with a high-stakes flash-forward teaser ("
                f"mentioning that {sim['total'] - 1} territories collapse — starting immediately with {sim['first_out'][0]['name']} — "
                f"until two surprise finalists remain, WITHOUT spoiling the winner's name), then rewind back to Day Zero! "
                f"Opening Style ({style_name}): {opening_dir}\n"
            )
        elif base_act["act_id"] == len(offline) - 1:
            extra_dir = f"Closing Direction: {closing_dir}\n"

        prompt = (
            f"{_v100_dir}\n"
            f"Rewrite and expand this documentary chapter into approximately {words_per_act} words of captivating, "
            f"intelligent narration in the style of RealLifeLore & Wendover Productions.\n"
            f"Episode: {sc['title_long']}\n"
            f"Chapter: {base_act['label']}\n"
            f"{extra_dir}"
            f"MANDATORY FACTS & NAMES TO KEEP ACCURATELY:\n{base_act['text']}\n\n"
            f"Rules: Keep ALL entity names, numbers, and outcome order 100% faithful. Explain real geographic, infrastructure, and economic causes vividly with fresh phrasing. "
            f"State assumptions as assumptions; never present a hypothetical simulation as archival fact. Use real satellite, public data, and verified infrastructure as evidence. "
            f"100% clean/halal, zero wars/politics/crime. Output plain spoken English prose ONLY (no headings, no bullets, no brackets)."
        )
        llm_txt = _llm_generate(prompt, min_words=max(120, words_per_act - 85), max_tokens=3200)
        act_copy = dict(base_act)
        if llm_txt:
            act_copy["text"] = llm_txt
        acts.append(act_copy)
    return acts


def _empire_v30_boost() -> str:
    try:
        from empire_brain_core import get_brain_prompt_boost
        return get_brain_prompt_boost()
    except Exception:
        return ""
