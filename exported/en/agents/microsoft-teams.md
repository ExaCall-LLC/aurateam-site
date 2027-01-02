# Connect an agent to Microsoft Teams

People in your Microsoft 365 organization can write to an agent in a one-to-one Teams chat. It is the same agent as in chat, with the same instructions, tools, knowledge, guardrails, approvals, limits and cost.

**What works now:** one-to-one chats, text. Group chats, channels, files, pictures and voice messages are not read; the person is told that only text works for now.

One **connection** is one agent and one bot. Owners, admins and builders manage connections.

## What you need

- A Microsoft 365 organization where custom apps may be uploaded.
- A bot: you create it in the Teams Developer Portal. No Azure subscription is needed.

## 1. Create the bot in Microsoft

Microsoft changes these screens from time to time. The steps marked † follow Microsoft's portal as we understand it and were not verified by us on a live organization.

1. Open [dev.teams.microsoft.com](https://dev.teams.microsoft.com), then **Tools** > **Bot management** > **New Bot**. Give it a name.
2. Copy the **Bot ID**. †
3. Open the bot, choose **Client secrets** and add one. Copy it: Microsoft shows it once. †
4. Find your **tenant ID**: Microsoft Entra admin center > **Overview** > **Tenant ID**.
5. In the bot's Entra app registration, check **Supported account types**. †  If it names only your organization, there is nothing to do. If the bot is registered for several organizations and replies are not sent, set `app_tenant_id` to `botframework.com`. †

## 2. Connect it to your agent

```bash
curl -X POST "$AURATEAM_BASE_URL/v1/agents/$AGENT_ID/channels/msteams" \
  -H "Authorization: Bearer $AURATEAM_API_KEY" -H "Content-Type: application/json" \
  -d '{
        "bot_app_id": "<Bot ID>",
        "tenant_id": "<Tenant ID>",
        "client_secret": "<client secret>",
        "audience": "listed",
        "allowed": [{"email": "sara@example.com"}]
      }'
```

The answer holds `messaging_endpoint`. Keep it to yourself, although a request that Microsoft did not sign is refused anyway.

| Field | Meaning |
|---|---|
| `bot_app_id` | The bot's ID |
| `tenant_id` | The Microsoft tenant whose people may write |
| `app_tenant_id` | The tenant where the bot is registered, if it is another one. Default: `tenant_id` |
| `client_secret` | Stored encrypted. It is never returned; send a new one to replace it |
| `audience` | `listed`: only the people in `allowed`. `tenant`: every member of the tenant |
| `allowed` | `{"email": "..."}` or `{"object_id": "..."}`, one per person |
| `enabled` | `false` stops the connection without removing it |

Guests, anonymous people and people of other tenants are never answered, whatever the list says. Before a delegated task or a wake-up runs for a person not checked for a day, Microsoft is asked again. Changing `tenant_id` forgets everyone the connection knew.

`GET`, `PATCH` and `DELETE` work on `/v1/agents/{agent_id}/channels/msteams/{connection_id}`.

## 3. Set the endpoint and install the app

1. In **Bot management**, open the bot, choose **Configure**, and paste `messaging_endpoint` as the **Endpoint address**. †
2. Make the app: **Apps** > **New app**. Fill **Basic information**. Under **App features** choose **Bot**, select your bot and the **Personal** scope.
3. Publish: **Publish** > **Publish to your org**. A Teams administrator then approves it in the Teams admin center (**Teams apps** > **Manage apps**). To try it yourself first, download the app package and in Teams choose **Apps** > **Manage your apps** > **Upload an app**. Your administrator may have to allow custom apps.

You can also build the package by hand: a zip of `manifest.json`, a 192×192 colour icon and a 32×32 outline icon. An example to copy (replace the two zero ids with a new app id and your Bot ID):

```json
{
  "$schema": "https://developer.microsoft.com/json-schemas/teams/v1.30/MicrosoftTeams.schema.json",
  "manifestVersion": "1.30",
  "version": "1.0.0",
  "id": "00000000-0000-0000-0000-000000000000",
  "developer": {
    "name": "Example Company",
    "websiteUrl": "https://www.example.com",
    "privacyUrl": "https://www.example.com/privacy",
    "termsOfUseUrl": "https://www.example.com/terms"
  },
  "name": { "short": "Assistant", "full": "Company assistant" },
  "description": { "short": "Ask the company assistant.", "full": "A one-to-one chat with the company assistant." },
  "icons": { "color": "color.png", "outline": "outline.png" },
  "accentColor": "#1F4E79",
  "bots": [{ "botId": "00000000-0000-0000-0000-000000000000", "scopes": ["personal"] }]
}
```

## How a chat behaves

- The agent shows that it is typing while it works.
- Messages sent within a short wait (1 second by default) are answered as one; messages sent while it is answering wait, and are answered together next (up to a size; the rest follow).
- After 8 hours of silence (by default) the next message starts a new conversation, which begins with a summary of the last one. The agent's other chats are not changed by this. The summary is made by the summary model. Its cost is recorded on the last run and is **not** deducted from your credit; no summary is made while the credit is used up. If a summary takes too long or cannot be made, the new conversation starts with the last few messages instead.
- A long answer arrives as several messages. A table that is split repeats its header.
- If a tool needs approval, the person is told that somebody has to approve it, and gets the answer afterwards. Approve it as any [paused run](tool-approvals.md). As in chat, a new message from the person ends that wait: the step is not carried out, they are told so, and the new message is answered. An agent set to `chat_message_on_paused_session: reject` keeps the approval instead and asks the person to send the message again afterwards.
- If the answer has to wait (a busy platform, the organization's message limit), they are told it will take a moment, and the answer follows.
- Too many messages in a minute get one sentence asking to slow down; those messages are not run.
- A failure is answered with a short sentence, in Arabic or English after the person's message.
- When Microsoft says to try again, AuraTeam does, so a message can rarely arrive twice. When it is unclear whether a message arrived, it is not sent again, the rest of that answer is held back and the person is told it may be incomplete.
- Deleting or switching off a connection stops what has not run. **Past conversations stay** and are deleted like any conversation.

## What the agent knows about the person

A person in Teams is an **end user** of the connection, identified by the tenant and their Microsoft object id, not by name or email. They are not signed in to AuraTeam and have none of your rights. So project files and project memories stay closed to them unless the agent's hire allows end users to read them (`end_user_read`). Their conversations appear with the agent's other conversations.

## Privacy

The email addresses and object ids you put on the list are stored with the connection. Nothing from a person's Microsoft profile (name, email) is stored. A message's text is removed from the connection as soon as it is answered; the conversation itself is kept like any conversation and is deleted the same way. Deleting a connection removes its people and anything waiting.

## If nothing arrives

- Check that `enabled` is `true` and that the endpoint in Microsoft is exactly `messaging_endpoint`.
- Check that the app is installed for the person and that they are on the list.
- **A wrong client secret** (or an expired one) looks like silence: Microsoft refuses the bot's sign-in, so nothing can be sent to anyone, not even an error. AuraTeam keeps each question and tries for 30 minutes by default, then drops it. Create a new secret in Microsoft and send it with `PATCH`. A wrong `app_tenant_id` does the same.
- Connecting fails with `PUBLIC_API_URL_NOT_CONFIGURED`: the platform has no public https address to give Microsoft. Your operator sets it.
