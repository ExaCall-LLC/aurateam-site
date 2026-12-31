# التفريغ الصوتي

حوّل تسجيلًا صوتيًا إلى نص مع توقيتات، ومع تحديد المتحدّث عندما يدعم النموذج ذلك.

ترسل ملفًا صوتيًا (رابطًا أو رفعًا مباشرًا). تقبل AuraTeam المهمة فورًا وتعمل عليها في الخلفية. تقرأ النتيجة عند
اكتمالها، أو يصلك webhook. لا يُحتفظ بالصوت إلا إلى أن تنتهي المهمة.

يناسب التسجيلات الموجودة لديك: تسجيلات المكالمات والملاحظات الصوتية والاجتماعات. وهو لا يصلح للصوت المباشر (انظر
[الصوت](../voice/overview.md)).

## إرسال تسجيل

**من رابط.** يجب أن يكون الرابط `https`. تجلبه AuraTeam مرة واحدة، فور أن يلتقط أحد العاملين المهمة (قبل أن تنتظر دورها في التفريغ)، ولا تحتفظ بالرابط
بعد ذلك، فلا بأس برابط موقَّع قصير العمر (مثل رابط مسبق التوقيع لتخزين الكائنات). وإذا فشل الجلب (`AUDIO_FETCH_FAILED`) فأعد الإرسال
برابط جديد وترويسة `Idempotency-Key` جديدة.

```bash
curl -X POST "$AURATEAM_BASE_URL/v1/transcriptions" \
  -H "Authorization: Bearer $AURATEAM_API_KEY" -H "Content-Type: application/json" \
  -d '{
    "audio_url": "https://recordings.example.com/call-1234.wav?X-Amz-Signature=...",
    "language_hints": ["ar", "en"],
    "diarize": true,
    "channels": "auto"
  }'
```

**من ملف.** أرسله بصيغة `multipart/form-data` إلى `POST /v1/transcriptions/uploads`:

```bash
curl -X POST "$AURATEAM_BASE_URL/v1/transcriptions/uploads" \
  -H "Authorization: Bearer $AURATEAM_API_KEY" \
  -F "file=@call-1234.wav" -F "language_hints=ar,en" -F "diarize=true"
```

يردّ الطلبان بالحالة `202` مع المهمة:

```json
{ "success": true, "status": 202, "data": { "id": "6f1c…", "status": "queued", "provider": "elevenlabs", "model": "scribe_v1", … } }
```

| الحقل | المعنى |
|---|---|
| `audio_url` | التسجيل (`https` فقط). تُرفض العناوين الداخلية بالحالة `422`. |
| `language_hints` | اللغات المرجّحة للصوت، الأرجح أولًا (`ar`، `en`). اختياري. |
| `diarize` | القيمة `true` تفصل المتحدّثين (`speaker_0`، `speaker_1`). للنماذج التي تدعمه فقط، وغيرها يردّ بـ `422`. الافتراضي `false`. |
| `channels` | `auto` (الافتراضي): التسجيل ثنائي القناة يُقسَّم وتصير كل قناة متحدّثًا (`channel_0`، `channel_1`)، وغيره يُرسل كما هو. `mono`: لا تقسيم أبدًا. `stereo-split`: تقسيم دائمًا، ويُرفض التسجيل غير الستيريو. |
| `provider`، `model` | اختر أحد النماذج المعروضة (مثلًا `openai` و`whisper-1`). اترك الاثنين فارغين لتستخدم الافتراضي لديك. |
| `workspace_id` | مساحة العمل. مفتاح مساحة العمل يستخدم مساحته، ومفتاح الشركة يجب أن يحدد واحدة. |
| `metadata` | كائن JSON صغير يعود مع المهمة ومع أحداث webhook الخاصة بها. |

أرسل الترويسة `Idempotency-Key` (حتى 200 حرف) ليعيد الطلب المكرَّر المهمةَ التي أنشأتها بالفعل بدل إنشاء مهمة ثانية.

