"""
AI-powered analysis engine for DevDNA.
Uses GitHub Models API (free with GitHub token) for narrative generation.
Falls back to pattern-based analysis if no token is available.
"""

import os
import httpx
import json
from typing import Optional

GITHUB_MODELS_URL = "https://models.inference.ai.azure.com/chat/completions"
MODEL = "gpt-4o-mini"


async def _ai_generate(prompt: str, system: str = "") -> Optional[str]:
    """Call GitHub Models API (free tier, requires GitHub token)."""
    token = os.getenv("GITHUB_TOKEN", "")
    if not token:
        return None

    messages = []
    if system:
        messages.append({"role": "system", "content": system})
    messages.append({"role": "user", "content": prompt})

    async with httpx.AsyncClient(timeout=30.0) as client:
        try:
            resp = await client.post(
                GITHUB_MODELS_URL,
                headers={"Authorization": f"Bearer {token}", "Content-Type": "application/json"},
                json={"model": MODEL, "messages": messages, "max_tokens": 800, "temperature": 0.85},
            )
            resp.raise_for_status()
            return resp.json()["choices"][0]["message"]["content"].strip()
        except Exception:
            return None


def _classify_archetype(stats: dict) -> tuple[str, str]:
    """Classify developer into one of several archetypes based on their stats."""
    langs = stats.get("top_languages", {})
    top_lang = list(langs.keys())[0] if langs else ""
    stars = stats.get("total_stars", 0)
    repos = stats.get("own_repos", 0)
    followers = stats.get("followers", 0)
    age = stats.get("account_age_years", 0)
    topics = stats.get("top_topics", [])
    hour = stats.get("peak_coding_hour", 12)

    # Archetype scoring
    if followers > 500 or stars > 1000:
        return ("🌟 Open Source Legend", "High-impact creator whose work is widely recognized and adopted by the community.")
    if repos > 50 and age > 5:
        return ("🏗️ The Architect", "A seasoned builder who creates systems, not just scripts. Consistency and structure define this developer.")
    if any(t in topics for t in ["machine-learning", "ai", "deep-learning", "nlp", "llm"]):
        return ("🤖 AI Whisperer", "At the frontier of machine intelligence — training models, building pipelines, and pushing the limits of what AI can do.")
    if any(t in topics for t in ["security", "ctf", "cryptography", "pentest"]):
        return ("🔐 The Guardian", "A security-focused mind who thinks in threat models and finds beauty in breaking things safely.")
    if top_lang in ("Jupyter Notebook", "R", "Python") and any(t in topics for t in ["data", "analytics", "visualization"]):
        return ("📊 The Data Sage", "Turns raw numbers into stories. Comfortable in notebooks, fluent in statistics, and passionate about insight.")
    if top_lang in ("TypeScript", "JavaScript") and any(t in topics for t in ["react", "vue", "nextjs", "frontend"]):
        return ("🎨 The UX Sculptor", "Crafts the digital experiences people actually touch. Detail-oriented, pixel-perfect, and user-obsessed.")
    if 0 <= hour <= 5 or hour >= 22:
        return ("🦉 The Night Owl Hacker", "While the world sleeps, this developer codes. Driven by focus and fueled by coffee at 2 AM.")
    if stats.get("forked_repos", 0) > repos * 2:
        return ("🔀 The Remixer", "Thrives on building on top of others' work — forking, customizing, and launching faster than anyone.")
    if repos > 20 and stars < 10:
        return ("⚡ The Prolific Builder", "Ships constantly. Not chasing stars — just building, experimenting, and shipping the next thing.")
    if top_lang in ("Go", "Rust", "C", "C++"):
        return ("⚙️ The Systems Craftsman", "Thinks in memory, performance, and concurrency. Where others use abstractions, this dev goes low-level.")
    return ("🧭 The Explorer", "Curious by nature, diverse in skill. Jumps across languages and domains, always learning something new.")


