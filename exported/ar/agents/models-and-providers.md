# النماذج والمزوّدون

## اختيار النموذج

اعرض النماذج المتاحة لمؤسستك:

```bash
curl "$AURATEAM_BASE_URL/v1/models?search=sonnet" -H "Authorization: Bearer $AURATEAM_API_KEY"
```

يمكنك التصفية بـ `search` و`provider_id` و`capability` (مثل `vision`) و`sort` و`order`. ويعرض كل نموذج ما يلي:

- `model_id`: المعرّف الذي تضعه في `config.model_id`.
- `capabilities`: قدرات النموذج، مثل `vision` و`tool_use` و`streaming` و`audio_input` و`audio_output` و`native_thinking` و`context_window` و`max_output_tokens` وغيرها.
- `pricing`: السعر لكل مليون رمز من رموز الإدخال والإخراج والتفكير.

يعيد `GET /v1/models/{model_id}` نموذجًا واحدًا. مرّر فيه قيمة `id` من عنصر القائمة (معرّف الإدخال في الفهرس)، لا قيمة `model_id`. وإذا كان المعرّف غير معروف، تحصل على `404 RESOURCE_NOT_FOUND`.

أما عند بدء التشغيل، فإن الوكيل الذي يحمل `config.model_id` غير معروف أو غير متاح لمؤسستك يفشل بالخطأ `400 MODEL_NOT_FOUND`.

### معرّفات النماذج

- تظهر النماذج التي تقدّمها AuraTeam بالصيغة `aurateam/<id>`، ويعمل المعرّف `<id>` وحده أيضًا.
- تظهر النماذج العاملة بمفتاح مزوّدك الخاص بالصيغة `<provider type>/<id>`، ويكون حقل `pricing` فيها فارغًا لأن المزوّد يحاسبك مباشرة.

## النموذج الافتراضي للمنصة

إذا كان `config.model_id` فارغًا، يستخدم الوكيل النموذج الافتراضي الذي اختاره مشغّل المنصة. وقد يتغير هذا النموذج، لذا اضبط `model_id` إذا احتجت إلى نموذج بعينه.

## المزوّدون

يعرض `GET /v1/providers` مصادر النماذج:

- `aurateam`: نماذج تقدّمها AuraTeam وتُحتسب تكلفتها عبرها.
- مفاتيح المزوّدين الخاصة بك (`owner: "org"`)، إن كانت مؤسستك تستخدمها.

## استخدام مفتاحك الخاص

إذا فعّل مشغّل المنصة المفاتيح الخاصة لمؤسستك (إعداد المؤسسة `providers.own_keys_allowed`)، يستطيع المشرف أو المالك إضافة مفتاح. ففي الاستوديو استخدم **المزوّدون ← إضافة مزوّد نماذج**، حيث يقابل `base_url` في واجهة API حقل **عنوان الخادم** لخادم متوافق مع OpenAI (راجع [مزوّدو النماذج الخاصون بك](../getting-started/studio.md#مزوّدو-النماذج-الخاصون-بك)).

ولإضافة مفتاح عبر واجهة API:

```bash
curl -X POST "$AURATEAM_BASE_URL/v1/providers" \
  -H "Authorization: Bearer $AURATEAM_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"type": "anthropic", "display_name": "Our Anthropic account", "api_key": "<your provider key>"}'
```

- `type`: واحد مما يلي: `anthropic` أو `openai` أو `google` أو `deepseek` أو `xai` أو `perplexity` أو `openrouter` أو `fireworks` أو `together` أو `deepinfra` (نماذج لغوية)، أو `elevenlabs` أو `deepgram` (صوت).
- `display_name`: اسم وصفي.
- `api_key`: يُخزَّن مشفّرًا ولا يُعاد أبدًا.
- `base_url`: اختياري، وهو عنوان `https` عام. إذا تُرك فارغًا يُستخدم العنوان الافتراضي للمزوّد. ومع خادم متوافق مع OpenAI استخدم النوع `openai` وعنوان ذلك الخادم (**عنوان الخادم** في الاستوديو).
- `is_active`: القيمة الافتراضية `true`.

لتدوير المفتاح أو تعطيله استخدم `PATCH /v1/providers/{provider_id}`، ولحذفه استخدم `DELETE`.

بعد ذلك حدّد طريقة استخدام مؤسستك للمفاتيح عبر إعداد المؤسسة `providers.key_source` (راجع [الإعدادات](../settings.md)):

- `managed` (القيمة الافتراضية): نماذج AuraTeam ومفاتيحها فقط.
- `own`: مفاتيحك فقط، وتعيد معرّفات النماذج `aurateam/…` الخطأ `422 MODEL_NOT_AVAILABLE`.
- `mixed`: بادئة معرّف النموذج هي التي تحدد المصدر: `aurateam/…` أو `<type>/…`.

لاستخدام نموذج من مزوّد خاص بك، اضبط `config.model_id` للوكيل على `<provider type>/<model id>`، مثل `openai/gpt-4o`: يُمرَّر معرّف النموذج إلى المزوّد كما كتبته تمامًا. ولا يُستخدم إلا مزوّد خاص واحد مفعّل لكل نوع (الأقدم). ولا يُستخدم المفتاح الذي أضفته إلا إذا كانت قيمة `providers.key_source` هي `own` أو `mixed`. وإذا لم يكن لدى مؤسستك مفتاح فعّال من هذا النوع، يفشل التشغيل بالخطأ `503 PROVIDER_NOT_CONFIGURED`.

إذا لم تكن مؤسستك مخوّلة باستخدام المفاتيح الخاصة، تحصل على `403 PROVIDER_OWN_KEYS_NOT_ALLOWED`.

## صفحات ذات صلة

- [النماذج الاحتياطية](backup-models.md)
- [تكلفة المكالمة](../calls/call-cost.md)
