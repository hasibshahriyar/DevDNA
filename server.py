"""
DevDNA MCP Server
=================
An MCP server that analyzes GitHub developer profiles and generates
AI-powered Developer DNA profiles, tech horoscopes, and compatibility reports.

Connect this to GitHub Copilot in VS Code to analyze any developer directly
from the Copilot Chat panel!

Tools:
  - analyze_developer     → Full Developer DNA profile
  - tech_horoscope        → Personalized 2026 tech prediction
  - compare_developers    → Compatibility score between two devs
  - get_dev_card          → Quick formatted stats card
"""

from mcp.server.fastmcp import FastMCP
from dotenv import load_dotenv
import github_client
import analyzer

load_dotenv()

mcp = FastMCP(
    "DevDNA",
    instructions=(
        "DevDNA analyzes GitHub developer profiles and generates fun, insightful "
        "personality reports. Use 'analyze_developer' to get a full DNA profile, "
        "'tech_horoscope' for 2026 predictions, 'compare_developers' to see how "
        "two devs work together, or 'get_dev_card' for a quick stats snapshot."
    ),
)


@mcp.tool()
async def analyze_developer(username: str) -> str:
    """
    Analyze a GitHub developer's coding DNA — their personality, archetype,
    strengths, thinking style, and unique development patterns.

    Args:
        username: GitHub username to analyze (e.g. 'leestott', 'torvalds', 'gvanrossum')

    Returns:
        A rich Developer DNA profile with archetype, strengths, and signature style.
    """
    try:
        stats = await github_client.fetch_all(username)
        return await analyzer.generate_dna_analysis(stats)
    except Exception as e:
        return f"❌ Could not analyze @{username}: {str(e)}\nMake sure the username exists and is a public GitHub account."


@mcp.tool()
async def tech_horoscope(username: str) -> str:
    """
    Generate a personalized 2026 tech horoscope for a GitHub developer.
    Predicts their technical trajectory, lucky frameworks, and what they'll build next
    — based entirely on their real GitHub data patterns.

    Args:
        username: GitHub username (e.g. 'leestott', 'gvanrossum')

    Returns:
        A fun, oddly accurate tech horoscope for 2026.
    """
    try:
        stats = await github_client.fetch_all(username)
        return await analyzer.generate_tech_horoscope(stats)
    except Exception as e:
        return f"❌ Could not generate horoscope for @{username}: {str(e)}"


@mcp.tool()
async def compare_developers(username1: str, username2: str) -> str:
    """
    Compare two GitHub developers and calculate their collaboration compatibility score.
    Finds shared skills, highlights differences, and suggests what they could build together.

    Args:
        username1: First GitHub username
        username2: Second GitHub username

    Returns:
        A compatibility report with score, shared strengths, and a dream project idea.
    """
    try:
        import asyncio
        stats1, stats2 = await asyncio.gather(
            github_client.fetch_all(username1),
            github_client.fetch_all(username2),
        )
        return await analyzer.generate_comparison(stats1, stats2)
    except Exception as e:
        return f"❌ Could not compare developers: {str(e)}"


@mcp.tool()
async def get_dev_card(username: str) -> str:
    """
    Get a quick, formatted Developer Card for a GitHub user — a snapshot of
    their key stats, top languages, archetype, and coding schedule at a glance.

    Args:
        username: GitHub username

    Returns:
        A formatted ASCII dev card with stats and personality archetype.
    """
    try:
        stats = await github_client.fetch_all(username)
        return analyzer.generate_dev_card(stats)
    except Exception as e:
        return f"❌ Could not generate dev card for @{username}: {str(e)}"


if __name__ == "__main__":
    mcp.run()