def _coding_time_descriptor(hour: int) -> str:
    if hour == -1:
        return "all hours of the day"
    if 5 <= hour < 9:
        return "the early morning"
    if 9 <= hour < 12:
        return "late morning"
    if 12 <= hour < 14:
        return "lunchtime"
    if 14 <= hour < 18:
        return "the afternoon"
    if 18 <= hour < 21:
        return "the evening"
    if 21 <= hour < 24:
        return "late night"
    return "the middle of the night"


def _build_dna_context(stats: dict) -> str:
    """Build a rich context string for AI prompting."""
    langs = stats.get("top_languages", {})
    lang_str = ", ".join(f"{k} ({v}%)" for k, v in list(langs.items())[:5]) or "unknown"
    archetype, _ = _classify_archetype(stats)

    return f"""
Developer: {stats['name']} (@{stats['username']})
Archetype: {archetype}
Account Age: {stats['account_age_years']} years on GitHub
Public Repos: {stats['own_repos']} original, {stats['forked_repos']} forked
Stars Earned: {stats['total_stars']}
Followers: {stats['followers']} | Following: {stats['following']}
Top Languages: {lang_str}
Top Topics: {', '.join(stats.get('top_topics', [])) or 'none'}
Peak Coding Time: {_coding_time_descriptor(stats.get('peak_coding_hour', -1))} on {stats.get('peak_coding_day', 'unknown days')}
Recent Activity: {stats.get('recent_pushes', 0)} pushes in last 90 events
Bio: {stats.get('bio', 'none')}
Company: {stats.get('company', 'independent')}
""".strip()


async def generate_dna_analysis(stats: dict) -> str:
    """Generate the full Developer DNA narrative."""
    archetype, archetype_desc = _classify_archetype(stats)
    context = _build_dna_context(stats)

    system = (
        "You are DevDNA, a witty and insightful developer personality analyst. "
        "You analyze GitHub data and write vivid, accurate, and entertaining developer profiles. "
        "Be specific — reference their actual languages, topics, and patterns. "
        "Tone: confident, fun, a bit like a personality test result mixed with a career coach."
    )

    prompt = f"""
Based on this developer's GitHub data, write their Developer DNA profile:

{context}

Structure your response as:
🧬 DEVELOPER DNA: [one punchy tagline]

⚡ ARCHETYPE: {archetype}
[2-3 sentences describing this archetype as it applies specifically to them]

💪 CORE STRENGTHS:
• [strength 1 — specific to their data]
• [strength 2]
• [strength 3]

🧠 THINKING STYLE:
[2 sentences about how they approach problems based on their patterns]

🚀 IMPACT SO FAR:
[1-2 sentences about their measurable GitHub footprint]

🎯 SIGNATURE MOVE:
[One sentence describing their most distinctive coding habit or pattern]
"""

    result = await _ai_generate(prompt, system)
    if result:
        return result

    # Fallback: pattern-based
    langs = stats.get("top_languages", {})
    top_lang = list(langs.keys())[0] if langs else "code"
    _, arch_desc = _classify_archetype(stats)
    return f"""🧬 DEVELOPER DNA: @{stats['username']} — The Digital Craftsperson

⚡ ARCHETYPE: {archetype}
{arch_desc}

💪 CORE STRENGTHS:
• {top_lang} mastery — {list(langs.values())[0] if langs else 0}% of their codebase
• {stats['own_repos']} original repos showing consistent creative output
• {stats['total_stars']} stars earned from the community

🧠 THINKING STYLE:
Builds systematically and ships with purpose. Peak productivity hits at {_coding_time_descriptor(stats.get('peak_coding_hour', -1))} on {stats.get('peak_coding_day', 'weekdays')}.

🚀 IMPACT SO FAR:
{stats['total_stars']} stars and {stats['followers']} followers after {stats['account_age_years']} years on GitHub.

🎯 SIGNATURE MOVE:
Consistently building in {top_lang} with a bias toward action over perfection."""


