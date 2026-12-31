# البدء السريع: وكيلك الأول

ينشئ هذا الدليل وكيلًا ثم يحاوره، أولًا بردّ واحد كامل، ثم ببث مباشر. يستغرق نحو خمس دقائق.

**ستحتاج إلى:** **مفتاح مساحة عمل** يحمل النطاقات `workspaces:read` و`agents:read` و`agents:write` و`agents:run` (راجع [أنشئ أول مفتاح مساحة عمل](authentication.md#أنشئ-أول-مفتاح-مساحة-عمل)). ولا يصلح هنا المفتاح على مستوى المؤسسة، إذ يعيد `403 TENANT_GOVERNS_ONLY`.

```bash
export AURATEAM_BASE_URL="https://<your AuraTeam API host>"
export AURATEAM_API_KEY="at_…"
export WORKSPACE_ID="<workspace id>"
```

لعرض مساحات العمل المتاحة لك:

```bash
curl "$AURATEAM_BASE_URL/v1/workspaces" -H "Authorization: Bearer $AURATEAM_API_KEY"
```

## 1. أنشئ وكيلًا

```bash
curl -X POST "$AURATEAM_BASE_URL/v1/agents" \
  -H "Authorization: Bearer $AURATEAM_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Customer Support Agent",
    "description": "Answers customer questions",
    "workspace_id": "'"$WORKSPACE_ID"'",
    "config": {
      "instructions": "You are a friendly support agent for Acme. Answer briefly."
    }
  }'
```

تحتوي الاستجابة (`201`) على الوكيل في `data`. احفظ قيمة `data.id`:

```bash
export AGENT_ID="<data.id from the response>"
```

لم نحدد `model_id`، لذا يستخدم الوكيل **النموذج الافتراضي للمنصة**. لاختيار نموذج بعينه، راجع [النماذج والمزوّدون](../agents/models-and-providers.md).

## 2. أرسل رسالة وانتظر الرد كاملًا

```bash
curl -X POST "$AURATEAM_BASE_URL/v1/agents/$AGENT_ID/messages" \
  -H "Authorization: Bearer $AURATEAM_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"message": "What are your opening hours?", "stream": false}'
```

```json
{
  "success": true,
  "status": 200,
  "message": "Message processed",
  "data": {
    "run_id": "…",
    "session_id": "…",
    "agent_id": "…",
    "content": "We are open Sunday to Thursday, 9am to 5pm.",
    "tool_calls": [],
    "input_tokens": 184,
    "output_tokens": 15,
    "cost": 0.0008,
    "latency_ms": 1240.5,
    "status": "completed"
  },
  "meta": {"request_id": "req_…", "timestamp": "…", "duration_ms": 1251}
}
```

لمتابعة المحادثة نفسها، أرسل قيمة `session_id` المُعادة مع الرسالة التالية.

## 3. استقبل الرد بالبث المباشر

البث هو السلوك الافتراضي (قيمة `stream` هي `true` ما لم تضبطها على `false`). وتكون الاستجابة سلسلة من أحداث Server-Sent Events:

```bash
curl -N -X POST "$AURATEAM_BASE_URL/v1/agents/$AGENT_ID/messages" \
  -H "Authorization: Bearer $AURATEAM_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"message": "And on Fridays?", "session_id": "<session_id from step 2>"}'
```

```text
event: run_start
data: {"run_id": "…", "session_id": "…"}

event: content_delta
data: {"delta": "On Fridays "}

event: content_delta
data: {"delta": "we are closed."}

event: run_end
data: {"run_id": "…", "input_tokens": 220, "output_tokens": 7, "cost": 0.0009, "latency_ms": 900.1}
```

اجمع قيم `delta` بالترتيب لتكوين الرد. تجد كل أنواع الأحداث في [إرسال رسالة](send-a-message.md).

## الخطوات التالية

- زوّد الوكيل بـ[الأدوات](../agents/tools.md) و[المعرفة](../agents/knowledge.md) و[الذاكرة](../agents/memory.md).
- احصل على إجابات بصيغة JSON عبر [المخرجات المنظَّمة](../agents/structured-output.md).
- اجعل الوكيل [يرد على الهاتف](../voice/overview.md).
- جرّبه في [الاستوديو](studio.md).