## قراءة النتيجة

```bash
curl "$AURATEAM_BASE_URL/v1/transcriptions/$ID" -H "Authorization: Bearer $AURATEAM_API_KEY"
```

قيمة `status` هي `queued` أو `processing` أو `completed` أو `failed`. عندما تكون `completed` (والمهمة داخل `data`):

```json
{
  "id": "6f1c…",
  "status": "completed",
  "language": "ar",
  "segments": [
    { "speaker": "speaker_0", "start_ms": 0, "end_ms": 4200, "text": "السلام عليكم", "language": "ar" },
    { "speaker": "speaker_1", "start_ms": 4400, "end_ms": 6100, "text": "وعليكم السلام", "language": "ar" }
  ],
  "usage": {
    "audio_seconds": 312.4, "billed_seconds": 312.4,
    "provider": "elevenlabs", "model": "scribe_v1",
    "price_per_minute": 0.00667, "cost": 0.034726, "currency": "USD"
  }
}
```

- تُحوَّل إجابة كل مزوّد إلى المقاطع نفسها، فلا يهمّك أي نموذج أنجز العمل.
- النموذج الذي يعطي نصًا فقط (بلا توقيتات) يرجع مقطعًا واحدًا يغطي التسجيل كله، وحقل `speaker` فيه فارغ.
- عندما تكون `status` هي `failed` يحمل `error` الحقلين `code` و`message` (انظر أدناه) ولا يوجد `usage`: المهمة الفاشلة بلا تكلفة.
- اسأل كل بضع ثوانٍ، أو استخدم webhook.

## تسمية المتحدّثين (الأدوار)

يقول التفريغ المفصول `speaker_0` و`speaker_1`، وغالبًا تريد أن تعرف من هو من. أرسل `speaker_roles` بالأدوار التي تهمّك،
وعندما يجهز النص يقرؤه نموذج لغوي صغير ورخيص ويعطي كل متحدّث دورًا واحدًا من أدوارك. ليس للمنصة أسماء أدوار خاصة بها: أنت
تختارها (مثل `agent` و`customer` و`ivr`).

```json
{
  "audio_url": "https://recordings.example.com/call-1234.wav?X-Amz-Signature=...",
  "diarize": true,
  "speaker_roles": {
    "roles": ["agent", "customer", "ivr"],
    "hints": { "agent": "يرحّب أولًا ويعرض المساعدة", "ivr": "قائمة صوتية مسجّلة" }
  }
}
```

- `roles`: من 2 إلى 8 رموز قصيرة (أحرف إنجليزية صغيرة وأرقام و`-` و`_`، حتى 32 حرفًا) دون تكرار.
- `hints`: اختيارية، حتى 8 عناصر (المفتاح حتى 64 حرفًا والقيمة حتى 500) تساعد النموذج.
- عند رفع ملف أرسل `speaker_roles` كحقل نموذج بصيغة نص JSON.
- يُرفض الطلب (`422`) إذا كانت `channels` هي `mono` ولم تُرسل `diarize`: لن يكون هناك متحدّثون.
- تحتاج إلى متحدّثين: أرسل `diarize: true` أو تسجيلًا ستيريو مقسَّمًا (`channel_0` و`channel_1`). النص بلا متحدّثين ينتهي
  بـ `speaker_roles.status` هي `failed` (`NO_SPEAKERS`).

**فُرّغ التسجيل من قبل؟** سمِّ متحدّثي مهمة منتهية دون إعادة التفريغ (الجسم نفسه، والصلاحية `transcriptions:write`):

```bash
curl -X POST "$AURATEAM_BASE_URL/v1/transcriptions/$ID/speaker-roles" \
  -H "Authorization: Bearer $AURATEAM_API_KEY" -H "Content-Type: application/json" \
  -d '{"roles": ["agent", "customer"]}'
```

