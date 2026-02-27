"""
DevDNA Demo Runner
==================
Runs all 4 DevDNA tools in sequence for demo/recording purposes.
Just run:  python demo.py
Then screen-record the output!
"""

import asyncio
import sys
import time

# Add color support on Windows
import os
os.system("")  # enables ANSI codes on Windows

CYAN    = "\033[96m"
YELLOW  = "\033[93m"
GREEN   = "\033[92m"
MAGENTA = "\033[95m"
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


async def run_demo():
    import github_client
    import analyzer
    from dotenv import load_dotenv
    load_dotenv()

    print(BANNER)
    time.sleep(0.8)

    # ── Demo 1: analyze_developer ──────────────────────────────
    print_section("🔬  TOOL 1 of 4 — analyze_developer('leestott')", CYAN)
    print(f"{DIM}> Fetching GitHub data for @leestott...{RESET}")

    try:
        stats_lee = await github_client.fetch_all("leestott")
    except Exception as e:
        if "403" in str(e) or "rate limit" in str(e).lower():
            print(f"\n{YELLOW}{BOLD}⚠️  GitHub API rate limit reached (60 requests/hour without a token).{RESET}")
            print(f"{YELLOW}   Fix in 30 seconds:{RESET}")
            print(f"   1. Go to: {CYAN}https://github.com/settings/tokens{RESET}")
            print(f"   2. Generate new token (classic) with: {GREEN}public_repo + read:user{RESET}")
            print(f"   3. Copy the token and run:  {CYAN}echo GITHUB_TOKEN=your_token > .env{RESET}")
            print(f"   4. Then re-run: {GREEN}python demo.py{RESET}\n")
            print(f"{DIM}   With a token: 5,000 req/hr + free AI narratives via GitHub Models{RESET}\n")
        else:
            print(f"\n❌ Error: {e}\n")
        return
    print(f"{GREEN}✓ Fetched {stats_lee['own_repos']} repos, {stats_lee['total_stars']} stars, {len(stats_lee['top_languages'])} languages{RESET}\n")
    time.sleep(0.3)

    print(f"{DIM}> Generating Developer DNA...{RESET}\n")
    dna = await analyzer.generate_dna_analysis(stats_lee)
    print_typing(dna, delay=0.005)
    time.sleep(1.0)

    # ── Demo 2: get_dev_card ───────────────────────────────────
    print_section("🃏  TOOL 2 of 4 — get_dev_card('leestott')", MAGENTA)
    card = analyzer.generate_dev_card(stats_lee)
    print_typing(card, delay=0.003)
    time.sleep(1.0)

    # ── Demo 3: tech_horoscope ─────────────────────────────────
    print_section("🔮  TOOL 3 of 4 — tech_horoscope('leestott')", YELLOW)
    print(f"{DIM}> Consulting the Tech Oracle...{RESET}\n")
    horoscope = await analyzer.generate_tech_horoscope(stats_lee)
    print_typing(horoscope, delay=0.006)
    time.sleep(1.0)

    # ── Demo 4: compare_developers ────────────────────────────
    # Using aycabas — organizer of Agents League 2026!
    user2 = "aycabas"
    print_section(f"⚔️   TOOL 4 of 4 — compare_developers('leestott', '{user2}')", GREEN)
    print(f"{DIM}> Fetching GitHub data for @{user2} (Agents League organizer!)...{RESET}")
    try:
        stats2 = await github_client.fetch_all(user2)
        print(f"{GREEN}✓ Fetched @{user2} — {stats2['own_repos']} repos, {stats2['total_stars']:,} stars{RESET}\n")
        time.sleep(0.3)
        print(f"{DIM}> Calculating compatibility...{RESET}\n")
        comparison = await analyzer.generate_comparison(stats_lee, stats2)
    except Exception as e:
        if "rate limit" in str(e).lower() or "403" in str(e):
            print(f"{YELLOW}⚠  GitHub API rate limit reached (60 req/hr without token).{RESET}")
            print(f"{YELLOW}   Add GITHUB_TOKEN to .env for 5,000 req/hr + AI narratives.{RESET}\n")
            # Demo with cached data
            comparison = await analyzer.generate_comparison(stats_lee, stats_lee)
        else:
            comparison = f"Could not fetch @{user2}: {e}"
    print_typing(comparison, delay=0.005)
    time.sleep(1.0)

    # ── Footer ─────────────────────────────────────────────────
    print(f"\n{CYAN}{BOLD}{'═' * 64}")
    print("  🧬  DevDNA — Built for Agents League 2026 (Creative Apps)")
    print("  🔌  Works as an MCP server inside GitHub Copilot in VS Code")
    print("  🐙  github.com/microsoft/agentsleague")
    print(f"{'═' * 64}{RESET}\n")


if __name__ == "__main__":
    asyncio.run(run_demo())