async def generate_tech_horoscope(stats: dict) -> str:
    """Generate a fun, personalized tech horoscope."""
    context = _build_dna_context(stats)

    system = (
        "You are TechOracle, a mystical yet surprisingly accurate tech prophecy generator. "
        "You blend real developer patterns with playful fortune-teller language. "
        "Be specific to their actual data. Keep it fun, a little dramatic, and oddly accurate."
    )

    prompt = f"""
Based on this GitHub developer's data, write their Tech Horoscope for 2026:

{context}

Format:
🔮 TECH HOROSCOPE FOR @{stats['username']} — 2026

✨ YOUR COSMIC TECH ALIGNMENT:
[2 sentences about their overall tech destiny this year, based on their patterns]

⚠️ BEWARE:
[One specific, funny warning based on their actual habits — e.g., if they code at night, warn about sleep debt]

🌱 YOUR NEXT EVOLUTION:
[One technology or skill they should explore next, based on their current stack]

💫 LUCKY FRAMEWORK:
[A specific framework or tool that aligns with their trajectory]

🏆 PROPHECY:
[One bold, specific prediction for what they'll build or achieve this year]
"""

    result = await _ai_generate(prompt, system)
    if result:
        return result

    # Fallback
    langs = list(stats.get("top_languages", {}).keys())
    next_lang = "Rust" if "Python" in langs else "Python"
    return f"""🔮 TECH HOROSCOPE FOR @{stats['username']} — 2026

✨ YOUR COSMIC TECH ALIGNMENT:
The stars have read your {stats['own_repos']} repositories and speak clearly: a major project is on the horizon. Your {stats['account_age_years']}-year journey has been preparation for your most impactful year yet.

⚠️ BEWARE:
Your {_coding_time_descriptor(stats.get('peak_coding_hour', -1))} coding sessions may lead to legendary commits but mysterious bugs that only appear in daylight.

🌱 YOUR NEXT EVOLUTION:
The cosmos points toward {next_lang} — your current stack has prepared you perfectly for this leap.

💫 LUCKY FRAMEWORK:
Based on your trajectory, FastAPI or MCP SDK will bring you unexpected joy this year.

🏆 PROPHECY:
Before 2026 ends, you will ship something that earns more stars than your current total of {stats['total_stars']}. The community is waiting."""


