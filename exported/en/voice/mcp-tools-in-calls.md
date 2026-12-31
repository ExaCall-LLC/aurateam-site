# MCP tools in calls

During a call, the voice model can use the agent's MCP tools directly (for example "find the caller" or "open a ticket" on a [qLink connection](../agents/mcp-connections.md)), without handing the question to the agent first. The tools appear next to `search_knowledge` and `ask_agent`, named `mcp_<server>_<id>_<tool>`.

| Engine | How the tools are used |
|---|---|
| ElevenLabs Realtime, OpenAI Realtime | Session tools, run by the platform (phone, mode 1 and mode 2). Browser sessions relay them to `POST /v1/agents/{agent_id}/voice/tools/mcp` |
| [HUMAIN](overview.md#humain) | Session tools, run by the platform (calls over the audio stream). They count toward HUMAIN's tool limit |
| Pipeline and turn engine | Tools of the model's turn |
| GPT-Live | Has no function tools. Its delegated agent uses the same MCP servers |

## Off by default, reads first

The feature is **off** until you turn it on for an agent (`config.voice.mcp_tools: true`, or the platform setting `voice.mcp_tools_enabled_default`). A tool that can change data (a qLink tool without a read-only hint, such as `create_ticket`) is **not offered** in a call unless its attachment allows it: set `approval.functions.<tool>` to `none` for that tool, or `voice_policy` to `allow`. Read tools (`find_contact`, `get_ticket`) are offered by default. Only the attachment's **own** `voice_policy: allow` (or naming the tool with mode `none`) unlocks a write tool: an allow inherited from the organization or platform setting never does. One person can make at most `voice.mcp_write_max_per_window` (default 10) write calls through one agent per `voice.mcp_write_window_seconds` (default one hour). The count is kept in shared state, so a new call or session, another server or a restart does not reset it, and nothing the page sends changes it; if it cannot be read, the write is refused. On top of that, `voice.mcp_write_max_per_agent_window` (default 50) caps all people together for one agent per window, so changing the end-user id a request sends does not get a fresh budget. The same budget applies to a write the agent makes through `ask_agent` during a call (the same person's counter, and the same agent-wide ceiling). The limits are read when the tool is called. A browser call must send its `session_id` for a write. The text runtime applies the same rule: a qLink write tool needs approval.

## Variables in the server's address and headers

Voice calls fill `{{name}}` placeholders in an MCP server's URL and headers, as chat does, for the tool list and for every tool call: for example `Authorization: Bearer {{secret__tool_token}}`. Where the values come from depends on the call:

