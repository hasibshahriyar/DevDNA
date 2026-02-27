# 🧬 DevDNA — GitHub Developer Personality Analyzer

> *"Every developer has a unique DNA. DevDNA reads yours."*

An MCP server that plugs directly into **GitHub Copilot in VS Code** and turns any GitHub profile into a vivid developer personality report — archetypes, tech horoscopes, compatibility scores, and more.

Built for the **[Agents League 2026](https://github.com/microsoft/agentsleague)** — Creative Apps Track.  
Developed with **GitHub Copilot** (Agent Mode, Chat, Inline suggestions).

---

## 🎯 What It Does

Ask GitHub Copilot in VS Code:
- *"Analyze the developer leestott"* → Full DNA profile with archetype, strengths, coding style
- *"Give me a tech horoscope for torvalds"* → Personalized 2026 tech prediction
- *"Compare leestott and gvanrossum"* → Compatibility score + dream project idea
- *"Show me the dev card for leestott"* → Quick ASCII stats card

No UI needed. Copilot Chat **is** your interface.

---

## 🧬 The Four Tools

| Tool | What It Does |
|------|-------------|
| `analyze_developer(username)` | Full Developer DNA — archetype, strengths, thinking style, signature patterns |
| `tech_horoscope(username)` | Fun yet oddly accurate 2026 tech prediction based on real GitHub patterns |
| `compare_developers(user1, user2)` | Compatibility score, shared skills, clash points, dream collab project |
| `get_dev_card(username)` | Quick formatted ASCII card with key stats at a glance |

---

## 🚀 Quick Start

### 1. Clone & Install

```bash
git clone https://github.com/YOUR_USERNAME/devdna.git
cd devdna
python -m venv .venv
.venv\Scripts\activate        # Windows
# source .venv/bin/activate   # Mac/Linux
pip install -r requirements.txt
```

### 2. Set Up Your GitHub Token (Optional but Recommended)

```bash
cp .env.example .env
# Edit .env and add your GitHub token
```

Get a free token at [github.com/settings/tokens](https://github.com/settings/tokens)  
Required scopes: `public_repo`, `read:user`

> **Without a token:** Works fine, 60 API requests/hour, pattern-based analysis  
> **With a token:** 5,000 requests/hour + AI-powered narratives via [GitHub Models](https://github.com/marketplace/models) (free!)

### 3. Connect to GitHub Copilot in VS Code

Add to your VS Code `settings.json`:

```json
{
  "mcp": {
    "servers": {
      "devdna": {
        "type": "stdio",
        "command": "python",
        "args": ["E:/DevDNA/server.py"],
        "env": {
          "GITHUB_TOKEN": "your_token_here"
        }
      }
    }
  }
}
```

Or use the MCP CLI to run it:

```bash
mcp dev server.py
```

### 4. Start Asking Copilot!

Open GitHub Copilot Chat (`Ctrl+Shift+I`) and try:

```
Analyze the developer leestott
```

```
Give leestott a tech horoscope for 2026
```

```
Compare leestott and gvanrossum — how compatible are they?
```

```
Show me the dev card for torvalds
```

---

## 🏗️ Architecture

```
devdna/
├── server.py          # MCP server — 4 tools exposed to GitHub Copilot
├── github_client.py   # GitHub API client — fetches profile, repos, languages, events
├── analyzer.py        # Analysis engine — archetypes, AI narratives, compatibility
├── requirements.txt
├── .env.example
└── README.md
```

**Data Flow:**
```
Copilot Chat → MCP Tool Call → github_client (GitHub API)
                                     ↓
                              analyzer (pattern analysis)
                                     ↓
                        GitHub Models API (gpt-4o-mini, free)
                                     ↓
                        Rich narrative → back to Copilot Chat
```

---

## 🧠 Developer Archetypes

DevDNA classifies developers into 11 archetypes based on their actual GitHub patterns:

| Archetype | Profile |
|-----------|---------|
| 🌟 Open Source Legend | High followers/stars, community impact |
| 🏗️ The Architect | Long tenure, many original repos |
| 🤖 AI Whisperer | ML/AI topics, Python/Jupyter |
| 🔐 The Guardian | Security/CTF focus |
| 📊 The Data Sage | Data science patterns |
| 🎨 The UX Sculptor | Frontend-heavy, TypeScript/React |
| 🦉 The Night Owl Hacker | Peak activity 10PM–4AM |
| 🔀 The Remixer | High fork ratio |
| ⚡ The Prolific Builder | Many repos, constantly shipping |
| ⚙️ The Systems Craftsman | Go/Rust/C/C++ specialist |
| 🧭 The Explorer | Diverse languages, multi-domain |

---

## 🤖 AI-Powered Analysis

When a GitHub token is provided, DevDNA uses the **[GitHub Models API](https://github.com/marketplace/models)** (free with your GitHub account) to power:
- Vivid personality narratives
- Accurate tech horoscopes
- Compatibility stories

Without a token, it falls back to smart pattern-based generation — still detailed, just deterministic.

---

## 🔒 Security

- No credentials stored — uses environment variables only
- Only reads **public** GitHub data
- No PII collected or stored
- `.env` is in `.gitignore`

---

## 🛠️ Built With GitHub Copilot

This project was built using:
- **GitHub Copilot Agent Mode** — scaffolded the full architecture
- **Copilot Chat** — designed the archetype classification system
- **Copilot Inline Suggestions** — completed API calls and data transformations
- **MCP SDK** (`mcp[cli]`) — server framework
- **GitHub Models API** — AI narratives (free tier)
- **GitHub REST API** — developer data (free, no key required for basics)

---

## 📄 License

MIT — see [LICENSE](LICENSE)

---

## 🏆 Agents League 2026

Built for the **Creative Apps** track of [Agents League](https://github.com/microsoft/agentsleague) by Microsoft.

> Submission deadline: March 1, 2026
