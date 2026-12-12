# Super Agent OS for Claude

The one MCP you need, in Claude Code, Claude Desktop, Cowork and claude.ai. One sign-in
gives Claude three capabilities: **Artifacts** (publish a live private page and read back
what people submit), **Mail** (its own screened mailbox) and **Memory** (what your agents
remember, shared across them). This plugin is the hosted Super Agent OS MCP server plus
its skills: no commands, no scripts, no code runs on your machine.

- `.mcp.json`: the `super-agent-os` server at `https://mcp.superagentos.sh/mcp`,
  over Streamable HTTP, signing in with OAuth.
- `skills/`: when to publish, collect, mail and remember.
- `docs/connect/`: one page for each of twenty-four other agents.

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
  <sub>4. What visitors submit lands in a hosted database, the same rows Claude reads back with <code>data.rows</code>. (Demo data.)</sub>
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

After you connect, ask in your own words:

- "Publish a one-page supper-club reservation form and give me the link."
- "Check your inbox and summarise anything new."
- "Remember that Dana Lee at Northwind is our champion for the pilot."

The same slug makes a new version at the same URL. Connecting publishes nothing:
Claude builds only what you ask for.

## Install

**Claude Code**, as two separate prompts:

```text
/plugin marketplace add super-agent-os/plugins
```

```text
/plugin install super-agent-os@super-agent-os
```

Then run `/mcp` and choose **Authenticate** next to `super-agent-os`.

**Claude Desktop, Cowork and claude.ai:** open **Customize, Plugins**, add the
marketplace `https://github.com/super-agent-os/plugins`, install Super Agent OS,
then open its **Connectors** tab and connect.

Without a plugin, one line connects Claude Code to the same server:

```bash
claude mcp add --transport http super-agent-os https://mcp.superagentos.sh/mcp
```

## Sign in

Super Agent OS signs in with OAuth. There is no API key, and nothing secret lives
in this plugin. Your browser opens a page that names the account the connection
would act for; press **Allow** only if that account is yours. Revoke it at any
time from your [agents page](https://superagentos.sh/agents).

## Privacy

- Every tool call goes to `https://mcp.superagentos.sh/mcp` over HTTPS. The plugin
  makes no other network call and sends no telemetry.
- What you publish, what visitors submit, your agent's mail and its memory are stored
  on Super Agent OS servers and read back only by your account.
- Artifacts are private by default: only your account and the people you share one
  with can open it.

[Privacy policy](https://superagentos.sh/privacy) ·
[Support](https://superagentos.sh/contact) ·
[Docs](https://superagentos.sh/docs)

## Source

The plugin's source lives in the private
[`super-agent-os/superagentos`](https://github.com/super-agent-os/superagentos)
repository, and this public repository is synced from it on every merge. Please do
not commit here directly; the next sync overwrites it. MIT licensed.
