# Skills

A skill is a written procedure the agent loads only when it needs it, for example "how to process a refund". Skills keep the agent's main instructions short: the agent sees each skill's name and description, and reads the full text on demand.

## Create a skill

Admins and owners create skills:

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

Leave out `workspace_id` (with an org-wide caller) for a skill shared by every workspace.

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

You can also list skill ids in `config.skills`. Both are combined at run time.

At run time the agent gets three tools: `get_skill_instructions`, `get_skill_reference` and `get_skill_script`.
