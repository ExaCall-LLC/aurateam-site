# خطافات الويب (Webhooks)

ترسل خطافات الويب (webhooks) الأحداث إلى خادمك لحظة وقوعها، فلا تحتاج إلى الاستعلام المتكرر: المكالمات، وعمليات
التشغيل، والموافقات، والجداول الزمنية، والمشغّلات. ويُحفظ كل حدث أيضًا في [سجل الأحداث](../more/event-log.md)،
فتستطيع استعادة ما فاتك.

## الأحداث

- `call.started`: فُتح سجل مكالمة (`state: "in_progress"`).
- `call.ended`: حُفظت مكالمة بالحالة `completed` أو `interrupted`. ويتضمن المدة و`ended_by` و`end_reason` والتكلفة والمتغيرات. المكالمة المنقطعة `interrupted` (انقطعت قبل حفظ نهايتها) يحمل حدثها `result_unknown: true`: فإذا وصلت نهايتها الفعلية لاحقًا يُرسل `call.ended` واحد آخر، وهو الصحيح.
- `call.failed`: يُرسل بدلًا من `call.ended` عند فشل المكالمة (المحرّك غير متاح، أو الصوت غير متاح، أو رُفضت المتغيرات). ويتضمن `error`. في [المكالمة الصادرة](../voice/outbound-calls.md) يبيّن `result_unknown` هل قد تُصحَّح النتيجة لاحقًا (أما هل رنّ الهاتف ففي `rang`): انظر [نتيجة المكالمة الصادرة](#نتيجة-المكالمة-الصادرة). المكالمة الصادرة المنتظرة التي تنتهي دون سجل مكالمة محفوظ لها [شكل آخر](#أحداث-بلا-call_id): `outbound_call_id` و`reason`، بلا `call_id` وبلا `error`.
- `call.analyzed`: اكتمل تحليل ما بعد المكالمة (تلقائيًا أو بعد إعادة تشغيله يدويًا). ويضيف `analysis` كاملًا ورابطًا مؤقتًا إلى `recording`.
- `call.completed`: يُرسل مرة واحدة لكل مكالمة، بعد `call.ended` أو `call.failed`، حين يُحسم أمر النص المكتوب والتسجيل والتحليل. وفي المكالمة المنقطعة `interrupted` يُرسل مرة واحدة بما حُفظ منها (مع `result_unknown: true`)، ولا يأتي التصحيح إلا بحدث `call.ended`. كل ما يخص المكالمة في حدث واحد: انظر [أي حدث تستخدم](#أي-حدث-من-أحداث-المكالمات-تستخدم). ولا يحمل حقل `rang` للمكالمة الصادرة: فهو على المكالمة نفسها وعلى أحداث نتيجتها الثلاثة `call.failed` و`call.missed` و`call.ended`.
- `call.planned`: حُفظت مكالمة صادرة لتنتظر ([مكالمة تنتظر](../voice/outbound-calls.md#مكالمة-تنتظر)): `outbound_call_id` و`reason` و`expires_at` ([كل الحقول](#أحداث-بلا-call_id)). قيمة `reason` هي `null` لمكالمة أنشأها جدول زمني أو مشغّل. لا يوجد `call_id` بعد.
- `call.missed`: بلغت مكالمة منتظرة `expires_at` دون أن تُطلب: `outbound_call_id` و`reason`. قيمة `reason` هي `null` إذا لم يُسجَّل سبب، كمكالمة أنشأها جدول زمني أو مشغّل ولم يُحاوَل طلبها.
- `call.message_taken`: أخذ وكيل صوتي رسالة أثناء مكالمة ([إجراءات المكالمة](../voice/call-actions.md)): `call_id` و`call_link`، و`message` وفيه `caller_name` و`callback_number` (كاملًا افتراضيًا) و`message` و`urgency`.
- `run.queued` و`run.started` و`run.resumed`: قُبل تشغيل في الخلفية، أو بدأ على أحد العمّال، أو استُؤنف بعد توقف مؤقت أو إعادة تشغيل.
- `run.paused`: توقف تشغيل مؤقتًا لأن أداة تحتاج إلى شخص ([موافقات الأدوات](../agents/tool-approvals.md)).
- `run.completed` و`run.failed` و`run.cancelled`: انتهى تشغيل في الخلفية، أو فشل بعد محاولته الأخيرة، أو أُلغي. وحقولها مذكورة [أدناه](#حقول-أحداث-التشغيل). اقرأ الإجابة من عملية التشغيل نفسها.
- `approval.requested` و`approval.decided` و`approval.expired`: استدعاء أداة ينتظر موافقة، أو رُدّ عليه، أو انتهت صلاحيته (`reason`: `expired` أو `superseded`).
- `request.created` و`request.answered` و`request.expired` و`request.cancelled`: أُنشئ [طلب](../agents/tool-approvals.md#كل-ما-ينتظرك-قائمة-الطلبات)، أو رُدّ عليه (`outcome` و`answered_by`)، أو انتهت صلاحيته، أو أُلغي (`reason`، مثل `run_ended`). ويتبع كلَّ حدث `approval.*` لاستدعاء أداة نظيرُه من `request.*`. ولا يحمل إلا المعرّفات والأنواع والحالات: اقرأ الطلب نفسه من خلال الواجهة البرمجية.
- `automation.stopped`: أُوقف جدول زمني أو مشغّل أو اشتراك لأن مفتاح API الذي يعمل باسمه أُلغي (`kind` و`id` و`name` و`reason`).
- `schedule.fired`: بدأ [جدول زمني](../more/schedules.md) تشغيله.
- `schedule.missed`: لم يحدث تشغيل جدول زمني؛ ويبيّن `due_at` و`outcome` و`reason` الموعد والنتيجة والسبب.
- `automation.loop_stopped`: لم تبدأ أتمتة عملًا لأن سلسلتها بلغت [حد التكرار](../more/schedules.md#تكرار-الأتمتة).
- `trigger.received`: بدأ طلب [مشغّل](../more/triggers.md) موقَّع تشغيله.
- `webhook.disabled`: أُوقفت نقطة نهاية أخرى في مساحة العمل بعد إخفاقات متكررة: `webhook_id` و`url` و`reason` و`failures`. ولا يُرسل إلا إلى نقاط النهاية التي تغطي مساحة العمل كلها.
- `agent.version_published`: نُشر [إصدار](../agents/versions.md) جديد من وكيل: `agent_id` و`version` (رقم) و`content_hash` و`reason`.
- `agent.alias_moved`: أصبح اسم مستعار يشير إلى إصدار آخر: `agent_id` و`alias` و`from_version` (`null` في المرة الأولى) و`to_version` و`reason`.
- `transcription.completed` و`transcription.failed`: اكتمل [تفريغ صوتي](../more/transcriptions.md#webhooks) أو فشل.
- `transcription.speaker_roles.completed` و`transcription.speaker_roles.failed`: اكتملت تسمية المتحدّثين في تفريغ أو فشلت.

ترسل عمليات التشغيل في الخلفية (من الجداول الزمنية والمشغّلات) كل أحداث `run.*`. أما عمليات تشغيل المحادثة فترسل
`run.paused` وأحداث `approval.*` و`request.*`.

### حقول أحداث التشغيل

يحمل كل حدث `run.*` الحقول `run_id` و`agent_id` و`session_id`. ويختلف الباقي:

- `run.queued`: لا شيء غير ذلك (لا `attempt`).
- `run.started` و`run.resumed`: الحقل `attempt`.
- `run.completed`: الحقل `attempt`، وفي الإصدار المؤرَّخ أيضًا `cost` و`usage` (‏`input_tokens` و`output_tokens` و`reasoning_tokens`). ونقاط `v1` لا تتلقى أيًّا منهما: اقرأ التكلفة من عملية التشغيل.
- `run.failed`: الحقل `attempt`، والحقل `error` حين يُعرف السبب.
- `run.cancelled`: الحقل `attempt`، و`cancelled_by` أو `reason` حين يُعرف.
- `run.paused` لتشغيل في الخلفية: الحقل `attempt`؛ وعند انتظار موافقة على أداة أيضًا `reason` و`pause_reason` و`pending_approvals` و`expires_at`.
- `run.paused` لتشغيل محادثة: `pending_approvals` و`expires_at` (لا `attempt`).

عامل كل حقل غير الثلاثة الأولى على أنه قد يغيب.

### أي حدث من أحداث المكالمات تستخدم

**تريد كل شيء؟ اشترك في `call.completed`** واضبط `include`. يُرسل مرة واحدة لكل مكالمة منتهية، حتى حين يكون التحليل
متوقفًا، أو لا يوجد تسجيل، أو انقطعت المكالمة بسبب إعادة تشغيل المنصة، أو كانت مكالمة صادرة لم تتصل أصلًا.

| تريد أن | استخدم |
|---|---|
| تعرض مكالمة جارية | `call.started` |
| تعرف فورًا أن المكالمة انتهت أو أنها لم تعمل | `call.ended` و`call.failed` |
| تحصل على التحليل حالما يجهز، وكذلك بعد إعادة تشغيله يدويًا | `call.analyzed` (لا يُرسل حين يكون التحليل متوقفًا) |
| تحفظ المكالمة المنتهية: التحليل والتسجيل والنص المكتوب | `call.completed` |

الاشتراك في `call.*` يشمل `call.completed`، وكذلك في نقاط النهاية المنشأة قبل وجوده. أما إن كنت تسرد أسماء الأحداث
فأضفه إليها. والمكالمات المخزنة قبل طرح `call.completed` لا ترسله.

بعد انقطاع طويل قد يصل `call.completed` المنتظر في الطابور متأخرًا، كأي خطاف ويب، وتحمل البيانات أوقات المكالمة نفسها.

ينتظر `call.completed` التسجيل والتحليل عشر دقائق على الأكثر (إعداد في المنصة). ويبيّن الحقل `parts` كيف انتهى كل جزء:

| الحالة | معناها |
|---|---|
| `ready` | الجزء موجود. |
| `off` | التسجيل أو التحليل متوقف. |
| `failed` | تعذّر إنتاجه (يبيّن `analysis.error` السبب). |
| `none` | لا يوجد شيء: لا كلام، أو لم تسجّل المنصة المكالمة أو لا تحتفظ بتسجيلها، أو مكالمة لم تعمل أصلًا. |
| `timed_out` | لم يكتمل ضمن المهلة. ويصل التحليل المتأخر في `call.analyzed`، ولا يُرسل `call.completed` مرة ثانية. |
| `withheld` | في المكالمة متغيرات سرية ولا توجد نسخة محجوبة مما قيل، فلا يُرسل شيء مكتوب منه (انظر أدناه). |

حقل `data` فيه بيانات المكالمة المعتادة مع `analysis` (أو `null`) و`recording` (بالصيغة `{url, format, expires_in}` أو
`null`) و`parts`، ومعها `transcript` و`tool_calls` إن كانت نقطة النهاية تطلبهما. مثال لمكالمة صادرة:

```json
{
  "event": "call.completed",
  "event_id": "evt_9c1d4b7a2e8f4c0a9b3d5e7f1a2c4b6d",
  "timestamp": "2026-12-22T09:41:19.204113+00:00",
  "data": {
    "call_id": "8a7c2e10-…",
    "agent_id": "c1d2e3f4-…",
    "workspace_id": "f0e1d2c3-…",
    "session_id": "3e4f5a6b-…",
    "external_call_id": "gw-20261222-000123",
    "channel": "voice_stream",
    "engine": "cascade",
    "direction": "outbound",
    "state": "completed",
    "started_at": "2026-12-22T09:39:02.500000+00:00",
    "ended_at": "2026-12-22T09:41:02.500000+00:00",
    "duration_seconds": 120.0,
    "ended_by": "agent",
    "end_reason": "caller said goodbye",
    "error": null,
    "cost": {"schema_version": 2, "total": 0.25, "currency": "USD", "call_total": 0.253, "engine_total": 0.25},
    "variables": {"name": "Sara", "called_number": "+9665•••678"},
    "summary": "The customer confirmed the delivery time.",
    "outbound_call_id": "5b2f9a64-…",
    "source": null,
    "analysis": {
      "status": "completed",
      "summary": "The customer confirmed the delivery time.",
      "sentiment": "positive",
      "frustration": "low",
      "success": true,
      "success_reason": "Delivery time confirmed.",
      "data": {"delivery_slot": "morning"},
      "analyzed_at": "2026-12-22T09:41:18.900000+00:00",
      "model": "openai:gpt-5-mini",
      "cost": 0.003
    },
    "recording": {"url": "https://files.example.com/…", "format": "opus", "expires_in": 3600},
    "parts": {"transcript": "ready", "recording": "ready", "analysis": "ready"},
    "transcript": [
      {"role": "assistant", "text": "Hello Sara, I am calling about your delivery.", "at": 0.8},
      {"role": "user", "text": "Yes, tomorrow morning is fine.", "at": 5.2}
    ],
    "tool_calls": [
      {"name": "lookup_order", "at": null, "duration_ms": 240.0, "ok": true,
       "arguments": {"order": "A-1042"}, "result": "{'status': 'out for delivery'}"}
    ]
  },
  "meta": {"api_version": "v1", "webhook_id": "0b8e5a4c-…", "attempt": 1, "idempotency_key": "evt_9c1d4b7a2e8f4c0a9b3d5e7f1a2c4b6d"}
}
```

حقول `analysis` و`recording` والتكلفة هي نفسها في `call.analyzed`.

### النص المكتوب واستدعاءات الأدوات

اضبط `include` في نقطة النهاية لإضافة محتوى المكالمة إلى `call.ended` و`call.failed` و`call.analyzed` و`call.completed`:

```bash
curl -X PATCH "$AURATEAM_BASE_URL/v1/webhooks/$WEBHOOK_ID" \
  -H "Authorization: Bearer $AURATEAM_API_KEY" -H "Content-Type: application/json" \
  -d '{"include": ["transcript", "tool_calls"]}'
```

- `transcript`: بالصيغة `[{role, text, at}]`، وهي الأدوار نفسها التي تعيدها `GET /v1/voice/calls/{call_id}`
  (`at` عدد الثواني منذ بدء المكالمة). وتظهر قيم متغيرات المكالمة السرية (`secret__…`، من أربعة أحرف فأكثر) على شكل `[redacted]` (انظر «الأسرار» أدناه). أما أرقام الهاتف
  التي نطقها المتصل أو الوكيل فلا تتغير، كما في واجهة المكالمات.
- `tool_calls`: بالصيغة `[{name, at, duration_ms, ok, arguments, result}]` للأدوات المستخدمة في المكالمة. تُخفى الأسرار
  والقيم الشبيهة ببيانات الدخول، وتُقتطع النتائج عند 500 حرف. وفي المكالمة التي فيها متغيرات سرية تكون قيمة `arguments` و`result` هي `null`. وما يتوفر منها يختلف بحسب من شغّل الأداة:
  - الأدوات التي شغّلها النموذج الصوتي بنفسه (البحث في المعرفة، وتحويل السؤال إلى الوكيل، وخوادم الأدوات المتصلة،
    وإجراءات المكالمة مثل التحويل أو أخذ رسالة): مع `at`. وأداة خادم الأدوات المتصل لا يُحفظ منها إلا شكل المعطيات
    وحجم الإجابة.
  - الأدوات التي شغّلها الوكيل أثناء الإجابة (خط تحويل الكلام إلى نص، والأسئلة المحوّلة إلى الوكيل): مع المعطيات
    والنتيجة، ويكون `at` بقيمة `null`.
- ضبط `include` يحتاج إلى `voice:read` مثل أحداث المكالمات. والقيمة `[]` توقفه. وهو فارغ افتراضيًا، ونقاط النهاية التي
  لا تضبطه تستقبل ما كانت تستقبله تمامًا.
- يُقرأ المحتوى عند كل إرسال، ولا يُحفظ في سجل الأحداث ولا في سجل التسليم، فلا تعيده `GET /v1/events` أبدًا.

### الأسرار

في المكالمة التي فيها متغيرات سرية يُبنى الملخص والتحليل والنص المكتوب المرسل هنا وسبب إنهاء الوكيل `end_reason`
من نسخة من الكلام حُجبت فيها الأسرار أثناء المكالمة. وإن لم توجد هذه النسخة تكون قيم `summary` و`end_reason`
و`analysis` هي `null` (في `call.ended` و`call.analyzed` و`call.completed`)، ويظهر نص الأدوار على شكل `[redacted]`،
ويبيّن `parts` القيمة `withheld`. ولا تُرسل ملاحظات فحص اللكنة لمثل هذه المكالمة. والمتغير السري الذي قيمته فارغة
لا يخفي شيئًا، فالمكالمة التي كل متغيراتها السرية فارغة لا تُعد مكالمة فيها أسرار.

وللحجب حدود:

- لا يُحجب إلا النص المطابق للقيمة تمامًا. فالسر الذي يُنطق حرفًا حرفًا، أو يتوزع على أكثر من دور، أو يكتبه التعرف على
  الكلام بصورة مختلفة، لا يُتعرف عليه.
- القيم الأقصر من أربعة أحرف لا تُحجب.
- **صوت التسجيل لا يُحجب أبدًا.** ومن يفتح رابط التسجيل يسمع ما قيل.
- واجهة المكالمات والنص المحفوظ لا يتغيران.

### المكالمات الصادرة

يحمل كل حدث لـ[مكالمة صادرة](../voice/outbound-calls.md) الحقلين `outbound_call_id` (المعرّف الذي أُعيد إليك عند بدء
المكالمة) و`source`، حتى لو لم تتصل المكالمة (وإن كان لمثل هذه المكالمة سجل، حمل `variables` المتغيرات العلنية التي
أرسلتها في طلبك). وفي الحدث الذي يحمل `call_id` تكون قيمة `source` هي `null`. وفي نقاط النهاية بصيغة `v1` يظهر هذان الحقلان الجديدان في `call.completed` وحده كي لا يتغير شكل
الأحداث الأقدم، أما الإصدارات المؤرَّخة فتحملهما في كل أحداث المكالمة. ويُستثنى من ذلك الحدث
الذي لا يحمل `call_id`: يحمل الحقلين في `v1` أيضًا، إذ لا شيء غيرهما يدل على المكالمة. وهذه الأحداث هي `call.planned`
و`call.missed` و`call.failed` لمكالمة منتظرة ليس لها سجل مكالمة (وكل `call.failed` غيره يحمل `call_id`). كما يضيف
`call.failed` للمكالمة الصادرة الحقل `result_unknown`، في `v1` أيضًا. وتضيف أحداث `call.failed` و`call.missed` و`call.ended` للمكالمة الصادرة الحقل `rang` (‏`yes` أو `no` أو `unknown`: [هل رنّ الهاتف](../voice/outbound-calls.md#هل-رن-الهاتف))، في `v1` أيضًا.

#### أحداث بلا `call_id`

لا تحمل `call.planned` و`call.missed`، ولا `call.failed` لمكالمة منتظرة ليس لها سجل مكالمة، في `data` إلا هذه
الحقول: `outbound_call_id` و`agent_id` و`workspace_id` و`direction` (‏`"outbound"`) و`state` (‏`waiting` أو `missed`
أو `failed`) و`reason` و`expires_at` و`source` (‏`"api"` أو `"schedule"` أو `"trigger"`: ما الذي أنشأ المكالمة)
و`source_id` (الجدول الزمني أو المشغّل، وإلا `null`). ويضيف `call.missed` الحقل `rang`، ويضيف `call.failed` هذا
الحقلين `rang` و`result_unknown`. والمستقبِل الذي يتوقع `call_id` في كل حدث `call.*` يتعطل عند هذه الأحداث:
اقرأ `outbound_call_id`.

### المكالمات على إصدار مختار

المكالمة من المتصفح على [إصدار مختار أو على المسودة](../agents/versions.md#تجربة-إصدار-آخر-أو-المسودة-في-مكالمة-من-المتصفح) مكالمة حقيقية ترسل الأحداث نفسها، مع حقل
إضافي في كل حدث منها، حتى في نقاط النهاية بصيغة `v1`: ‏`agent_version` (قيمته `"draft"` أو رقم الإصدار). ولا يظهر
الحقل في المكالمات الأخرى. إذا كان تطبيقك يتصرف بناءً على المكالمات فتحقق منه.

### كتالوج الأحداث

تعيد `GET /v1/webhooks/events?api_version=…` كتالوج صيغة أحداث واحدة: كل حدث مع حالته `status` ووصفه بالإنجليزية
والعربية، والعائلات `families` التي يمكنك الاشتراك فيها بحرف بدل، والإصدارات المعروفة `api_versions`، وصيغة التوقيع.

- الأحداث `active` تُرسل اليوم.
- الأحداث `reserved` أسماء محجوزة لميزات قادمة (المهام، والجلسات، والرسائل، وسير العمل، والمستندات،
  والاختبارات وغيرها). والاشتراك في أحدها يحصل على `422 EVENT_RESERVED`. ومن هذه الأسماء المحجوزة أحداث `task.*`
  (إنشاء مهمة أو تكليفها أو قبولها أو الاعتذار عنها أو بدء العمل عليها أو تعطّلها أو التقدّم فيها أو اكتمالها أو
  فشلها أو إلغاؤها). وحين تُفعَّل لن تحمل إلا المعرّفات والأنواع والحالات، وتقرأ المهمة نفسها من خلال الواجهة البرمجية.
- الأحداث `deprecated` تظل تعمل حتى تاريخ `sunset_at` الخاص بها.

يمكنك الاشتراك في عائلة كاملة بحرف بدل مثل `run.*` إذا كان في العائلة حدث نشط. وتقبل نقطة النهاية حتى 100 اسم حدث (إعداد في المنصة).

## نتيجة المكالمة الصادرة

للمكالمة الصادرة الواحدة نتيجة واحدة: `call.ended` أو `call.failed` أو `call.missed`. ولا يصلك `call.failed` مرتين لها مهما حدث لاحقًا (بلاغ متأخر من شبكة الهاتف، أو إلغاء).

التصحيح الوحيد: `call.failed` مع `result_unknown: true` يعني أننا لا نعرف كيف جرت المكالمة: هل طُلب الرقم أصلًا، أو كيف انتهت مكالمة رُدّ عليها وغاب سجلّها. فإن كانت المكالمة قد اتصلت فعلًا يصلك بعده `call.ended`، وهو الصحيح. ومع `result_unknown: false` فالنتيجة مؤكدة ولا تتبعها نتيجة أخرى: لا يُرسل `call.ended` بعدها. يبيّن `result_unknown` هل قد تُصحَّح النتيجة لاحقًا؛ أما هل رنّ الهاتف فيبيّنه [`rang`](../voice/outbound-calls.md#هل-رن-الهاتف) وحده.

ويصلك `call.completed` مرة واحدة حين تظهر المكالمة في سجل المكالمات، حتى بعد `call.failed` المبكر هذا.

## إنشاء نقطة نهاية

ينشئ المشرفون والمالكون، وكذلك أفراد الشركة بدور `builder`، نقاط النهاية (ويحتاج مفتاح API أيضًا إلى النطاق `webhooks:write`، وإلى `webhooks:read` لعرضها):

```bash
curl -X POST "$AURATEAM_BASE_URL/v1/webhooks" \
  -H "Authorization: Bearer $AURATEAM_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "url": "https://hooks.example.com/aurateam",
    "events": ["call.ended", "call.failed", "call.analyzed"],
    "workspace_id": "'"$WORKSPACE_ID"'",
    "description": "CRM sync"
  }'
```

- `url`: إلزامي، ويجب أن يكون عنوان `http(s)` عامًا. وتُرفض العناوين الخاصة والداخلية.
- `events`: إلزامي، ويضم اسم حدث واحدًا على الأقل أو عائلة بحرف بدل (`run.*`)، وحتى 100 اسم افتراضيًا.
- `api_version`: [صيغة الأحداث](#صيغ-الأحداث-وإصداراتها): `v1` (الافتراضية) أو إصدار مؤرَّخ مثل `2026-12-01`.
- `include` (اختياري): `transcript` و`tool_calls` ([محتوى المكالمة](#النص-المكتوب-واستدعاءات-الأدوات)).
- `agent_id`: لاستقبال أحداث هذا الوكيل فقط (المكالمات، وعمليات التشغيل، والموافقات وغيرها). ودونه تُرسل أحداث جميع الوكلاء في مساحة العمل.
- `workspace_id`: مساحة العمل التي تتبعها نقطة النهاية (القيمة الافتراضية هي مساحة الوكيل أو مساحة المفتاح).
- `secret`: اختياري (من 16 إلى 200 حرف). وإن لم ترسله، يُولَّد سر بالصيغة `whsec_…`.
- `timeout_ms`: مهلة كل محاولة (من 100 إلى 60000، والقيمة الافتراضية 5000).
- `enabled`: القيمة الافتراضية `true`.

تتضمن الاستجابة قيمة `secret` **مرة واحدة فقط**، فاحفظها. ولا تعرض القراءات اللاحقة سوى `secret_hint`.

عمليات أخرى:

- `GET /v1/webhooks`، و`GET/PATCH/DELETE /v1/webhooks/{webhook_id}`
- `POST /v1/webhooks/{webhook_id}/rotate-secret`: سر جديد يسري **فورًا** (ويتوقف السر القديم عن العمل في الحال).
- `POST /v1/webhooks/{webhook_id}/test`: يرسل حدث `webhook.test` الآن (محاولة واحدة دون إعادة).
- `GET /v1/webhooks/{webhook_id}/deliveries`: سجل التسليم (يمكن تصفيته حسب `status` و`event`)، ويُحتفظ به 30 يومًا افتراضيًا.

الحد الأقصى افتراضيًا 20 نقطة نهاية لكل مساحة عمل، بما فيها webhooks البدء (`409 WEBHOOK_LIMIT`).

### أحداث المكالمات تحتاج إلى `voice:read`

تحمل أحداث `call.*` محتوى المكالمات: أسماء المتصلين، وأرقام معاودة الاتصال، والرسائل، والتحليلات. لذلك تنطبق عليها
القاعدة نفسها المطبّقة في [سجل الأحداث](../more/event-log.md):

- يحتاج مفتاح API (أو الشخص الذي يسجّل دخوله عبر مزوّد هوية) إلى `voice:read` لينشئ نقطة نهاية أو يعدّلها إذا
  كانت أحداثها تضم حدث مكالمة، أو `call.*`، أو `*`. ومن دونه يكون الرد `403 INSUFFICIENT_SCOPE`. ويسري ذلك على كل
  تعديل لنقطة كهذه، بما فيه تغيير `url` أو `enabled`، وعلى تدوير سرّها (فمن يملك السر يستطيع توقيع طلبات
  تبدو كأحداث مكالمات). وتُفحص أسماء الأحداث أولًا، فالاسم غير الصحيح أو غير المعروف مثل `call` أو `*.*` يُرد بـ `422`. أما إزالة أحداث المكالمات فمسموحة، وحذف نقطة النهاية مسموح دائمًا.
- من أنشأ نقطة النهاية أو عدّلها آخر مرة يصبح **مشتركها**. وقبل كل تسليم لحدث `call.*` يُتحقَّق من المشترك من جديد.
  فإن حُذف مفتاحه، أو انتهت صلاحيته، أو لم يعد يحمل `voice:read`، أو غادر الشخص المؤسسة، أو كان المشترك تابعًا
  لشركة غير شركة مساحة العمل التي تتبعها نقطة النهاية، فلا يُرسل حدث المكالمة.
  ويظهر تسليمه بالحالة `status: failed` مع السبب في `last_error`، ولا يُحتفظ بمحتواه. وتستمر الأحداث الأخرى في
  الوصول، ولا يُحسب هذا التخطي أبدًا ضمن [الإيقاف التلقائي](#الإيقاف-التلقائي).
- ما دامت أحداث المكالمات مرفوضة تقول نقطة النهاية ذلك بنفسها: يُرجع `GET /v1/webhooks` و`GET /v1/webhooks/{webhook_id}`
  الحقل `call_content_refused` (`reason` و`message` و`message_ar`، وإلا فقيمته `null`). ولإصلاح ذلك يحفظ نقطة النهاية
  أحد أعضاء الشركة، أو يملكها مفتاح API يحمل `voice:read` (احفظها بذلك المفتاح). ولا يفيد أن يحفظها شخص ليس عضوًا.
- **نقاط النهاية التي أُنشئت قبل هذه القاعدة تستمر في العمل.** لم يُسجَّل لها مشترك، فتظل تستقبل أحداث `call.*` كما
  كانت. وأول مرة تُحفظ فيها من جديد (أي طلب `PATCH` ناجح من مالك، أو مشرف، أو مفتاح يحمل `voice:read`) يصبح من حفظها
  مشتركها، وتسري عليها القاعدة الجديدة من حينها. أما المفتاح الذي لا يحمل `voice:read` فلا يستطيع حفظها (`403`)،
  وتبقى نقطة النهاية على حالها.
- أحداث المكالمات التي تُخطّى لأن المشترك فقد صلاحيته لا تُرسل لاحقًا، حتى بعد حفظ نقطة النهاية من جديد. ويمكنك
  استعادتها من [سجل الأحداث](../more/event-log.md) (`GET /v1/events` مع `voice:read`).
- يستبعد سجل التسليم تسليمات `call.*` عن المفتاح الذي لا يحمل `voice:read`.

## محتوى الحدث

```json
{
  "event": "call.ended",
  "event_id": "evt_3f9a1c7e5b2d4a6f8e0c1b3d5f7a9c2e",
  "timestamp": "2026-11-24T09:41:02.512345+00:00",
  "data": {
    "call_id": "8a7c2e10-…",
    "agent_id": "c1d2e3f4-…",
    "workspace_id": "f0e1d2c3-…",
    "session_id": "3e4f5a6b-…",
    "external_call_id": "gw-20261124-000123",
    "channel": "voice_phone",
    "engine": "elevenlabs",
    "direction": "inbound",
    "state": "completed",
    "started_at": "2026-11-24T09:39:02.500000+00:00",
    "ended_at": "2026-11-24T09:41:02.500000+00:00",
    "duration_seconds": 120.0,
    "ended_by": "agent",
    "end_reason": "caller said goodbye",
    "error": null,
    "cost": {
      "schema_version": 2,
      "total": 0.25, "voice": 0.2, "delegation": 0.04, "tool": 0.01, "currency": "USD",
      "components": {"voice": 0.2, "agent": 0.04, "tools": 0.01, "waiting": 0.0, "analysis": 0.0, "storage": 0.0},
      "per_minute": 0.125,
      "call_total": 0.25,
      "engine_total": 0.25
    },
    "variables": {"name": "Sara", "caller_number": "+9665•••678"},
    "summary": null
  },
  "meta": {"api_version": "v1", "webhook_id": "0b8e5a4c-…", "attempt": 1, "idempotency_key": "evt_3f9a1c7e5b2d4a6f8e0c1b3d5f7a9c2e"}
}
```

- `data.call_id` هو المعرّف الذي تستخدمه مع `GET /v1/voice/calls/{call_id}`.
- لا يُرسل النص المكتوب واستدعاءات الأدوات إلا إلى نقاط النهاية التي [تطلبها](#النص-المكتوب-واستدعاءات-الأدوات).
- يضيف الحدث `call.analyzed` الحقلين `analysis` و`recording` (بالصيغة `{url, expires_in, format}` أو `null`، ويبقى الرابط صالحًا ساعة واحدة افتراضيًا)، ويملأ `summary`. ويُوقَّع الرابط من جديد مع كل محاولة، فتحمل إعادة المحاولة المتأخرة رابطًا صالحًا.
- حقول التكلفة مشروحة في [تكلفة المكالمة](call-cost.md#في-خطافات-الويب-webhooks).

## صيغ الأحداث وإصداراتها

لكل نقطة نهاية `api_version`، وهي الصيغة التي تُرسل بها أحداثها.

- **`v1`** هي الصيغة أعلاه. وتحتفظ بها نقاط النهاية الموجودة كما هي بايتًا ببايت.
- **الإصدارات المؤرَّخة** (أولها `2026-12-01`) تضيف `schema_version` و`context`، وهما بالشكل نفسه في كل الأحداث:

```json
{
  "event": "run.completed",
  "event_id": "evt_6b1f0e2d4c8a4f0b9d7e5c3a1b2f4d6e",
  "timestamp": "2026-12-02T07:00:04.120000+00:00",
  "schema_version": 1,
  "context": {
    "org_id": "…", "workspace_id": "…",
    "subject": {"type": "run", "id": "…"},
    "sequence": 4,
    "agent": {"id": "…", "slug": null, "name": "Morning reporter", "version": null},
    "channel": null, "transport": null,
    "session_id": "…", "run_id": "…",
    "correlation": {"conversation_id": null, "causation_id": null, "trace_id": null},
    "source": {"kind": "control_plane", "id": null}
  },
  "data": {"run_id": "…", "agent_id": "…", "session_id": "…", "attempt": 1},
  "meta": {"api_version": "2026-12-01", "webhook_id": "…", "attempt": 1, "idempotency_key": "evt_6b1f0e2d4c8a4f0b9d7e5c3a1b2f4d6e"}
}
```

- يرتّب `context.sequence` أحداث الموضوع الواحد (مكالمة واحدة، أو تشغيل واحد). والفجوة في الترقيم قد تعني حدثًا لم
  تشترك فيه أو استبعدته بالتصفية، لا حدثًا ضائعًا.
  وحدث المكالمة الصادرة الذي لا يحمل `call_id` (`call.planned` و`call.missed`، و`call.failed` لمكالمة منتظرة بلا سجل
  مكالمة) له `subject.id` خاص به وحده (`evt:…`): اربط هذه الأحداث بالمكالمة عبر `data.outbound_call_id`.
- قيمتا `context.agent.slug` و`context.agent.version` تساويان `null` حاليًا، وتُملآن حين تصدر المعرّفات النصية
  للوكلاء وإصداراتهم.
- في الإصدار المؤرَّخ، إذا زاد جسم `call.analyzed` على 256 كيلوبايت (إعداد في المنصة) حمل `fetch_url` و`truncated: true` بدل `analysis`؛
  فاجلب المكالمة للحصول على التحليل كاملًا.
- وفي كل الإصدارات، إذا زاد جسم `call.completed` أو جسم فيه محتوى من `include` على 256 كيلوبايت حُذف منه
  `transcript` و`tool_calls` أولًا ثم `analysis`، وحمل `fetch_url` و`truncated: true`. اجلب المكالمة من `fetch_url`.

**حدّث صيغة أحداث نقطة النهاية** حين يصبح المستقبِل لديك يفهم الصيغة الجديدة:

```bash
curl -X PATCH "$AURATEAM_BASE_URL/v1/webhooks/$WEBHOOK_ID" \
  -H "Authorization: Bearer $AURATEAM_API_KEY" -H "Content-Type: application/json" \
  -d '{"api_version": "2026-12-01"}'
```

يبقى سر التوقيع كما هو. والأحداث الموجودة في الطابور تحتفظ بالصيغة التي أُنشئت بها، فلا يتغير شكل إعادة المحاولة
أبدًا. ويُكتب التغيير في [سجل التدقيق](../more/audit-log.md). ويحمل كل طلب صيغة نقطة النهاية في الترويسة
`X-AuraTeam-Api-Version`.

## الترويسات

- `X-AuraTeam-Signature`: بالصيغة `t=<unix seconds>,v1=<hex signature>`
- `X-AuraTeam-Event`: اسم الحدث.
- `X-AuraTeam-Delivery`: معرّف التسليم (يبقى كما هو في كل إعادة محاولة إلى نقطة النهاية هذه).
- `X-AuraTeam-Webhook-Id`: معرّف نقطة النهاية الخاصة بك.
- `X-AuraTeam-Api-Version`: صيغة أحداث نقطة النهاية: `v1` أو إصدار مؤرَّخ.
- `User-Agent`: القيمة `AuraTeam-Webhooks/1`

## التحقق من التوقيع

التوقيع هو HMAC-SHA256 للقيمة `"<t>." + <raw request body>`، بمفتاح هو السر كاملًا (بما فيه `whsec_`)، ويُكتب بنظام ست عشري بأحرف صغيرة. تحقّق منه مقابل **البايتات الخام** لجسم الطلب؛ لأن تحليل JSON ثم إعادة تسلسله يُفسد التوقيع.

```python
import hashlib, hmac, time

def verify_aurateam_signature(secret: str, header: str, raw_body: bytes, tolerance_seconds: int = 300) -> bool:
    parts = dict(p.split("=", 1) for p in header.split(",") if "=" in p)
    try:
        ts = int(parts.get("t", ""))
    except ValueError:
        return False
    if abs(time.time() - ts) > tolerance_seconds:
        return False
    expected = hmac.new(secret.encode(), f"{ts}.".encode() + raw_body, hashlib.sha256).hexdigest()
    return hmac.compare_digest(expected, parts.get("v1", ""))
```

```javascript
// Node.js
const crypto = require("crypto");
function verifyAuraTeamSignature(secret, header, rawBody, toleranceSeconds = 300) {
  const parts = Object.fromEntries(header.split(",").map((p) => p.split("=", 2)));
  const ts = Number(parts.t);
  if (!Number.isInteger(ts) || Math.abs(Date.now() / 1000 - ts) > toleranceSeconds) return false;
  const expected = crypto.createHmac("sha256", secret).update(`${ts}.`).update(rawBody).digest("hex");
  const given = Buffer.from(parts.v1 || "", "utf8");
  return given.length === expected.length && crypto.timingSafeEqual(given, Buffer.from(expected, "utf8"));
}
```

القيمة `t` هي وقت كل محاولة، إذ تُوقَّع كل إعادة محاولة من جديد.

## التسليم وإعادة المحاولة

- يُعدّ التسليم ناجحًا إذا جاء الرد برمز HTTP من فئة `2xx`. ولا تُتبع عمليات إعادة التوجيه.
- تنتهي مهلة كل محاولة بعد `timeout_ms` (5 ثوانٍ افتراضيًا).
- افتراضيًا ما يصل إلى 6 محاولات، بفواصل انتظار تقارب 5 ثوانٍ، ثم 20، ثم 80، ثم 320، ثم 1280 ثانية (نحو 28 دقيقة إجمالًا). وهذه إعدادات في المنصة.
- يتغيّر جسم الطلب بين المحاولات (تزداد قيمة `meta.attempt`)، لذا **أزِل التكرار اعتمادًا على `event_id`** (ويُرسل أيضًا باسم `meta.idempotency_key`).
- قد تصل الأحداث بغير ترتيبها، فاعتمد على `timestamp` وعلى `state` الخاص بالمكالمة.
- لا يؤثر فشل الـ webhook في المكالمة أبدًا.

## الإيقاف التلقائي

إذا فشلت جميع المحاولات لعدد محدد من الأحداث المتتالية (15 افتراضيًا)، تُوقَف نقطة النهاية (`enabled: false`، مع `disabled_at` و`disabled_reason`)، ويُرسل الحدث `webhook.disabled` إلى نقاط النهاية الأخرى في مساحة العمل. أصلح المستقبِل لديك، ثم أعد تفعيلها عبر `PATCH /v1/webhooks/{webhook_id}` بالقيمة `{"enabled": true}`، وهذا يُصفّر عدّاد الإخفاقات أيضًا.

تبيّن كل نقطة نهاية حالتها في الحقل `health`:

| `health` | المعنى |
|---|---|
| `ok` | لا توجد مشكلة، أو أن شخصًا أوقف نقطة النهاية (حتى لو كانت قد أُوقفت تلقائيًا من قبل). |
| `failing` | ما زالت مفعّلة، لكن عدة أحداث متتالية فشلت في كل المحاولات (10 افتراضيًا). ونجاح واحد يعيدها إلى `ok`. |
| `switched_off` | أُوقفت بعد إخفاقات متكررة. |

يعرض `GET /v1/webhooks?health=failing` و`?health=switched_off` نقاط النهاية التي تحتاج إلى انتباه.

**ما دامت نقطة النهاية متوقفة لا تُسلَّم إليها الأحداث.** ولا يُعلَّم التسليم الذي ينتظر إعادة المحاولة بأنه فاشل إلا إذا حان موعد إعادته ونقطة النهاية متوقفة؛ فإن أعدت تفعيلها قبل ذلك فسيُرسل. تبقى الأحداث في [سجل الأحداث](../more/event-log.md) ما دام السجل يحتفظ بها (30 يومًا افتراضيًا). اقرأها عبر `GET /v1/events` (وأحداث المكالمات تحتاج أيضًا إلى `voice:read`). وإعادة تفعيل نقطة النهاية لا ترسلها.

### من يُبلَّغ

عندما تصبح نقطة النهاية `failing` أو `switched_off`، يصل إشعار إلى صندوق الوارد في الاستوديو لمشرفي الشركة، ولمالكي المؤسسة ومشرفيها الأعضاء في تلك الشركة. يذكر الإشعار كل نقطة نهاية بالاسم الذي أعطيته لها (وصفها)، أو بمعرّفها إن لم يكن لها وصف، ولا يذكرها بعنوانها أبدًا. أما الاسم الذي يبدو أنه يحوي عنوانًا (فيه `://`، أو مضيف يتبعه مسار، أو اسم مستخدم وكلمة مرور قبل مضيف) فيُترك ويُستخدم المعرّف. وما دام الإشعار غير مقروء تنضم إليه نقاط النهاية الأخرى في مساحة العمل نفسها التي تصبح بالحالة نفسها بدل إنشاء إشعارات جديدة. ويُزال مع نقطة النهاية أو مساحة العمل أو الشخص. ولا يُعلَن عن الحالة نفسها لنقطة نهاية واحدة أكثر من مرة خلال 24 ساعة. **لا يُبلَّغ أحد خارج AuraTeam**: لا بريد إلكتروني ولا رسالة، فلا بد أن يفتح شخص ما الاستوديو ليراه. وفي الشركة التي لها تسجيل دخول خاص بها لا يُبلَّغ إلا من ينتمون إلى تلك الشركة بدور مشرف وسبق لهم الدخول مرة على الأقل: فمن كان من أشخاص المؤسسة كلها ومشرفًا عبر دخول الشركة وحده لا يُبلَّغ. ويستطيع مشرف المؤسسة إيقاف هذه الإشعارات بالإعداد `webhooks.notify_admins` (مفعّل افتراضيًا).

يُقرأ الإشعار عبر `GET /v1/inbox` (`kind: "notice"` مع `notice_type` و`link` والنص العربي في `title_ar` و`instruction_ar`) ويُصرف عبر `PATCH /v1/inbox/{item_id}` بالقيمة `{"status": "dismissed"}`. ولا يمكن الرد عليه.

## webhooks البدء

نوع ثانٍ من نقاط النهاية، هو `kind: "initiation"`، يتيح لك ضبط متغيرات المكالمة وتجاوز الإعدادات قبل أن يتحدث الوكيل. راجع [متغيرات المكالمة](../voice/call-variables.md#webhook-البدء).