async def generate_comparison(stats1: dict, stats2: dict) -> str:
    """Compare two developers and calculate compatibility."""
    ctx1 = _build_dna_context(stats1)
    ctx2 = _build_dna_context(stats2)
    arch1, _ = _classify_archetype(stats1)
    arch2, _ = _classify_archetype(stats2)

    # Pattern-based compatibility score
    langs1 = set(stats1.get("top_languages", {}).keys())
    langs2 = set(stats2.get("top_languages", {}).keys())
    shared_langs = langs1 & langs2
    topics1 = set(stats1.get("top_topics", []))
    topics2 = set(stats2.get("top_topics", []))
    shared_topics = topics1 & topics2

    # Score formula
    lang_score = min(len(shared_langs) * 15, 40)
    topic_score = min(len(shared_topics) * 10, 30)
    time_diff = abs(stats1.get("peak_coding_hour", 12) - stats2.get("peak_coding_hour", 12))
    time_score = max(0, 20 - time_diff)
    base_score = lang_score + topic_score + time_score + 10
    compatibility = min(base_score, 99)

    system = (
        "You are a developer compatibility analyst. You write witty, insightful comparisons "
        "between two developers based on their GitHub data. Be specific, fair, and entertaining."
    )

    prompt = f"""
Compare these two GitHub developers:

DEVELOPER 1:
{ctx1}

DEVELOPER 2:
{ctx2}

Compatibility Score (pre-calculated): {compatibility}%
Shared Languages: {', '.join(shared_langs) if shared_langs else 'none'}
Shared Topics: {', '.join(shared_topics) if shared_topics else 'none'}

Write a compatibility report:

⚔️ DEVELOPER COMPATIBILITY REPORT
@{stats1['username']} ({arch1}) vs @{stats2['username']} ({arch2})

🤝 COMPATIBILITY SCORE: {compatibility}%
[One sentence verdict]

🔗 WHAT THEY SHARE:
[2 specific things in common based on their data]

⚡ WHERE THEY CLASH:
[2 specific differences that could create tension OR creative friction]

🚀 DREAM PROJECT TOGETHER:
[One specific project they could build together that plays to both their strengths]

🎯 COLLABORATION VERDICT:
[One punchy final line]
"""

    result = await _ai_generate(prompt, system)
    if result:
        return result

    # Fallback
    return f"""⚔️ DEVELOPER COMPATIBILITY REPORT
@{stats1['username']} ({arch1}) vs @{stats2['username']} ({arch2})

🤝 COMPATIBILITY SCORE: {compatibility}%
{"A powerful alliance — shared DNA, shared vision." if compatibility > 70 else "Different worlds, but difference drives innovation."}

🔗 WHAT THEY SHARE:
• Common languages: {', '.join(shared_langs) if shared_langs else 'Different stacks — complementary rather than overlapping'}
• Both committed to open source with {stats1['own_repos'] + stats2['own_repos']} combined repos

⚡ WHERE THEY CLASH:
• @{stats1['username']} peaks at {_coding_time_descriptor(stats1.get('peak_coding_hour', 12))} — @{stats2['username']} at {_coding_time_descriptor(stats2.get('peak_coding_hour', 12))}
• Different scale: {stats1['total_stars']} vs {stats2['total_stars']} stars earned

🚀 DREAM PROJECT TOGETHER:
An open-source tool combining {list(langs1)[0] if langs1 else 'their'} expertise with {list(langs2)[0] if langs2 else 'cross-platform'} reach.

🎯 COLLABORATION VERDICT:
{"Ship it. This collab has the makings of a legendary repo." if compatibility > 70 else "Worth a try — contrasting styles often produce breakthrough work."}"""


def generate_dev_card(stats: dict) -> str:
    """Generate a formatted ASCII dev card."""
    archetype, _ = _classify_archetype(stats)
    langs = stats.get("top_languages", {})
    top_langs = "  |  ".join(f"{k} {v}%" for k, v in list(langs.items())[:3]) or "—"

    name = (stats.get("name") or stats.get("username") or "Unknown")[:30]
    username = stats.get("username", "")
    bio_raw = stats.get("bio") or ""
    bio = bio_raw[:48] + ("..." if len(bio_raw) > 48 else "")

    stars = stats.get("total_stars", 0)
    followers = stats.get("followers", 0)
    repos = stats.get("own_repos", 0)
    age = stats.get("account_age_years", 0)
    peak_day = stats.get("peak_coding_day", "?")[:9]
    peak_time = _coding_time_descriptor(stats.get("peak_coding_hour", -1))
    url = f"github.com/{username}"

    W = 52  # inner width

    def row(content: str) -> str:
        return f"║  {content:<{W}}║"

    sep = "╠" + "═" * (W + 2) + "╣"
    top = "╔" + "═" * (W + 2) + "╗"
    bot = "╚" + "═" * (W + 2) + "╝"
    title = "🧬  DevDNA DEVELOPER CARD"

    lines = [
        top,
        row(title.center(W - 2)),
        sep,
        row(f"👤  {name}"),
        row(f"🔗  {url}"),
        row(f"💬  {bio}"),
        sep,
        row(f"⚡  {archetype}"),
        sep,
        row(f"📅  {age} yrs on GitHub    ⭐ {stars:,} stars"),
        row(f"📦  {repos} original repos   👥 {followers:,} followers"),
        row(f"🕐  Peak: {peak_day}, {peak_time}"),
        sep,
        row(f"💻  {top_langs}"),
        bot,
    ]
    return "\n".join(lines)
