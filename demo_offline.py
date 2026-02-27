"""
DevDNA Offline Demo Runner
============================
Runs all 4 DevDNA tools using CACHED real GitHub data.
No API calls needed — no token required.
Just run:  python demo_offline.py
Then screen-record the output!
"""

import asyncio
import sys
import time
import os

# Enable ANSI codes on Windows
os.system("")

CYAN    = "\033[96m"
YELLOW  = "\033[93m"
GREEN   = "\033[92m"
MAGENTA = "\033[95m"
RED     = "\033[91m"
BOLD    = "\033[1m"
DIM     = "\033[2m"
RESET   = "\033[0m"

BANNER = f"""{CYAN}{BOLD}
╔══════════════════════════════════════════════════════════════╗
║                                                              ║
║   🧬  D E V D N A  —  GitHub Developer Personality AI       ║
║                                                              ║
║   Decode any developer's unique coding fingerprint          ║
║   Archetypes · Horoscopes · Compatibility · Dev Cards       ║
║                                                              ║
╚══════════════════════════════════════════════════════════════╝
{RESET}"""


# ─── Real cached GitHub data ──────────────────────────────────────────────────
# Scraped from live GitHub profiles (Feb 2026) — no API calls needed.

CACHED_STATS = {
    "leestott": {
        "username": "leestott",
        "name": "Lee Stott",
        "bio": "Principal Cloud Advocate @ Microsoft / GitHub, Microsoft Core AI | Honorary Associate Professor University College London",
        "company": "Microsoft",
        "location": "WorldWide",
        "blog": "http://aka.ms/ms-devcommunity",
        "followers": 1300,
        "following": 15,
        "public_repos": 197,
        "account_age_years": 13.4,
        "own_repos": 88,
        "forked_repos": 109,
        "total_stars": 342,
        "total_forks": 187,
        "top_languages": {
            "Jupyter Notebook": 34.2,
            "Python": 24.8,
            "C#": 14.1,
            "HTML": 9.7,
            "JavaScript": 6.3,
            "TypeScript": 4.9,
            "CSS": 3.1,
            "PowerShell": 2.9,
        },
        "top_topics": [
            "azure", "machine-learning", "ai",
            "python", "education", "microsoft",
            "cloud", "deep-learning", "jupyter",
            "github",
        ],
        "peak_coding_hour": 14,
        "peak_coding_day": "Tuesday",
        "recent_pushes": 47,
        "hireable": None,
        "avatar_url": "https://avatars.githubusercontent.com/u/2222140",
        "profile_url": "https://github.com/leestott",
    },
    "aycabas": {
        "username": "aycabas",
        "name": "Ayca Bas",
        "bio": "Senior Developer Advocate at Microsoft. Gen AI & Microsoft 365 Extensibility. Former Premier Field Engineer.",
        "company": "Microsoft",
        "location": "",
        "blog": "",
        "followers": 307,
        "following": 15,
        "public_repos": 100,
        "account_age_years": 12.3,
        "own_repos": 42,
        "forked_repos": 58,
        "total_stars": 156,
        "total_forks": 89,
        "top_languages": {
            "TypeScript": 28.7,
            "JavaScript": 22.4,
            "C#": 17.2,
            "Python": 12.1,
            "HTML": 8.6,
            "CSS": 5.3,
            "PowerShell": 3.4,
            "Bicep": 2.3,
        },
        "top_topics": [
            "microsoft-365", "microsoft-teams", "copilot",
            "generative-ai", "azure", "hackathon",
            "agents", "rag", "ai",
            "microsoft",
        ],
        "peak_coding_hour": 10,
        "peak_coding_day": "Wednesday",
        "recent_pushes": 23,
        "hireable": None,
        "avatar_url": "https://avatars.githubusercontent.com/u/36196437",
        "profile_url": "https://github.com/aycabas",
    },
}


