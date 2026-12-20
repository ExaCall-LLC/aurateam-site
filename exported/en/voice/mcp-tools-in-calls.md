# MCP tools in calls

During a call, the voice model can use the agent's MCP tools directly (for example "find the caller" or "open a ticket" on a [qLink connection](../agents/mcp-connections.md)), without handing the question to the agent first. The tools appear next to `search_knowledge` and `ask_agent`, named `mcp_<server>_<id>_<tool>`.

| Engine | How the tools are used |
|---|---|
| ElevenLabs Realtime, OpenAI Realtime | Session tools, run by the platform (phone, mode 1 and mode 2). Browser sessions relay them to `POST /v1/agents/{agent_id}/voice/tools/mcp` |
| Pipeline and turn engine | Tools of the model's turn |
| GPT-Live | Has no function tools. Its delegated agent uses the same MCP servers |

## Off by default, reads first

The feature is **off** until you turn it on for an agent (`config.voice.mcp_tools: true`, or the platform setting `voice.mcp_tools_enabled_default`). A tool that can change data (a qLink tool without a read-only hint, such as `create_ticket`) is **not offered** in a call unless its attachment allows it: set `approval.functions.<tool>` to `none` for that tool, or `voice_policy` to `allow`. Read tools (`find_contact`, `get_ticket`) are offered by default. Only the attachment's **own** `voice_policy: allow` (or naming the tool with mode `none`) unlocks a write tool: an allow inherited from the organization or platform setting never does. One person can make at most `voice.mcp_write_max_per_window` (default 10) write calls through one agent per `voice.mcp_write_window_seconds` (default one hour). The count is kept in shared state, so a new call or session, another server or a restart does not reset it, and nothing the page sends changes it; if it cannot be read, the write is refused. On top of that, `voice.mcp_write_max_per_agent_window` (default 50) caps all people together for one agent per window, so changing the end-user id a request sends does not get a fresh budget. The same budget applies to a write the agent makes through `ask_agent` during a call (the same person's counter, and the same agent-wide ceiling). The limits are read when the tool is called. A browser call must send its `session_id` for a write. The text runtime applies the same rule: a qLink write tool needs approval.

## Speed

- A call starts from the remembered tool lists (`voice.mcp_tool_list_ttl_seconds`). A list past that age is still used while a fresh one is read in the background (`voice.mcp_tool_list_stale_hours` is how long an old list is kept, and with Redis it is shared by all servers). Only a list never read yet is read in the background and that call starts **without** those tools instead of waiting. The next call has them.
- A starting call never asks the provider anything: it uses the remembered list and the stored address, within `voice.mcp_session_budget_ms` (default 1 s), and starts without the tools if that is not enough.
- One tool call (the whole of it, a list read included) is limited to `voice.mcp_tool_timeout_seconds`. If it fails or is too slow, the voice model receives the tool failure message and the call goes on.
- A tool result is cut at `voice.mcp_result_max_chars`, so it is short enough to say aloud.
- At most `voice.mcp_tools_max` MCP tools are offered; the rest stay with `ask_agent`.

## What the tool is told about the call

Every tool call to a qLink connection carries the call id, the company, and a **keyed hash** of the caller (the phone number on a phone call; the authenticated end user on a browser call, never a value the page sends; never the number itself) in the headers `X-AuraTeam-Call-Id`, `X-AuraTeam-Company` and `X-AuraTeam-Caller`, and in the MCP `_meta` under `aurateam`.

## Approval

The tool's approval setting applies as in every call: a tool that needs approval is refused during a call (the agent hears `approvals.voice_refusal_message`) unless its `voice_policy` is `allow`. See [Tool approvals](../agents/tool-approvals.md).

## Turn it off

Set `config.voice.mcp_tools` to `false` on an agent, or the platform setting `voice.mcp_tools_enabled_default` to `false`. Every call is recorded as a tool run (`voice_tool`) on the call's session with the tool name and the shape of the call (argument names and a short hash), never the arguments or the app's answer. Other MCP servers never get the call context.