| Call | Values |
|---|---|
| Phone, mode 1 stream and mode 2 session | All the [call's variables](call-variables.md): agent defaults, system variables, the ticket or request, the initiation webhook |
| Browser realtime and the turn engine | The values already stored on the session (a chat session continued by voice). Otherwise the agent's defaults and the system variables; the initiation webhook is not asked |

- A value that contains a line break is **refused**, in calls and in chat: the server is not contacted and its tools are left out.
- A caller's values may fill the path and the query only. The host and port come from your organization: see [Variables in tool addresses](call-variables.md#variables-in-tool-addresses).
- The platform's network rules apply to the address after the values are filled in.
- A `secret__` value that was sent to a server and comes back in a tool's result, description or schema text is masked before the voice model reads it. A long, token-like value (at least 16 characters, or 12 with letters and digits) is masked wherever it appears, and a tool that has it in its name or a parameter's name is left out. A shorter or ordinary word is masked only where it stands as a whole word, and one under 4 characters is not masked.
- Calls with different values never share a remembered tool list. These lists are kept for `voice.mcp_tool_list_ttl_seconds` only. A value that changes on every turn (such as `{{now}}`) in an MCP header or URL makes the tool list be read again each time.
- On browser realtime and turn engine calls, the agent that `ask_agent` hands the question to does not get these values yet. Let the voice model use the MCP tool directly on those calls.

## Speed

- A call starts from the remembered tool lists (`voice.mcp_tool_list_ttl_seconds`). A list past that age is still used while a fresh one is read in the background (`voice.mcp_tool_list_stale_hours` is how long an old list is kept, and with Redis it is shared by all servers). Only a list never read yet is read in the background and that call starts **without** those tools instead of waiting. The next call has them. A server whose URL or headers hold a `{{variable}}` is different, see below.
- A starting call never asks the provider anything: it uses the remembered list and the stored address, within `voice.mcp_session_budget_ms` (default 1 s), and starts without the tools if that is not enough.
- A server whose URL or headers hold a `{{variable}}` has a list of its own per set of values, so it is usually read when the call starts. The greeting waits for it, up to `voice.mcp_session_budget_ms`, with several such servers read at the same time. Tools that are ready in time are offered; a server that is too slow is left out of **that call** (its list is still read, for later calls with the same values). If your server is far away or slow to start, raise the budget.
- **With a stream ticket, send the variables in the ticket and ask for it as early as you can.** `POST /v1/agents/{agent_id}/voice/stream-ticket` with `variables` starts reading these lists at once, so they are ready when you open the stream. The ticket answer does not wait for the read and does not report it. Leave some time between the ticket and the stream: about three times what your server takes to answer one request (2 seconds is plenty for a server that answers in 0.5 s). A phone call that arrives with variables from your [call control app](call-control.md), and an answered outbound call, start the read the same way.
- A list is read ahead only when every value its address and headers need is already known: a value from the ticket, the agent's default (not when the agent has an initiation webhook), the time zone, or the company's name or language. A server with a placeholder in the host, port or user part of its URL (or in a `Host` header) is never read ahead, and neither is one with any placeholder in its URL when the agent has an initiation webhook. Keep changing values such as tokens in a header to get the read ahead. A server that needs `{{call_id}}`, a phone number, `{{direction}}`, `{{channel}}`, `{{engine}}`, the date or time, or a value that only the start message or the initiation webhook gives is read when the call starts. If the start message or the webhook replaces a ticket value, the call reads the list again with the new value. Under heavy load a read ahead can be skipped; the call then reads the list itself. The platform settings `voice.mcp_read_ahead_max_per_org` (default 8), `voice.mcp_read_ahead_max_reads_per_org` (default 8), `voice.mcp_read_ahead_max_reads_per_ticket` (default 4) and `voice.mcp_read_ahead_max_running` (default 64) limit how many run at once; 0 in any of them turns reading ahead off.
- **How fast a tool server should be.** A list read is three requests one after another, on one connection when the server answers in plain JSON (a server that answers as an event stream is connected to again, which is slower). To fit in the default 1 second when the call starts (gateway sessions, browser calls, calls without a ticket), your server should answer each request in under about 0.25 seconds. Read ahead from a ticket, a slower server still works if the ticket comes early enough.
- One tool call (the whole of it, a list read included) is limited to `voice.mcp_tool_timeout_seconds`. If it fails or is too slow, the voice model receives the tool failure message and the call goes on.
- A tool result is cut at `voice.mcp_result_max_chars`, so it is short enough to say aloud.
- At most `voice.mcp_tools_max` MCP tools are offered; the rest stay with `ask_agent`.

## What the tool is told about the call

Every tool call to a qLink connection carries the call id, the company, and a **keyed hash** of the caller (the phone number on a phone call; the authenticated end user on a browser call, never a value the page sends; never the number itself) in the headers `X-AuraTeam-Call-Id`, `X-AuraTeam-Company` and `X-AuraTeam-Caller`, and in the MCP `_meta` under `aurateam`.

This is the same when the agent calls the tool during the call (`ask_agent`, a GPT-Live hand-off, a pipeline turn) as when the voice model calls it itself. Outside a call (typed chat, background and scheduled runs, and work the agent hands to another agent) none of these are sent. (One case in a browser: a tool the page relays to `/voice/tools/mcp` while no call is going on still carries the company and the signed-in person's hash, never a call id.)

On the voice stream (`/voice/stream`), the call id and the caller's number in the `start` message are passed to the app only on a call AuraTeam set up (phone and outbound calls), or when the connection is made with an organization's API key, or by an owner or admin, or with a stream ticket one of those created. A stream ticket made for an end user (`end_user` or `X-AuraTeam-End-User`) keeps that end user as the caller whatever number the `start` message names. If whoever minted the ticket named both a number (`from`) and an end user, the ticket's number stays the caller. **Whoever holds an organization API key, or such a ticket, decides which call id (and, when the ticket names no end user, which caller number) the app sees**: a phone gateway needs this, so keep both on your server. A member (also with their own key from `aurateam login`) cannot name another call or number: the app gets AuraTeam's session id as the call id and a hash of who signed in (the member, or with a member's own key, that key). An organization API key is never a caller: with no end user named, the app gets no caller, so anonymous callers through one key are not taken for one person. In a browser, a call id is sent only while a call is going on in the session, not in a typed chat or after the call was recorded. `{{call_id}}` and `{{caller_number}}` in your own headers are call variables filled from what the client sends; identify a caller by the `X-AuraTeam-*` headers.

## Approval

The tool's approval setting applies as in every call: a tool that needs approval is refused during a call (the agent hears `approvals.voice_refusal_message`) unless its `voice_policy` is `allow`. See [Tool approvals](../agents/tool-approvals.md).

## Turn it off

Set `config.voice.mcp_tools` to `false` on an agent, or the platform setting `voice.mcp_tools_enabled_default` to `false`. Every call is recorded as a tool run (`voice_tool`) on the call's session with the tool name and the shape of the call (argument names and a short hash), never the arguments or the app's answer. Other MCP servers never get the call context.