يردّ فورًا بـ `202` وفيه `speaker_roles.status` هي `pending`، ويقوم عامل (worker) بالتسمية. بعد انتهائها يستبدل الطلب مرة أخرى النتيجة السابقة، وما دامت إحداها `pending` يكون الرد `409 SPEAKER_ROLES_PENDING`. وتعني `429 SPEAKER_ROLES_QUEUE_FULL` أن عمليات وسم كثيرة من مؤسستك تنتظر. وتعني `409 TRANSCRIPTION_NOT_LABELLABLE` أن المهمة ليست `completed` أو أن مقاطعها لم تعد موجودة.

تظهر النتيجة في المهمة باسم `speaker_roles`:

```json
"speaker_roles": {
  "status": "completed",
  "items": [
    { "speaker": "speaker_0", "role": "agent", "confidence": 0.93, "source": "inferred" },
    { "speaker": "speaker_1", "role": "customer", "confidence": 0.8, "source": "inferred" }
  ],
  "model": "claude-haiku-5-5",
  "usage": { "input_tokens": 1000, "output_tokens": 100, "cost": 0.0015, "currency": "USD" },
  "error": null
}
```

قيمة `status` هي `pending` أو `completed` أو `failed`. التسميات استنتاج من النموذج (`source: "inferred"`) مع `confidence`
بين 0 و1. وتُفحص الخطوة بصرامة: يجب أن يكون كل دور من أدوارك، وكل متحدّث موجودًا في النص، وأن يُسمّى كل متحدّث مرة واحدة،
وإلا تفشل الخطوة (`error.code`: ‏`BAD_MODEL_OUTPUT` أو `UNKNOWN_ROLE` أو `UNKNOWN_SPEAKER` أو `INCOMPLETE_LABELS` أو
`MODEL_FAILED` أو `NO_SPEAKERS` أو `MODEL_NOT_AVAILABLE` أو `MODEL_UNPRICED`). وفشل التسمية لا يغيّر التفريغ نفسه. وتكلفتها بند مستقل عن
`usage` الخاص بتحويل الكلام إلى نص: سعر النموذج في فهرس نماذج المنصة مضروبًا في الرموز (tokens)، وتُسجَّل في استهلاكك أيضًا
(بقناة `transcription_speaker_roles`). يضبط مسؤولو المنصة النموذج والتعليمات وقدر النص الذي يقرؤه، ويمكنهم إيقاف الميزة
لمؤسسة (`422 SPEAKER_ROLES_DISABLED`).

## التكلفة

التكلفة هي سعر الدقيقة الصوتية للنموذج مضروبًا في ثواني الصوت. التسجيل الستيريو المقسَّم إلى قناتين يُرسل كتسجيلين، فيُحاسَب
على ضعف طوله (`billed_seconds`)، بينما يبقى `audio_seconds` طول التسجيل نفسه. قائمة الأسعار وحدودك تضبطها المنصة، وقد تكون
لمؤسستك أسعار خاصة بها. وإذا أبلغ المزوّد عن تسجيل أطول مما يذكره ترويسة الملف فتُحاسَب على الأطول. وتُسجَّل التكلفة أيضًا في استهلاك مؤسستك (قائمة التشغيلات، بقناة `transcription`).

## Webhooks

اشترك بـ [webhook](../calls/webhooks.md) في `transcription.completed` و`transcription.failed`. ولتسمية المتحدّثين هناك
`transcription.speaker_roles.completed` و`transcription.speaker_roles.failed` (النتيجة في `speaker_roles`). تحمل بيانات الحدث
`transcription_id` (معرّف المهمة) و`workspace_id` و`status` و`provider` و`model` و`language` و`usage` و`error`
و`completed_at` و`metadata` الخاصة بك. أما بيانات حدث أدوار المتحدّثين فتحمل `transcription_id` و`workspace_id`
و`status` (حالة التصنيف) و`speaker_roles` و`metadata`. ولا يحمل أيٌّ منهما النص: اقرأه بـ
`GET /v1/transcriptions/{id}`.

## النص المكرَّر والمخترَع

