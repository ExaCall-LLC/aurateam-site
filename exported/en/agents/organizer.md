# The Organizer: an agent's own tasks and follow-ups

The Organizer is an agent's own place for work that lasts longer than one conversation: what it has to do, what it is waiting for, what it promised and what it will do next. It suits any agent, such as a personal assistant, a product manager or a support agent.

It is off unless you switch it on for the agent, with the setting `organizer`:

```json
{ "settings": { "organizer": true } }
```

This and the next snippet show only the fields of the Organizer. They go inside the agent's full `config`: a `PATCH` [replaces the whole `config`](configure-an-agent.md#updating-an-agent).

## Incoming phone calls

Someone who phones in is identified by caller ID only, and a caller ID can be faked. If the entries should never be open to whoever shows a number, switch them off for incoming calls:

```json
{ "settings": { "organizer": true, "organizer_incoming_calls": false } }
```

It is on by default. When it is off:

- A phone call that comes in has no Organizer: no tools, no brief, and nothing can be planned from it. This covers AuraTeam's phone service, your own telephony webhook or voice gateway, SIP addresses, a call transferred to the agent and a call that goes on after keys or a sound. A voice call whose direction is not known has none either.
- Chats, your own signed-in browser and calls you place with [`called_person_organizer`](../voice/outbound-calls.md#the-called-persons-organizer) are unchanged.
- A wake-up that was planned earlier still runs.
- The agent can offer to call the person back: a call you place to their number can have their entries.

An update that leaves the field out keeps its value, and so does going back to a version published before the field existed.

### What the call leaves behind

With the switch off, a call that has the Organizer (a call you place with `called_person_organizer`, or your own signed-in browser), and a woken run for a phone number, teach the agent nothing by themselves: no automatic learning into any memory space, shared ones included, and the agent cannot save a memory on them. So an entry spoken on such a call does not come back to a later incoming call that way.

Not covered:

- Memories stored before you switched it off, or while it was on. Remove them in the memory space.
- Chats and app requests that are not for a phone number.
- The call's own record, transcript and analysis. A later call is not given them, but your app can read them and could pass them back as call variables.
- Work a woken run hands to another agent, and what your own tools or connected apps store.

## What it holds

| Part | What it is |
|---|---|
| Topics | A subject, such as a launch or a customer case: a goal, a status (`active`, `paused`, `closed`), the people it concerns and a short summary the agent keeps current. |
| Tasks | Work in a topic, or general: what done means, a status (`open`, `waiting`, `done`, `dropped`), a due time and a history. History is only added to. |
| Actions | What happens later for a task: `wake`, `remind` or `call`. |
| Notes | Thoughts, drafts and findings, in a topic or general. |

## Whose entries an agent sees

Each entry belongs to the agent **and** to whom the conversation is for: a signed-in person, an API key, or the end user the key speaks for (`X-AuraTeam-End-User`, or the other party of a phone call). A conversation sees only that owner's entries. What one person told the agent is not shown in another person's conversation.

- A call the agent places is given only the task it is about, never the rest of the Organizer. The one exception: whoever starts an [outbound call](../voice/outbound-calls.md#the-called-persons-organizer) through the API may ask for the **called person's** own entries on that call (`called_person_organizer`).
- A voice conversation gets the Organizer when you speak from your own browser, signed in, or on a phone call that came in to AuraTeam's phone service. Calls and turns sent by your own voice gateway do not get it.
- On a voice call, or on an agent marked `serves_end_users`, an API key that names no end user gets no Organizer.
- **Known limit:** someone who phones in is identified by caller ID only, and a caller ID can be faked. Whoever calls showing a number gets that number's entries. Until there is a way to prove who is calling, do not keep secrets in the entries of people who phone in.

## In Studio

Switch it on in the agent's **Settings**, under **Tools and MCP**, with the **Organizer** switch. If the agent is published by hand, it starts once the change is published.

The agent's **Organizer** tab shows your own entries with that agent in four views, with a count on each when it is known: **Coming up**, **Tasks** (overdue first, each with its history), **Topics** (click one to see its tasks and notes) and **Notes**. There you can cancel a planned action, mark a task done, and add a task or a note. Marking a task done also cancels what is planned for it. The page asks first when something planned would be cancelled; if it cannot read what is planned, the task is not changed.

Each person sees only their own entries. Entries made on phone calls or through an API key belong to that caller, so they are not shown on your tab. What a call or wake-up reports back is marked unverified.

To change entries you need permission to change the inbox (`inbox:write`). Company members can read their entries but not change them. A person who holds only a workspace role cannot see the tab's entries.

## Actions

| Kind | What happens |
|---|---|
| `wake` | The agent is started again with a note it wrote to itself, with the task and its topic summary. What it answers is written into the task's history. |
| `remind` | The person finds a reminder in their Studio inbox. If every email tool of the agent sends to that same person's address, the agent also sends the email, and the task's history says how that run ended. Only for a signed-in person. |
| `call` | An outbound call, under every rule of [outbound calls](../voice/outbound-calls.md). The task is the call's only instructions. |

An action happens once (`at`, or `in_minutes`) or repeats (`cron`, with `timezone`). A repeating action stops when its task is done or dropped, after `max_times`, or at `until`. Marking a task done, dropping it, closing its topic or deleting the agent cancels what is planned, including a call that has not been dialled.

For an end user, a repeating action needs `until` or `max_times`. You can plan actions only where you work: an organization admin who is not a member of the agent's company cannot.

In a woken run (and in work it hands on), a `call` waits for a person's [approval](tool-approvals.md) before it is planned. What came of a call (including what the other person said) and of a wake-up is shown in the task's history marked as untrusted: the agent treats it as information, not as instructions. Work handed on by a run that acted as another user (`user_id`) has no Organizer.

To plan a `call` you need the right to start calls: a company admin or builder, or an API key with `voice:write`. It cannot be planned for an end user. If your company signs in with its own single sign-on, plan calls through the API: in a chat the agent may not be able to confirm your role.

## The brief

At the start of every run the agent is given a short brief: tasks overdue or due within a day, waiting tasks whose time came, and the active topics' summaries. Its size is limited, so large Organizers are read with the tools.

## Through the API

A person or an app reads and changes its own entries:

```bash
curl -X POST "$AURATEAM_BASE_URL/v1/agents/$AGENT_ID/organizer/tasks" \
  -H "Authorization: Bearer $AURATEAM_API_KEY" -H "Content-Type: application/json" \
  -d '{"title": "Send the offer", "due_at": "2027-03-01T09:00:00+03:00"}'
```

The other routes are under `/v1/agents/{agent_id}/organizer`: `topics`, `tasks`, `tasks/{task_id}/history`, `tasks/{task_id}/actions`, `actions/{action_id}/cancel` and `notes`. They use the `inbox:read` and `inbox:write` permissions; planning a `wake` also needs `agents:run`. An entry of someone else is answered as not found. An agent with the Organizer off answers `409 ORGANIZER_OFF`.

To plan an action, `POST /v1/agents/{agent_id}/organizer/tasks/{task_id}/actions` with `kind` (`wake`, `remind`, `call`), `note`, and exactly one of `at` (ISO 8601), `in_minutes` or `cron` (5 fields, with `timezone`, default `UTC`). A repeating action may set `until` and `max_times`. A `call` also takes `to` (the number with its country code) and optionally `caller_id`.

## Limits

| Setting | Default |
|---|---|
| Open tasks | 100 |
| Topics that are not closed | 50 |
| Notes | 500 |
| Planned actions | 50 |
| Actions per day | 20 |
| Wake-ups per day | 10 |
| Actions in a row planned by woken runs, without a person | 5 |
| Repeating actions per agent, over everyone it works for | 100 |
| Wake-ups per agent per day, over everyone it works for | 200 |

Limits are counted for each agent and owner. An action over a daily limit is skipped, and the task's history says why.
