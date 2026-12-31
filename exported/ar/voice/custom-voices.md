# الأصوات المخصصة

الصوت المخصص صوتٌ يُصمَّم لمؤسستك انطلاقًا من وصف مكتوب، مثل «صوت أنثوي دافئ لامرأة بالغة بلكنة نجدية». تشير إليه بمعرّفه في AuraTeam داخل الوكلاء والأساليب والمكالمات، وتتولى AuraTeam إنشاء الصوت المقابل لدى كل مزوّد صوت وإدارته.

يتطلب إنشاء الأصوات وتعديلها الدور `admin` أو `owner` (ويستطيع ذلك أيضًا «الباني» في الشركة).

## أين تعمل الأصوات المخصصة

- `openai`: في محرّك GPT-Live.
- `elevenlabs`: في محرّك Eleven Realtime، وفي تحويل النص إلى كلام عبر ElevenLabs ضمن محرّك السلسلة (Pipeline).

لا يستطيع محرّك OpenAI Realtime ولا المحرّك بالأدوار استخدام الأصوات المخصصة (`VOICE_ENGINE_INCOMPATIBLE`). أما [HUMAIN](overview.md#humain) فيتكلم بأصواته فقط: لا يُستخدم فيه الصوت المخصص، وتأخذ المكالمة صوتًا من أصوات HUMAIN دون خطأ.

يحصل كل مزوّد على **نسخته** الخاصة من الصوت (تسميها واجهة API *realisation*). وفي المحرّكات المذكورة أعلاه لا تعود المكالمة أبدًا بصمت إلى صوت جاهز؛ فإذا لم تكن لدى مزوّد المحرّك نسخة جاهزة، تفشل المكالمة بالخطأ `VOICE_REALISATION_MISSING`.

## الموافقة

تُصمَّم الأصوات انطلاقًا من أوصاف. **لا تقلّد أبدًا شخصًا حقيقيًا دون موافقته الموثَّقة.** وتؤكد ذلك بإرسال `consent_confirmed: true` عند إنشاء الصوت، فتسجّل AuraTeam من أكّد ذلك ومتى.

الأصوات التي أُنشئت قبل بدء تسجيل الموافقة تظهر مع `consent.legacy: true`. سجّل الموافقة لها هكذا:

```bash
curl -X POST "$AURATEAM_BASE_URL/v1/voice/voices/$VOICE_ID/consent" \
  -H "Authorization: Bearer $AURATEAM_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"consent_confirmed": true, "note": "Designed from a description; no real person."}'
```

## إنشاء صوت

```bash
curl -X POST "$AURATEAM_BASE_URL/v1/voice/voices" \
  -H "Authorization: Bearer $AURATEAM_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Najdi female",
    "description_fields": {"gender": "female", "age": "adult", "accent": "Saudi Najdi", "tone": "warm"},
    "script_hint": "هلا والله، معك نورة من خدمة العملاء…",
    "language": "ar",
    "consent_confirmed": true,
    "providers": ["openai", "elevenlabs"]
  }'
```

الحقول:

- `name`: إلزامي.
- `description` أو `description_fields`: كيف يبدو الصوت (10 أحرف على الأقل). والحقول المتاحة: `gender` و`age` و`accent` و`tone` و`energy` و`pace` و`pitch` و`use_case` و`extra`. صِف صوتًا، ولا تصف أبدًا شخصًا حقيقيًا.
- `script_hint`: النص الذي ينطقه الصوت أثناء تصميمه، ويوجّه النطق والإيقاع.
- `language` و`locale` و`gender` و`notes`: تفاصيل اختيارية.
- `providers`: المزوّدون الذين تُنشأ لهم نسخ الآن. الافتراضي `["openai"]`، والقيمة `[]` لا تنشئ أي نسخة بعد.
- `workspace_id`: إذا تُرك فارغًا يكون الصوت على مستوى المؤسسة.

اطّلع مسبقًا على النص الدقيق الذي سيتلقاه كل مزوّد عبر `POST /v1/voice/voices/description-preview`. وتعرض `GET /v1/voice/voices/providers` قدرات كل مزوّد، واستهلاكك من الحصة، وسياسة الموافقة.

إذا فشل أحد المزوّدين، يصلك الخطأ `424 VOICE_PROVIDER_ERROR`، ويُحتفظ بالصوت لتتمكن من إعادة محاولة إنشاء تلك النسخة.

## ElevenLabs: الاختيار من بين المعاينات

يعمل ElevenLabs على خطوتين:

```bash
# 1. Generate previews
curl -X POST "$AURATEAM_BASE_URL/v1/voice/voices/$VOICE_ID/realisations" \
  -H "Authorization: Bearer $AURATEAM_API_KEY" -H "Content-Type: application/json" \
  -d '{"provider": "elevenlabs", "preview_text": "مرحبا، معك نورة من خدمة العملاء. كيف أقدر أساعدك اليوم؟ …"}'

# 2. Keep the one you like
curl -X POST "$AURATEAM_BASE_URL/v1/voice/voices/$VOICE_ID/realisations" \
  -H "Authorization: Bearer $AURATEAM_API_KEY" -H "Content-Type: application/json" \
  -d '{"provider": "elevenlabs", "preview_id": "<chosen preview>"}'
```

تعيد الخطوة 1 القيمة `status: "previews"` مع مقطع صوتي قابل للتشغيل لكل معاينة. والخيار `auto_pick: true` يحتفظ بالمعاينة الأولى في خطوة واحدة. ويتوقع ElevenLabs قيمة `preview_text` بطول يتراوح بين 100 و1000 حرف. وإذا استخدمت معرّف معاينة من مجموعة أقدم، يصلك الخطأ `409 VOICE_PREVIEW_UNKNOWN`؛ فولّد المعاينات من جديد.

أما نسخ OpenAI فتُنشأ في خطوة واحدة.

## التجارب (takes): جرّب نسخة أخرى

أبقِ النسخة المستخدمة حاليًا، وجرّب بدائل لها («تجارب») بجانبها:

```bash
curl -X POST "$AURATEAM_BASE_URL/v1/voice/voices/$VOICE_ID/realisations/elevenlabs/candidates" \
  -H "Authorization: Bearer $AURATEAM_API_KEY" -H "Content-Type: application/json" \
  -d '{"auto_pick": true}'
```

- يمكن أن تستخدم التجربة نص الصوت نفسه أو نصها الخاص (`description` و`description_fields` و`script_hint`).
- استمع إليها عبر `POST …/realisations/{provider}/sample` (يحدد `realisation_id` التجربة المطلوبة؛ وهذا متاح في ElevenLabs فقط، إذ لا تُسمع أصوات OpenAI إلا في مكالمات GPT-Live).
- اعتمد تجربة للاستخدام عبر `POST …/candidates/{candidate_id}/activate`. تنتقل المكالمات إليها فورًا، ويصبح نصها هو نص الصوت، وتبقى النسخة السابقة تجربةً.
- احذف تجربة عبر `DELETE …/candidates/{candidate_id}`. ولا يمكنك حذف النسخة المستخدمة حاليًا (`409 VOICE_CANDIDATE_ACTIVE`).
- حتى 3 تجارب افتراضيًا لكل مزوّد إلى جانب النسخة المستخدمة (`409 VOICE_CANDIDATE_LIMIT`).

## النسخ القديمة (stale)

إذا عدّلت `description` أو `description_fields` أو `script_hint` لصوت ما، تحتفظ النسخ الموجودة بالصوت الذي صُنعت به، وتظهر النسخة المستخدمة حينها مع `stale: true`.

تظل النسخة القديمة صالحة للعمل. ولتحديثها، أنشئ تجربة بالنص الحالي، واستمع إليها، ثم اعتمدها.

## حالة النسخة

- `creating`: يُنشئها المزوّد حاليًا.
- `previews`: معاينات ElevenLabs بانتظار اختيارك.
- `ready`: صالحة للاستخدام في المكالمات.
- `failed`: فشل الإنشاء (لا تظهر في عرض الصوت).
- `needs_regeneration`: غير صالحة للاستخدام؛ أنشئها من جديد، أو أبقِها كما هي عبر `POST …/realisations/{provider}/accept`.
- `unknown`: انتهت مهلة الإنشاء، وقد تكون موجودة لدى المزوّد.

## استخدام صوت مخصص

- على الوكيل: `config.voice.openai_live_voice` أو `config.voice.elevenlabs_voice` أو `config.voice.tts_voice` (لمحرّك السلسلة).
- في الأسلوب: `tts_voices`.
- لمكالمة واحدة: `voice` في رسالة بدء البث أو في `overrides` في الوضع 2.

تعرض `GET /v1/voice/catalog` أصواتك المخصصة مع `custom: true`.

## الحذف والتنظيف

- يُخفي `DELETE /v1/voice/voices/{voice_id}` الصوت فورًا ويحذف نسخته لدى كل مزوّد. وبعدها تفشل المكالمات التي تشير إليه بالخطأ `VOICE_NOT_FOUND`.
- يزيل `DELETE /v1/voice/voices/{voice_id}/realisations/{provider}` جميع النسخ الخاصة بمزوّد واحد.
- يعيد `POST /v1/voice/voices/cleanup` محاولة عمليات الحذف لدى المزوّدين التي لم تكتمل (ويعمل أيضًا يوميًا).
- يقارن `POST /v1/voice/voices/reconcile` حسابك لدى المزوّد بسجلات AuraTeam. أرسل `provider` (‏`openai` أو `elevenlabs`)، ويكون تشغيلًا تجريبيًا دون تنفيذ إذا لم تُرسل `delete_ids`. ويحتاج كلاهما إلى مفتاح API للشركة غير مقيّد بمساحة عمل واحدة (مفتاح مساحة العمل يحصل على 403).

## الحدود

- 50 صوتًا مخصصًا لكل مؤسسة افتراضيًا (`409 VOICE_LIMIT`).
- تُحتسب كل تجربة ضمن الحصة الخاصة بالمزوّد (في OpenAI: 100 افتراضيًا؛ `409 VOICE_PROVIDER_QUOTA`).

## استنساخ الصوت

استنساخ الصوت من التسجيلات ميزة موجودة لكنها **معطّلة افتراضيًا** (`403 VOICE_CLONING_DISABLED`). وعندما يفعّلها مشغّل المنصة، تتطلب موافقة المتحدث الموثَّقة (`speaker_consent`) وعيّنات WAV نظيفة.
