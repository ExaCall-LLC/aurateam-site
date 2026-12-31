# Skills

A skill is a written procedure the agent loads only when it needs it, for example "how to process a refund". Skills keep the agent's main instructions short: the agent sees each skill's name and description, and reads the full text on demand.

## Create a skill

Owners, admins and builders create skills (scope `skills:write`, with a workspace or company key):

```bash
curl -X POST "$AURATEAM_BASE_URL/v1/skills" \
  -H "Authorization: Bearer $AURATEAM_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "refund-policy",
    "description": "How to handle refund requests",
    "instructions": "1. Confirm the order id. 2. Check the purchase date. 3. …",
    "workspace_id": "'"$WORKSPACE_ID"'"
  }'
```

For a skill shared by every workspace of the company, send `"workspace_id": null` with a company key. Leaving the field out is `422`. A workspace key always creates the skill in its own workspace.

## Add reference files and scripts

- References: `POST /v1/skills/{skill_id}/references` with `{"path": "policy.md", "content": "…"}`. Update with `PATCH`, remove with `DELETE /v1/skills/{skill_id}/references/{ref_id}`.
- Scripts: `POST /v1/skills/{skill_id}/scripts` with `{"path": "…", "content": "…"}`. Scripts are given to the agent as text; the skill itself does not run them.

## Attach to an agent

```bash
curl -X POST "$AURATEAM_BASE_URL/v1/agents/$AGENT_ID/skills" \
  -H "Authorization: Bearer $AURATEAM_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"skill_id": "<skill id>"}'
```

Attaching needs the `agents:write` scope. Detach with `DELETE /v1/agents/{agent_id}/skills/{skill_id}`.

You can also list skill ids in `config.skills`. Both are combined at run time.

At run time the agent gets three tools: `get_skill_instructions`, `get_skill_reference` and `get_skill_script`.
