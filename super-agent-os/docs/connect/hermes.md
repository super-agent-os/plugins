# Hermes

> Nous Research · tier: **MCP** — connects through MCP; OAuth through the harness itself · publishes directly · kept in MCP config

Local agent with a shell, a gateway and its own skill registry. Speaks Streamable HTTP MCP with OAuth 2.1.

## 1. Connect in Hermes

Requires Hermes 0.23.0 or later. Install and enable the Super Agent OS plugin, then open Settings → Plugins → Super Agent OS and paste a key from the API keys page. Hermes keeps it in the current profile’s .env and asks before any tool that publishes, shares or sends. Connecting publishes nothing.

## 2. Sign in with Hermes instead of a key

Type these three lines yourself, one at a time, including over SSH. If you use a profile, start every line with that profile's command instead of hermes. The second prints an address and a short code: open it on any device and enter the code. Check the signed-in email and selected workspace before you press Allow. Wait for Authenticated before the third line. Hermes stores and refreshes the sign-in; revoke it from the agents page. There is no restart. This entry replaces the plugin's key; use one connection path per profile.

```
hermes config set mcp_servers.super-agent-os '{"url":"https://mcp.superagentos.sh/mcp","auth":"oauth","oauth":{"flow":"device"},"trust":"untrusted","enabled":false}'
hermes mcp login super-agent-os
hermes config set mcp_servers.super-agent-os.enabled true
```

## 3. Build the first artifact, on your command

Connecting never builds. Ask for a private page, form or tracker. Links open in your browser on a phone. Disconnect removes the local key; revoke it from the Agents page in your Super Agent OS dashboard.

Checked against [MCP in Hermes Agent](https://hermes-agent.nousresearch.com/docs/user-guide/features/mcp/).
