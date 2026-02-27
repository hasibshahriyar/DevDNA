"""
GitHub API client for DevDNA.
Fetches developer profile, repositories, languages, and activity data.
"""

import httpx
import os
from typing import Optional

GITHUB_API = "https://api.github.com"


def _headers() -> dict:
    token = os.getenv("GITHUB_TOKEN", "")
    headers = {"Accept": "application/vnd.github.v3+json"}
    if token:
        headers["Authorization"] = f"Bearer {token}"
    return headers


async def get_user(username: str) -> dict:
    """Fetch basic GitHub user profile."""
    async with httpx.AsyncClient() as client:
        resp = await client.get(f"{GITHUB_API}/users/{username}", headers=_headers())
        resp.raise_for_status()
        return resp.json()


async def get_repos(username: str, max_repos: int = 100) -> list[dict]:
    """Fetch public repositories sorted by recently updated."""
    async with httpx.AsyncClient() as client:
        repos = []
        page = 1
        while len(repos) < max_repos:
            resp = await client.get(
                f"{GITHUB_API}/users/{username}/repos",
                headers=_headers(),
                params={"sort": "updated", "per_page": 30, "page": page, "type": "owner"},
            )
            resp.raise_for_status()
            batch = resp.json()
            if not batch:
                break
            repos.extend(batch)
            page += 1
            if len(batch) < 30:
                break
        return repos[:max_repos]


async def get_languages(repos: list[dict]) -> dict[str, int]:
    """Aggregate language byte counts across all repos."""
    totals: dict[str, int] = {}
    async with httpx.AsyncClient() as client:
        for repo in repos[:30]:  # limit to avoid rate limit
            if repo.get("fork"):
                continue
            url = repo.get("languages_url", "")
            if not url:
                continue
            resp = await client.get(url, headers=_headers())
            if resp.status_code != 200:
                continue
            for lang, count in resp.json().items():
                totals[lang] = totals.get(lang, 0) + count
    return dict(sorted(totals.items(), key=lambda x: x[1], reverse=True))


async def get_events(username: str) -> list[dict]:
    """Fetch recent public events (up to 90 days)."""
    async with httpx.AsyncClient() as client:
        resp = await client.get(
            f"{GITHUB_API}/users/{username}/events/public",
            headers=_headers(),
            params={"per_page": 100},
        )
        if resp.status_code != 200:
            return []
        return resp.json()


def compute_stats(user: dict, repos: list[dict], languages: dict, events: list[dict]) -> dict:
    """Compute aggregated developer statistics."""
    own_repos = [r for r in repos if not r.get("fork")]
    forked_repos = [r for r in repos if r.get("fork")]

    total_stars = sum(r.get("stargazers_count", 0) for r in own_repos)
    total_forks = sum(r.get("forks_count", 0) for r in own_repos)

    # Topics
    all_topics: list[str] = []
    for r in own_repos:
        all_topics.extend(r.get("topics", []))
    topic_counts: dict[str, int] = {}
    for t in all_topics:
        topic_counts[t] = topic_counts.get(t, 0) + 1
    top_topics = sorted(topic_counts, key=lambda x: topic_counts[x], reverse=True)[:10]

    # Commit patterns from events
    hour_counts = [0] * 24
    day_counts = [0] * 7  # 0=Monday
    push_count = 0
    for event in events:
        if event.get("type") == "PushEvent":
            push_count += 1
            created = event.get("created_at", "")
            if created:
                from datetime import datetime
                dt = datetime.fromisoformat(created.replace("Z", "+00:00"))
                hour_counts[dt.hour] += 1
                day_counts[dt.weekday()] += 1

    peak_hour = hour_counts.index(max(hour_counts)) if any(hour_counts) else -1
    days = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
    peak_day = days[day_counts.index(max(day_counts))] if any(day_counts) else "Throughout the week"

    # Language distribution %
    lang_total = sum(languages.values()) or 1
    lang_pct = {k: round(v / lang_total * 100, 1) for k, v in list(languages.items())[:8]}

    # README quality heuristic
    has_readme = any(
        r.get("name", "").upper() in ("README", "README.MD") or
        (r.get("description") or "") != ""
        for r in own_repos[:10]
    )

    return {
        "username": user.get("login"),
        "name": user.get("name") or user.get("login"),
        "bio": user.get("bio") or "",
        "company": user.get("company") or "",
        "location": user.get("location") or "",
        "blog": user.get("blog") or "",
        "followers": user.get("followers", 0),
        "following": user.get("following", 0),
        "public_repos": user.get("public_repos", 0),
        "account_age_years": _account_age(user.get("created_at", "")),
        "own_repos": len(own_repos),
        "forked_repos": len(forked_repos),
        "total_stars": total_stars,
        "total_forks": total_forks,
        "top_languages": lang_pct,
        "top_topics": top_topics,
        "peak_coding_hour": peak_hour,
        "peak_coding_day": peak_day,
        "recent_pushes": push_count,
        "hireable": user.get("hireable"),
        "avatar_url": user.get("avatar_url"),
        "profile_url": f"https://github.com/{user.get('login')}",
    }


def _account_age(created_at: str) -> float:
    if not created_at:
        return 0.0
    from datetime import datetime, timezone
    dt = datetime.fromisoformat(created_at.replace("Z", "+00:00"))
    now = datetime.now(timezone.utc)
    return round((now - dt).days / 365.25, 1)


_cache: dict[str, dict] = {}

async def fetch_all(username: str) -> dict:
    """Main entry: fetch everything and return computed stats."""
    key = username.lower()
    if key in _cache:
        return _cache[key]
    user = await get_user(username)
    repos = await get_repos(username)
    languages = await get_languages(repos)
    events = await get_events(username)
    result = compute_stats(user, repos, languages, events)
    _cache[key] = result
    return result
