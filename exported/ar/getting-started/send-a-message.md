# إرسال رسالة

يشغّل `POST /v1/agents/{agent_id}/messages` الوكيل على رسالة واحدة. ويأتي الرد إما استجابة JSON واحدة أو بثًا مباشرًا للأحداث.

## الطلب

- `message` (نص، إلزامي): رسالة المستخدم.
- `stream` (قيمة منطقية، الافتراضي `true`): القيمة `true` تعيد أحداث Server-Sent Events، والقيمة `false` تعيد استجابة JSON واحدة.
- `session_id` (نص): لمتابعة محادثة قائمة. احذفه لبدء محادثة جديدة.
- `user_id` (نص): هوية المتحدث. القيمة الافتراضية هي الجهة المستدعية (المستخدم أو مفتاح API).
- `workspace_id` (نص): للعمل داخل مساحة العمل هذه (لرموز المستخدمين والمفاتيح على مستوى المؤسسة).
- `variables` (كائن): قيم لـ `{{placeholders}}` الواردة في تعليمات الوكيل (حتى 500 مُدخل). راجع [إعداد الوكيل](../agents/configure-an-agent.md#المتغيرات).
- `output_schema` (كائن): مخطط JSON Schema لهذه الإجابة وحدها. راجع [المخرجات المنظَّمة](../agents/structured-output.md).
- `expose_thinking` (قيمة منطقية): بث تفكير النموذج في هذا التشغيل (يتجاوز إعداد الوكيل).
- `inspect` (قيمة منطقية): تسجيل طلبات النموذج في هذا التشغيل كما هي تمامًا. وهذا متاح للمالكين والمشرفين. راجع [فاحص الطلبات](../more/observability.md#فاحص-الطلبات).
- `trace` (قيمة منطقية): حفظ تتبّع هذا التشغيل، وهذا متاح للمالكين والمشرفين. راجع [التتبّع](../more/observability.md#التتبّع).
- `background` (قيمة منطقية، الافتراضي `false`): تشغيل الرسالة في الخلفية؛ يصلك الرد `202` فورًا ويتولى أحد العمّال تنفيذها. راجع [التشغيل في الخلفية](#التشغيل-في-الخلفية).

ترويسة اختيارية: `X-AuraTeam-End-User` لوسم الجلسة والتشغيل بمعرّف المستخدم النهائي الخاص بك.

## الاستجابة دون بث (`"stream": false`)

يحتوي `data` على:

- `run_id` و`session_id` و`agent_id`
- `content`: نص الرد، أو كائن JSON عند استخدام المخرجات المنظَّمة
- `content_type`: يأخذ القيمة `"json"` في حالة المخرجات المنظَّمة فقط
- `tool_calls`: قائمة من `{tool, input, output}` (تُقتطع المخرجات عند 500 حرف، وتُخفى في كليهما الأسرار وما يشبه بيانات الاعتماد مثل `password=…`)
- `input_tokens` و`output_tokens` و`cost` و`latency_ms`
- `status`: `"completed"`
- `load_warnings`: يظهر فقط إذا حُمّلت أداة مع تحذيرات

## الاستجابة مع البث

نوع محتوى الاستجابة `text/event-stream`، وكل إطار فيها بهذا الشكل:

```text
event: <name>
data: <JSON>
```

الأحداث:

- `run_start` — البيانات: `{run_id, session_id}`. أول حدث في كل تشغيل.
- `tool_load_warning` — البيانات: تفاصيل التحذير. حُمّلت أداة مع تحذير.
- `content_delta` — البيانات: `{delta}`. جزء من الرد، اجمع الأجزاء بالترتيب.
- `thinking_delta` — البيانات: `{delta}`. جزء من تفكير النموذج، ولا يظهر إلا عند إتاحة التفكير وكان النموذج يستدل.
- `tool_call_start` — البيانات: `{tool, input}`. بدأ الوكيل استخدام أداة.
- `tool_call_end` — البيانات: `{tool, output, duration_ms}`. انتهت الأداة (تُقتطع المخرجات عند 500 حرف).
- `error` — البيانات: `{code, message}`. حدث خطأ، وقد يصل أكثر من حدث خطأ واحد.
- `run_end` — البيانات: `{run_id, input_tokens, output_tokens, cost, latency_ms, …}`. آخر حدث، وقد يحمل أيضًا `reasoning_tokens` و`status: "failed"` و`structured`.

ملاحظات:

- الأخطاء التي تُكتشف **قبل** بدء البث (مفتاح غير صالح، أو وكيل غير معروف، أو خطأ تحقق، أو تجاوز حد المعدل) تعود في صورة خطأ JSON عادي مع رمز حالة HTTP المناسب. أما بعد بدء البث، فيكون رمز حالة HTTP هو `200` حتى لو فشل التشغيل، لذا راقب أحداث `error`.
- رموز `error` في البث: `AGENT_PAUSED` (الوكيل موقوف مؤقتًا، ولن يصلك سوى هذا الحدث)، و`TOOL_LOAD_FAILED` (يتبعه `run_end` مختصر بالقيمة `status: "failed"`)، و`AGENT_RUN_FAILED`.

## التشغيل في الخلفية

أرسل `"background": true` حين لا تريد انتظار الإجابة، كمهمة طويلة أو رسالة ترسلها من مهمة مجدولة لديك:

```bash
curl -X POST "$AURATEAM_BASE_URL/v1/agents/$AGENT_ID/messages" \
  -H "Authorization: Bearer $AURATEAM_API_KEY" -H "Content-Type: application/json" \
  -H "Idempotency-Key: weekly-report-2026-48" \
  -d '{"message": "Summarise this week'"'"'s tickets", "background": true}'
```

يكون الرد `202` وفيه `data` = `{run_id, session_id, status: "queued", duplicate}`. وبعدها:

- يتولى أحد العمّال تنفيذ الرسالة. ولا تضيع عند إعادة تشغيل الخادم أو نشر إصدار جديد، بل تكمل من آخر خطوة انتهت على أي
  خادم (راجع [عمليات التشغيل في الخلفية وإلغاؤها](../more/observability.md#عمليات-التشغيل-في-الخلفية-وإلغاؤها)).
- تابعها عبر `GET /v1/runs/{run_id}` (`queued` ثم `running` ثم `completed` أو `failed` أو `paused` أو `cancelled`)، أو عبر
  أحداث `run.*` في [خطافات الويب](../calls/webhooks.md).
- اقرأ الإجابة في المحادثة نفسها: `GET /v1/agents/{agent_id}/sessions/{session_id}/messages`.
- أوقفها عبر `POST /v1/runs/{run_id}/cancel`.
- الأداة التي تحتاج إلى موافقة توقف التشغيل مؤقتًا حتى يجيب أحد (راجع [موافقات الأدوات](../agents/tool-approvals.md)).
- `Idempotency-Key` (ترويسة اختيارية، من 1 إلى 200 حرف: حروف وأرقام و`. _ : -`، وإلا فالرد `422`): إذا تكرر المفتاح
  نفسه من الجهة نفسها للرسالة نفسها أعاد التشغيلَ المقبول من قبل (`duplicate: true`) بدل أن يبدأ تشغيلًا ثانيًا. والمفتاح
  خاص بك وحدك: إذا استخدمه شخص أو مفتاح آخر بدأ تشغيلًا خاصًا به. أما المفتاح نفسه لرسالة مختلفة فرده
  `409 IDEMPOTENCY_KEY_REUSED`.

تعالج المحادثة الواحدة رسالة واحدة في كل مرة. وما دام في المحادثة تشغيل في الخلفية ينتظر أو يعمل:

- تنتظر أي رسالة أخرى في الخلفية دورها بعده؛
- وتحصل الرسالة التي تُجاب داخل الطلب (من دون `background`) على `409 SESSION_BUSY`. انتظر انتهاء التشغيل، أو أرسلها
  مع `background: true`.

وكذلك ما دامت رسالة من المحادثة تُجاب داخل طلبها، تحصل أي رسالة في الخلفية إليها على `409 SESSION_BUSY`؛ أرسلها بعد
وصول الإجابة.

لا يُجمع `background` مع `attachments` أو `output_schema` أو `inspect` أو `trace` أو `"stream": true` أو قيمة
`user_id` غير قيمتك أنت (`422`). ويعني `429 QUEUE_FULL` أن لدى مؤسستك عمليات تشغيل كثيرة تنتظر في الطابور.

## عرض تفكير النموذج

اضبط `config.settings.expose_thinking` على `true` في إعدادات الوكيل، أو أرسل `expose_thinking: true` مع الرسالة. يصل التفكير في أحداث `thinking_delta`، في وضع البث فقط، ومع النماذج التي تستدل فقط. ويظهر `run_end.reasoning_tokens` حين تكون قيمته أكبر من صفر.

## الأخطاء دون بث

- `400` `AGENT_PAUSED`: قيمة `status` للوكيل ليست `active`.
- `409` `TOOL_LOAD_FAILED`: تعذّر تحميل أداة مرفقة، ولا يستمر التشغيل من دونها.
- `409` `SESSION_BUSY`: في هذه المحادثة تشغيل في الخلفية لم ينتهِ بعد.
- `424` `AGENT_RUN_FAILED`: فشل النموذج أو التشغيل.
- `429` `RATE_LIMIT_EXCEEDED`: رسائل كثيرة جدًا. راجع [الحدود](../limits.md).

## الجلسات والسجل

- `GET /v1/agents/{agent_id}/sessions` يعرض الجلسات (مع التصفية بـ `user_id` أو `end_user_id`).
- `GET /v1/agents/{agent_id}/sessions/{session_id}/messages` يعيد الرسائل من الأقدم إلى الأحدث. أضف `include=tool_calls` لتضمين استدعاءات الأدوات.
- `DELETE /v1/agents/{agent_id}/sessions/{session_id}` ينهي الجلسة.
- يتحكم الإعدادان `config.settings.add_history_to_context` و`num_history_runs` في مقدار السجل الذي يراه الوكيل (افتراضيًا 5 عمليات تشغيل سابقة).

## عمليات التشغيل

تُحفظ كل إجابة في صورة تشغيل.

- `GET /v1/runs` يعرض عمليات التشغيل (مع التصفية بـ `agent_id` و`session_id` و`status` و`end_user_id` و`workspace_id`).
- `GET /v1/runs/{run_id}` يعيد الرموز (tokens) والتكلفة وزمن الاستجابة والتوقيت والحالة.
- `GET /v1/agents/{agent_id}/metrics` و`GET /v1/workspaces/{workspace_id}/metrics` يقدّمان إحصاءات مجمّعة.
- `GET /v1/runs/{run_id}/trace` يعرض مقاطع التشغيل المتتبَّع وتوقيتاتها، و`GET /v1/runs/{run_id}/model-requests` يعرض طلبات النموذج في التشغيل كما هي تمامًا إذا كان الفحص مفعّلًا. راجع [المراقبة وتتبّع الأخطاء](../more/observability.md).
