# المشغّلات الواردة

يتيح المشغّل (trigger) لنظام آخر أن يبدأ تشغيلًا للوكيل بإرسال طلب HTTP موقَّع: طلب شراء جديد، أو نموذج أُرسل، أو
تنبيه. ولا يحتاج الطلب إلى مفتاح API، بل يُوقَّع بالسر الخاص بالمشغّل. وكل تشغيل منها هو
[تشغيل في الخلفية](observability.md#عمليات-التشغيل-في-الخلفية-وإلغاؤها).

## إنشاء مشغّل

ينشئ المالكون والمشرفون المشغّلات. وتحتاج مفاتيح API أيضًا إلى `triggers:write` و`agents:run`.

```bash
curl -X POST "$AURATEAM_BASE_URL/v1/triggers" \
  -H "Authorization: Bearer $AURATEAM_API_KEY" -H "Content-Type: application/json" \
  -d '{
    "name": "New order",
    "target": {"type": "agent", "agent_id": "<agent id>"},
    "input_template": "A new order arrived: {{body.order_id}}. Full payload: {{payload}}",
    "workspace_id": "<workspace id>"
  }'
```

تحتوي الاستجابة على:

- `secret` (`trsec_…`)، ويظهر **مرة واحدة فقط**. احفظه حيث يستطيع النظام المرسِل استخدامه. ولا تعرض القراءات اللاحقة
  سوى `secret_hint`.
- `url_path`: `/v1/triggers/{trigger_id}`، وهو العنوان الذي ترسل إليه (بعد `$AURATEAM_BASE_URL`).

المتغيرات المتاحة في `input_template`: `{{payload}}` (جسم الطلب الخام)، و`{{body.<field>}}` (حقل من جسم JSON)،
و`{{trigger.name}}`، و`{{received_at}}`.

### بدء سير عمل

استخدم `"target": {"type": "workflow", "workflow_id": "<workflow id>"}`. ويقرأ التشغيل نص الطلب بصيغة [`{{start.data.<field>}}`](workflows.md#ما-يعرفه-التشغيل-عن-بدايته)، وقالب `input_template` إن وُجد هو `{{input}}`، ويُعلَّم فيه نص الطلب على أنه بيانات. ويعرض المُشغِّل حينها `last_status` (`fired` أو `skipped` أو `refused`) و`last_error`. سير العمل المحذوف أو المعطوب يجيب المرسل بـ `422 TRIGGER_TARGET_UNAVAILABLE`، وحد البدء التلقائي لسير العمل يجيب بـ `429`. وتُعرض تشغيلاته كتشغيلات الوكيل، دون `session_id` و`agent_id` و`input`، ولا رسائل لها؛ اقرأ الواحد منها بـ `GET /v1/workflows/{workflow_id}/runs/{run_id}`. وتعرض القائمة تشغيلات نوع الهدف الحالي للمُشغِّل. ويحتاج مفتاح API إلى `workflows:write` لهدف سير العمل.

## إرسال طلب موقَّع

وقّع بالطريقة نفسها التي توقّع بها AuraTeam [خطافات الويب](../calls/webhooks.md#التحقق-من-التوقيع):

- الترويسة: `X-AuraTeam-Signature: t=<unix seconds>,v1=<hex>`.
- قيمة `v1` هي HMAC-SHA256 للنص `"<t>." + <raw request body>`، بمفتاح هو السر **كاملًا** (بما فيه `trsec_`)، في
  صورة 64 حرفًا ست عشريًا بأحرف صغيرة.
- قيمة `t` هي الوقت الحالي بالثواني الكاملة، دون أصفار في البداية. لا مسافات في الترويسة، ولا مفاتيح غير هذين.
- وقّع البايتات نفسها التي ترسلها بالضبط. حوّل JSON إلى نص مرة واحدة وأرسل ذلك النص.

**curl** (استخدم `--data-binary` حتى يُرسل الجسم كما هو بايتًا ببايت):

```bash
SECRET="trsec_..."        # the trigger's secret
BODY='{"order_id": "A-1001", "status": "paid"}'
T=$(date +%s)
SIG=$(printf '%s.%s' "$T" "$BODY" | openssl dgst -sha256 -hmac "$SECRET" | awk '{print $NF}')
curl -X POST "$AURATEAM_BASE_URL/v1/triggers/$TRIGGER_ID" \
  -H "Content-Type: application/json" \
  -H "X-AuraTeam-Signature: t=$T,v1=$SIG" \
  --data-binary "$BODY"
```

**Node.js** (الإصدار 18 أو أحدث):

```javascript
const crypto = require("crypto");

async function sendTrigger(baseUrl, triggerId, secret, payload) {
  const body = JSON.stringify(payload);
  const t = Math.floor(Date.now() / 1000);
  const v1 = crypto.createHmac("sha256", secret).update(`${t}.${body}`).digest("hex");
  const res = await fetch(`${baseUrl}/v1/triggers/${triggerId}`, {
    method: "POST",
    headers: { "Content-Type": "application/json", "X-AuraTeam-Signature": `t=${t},v1=${v1}` },
    body,
  });
  return res.json();
}
```

**Python**:

```python
import hashlib, hmac, json, time, urllib.request

def send_trigger(base_url: str, trigger_id: str, secret: str, payload: dict) -> dict:
    body = json.dumps(payload).encode()
    t = int(time.time())
    v1 = hmac.new(secret.encode(), f"{t}.".encode() + body, hashlib.sha256).hexdigest()
    request = urllib.request.Request(
        f"{base_url}/v1/triggers/{trigger_id}",
        data=body,
        method="POST",
        headers={"Content-Type": "application/json", "X-AuraTeam-Signature": f"t={t},v1={v1}"},
    )
    with urllib.request.urlopen(request) as response:
        return json.load(response)
```

الطلب السليم يجيب بـ `202` مع `{trigger_id, run_id, status: "queued"}`، ويُرسل حدثا `run.queued` و`trigger.received`.

## مشغّل يُجري مكالمة هاتفية

يمكن أن يكون `target` من نوع `{"type": "call", …}` كما في [الجداول الزمنية](schedules.md). فيخزّن الطلب الموقَّع
مكالمة واحدة ويرد `202` مع `outbound_call_id` (ويكون `run_id` فارغًا).

- يمكن أن يكون `to` هو `{{body.<field>}}` وحدها: **فيختار مرسل الطلب مَن تتصل به**، فاحفظ سر المشغّل. ويمر الرقم
  بقواعد أي مكالمة (الدول وساعات الاتصال وقائمة عدم الاتصال وحدودك) ولا يمر أبدًا عبر نظام هاتف خاص. والرقم الثابت
  يبقى ثابتًا.
- يمكن لنص المتغير أن يستخدم `{{body.<field>}}`، أما التعليمات فلا. وهذه القيم نص من خارج مؤسستك.
- ما دامت مكالمة هذا المشغّل إلى رقم مفتوحة، يحصل طلب آخر للرقم نفسه على `409 OUTBOUND_CALL_ALREADY_OPEN` ومعه معرّف
  المكالمة المفتوحة في `data.outbound_call_id`. ولا يُخزَّن شيء، فيمكن إرسال الطلب نفسه لاحقًا.
- حين يختار الطلب الرقم ولا يجوز الاتصال به (قائمة عدم الاتصال أو وجهة غير مسموحة) يكون الرد واحدًا لكل هذه الأسباب:
  `422 OUTBOUND_DESTINATION_REFUSED`. والسبب الحقيقي في `last_error` للمشغّل.
- إيقاف المشغّل أو حذفه أو تغيير `target` فيه يلغي مكالماته المنتظرة، كما في الجداول.
- أي رفض آخر يرد برمزه ويُحفظ في `last_error` للمشغّل.

## أين تظهر الردود

كل طلب تشغيلٌ مستقل ومحادثةٌ مستقلة. والمحادثة ملك للمشغّل لا لشخص بعينه، ولذلك **لا** تظهر في قائمة محادثات أحد.
اقرأها من المشغّل نفسه:

- `GET /v1/triggers/{trigger_id}/runs`: أحدث عمليات تشغيل المشغّل، الأحدث أولًا. لكل تشغيل `started_at`، و`status`
  (`queued` أو `running` أو `paused` أو `completed` أو `failed` أو `cancelled`)، وبداية الرسالة التي أرسلها (`input`)،
  وبداية الرد (`output`)، و`error` للتشغيل الذي فشل (للمالكين والمشرفين فقط)، و`session_id` و`agent_id`. تتصفحها بـ `page` و`limit` (100 على
  الأكثر)، وتصفّيها بـ `status`. والتشغيل الذي لم يبدأ بعد ليس له `input` ولا `output` حتى الآن.
- `GET /v1/triggers/{trigger_id}/runs/{run_id}/messages`: محادثة ذلك التشغيل كاملة (الرسالة التي بناها المشغّل وردّ
  الوكيل عليها)، للقراءة فقط. ويستطيع المالكون والمشرفون إضافة `include=tool_calls` لرؤية استدعاءات الأدوات.

كل من يستطيع قراءة المشغّل يستطيع قراءة عمليات تشغيله: كل أشخاص المؤسسة (والأعضاء أيضًا؛ ويعرض الاستوديو مشغّلات
مساحة العمل التي أنت فيها)، ومفاتيح API الخاصة بمساحة عمل المشغّل أو مفاتيح المؤسسة، التي تحمل `triggers:read`. أما مفتاح مساحة عمل أخرى أو مؤسسة أخرى فيحصل على `404`، والمفتاح
الذي لا يحمل `triggers:read` يحصل على `403 INSUFFICIENT_SCOPE`، والطلب الذي يتحدث باسم مستخدم نهائي
(`X-AuraTeam-End-User`) يحصل على `404`.

**تفاصيل التشغيل للمالكين والمشرفين.** لا يظهر خطأ التشغيل ولا استدعاءات أدواته إلا لمالكي المؤسسة ومشرفيها (من
الأشخاص ومفاتيح API الإدارية)، كما في [`GET /v1/runs/{run_id}`](observability.md). أما الأعضاء ومفاتيح الأعضاء فيرون
حالة كل تشغيل والرسالة التي أرسلها والرد: فلا يظهر لهم الحقل `error` في قائمة التشغيلات، ويُتجاهل
`include=tool_calls`. ولأن كل أشخاص المؤسسة يستطيعون قراءة كل المشغّلات، تبقى التفاصيل مع الأدوار التي تراها أصلًا.

المستخدم النهائي `trigger:…` محجوز لهذه التشغيلات: ترويسة `X-AuraTeam-End-User` التي تبدأ بـ `trigger:` تُرفض بـ `422`.

ويظل بوسع مالكي المؤسسة ومشرفيها فتح المحادثة كما في السابق: يعطيك `GET /v1/runs/{run_id}` قيمة `session_id`، ثم اطلب
`GET /v1/agents/{agent_id}/sessions/{session_id}/messages`. أما تشغيلات الجدول الزمني فهي محادثات من أنشأه ما دام موجودًا، ثم محادثات الجدول نفسه.

## القواعد

- **نافذة الوقت:** يجب أن تكون `t` ضمن 5 دقائق من ساعة الخادم.
- **كل توقيع يعمل مرة واحدة.** إرسال الطلب الموقَّع نفسه مرة أخرى يحصل على `409 TRIGGER_REPLAYED`. ولإعادة المحاولة،
  وقّع من جديد بقيمة `t` جديدة.
- **رد واحد لكل رفض:** المشغّل غير الموجود أو المتوقف، وترويسة التوقيع المشوَّهة، وقيمة `t` خارج النافذة، والتوقيع الخاطئ كلها تحصل على `401 TRIGGER_SIGNATURE_INVALID`،
  فلا يكشف العنوان شيئًا.
- **الحجم:** 64 كيلوبايت على الأكثر لجسم الطلب (`413 PAYLOAD_TOO_LARGE`).
- **المعدل:** 60 طلبًا في الدقيقة لكل مشغّل و120 لكل عنوان مرسِل (`429`)، ويُحتسب كل تشغيل ضمن حد رسائل مؤسستك.
- **عمليات تشغيله لمستخدم نهائي.** تحمل عمليات تشغيل المشغّل المستخدم النهائي `trigger:<trigger_id>`: فلا تحمّل أبدًا
  الذاكرة الشخصية لمن أنشأه، وتتبع [قواعد المشاريع](projects.md) الخاصة بالمستخدمين النهائيين. ومن أنشأه يأذن بها
  فقط، ويستمر المشغّل بعد رحيله. وإلغاء مفتاح API الذي يعمل باسمه يوقف المشغّل. وحين لا يمكنه البدء (الشركة موقوفة، أو
  الهدف غير موجود) يحصل الطلب على `422 TRIGGER_TARGET_UNAVAILABLE`.
  ويرى محادثة التشغيل ويجيب عن طلبات الموافقة فيه المالكون والمشرفون ومن يحق له تعديل المشغّل الآن.
- **أخطاء أخرى:** `409 TRIGGER_LIMIT` عند إنشاء أكثر من 100 مشغّل في مساحة العمل، و`429 QUEUE_FULL` حين تنتظر
  عمليات تشغيل كثيرة في مؤسستك (حاول لاحقًا).

## إدارة المشغّلات

- `GET /v1/triggers` و`GET /v1/triggers/{trigger_id}` (يعرض `last_received_at` و`last_run_id` و`receive_count`)
- `GET /v1/triggers/{trigger_id}/runs` و`GET /v1/triggers/{trigger_id}/runs/{run_id}/messages`: انظر
  [أين تظهر الردود](#أين-تظهر-الردود)
- `PATCH /v1/triggers/{trigger_id}`: الاسم، والوصف، والهدف، والقالب، و`enabled`
- `DELETE /v1/triggers/{trigger_id}`
- `POST /v1/triggers/{trigger_id}/rotate-secret`: سر جديد يظهر مرة واحدة. ويتوقف السر القديم فورًا (ما لم يضبط مشغّل
  المنصة مهلة سماح).

ومن يعدّل المشغّل أو يغيّر سره يصبح هو من تُؤذن عمليات تشغيله باسمه. ومفتاح API الذي يفعل ذلك يجب أن يكون مفتاح
مشرف أو مُنشئ يحمل صلاحية الهدف (`agents:run` أو `workflows:write`)، وإلا يُرفض الطلب بـ `403`. أما `PATCH` الذي يضبط `enabled` على `false` فقط فلا يحتاج إلى صلاحية الهدف ولا يغيّر ذلك.

## في الاستوديو

تعرض صفحة **Triggers** (في مجموعة Operate) العنوان الكامل لكل مشغّل، والوكيل، وآخر طلب، والعدد. وعند إنشاء مشغّل أو
تغيير سره تُفتح نافذة تعرض السر مع مقتطفات جاهزة بـ curl وNode وPython. ولا يظهر السر إلا في تلك النافذة.

يفتح رابط **آخر التشغيلات** في بطاقة المشغّل صفحةَ المشغّل، وفيها قائمة عمليات تشغيله: الوقت، والحالة، وبداية الرسالة
التي أرسلها، وبداية الرد (ويرى المالكون والمشرفون أيضًا خطأ التشغيل الفاشل واستدعاءات الأدوات في المحادثة). اختر تشغيلًا لتقرأ محادثته كاملة. والمحادثة للقراءة فقط، فلا يمكنك الرد فيها. ويرى الأعضاء
عمليات التشغيل أيضًا، أما تعديل المشغّل فللمالكين والمشرفين وحدهم.
