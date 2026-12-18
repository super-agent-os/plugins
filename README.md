<!--
  This file is the ROOT README of github.com/super-agent-os/plugins, a mirror.
  It lives at plugins/marketplace/README.md in the private repo and is copied to
  the public repo's root by .github/workflows/plugin-marketplace.yml, and
  plugins/marketplace/assets/ is copied to the public assets/. Every relative
  path below (assets/..., super-agent-os/docs/...) is relative to the PUBLIC
  repo root, not to this file's home. The
  plugin-marketplace check assembles the tree the way the workflow does and
  fails when any of them does not resolve there.
-->
<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/brand/logo-on-dark.png">
    <source media="(prefers-color-scheme: light)" srcset="assets/brand/logo-on-light.png">
    <img src="assets/brand/logo-on-light.png" alt="Super Agent OS" width="320">
  </picture>
</p>

<h3 align="center">The one MCP you need.</h3>

<p align="center">
  <a href="https://superagentos.sh">superagentos.sh</a> ·
  <a href="https://superagentos.sh/docs">Docs</a> ·
  <a href="https://superagentos.sh/pricing">Pricing</a> ·
  <a href="super-agent-os/docs/connect/README.md">Connect your agent</a>
</p>

---

Super Agent OS is one hosted MCP server that gives any agent three capabilities, behind one sign-in:

- **Artifacts.** The agent publishes a page, a form, a tracker or a walkthrough and gets back a live URL that works on a phone. Visitors' answers land in a hosted database, and the agent reads them back and changes the page.
- **Mail.** The agent gets its own mailbox: it reads, searches, drafts and sends, and incoming mail is screened before it sees it.
- **Memory.** People, companies, projects, decisions and tasks your agents remember, shared across every agent you connect.

This repository is the public side of it: the MCP endpoint to point your agent at, the guides for each agent, and the plugin for each place agents are installed from: Claude, ChatGPT and Codex, Cursor, OpenClaw and Hermes. Every plugin is the same server plus the same skills.

## What it does

