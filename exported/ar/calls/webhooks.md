# خطافات الويب (Webhooks)

ترسل خطافات الويب (webhooks) الأحداث إلى خادمك لحظة وقوعها، فلا تحتاج إلى الاستعلام المتكرر: المكالمات، وعمليات
التشغيل، والموافقات، والجداول الزمنية، والمشغّلات. ويُحفظ كل حدث أيضًا في [سجل الأحداث](../more/event-log.md)،
فتستطيع استعادة ما فاتك.

## الأحداث

- `call.started`: فُتح سجل مكالمة (`state: "in_progress"`).
- `call.ended`: حُفظت مكالمة بالحالة `completed` أو `interrupted`. ويتضمن المدة و`ended_by` و`end_reason` والتكلفة والمتغيرات.
- `call.failed`: يُرسل بدلًا من `call.ended` عند فشل المكالمة (المحرّك غير متاح، أو الصوت غير متاح، أو رُفضت المتغيرات). ويتضمن `error`.
- `call.analyzed`: اكتمل تحليل ما بعد المكالمة (تلقائيًا أو بعد إعادة تشغيله يدويًا). ويضيف `analysis` كاملًا ورابطًا مؤقتًا إلى `recording`.
- `call.message_taken`: أخذ وكيل صوتي رسالة أثناء مكالمة ([إجراءات المكالمة](../voice/call-actions.md)): اسم المتصل، ورقم معاودة الاتصال (كاملًا افتراضيًا)، والرسالة، ودرجة الإلحاح، ورابط المكالمة.
- `run.queued` و`run.started` و`run.resumed`: قُبل تشغيل في الخلفية، أو بدأ على أحد العمّال، أو استُؤنف بعد توقف مؤقت أو إعادة تشغيل.
- `run.paused`: توقف تشغيل مؤقتًا لأن أداة تحتاج إلى شخص ([موافقات الأدوات](../agents/tool-approvals.md)).
- `run.completed` و`run.failed` و`run.cancelled`: انتهى تشغيل في الخلفية، أو فشل بعد محاولته الأخيرة، أو أُلغي.
- `approval.requested` و`approval.decided` و`approval.expired`: استدعاء أداة ينتظر موافقة، أو رُدّ عليه، أو انتهت صلاحيته (`reason`: انتهت الصلاحية أو استُبدل).
- `request.created` و`request.answered` و`request.expired` و`request.cancelled`: أُنشئ [طلب](../agents/tool-approvals.md#كل-ما-ينتظرك-قائمة-الطلبات)، أو رُدّ عليه (`outcome` و`answered_by`)، أو انتهت صلاحيته، أو أُلغي (`reason`، مثل `run_ended`). ويتبع كلَّ حدث `approval.*` لاستدعاء أداة نظيرُه من `request.*`. ولا يحمل إلا المعرّفات والأنواع والحالات: اقرأ الطلب نفسه من خلال الواجهة البرمجية.
- `schedule.fired`: بدأ [جدول زمني](../more/schedules.md) تشغيله.
- `trigger.received`: بدأ طلب [مشغّل](../more/triggers.md) موقَّع تشغيله.
- `webhook.disabled`: أُوقفت نقطة نهاية أخرى في مساحة العمل بعد إخفاقات متكررة. ولا يُرسل إلا إلى نقاط النهاية التي تغطي مساحة العمل كلها.

ترسل عمليات التشغيل في الخلفية (من الجداول الزمنية والمشغّلات) كل أحداث `run.*`. أما عمليات تشغيل المحادثة فترسل
`run.paused` وأحداث `approval.*` و`request.*`.

### كتالوج الأحداث

تعيد `GET /v1/webhooks/events?api_version=…` كتالوج صيغة أحداث واحدة: كل حدث مع حالته `status` ووصفه بالإنجليزية
والعربية، والعائلات `families` التي يمكنك الاشتراك فيها بحرف بدل، والإصدارات المعروفة `api_versions`، وصيغة التوقيع.

- الأحداث `active` تُرسل اليوم.
- الأحداث `reserved` أسماء محجوزة لميزات قادمة (المهام، والجلسات، والرسائل، وسير العمل، والمستندات،
  والاختبارات وغيرها). والاشتراك في أحدها يحصل على `422 EVENT_RESERVED`. ومن هذه الأسماء المحجوزة أحداث `task.*`
  (إنشاء مهمة أو تكليفها أو قبولها أو الاعتذار عنها أو بدء العمل عليها أو تعطّلها أو التقدّم فيها أو اكتمالها أو
  فشلها أو إلغاؤها). وحين تُفعَّل لن تحمل إلا المعرّفات والأنواع والحالات، وتقرأ المهمة نفسها من خلال الواجهة البرمجية.
- الأحداث `deprecated` تظل تعمل حتى تاريخ `sunset_at` الخاص بها.

يمكنك الاشتراك في عائلة كاملة بحرف بدل مثل `run.*` إذا كان في العائلة حدث نشط. وتقبل نقطة النهاية حتى 100 اسم حدث.

## إنشاء نقطة نهاية

ينشئ المشرفون والمالكون نقاط النهاية:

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
- `events`: إلزامي، ويضم اسم حدث واحدًا على الأقل أو عائلة بحرف بدل (`run.*`)، وحتى 100 اسم.
- `api_version`: [صيغة الأحداث](#صيغ-الأحداث-وإصداراتها): `v1` (الافتراضية) أو إصدار مؤرَّخ مثل `2026-12-01`.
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
- `GET /v1/webhooks/{webhook_id}/deliveries`: سجل التسليم (يمكن تصفيته حسب `status` و`event`)، ويُحتفظ به 30 يومًا.

الحد الأقصى 20 نقطة نهاية لكل مساحة عمل (`409 WEBHOOK_LIMIT`).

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
- لا تتضمن الـ webhooks نص المحادثة أبدًا؛ اجلب المكالمة للحصول عليه.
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
- قيمتا `context.agent.slug` و`context.agent.version` تساويان `null` حاليًا، وتُملآن حين تصدر المعرّفات النصية
  للوكلاء وإصداراتهم.
- في الإصدار المؤرَّخ، إذا زاد جسم `call.analyzed` على 256 كيلوبايت حمل `fetch_url` و`truncated: true` بدل `analysis`؛
  فاجلب المكالمة للحصول على التحليل كاملًا.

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
- ما يصل إلى 6 محاولات، بفواصل انتظار تقارب 5 ثوانٍ، ثم 20، ثم 80، ثم 320، ثم 1280 ثانية (نحو 28 دقيقة إجمالًا).
- يتغيّر جسم الطلب بين المحاولات (تزداد قيمة `meta.attempt`)، لذا **أزِل التكرار اعتمادًا على `event_id`** (ويُرسل أيضًا باسم `meta.idempotency_key`).
- قد تصل الأحداث بغير ترتيبها، فاعتمد على `timestamp` وعلى `state` الخاص بالمكالمة.
- لا يؤثر فشل الـ webhook في المكالمة أبدًا.

## الإيقاف التلقائي

إذا فشلت جميع محاولات 15 حدثًا متتاليًا، تُوقَف نقطة النهاية (`enabled: false`، مع `disabled_at` و`disabled_reason`)، ويُرسل الحدث `webhook.disabled` إلى نقاط النهاية الأخرى في مساحة العمل. أصلح المستقبِل لديك، ثم أعد تفعيلها عبر `PATCH /v1/webhooks/{webhook_id}` بالقيمة `{"enabled": true}`، وهذا يُصفّر عدّاد الإخفاقات أيضًا.

## webhooks البدء

نوع ثانٍ من نقاط النهاية، هو `kind: "initiation"`، يتيح لك ضبط متغيرات المكالمة وتجاوز الإعدادات قبل أن يتحدث الوكيل. راجع [متغيرات المكالمة](../voice/call-variables.md#webhook-البدء).
