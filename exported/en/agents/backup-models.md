# Backup models

A backup model answers when the agent's own model fails. If the provider returns an error or a rate limit, the platform retries the same run on the next model in the agent's backup list, so the caller still gets an answer.

## Set backup models on an agent

Add `backup_models` to the agent's `config`. It is a list of up to **5** model ids from the model catalog (`GET /v1/models`). The models are tried in the order you list them.

```bash
curl -X PATCH "$AURATEAM_BASE_URL/v1/agents/$AGENT_ID" \
  -H "Authorization: Bearer $AURATEAM_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "config": {
      "instructions": "You are a helpful support agent.",
      "model_id": "<primary model id>",
      "backup_models": ["<first backup id>", "<second backup id>"]
    }
  }'
```

> **Send the whole config.** `PATCH /v1/agents/{agent_id}` replaces the stored `config`; it does not merge it. Read the agent first, change the fields you need, and send the complete `config` back. See [Configure an agent](configure-an-agent.md#updating-an-agent).

## How the list is chosen

| Value of `config.backup_models` | Result |
|---|---|
| Not set (or `null`) | The platform default list is used (`defaults.backup_models`). By default this list is empty. |
| `[]` | No backups for this agent, even if the platform has a default list. |
| A list of ids | Exactly this list, in this order. It replaces the platform list; the two are not merged. |

The platform default list is set by your platform operator. There is no org-level setting for it.

## What to expect

- **When it switches.** A backup is used when the model provider returns an error or a rate limit.
- **Resolution.** Each backup is resolved like the agent's own model, using the same provider keys (including your own keys, see [Models and providers](models-and-providers.md)).
- **Skipped entries.** An id that cannot be resolved, or that is the same model as the agent's own model, is skipped. The run is not failed because of it. Ids are not checked when you save the agent, so check spelling against `GET /v1/models`.
- **Streaming.** If the primary model fails before it sends any text, the backup takes over cleanly. If it fails part-way through a streamed answer, the text already sent stays, and the backup starts its answer from the beginning. Your client may see both.
- **Cost.** You never pay more than the price of the model you chose, and you may pay less when a cheaper backup answered. If a model served on your own key answered any call of the run, you are not charged for the run's model use. A run that pauses for an approval is judged in parts. If your own key answered any call in a part, you are not charged for that part's model use.
- **Visibility.** The response and the stream do not currently say that a backup answered.
- **Voice.** Backup models also apply to the agent turns of voice calls.

## Related

- [Models and providers](models-and-providers.md)
- [Configure an agent](configure-an-agent.md)