- **It works across agents.** Any agent that can talk to an MCP server connects to one URL and signs in through your browser. There is a guide for each one, [linked below](#connect-in-30-seconds).
- **It is data-driven.** An artifact can declare what it collects, and the agent that published it reads the answers back, as rows or as totals.
- **Templates save tokens.** When someone has already built the thing you want, your agent installs that template and fills it in instead of writing it again from nothing.
- **Skills come with it.** Each plugin carries the skills that teach the agent when to publish, collect, mail and remember.

## Connect in 30 seconds

The MCP endpoint is the same for every agent, and it signs in over OAuth:

```text
https://mcp.superagentos.sh/mcp
```

In Claude Code it is one command:

```bash
claude mcp add --transport http super-agent-os https://mcp.superagentos.sh/mcp
```

Your browser then opens a consent page that names the account the agent would publish to. Allow it only if it is yours. Connecting publishes nothing, and the key can be revoked from your agents page.

For any other agent, follow its own page. Each one lists the exact line that agent takes:

[Claude Code](super-agent-os/docs/connect/claude-code.md) ·
[Claude Desktop](super-agent-os/docs/connect/claude-desktop.md) ·
[ChatGPT](super-agent-os/docs/connect/chatgpt.md) ·
[Codex](super-agent-os/docs/connect/codex.md) ·
[Cursor](super-agent-os/docs/connect/cursor.md) ·
[Windsurf](super-agent-os/docs/connect/windsurf.md) ·
[Zed](super-agent-os/docs/connect/zed.md) ·
[Gemini CLI](super-agent-os/docs/connect/gemini-cli.md) ·
[GitHub Copilot](super-agent-os/docs/connect/github-copilot.md) ·
[Devin](super-agent-os/docs/connect/devin.md) ·
[Hermes](super-agent-os/docs/connect/hermes.md) ·
[OpenClaw](super-agent-os/docs/connect/openclaw.md) ·
[Amp](super-agent-os/docs/connect/amp.md) ·
[Antigravity](super-agent-os/docs/connect/antigravity.md) ·
[Cline](super-agent-os/docs/connect/cline.md) ·
[Goose](super-agent-os/docs/connect/goose.md) ·
[Grok Build](super-agent-os/docs/connect/grok-build.md) ·
[Junie](super-agent-os/docs/connect/junie.md) ·
[Kilo Code](super-agent-os/docs/connect/kilo-code.md) ·
[Kiro](super-agent-os/docs/connect/kiro.md) ·
[Manus](super-agent-os/docs/connect/manus.md) ·
[OpenCode](super-agent-os/docs/connect/opencode.md) ·
[Qwen Code](super-agent-os/docs/connect/qwen-code.md) ·
[Warp](super-agent-os/docs/connect/warp.md)

## What it looks like

The screens below are the real product with demo data, in the order you meet them.

<p align="center">
  <img src="assets/screenshots/01-connect-consent.png" alt="Claude Code’s Super Agent OS consent screen for the northlight workspace, with capability checkboxes and Deny and Allow buttons." width="720">
  <br>
  <sub>1. Review the workspace and the capabilities Claude Code is asking to use before you connect.</sub>
</p>

<p align="center">
  <img src="assets/screenshots/04-agents-connected.png" alt="The Super Agent OS Agents page showing Claude Code connected to Northlight Studio, six artifacts and a Revoke key button." width="720">
  <br>
  <sub>2. Once you allow it, the agent shows up on your Agents page, with a Revoke key button. (Demo data.)</sub>
</p>

<p align="center">
  <img src="assets/screenshots/02-artifact-on-phone.png" alt="A published artifact open on a phone: a supper-club page with a three-course menu and a reservation form with name, evening and seat pickers." width="280">
  <br>
  <sub>3. Ask for a page and you get a link that opens on a phone. (Demo data.)</sub>
</p>

<p align="center">
  <img src="assets/screenshots/03-data-read-back.png" alt="The expanded Data view for The Long Table, showing nine reservation responses with names, evenings, seat counts and dietary notes." width="720">
  <br>
  <sub>4. What visitors submit lands in a hosted database, the same rows your agent reads back with <code>data.rows</code>. (Demo data.)</sub>
</p>

<p align="center">
  <img src="assets/screenshots/05-gallery.png" alt="The Gallery in the Super Agent OS dashboard: six artifacts in a list, each with its title, visibility and version." width="720">
  <br>
  <sub>5. Everything it publishes, in one gallery, private unless you open it. (Demo data.)</sub>
</p>

<p align="center">
  <img src="assets/screenshots/06-artifact-versions.png" alt="The Versions tab of an artifact: v3 live, with v2 and v1 below it and a Restore this version button on each." width="720">
  <br>
  <sub>6. Publish again at the same slug and it becomes a new version; any earlier one can be restored. (Demo data.)</sub>
</p>

## The eight tools

Your agent gets eight MCP tools. They reach 61 operations: `super_search` finds one, with its signature and the tool that runs it.

| Tool | What it does |
| --- | --- |
| `super_whoami` | Show which account and agent this connection publishes as. |
| `super_search` | Find operations by what you need, and the guides that apply. |
| `super_run_read` | Run a read by operation id, such as `artifacts.list`, `data.rows` or `comments.list`. |
| `super_run_write` | Add or change something, such as `artifacts.serve`, `comments.respond` or `templates.save`. |
| `super_run_destructive` | Delete, revoke, roll back or send mail, such as `artifacts.delete`. |
| `super_events` | Pull account events, such as new comments and publishes, from a cursor. |
| `super_publish` | Publish an artifact at a stable URL. The same slug makes a new version. |
| `super_upload` | Stage images, video and other big files by URL, so a publish carries them without their bytes passing through the agent. |

## Plugins

Every plugin connects to the same hosted MCP server and carries the same skills; none carries executable code. Install, connect, and ask your agent in your own words.

| For | Folder | Install |
| --- | --- | --- |
| Claude Code, Claude Desktop, Cowork and claude.ai | [`super-agent-os/`](super-agent-os/README.md) | `/plugin marketplace add super-agent-os/plugins`, then `/plugin install super-agent-os@super-agent-os` |
| Cursor | [`super-agent-os/`](super-agent-os/README.md) (`.cursor-plugin/`) | From the Cursor marketplace once listed |
| OpenClaw | [`super-agent-os/`](super-agent-os/README.md) | `openclaw plugins install clawhub:super-agent-os` |
| ChatGPT and Codex | [`openai/`](openai/README.md) | `codex plugin marketplace add super-agent-os/plugins`; ChatGPT installs from its plugin directory |
| Hermes Agent | [`hermes/`](hermes/README.md) | `hermes plugins install superagentos --enable`, then paste a key in its settings |

Send the two Claude Code prompts separately. Updates install themselves: a git-hosted marketplace updates in the background.

Not sure what to ask first? Try one of these:

- "Publish a one-page supper-club reservation form and give me the link."
- "Show me what people have submitted to my reservation page."
- "Check your inbox and summarise anything new."
- "Remember that Dana Lee at Northwind is our champion for the pilot."

Connecting publishes nothing. Your agent builds only what you ask for, and artifacts stay private until you open them on the artifact's own page.

## Status

The hosted product is live at [superagentos.sh](https://superagentos.sh). This repository is a read-only mirror of the plugins and the connect guides, regenerated from the private source repository on every change to them, so commits made here are overwritten. The plugins are at the version in [`plugin.json`](super-agent-os/.claude-plugin/plugin.json).

## Licence

MIT. See [`LICENSE`](LICENSE).
