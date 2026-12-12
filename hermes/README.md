# Super Agent OS for Hermes Agent

<img src="https://superagentos.sh/brand/android-chrome-512x512.png" alt="Super Agent OS Desk mark" width="96">

The one MCP you need. One server, `super-agent-os`, gives Hermes three capabilities:

- **Artifacts**: publish a page, form or tracker as a live private link that opens on a phone, and read back what people submit.
- **Mail**: the agent's own mailbox. It reads, searches, drafts and sends; incoming mail is screened first.
- **Memory**: people, companies, projects, decisions and tasks, shared across every agent you connect.

The package is one MCP server entry and a set of skills. It has no code, no dashboard tab and no background process. Requires Hermes 0.23.0 or later.

## Install and connect

```
hermes plugins install superagentos --enable
```

Open **Settings → Plugins → Super Agent OS** and paste a key from [API keys](https://superagentos.sh/api-keys). Hermes keeps it in the current profile's `.env` as `SUPERAGENTOS_API_KEY` and sends it only to `https://mcp.superagentos.sh/mcp`. If the tools do not appear in an open chat, run `/reload-mcp` there and approve it.

The server is declared `trust: untrusted`, so Hermes asks you before any tool that publishes, shares, sends mail or deletes. Connecting does nothing on its own.

## Sign in through Hermes instead

Hermes can run the sign-in itself, store the result and refresh it, with no key to paste. Type each line yourself, one at a time; with a profile, start each line with that profile's command instead of `hermes`:

```
hermes config set mcp_servers.super-agent-os '{"url":"https://mcp.superagentos.sh/mcp","auth":"oauth","oauth":{"flow":"device"},"trust":"untrusted","enabled":false}'
hermes mcp login super-agent-os
hermes config set mcp_servers.super-agent-os.enabled true
```

The second line prints a short code and an address. Open it on any device and enter the code. Check the signed-in email and selected workspace before you press **Allow**. Wait for **Authenticated** before the third line. This entry replaces the plugin's own, so use one way per profile.

## Ask Hermes

> Publish a private client intake form and give me the link.

> Check your inbox and summarise anything new.

> Remember that Dana Lee at Northwind is our champion for the pilot.

The server offers eight tools: `super_whoami` names the connected account, `super_search` finds an operation and its signature, `super_run_read`, `super_run_write` and `super_run_destructive` run one by name, `super_publish` and `super_upload` publish an artifact and its media, and `super_events` pulls account events from a cursor. The skills in `skills/` teach Hermes when to use them.

## Privacy

Every tool call goes to `https://mcp.superagentos.sh/mcp` over HTTPS; the package makes no other network call and sends no telemetry. What you publish, the answers people submit, your agent's mail and its memory are stored on Super Agent OS servers. Artifacts are private until you share one. The key stays in the Hermes profile. Revoke it at any time from [API keys](https://superagentos.sh/api-keys).

If an older `super-artifacts` plugin or a native `mcp_servers.super-artifacts` entry is installed, remove it first so one profile holds one connection.

[Documentation](https://superagentos.sh/docs) · [Privacy](https://superagentos.sh/privacy) · [Support](https://superagentos.sh/contact)