تعلق نماذج الكلام أحيانًا في عبارة واحدة ("شكرًا شكرًا ...") فوق الصمت، أو تخترع عبارة شائعة. تحذف المنصة نُسَخ المقطع التي
تتكرر أكثر من عدد محدد من المرات متتاليةً من المتحدّث نفسه، وتسقط المقاطع المطابقة تمامًا لعبارة مخترَعة معروفة. كلا
الأمرين من إعدادات المنصة.

## الحدود والأخطاء

أقصى طول للصوت وأقصى حجم للملف وعدد مهام مؤسستك التي تعمل معًا وعدد ما يمكن أن ينتظر كلها إعدادات للمنصة (مع تخصيص لكل
مؤسسة): انظر [الحدود](../limits.md).

| الحالة والرمز | المعنى |
|---|---|
| `403 INSUFFICIENT_SCOPE` | يحتاج المفتاح إلى `transcriptions:write` للإرسال و`transcriptions:read` للقراءة. |
| `404 RESOURCE_NOT_FOUND` | لا توجد مهمة كهذه في مؤسستك ومساحة عملك (ومهمة مؤسسة أخرى أو مساحة عمل أخرى تبدو كذلك). |
| `413 AUDIO_TOO_LARGE` | الملف أكبر من الحد. |
| `422 VALIDATION_ERROR` | خيار غير صالح، أو نموذج غير معروف، أو `diarize` على نموذج لا يدعمه، أو رابط غير مسموح (إذا كانت مؤسستك تحدّ المضيفين الخارجيين فيجب أن يكون مضيف الصوت في قائمتها المسموحة). |
| `422 METADATA_TOO_LARGE` | حجم `metadata` أكبر من 8192 بايت (الأرقام مثل `1e300` تُحتسب بعدد خاناتها كما تُخزَّن). |
| `422 AUDIO_TOO_LONG` | التسجيل أطول من الحد. |
| `422 SPEAKER_ROLES_DISABLED` | أدوار المتحدّثين متوقفة لمؤسستك. |
| `422 SPEAKER_ROLES_MODEL_NOT_AVAILABLE` | نموذج أدوار المتحدّثين في المنصة لا يمكنه العمل الآن (غير موجود في الفهرس أو بلا سعر). لم يُوضع شيء في الطابور ولم يُدفع شيء. |
| `409 SPEAKER_ROLES_PENDING` | المهمة قيد الوسم بالفعل. |
| `409 TRANSCRIPTION_NOT_LABELLABLE` | استدعاء `POST /v1/transcriptions/{id}/speaker-roles` على مهمة ليست `completed` أو لم تعد مقاطعها موجودة. |
| `429 TRANSCRIPTION_QUEUE_FULL` | مهام كثيرة من مهامك تنتظر. حاول بعد قليل. |
| `503 PROVIDER_NOT_CONFIGURED` | لم يُضبط مفتاح لهذا المزوّد. يضيفه المسؤول من صفحة المزوّدين. |

للمهمة الفاشلة أحد رموز `error.code` التالية: `AUDIO_URL_BLOCKED` و`AUDIO_FETCH_FAILED` و`AUDIO_TOO_LARGE` و`AUDIO_TOO_LONG` و`CHANNELS_NOT_STEREO`
و`PROVIDER_ERROR` و`PROVIDER_TIMEOUT` و`PROVIDER_NOT_CONFIGURED` و`MODEL_NOT_OFFERED` و`JOB_FAILED`. وإذا كان المزوّد مشغولًا أو لا يمكن الوصول إليه
تُعاد المحاولة عدة مرات بفواصل متزايدة قبل أن تفشل المهمة.

## النماذج

تعرض المنصة ElevenLabs Scribe (يفصل المتحدّثين) وOpenAI (`gpt-4o-transcribe` و`whisper-1`) وGroq (`whisper-large-v3-turbo`)
وAssemblyAI (يفصل المتحدّثين). يصبح المزوّد جاهزًا عندما يُضاف مفتاحه إلى المزوّدين.