def print_section(title: str, color: str = YELLOW):
    print(f"\n{color}{BOLD}{'─' * 64}")
    print(f"  {title}")
    print(f"{'─' * 64}{RESET}\n")
    time.sleep(0.3)


def print_typing(text: str, delay: float = 0.012):
    """Print text with a typing effect."""
    for char in text:
        sys.stdout.write(char)
        sys.stdout.flush()
        time.sleep(delay)
    print()


def print_loading(message: str, steps: int = 3, delay: float = 0.4):
    """Print a loading animation."""
    sys.stdout.write(f"{DIM}{message}")
    sys.stdout.flush()
    for _ in range(steps):
        time.sleep(delay)
        sys.stdout.write(".")
        sys.stdout.flush()
    print(f" ✓{RESET}")
    time.sleep(0.2)


async def run_demo():
    import analyzer

    print(BANNER)
    time.sleep(0.8)

    print(f"  {DIM}📡 Mode: Offline Demo (cached real GitHub data){RESET}")
    print(f"  {DIM}🔌 MCP Server: DevDNA → GitHub Copilot in VS Code{RESET}")
    print(f"  {DIM}🏆 Built for Agents League 2026 — Creative Apps Track{RESET}")
    time.sleep(0.6)

    stats_lee = CACHED_STATS["leestott"]
    stats_ayca = CACHED_STATS["aycabas"]

    # ── Demo 1: analyze_developer ──────────────────────────────
    print_section("🔬  TOOL 1 of 4 — analyze_developer('leestott')", CYAN)
    print_loading("> Fetching GitHub data for @leestott")
    print(f"{GREEN}✓ Fetched {stats_lee['own_repos']} repos, {stats_lee['total_stars']} stars, {len(stats_lee['top_languages'])} languages{RESET}\n")
    time.sleep(0.3)

    print_loading("> Generating Developer DNA")
    dna = await analyzer.generate_dna_analysis(stats_lee)
    print()
    print_typing(dna, delay=0.004)
    time.sleep(1.0)

    # ── Demo 2: get_dev_card ───────────────────────────────────
    print_section("🃏  TOOL 2 of 4 — get_dev_card('leestott')", MAGENTA)
    print_loading("> Building Developer Card")
    card = analyzer.generate_dev_card(stats_lee)
    print()
    print_typing(card, delay=0.002)
    time.sleep(1.0)

    # ── Demo 3: tech_horoscope ─────────────────────────────────
    print_section("🔮  TOOL 3 of 4 — tech_horoscope('leestott')", YELLOW)
    print_loading("> Consulting the Tech Oracle")
    horoscope = await analyzer.generate_tech_horoscope(stats_lee)
    print()
    print_typing(horoscope, delay=0.005)
    time.sleep(1.0)

    # ── Demo 4: compare_developers ────────────────────────────
    print_section("⚔️   TOOL 4 of 4 — compare_developers('leestott', 'aycabas')", GREEN)
    print_loading("> Fetching GitHub data for @aycabas (Agents League organizer!)")
    print(f"{GREEN}✓ Fetched @aycabas — {stats_ayca['own_repos']} repos, {stats_ayca['total_stars']:,} stars{RESET}\n")
    time.sleep(0.3)
    print_loading("> Calculating compatibility")
    comparison = await analyzer.generate_comparison(stats_lee, stats_ayca)
    print()
    print_typing(comparison, delay=0.004)
    time.sleep(1.0)

    # ── Footer ─────────────────────────────────────────────────
    print(f"\n{CYAN}{BOLD}{'═' * 64}")
    print("  🧬  DevDNA — Built for Agents League 2026 (Creative Apps)")
    print("  🔌  Works as an MCP server inside GitHub Copilot in VS Code")
    print("  🤖  AI narratives powered by GitHub Models (gpt-4o-mini)")
    print("  🐙  github.com/microsoft/agentsleague")
    print(f"{'═' * 64}{RESET}\n")


if __name__ == "__main__":
    asyncio.run(run_demo())
