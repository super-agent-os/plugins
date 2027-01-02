# Super Agent OS agent channel for Hermes

Connect your Hermes gateway to the chat panel in your Super Agent OS team.
Each chat thread uses its own Hermes session. A team Administrator or Editor
creates the channel in **Agents** and gets its token and URL.

## Install and connect

1. In the Hermes profile that should answer the channel, install and enable the adapter.

   ```sh
   hermes plugins install super-agent-os/plugins/hermes-channel --enable
   ```

2. Paste the two lines from the channel drawer into that profile's `.env`. Keep the
   channel token private.

   ```dotenv
   SUPERAGENTOS_CHANNEL_TOKEN=sac_…
   SUPERAGENTOS_CHANNEL_URL=wss://api.superart.page/v1/channels/connect
   ```

3. Enable live replies and reasoning.

   ```sh
   hermes config set streaming.enabled true
   hermes config set plugins.stream_reasoning_deltas true
   ```

4. Restart the gateway.

   ```sh
   hermes gateway restart
   ```

The channel drawer shows **Connected** after the gateway connects. Send a message
from **Open chat** to check that Hermes replies. If the token was replaced, paste
the new one into the profile before restarting.

If the plugin is already installed and disabled, enable it with
`hermes plugins enable superagentos-channel`.

The channel needs no pairing code. The token authorizes the gateway for this
channel, and Super Agent OS authorizes each team member before relaying a
message. For MCP tools such as Memory and Artifacts, connect the separate Super
Agent OS MCP plugin.

## What crosses the channel

Hermes receives the sender's team ID and display name, messages, attached
files, context references shown in the composer, and answers to cards. It sends
back replies, reasoning when enabled, tool and approval cards, reactions, and
available model usage. Attached context becomes part of the Hermes session history.
An unchanged context reference can still appear in the history of a later turn.

The gateway connects outbound over WebSocket and uses the token for file
transfers. The agent can send up to 25 MiB per upload, subject to the team
library's file type and size limits.
