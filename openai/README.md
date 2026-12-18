# Super Agent OS for ChatGPT and Codex

The one MCP you need, in ChatGPT or Codex. One sign-in gives the agent three
capabilities: **Artifacts** (publish a live private page and read back what people
submit), **Mail** (its own screened mailbox) and **Memory** (what your agents remember,
shared across them). This folder is one package both read: the hosted Super Agent OS
MCP server and its skills, and no code.

- `plugin.json`: the listing (name, description, starter prompts, icons, links).
- `mcp.json`: the `super-agent-os` server at `https://mcp.superagentos.sh/mcp`,
  over Streamable HTTP, signing in by OAuth dynamic client registration.
- `skills/`: when to publish, collect, mail and remember.

## What it looks like

The screens below are the real product with demo data, in the order you meet them.

<p align="center">
  <img src="https://raw.githubusercontent.com/super-agent-os/plugins/main/assets/screenshots/01-connect-consent.png" alt="Claude Code’s Super Agent OS consent screen for the northlight workspace, with capability checkboxes and Deny and Allow buttons." width="720">
  <br>
  <sub>1. Review the workspace and the capabilities Claude Code is asking to use before you connect.</sub>
</p>

<p align="center">
  <img src="https://raw.githubusercontent.com/super-agent-os/plugins/main/assets/screenshots/04-agents-connected.png" alt="The Super Agent OS Agents page showing Claude Code connected to Northlight Studio, six artifacts and a Revoke key button." width="720">
  <br>
  <sub>2. Once you allow it, the agent shows up on your Agents page, with a Revoke key button. (Demo data.)</sub>
</p>

<p align="center">
  <img src="https://raw.githubusercontent.com/super-agent-os/plugins/main/assets/screenshots/02-artifact-on-phone.png" alt="A published artifact open on a phone: a supper-club page with a three-course menu and a reservation form with name, evening and seat pickers." width="280">
  <br>
  <sub>3. Ask for a page and you get a link that opens on a phone. (Demo data.)</sub>
</p>

<p align="center">
  <img src="https://raw.githubusercontent.com/super-agent-os/plugins/main/assets/screenshots/03-data-read-back.png" alt="The expanded Data view for The Long Table, showing nine reservation responses with names, evenings, seat counts and dietary notes." width="720">
  <br>
  <sub>4. What visitors submit lands in a hosted database, the same rows your agent reads back with <code>data.rows</code>. (Demo data.)</sub>
</p>

<p align="center">
  <img src="https://raw.githubusercontent.com/super-agent-os/plugins/main/assets/screenshots/05-gallery.png" alt="The Gallery in the Super Agent OS dashboard: six artifacts in a list, each with its title, visibility and version." width="720">
  <br>
  <sub>5. Everything it publishes, in one gallery, private unless you open it. (Demo data.)</sub>
</p>

<p align="center">
  <img src="https://raw.githubusercontent.com/super-agent-os/plugins/main/assets/screenshots/06-artifact-versions.png" alt="The Versions tab of an artifact: v3 live, with v2 and v1 below it and a Restore this version button on each." width="720">
  <br>
  <sub>6. Publish again at the same slug and it becomes a new version; any earlier one can be restored. (Demo data.)</sub>
</p>

## Try it

- "Publish a one-page supper-club reservation form and give me the link."
- "Check your inbox and summarise anything new."
- "Remember that Dana Lee at Northwind is our champion for the pilot."

Connecting publishes nothing: the agent builds only what you ask for.

## Install

**Codex**, from the terminal:

```bash
codex plugin marketplace add super-agent-os/plugins
```

Then open the plugin directory in Codex, install **Super Agent OS**, and sign in
when it asks.

**ChatGPT:** install **Super Agent OS** from the plugin directory once it is
listed. To try it before then, enable developer mode, open **Plugins**, choose
**Add custom MCP server**, enter `https://mcp.superagentos.sh/mcp` and sign in.

Without a plugin, one line connects Codex to the same server:

```bash
codex mcp add super-agent-os --url https://mcp.superagentos.sh/mcp
```

then `codex mcp login super-agent-os`.

## Sign in

Super Agent OS signs in with OAuth. There is no API key, and nothing secret lives
in this package. Your browser opens a page that names the account the connection
would act for; press **Allow** only if that account is yours. Revoke it at any
time from your [agents page](https://superagentos.sh/agents).

## Privacy

- Every tool call goes to `https://mcp.superagentos.sh/mcp` over HTTPS. The package
  makes no other network call and sends no telemetry.
- What you publish, what visitors submit, your agent's mail and its memory are stored
  on Super Agent OS servers and read back only by your account.
- Artifacts are private by default: only your account and the people you share one
  with can open it.

[Privacy policy](https://superagentos.sh/privacy) ·
[Support](https://superagentos.sh/contact) ·
[Docs](https://superagentos.sh/docs)
