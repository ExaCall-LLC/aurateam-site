# Structured output

Structured output makes an agent answer with a JSON object that follows a schema you define, instead of free text. Use it when another system reads the answer: classifying a request, extracting fields, filling a form.

It works with any model in the catalog. The platform turns your schema into a strict output format and runs the model in JSON mode, so models without native structured-output support work too.

## Two ways to set a schema

- **On the agent:** `config.output_schema`. Every chat message to the agent returns JSON.
- **On one message:** `output_schema` in the body of `POST /v1/agents/{agent_id}/messages`. It replaces the agent's schema for that run only.

Structured output is never used on voice calls.

## Schema rules

The schema is a JSON Schema object:

- The top level must be `"type": "object"` with a non-empty `properties` object.
- The serialized schema can be at most 20,000 characters.
- Supported: `string`, `number`, `integer`, `boolean`, `array`, `object`; `enum`; nested objects; typed arrays (`items`); nullable types such as `["string", "null"]`; `required`. Nesting is supported up to 4 levels.
- Not supported (ignored): `anyOf`, `oneOf`, `$ref`, `pattern`, `minimum` and similar constraints.
- Properties that are not `required` are optional and come back as `null` when the model leaves them out.
- A property without a `type` is treated as a string.

A schema that breaks these rules is rejected with `422 VALIDATION_ERROR` on the `output_schema` (or `config.output_schema`) field. It is checked when you create or update the agent, and on each message.

## Example: one message

```bash
curl -X POST "$AURATEAM_BASE_URL/v1/agents/$AGENT_ID/messages" \
  -H "Authorization: Bearer $AURATEAM_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "message": "I was charged twice for my order",
    "stream": false,
    "output_schema": {
      "type": "object",
      "properties": {
        "intent": {"type": "string", "enum": ["refund", "billing", "other"]},
        "customer": {"type": "object", "properties": {"name": {"type": "string"}, "vip": {"type": "boolean"}}},
        "tags": {"type": "array", "items": {"type": "string"}}
      },
      "required": ["intent"]
    }
  }'
```

## Reading the result

### Without streaming

`data.content` is the parsed JSON object, and `data.content_type` is `"json"`:

```json
{
  "success": true,
  "data": {
    "run_id": "…",
    "session_id": "…",
    "content": {"intent": "billing", "customer": null, "tags": ["duplicate_charge"]},
    "content_type": "json",
    "status": "completed"
  }
}
```

If the model did not produce a valid object, `content` is a plain string and `content_type` is absent. Always check `content_type` before you parse.

### With streaming

The `content_delta` events spell out the JSON text as it is written. The final `run_end` event carries a `structured` field with the parsed object:

```text
event: run_end
data: {"run_id": "…", "input_tokens": 412, "output_tokens": 38, "structured": {"intent": "billing", "customer": null, "tags": ["duplicate_charge"]}}
```

`structured` is `null` when the output was not valid JSON, and it is left out when the run ended with an error.

## Good practice

- Keep schemas small and flat. Each extra level makes it harder for the model to follow.
- Use `enum` for fields that drive logic in your system.
- Describe what you expect in the agent's instructions as well; the schema controls the shape, the instructions control the meaning.

## Related

- [Send a message](../getting-started/send-a-message.md)
- [Configure an agent](configure-an-agent.md)
