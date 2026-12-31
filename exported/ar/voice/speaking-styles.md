# أساليب التحدث وقوالب البداية

يصف أسلوب التحدث **طريقة** كلام الوكيل في المكالمات: اللهجة، والمفردات، والنبرة، ودرجة الرسمية، والنطق، والأصوات المفضّلة. تكتب المحتوى مرة واحدة، فترسل AuraTeam كل جزء منه إلى المحرّكات القادرة على استخدامه، ثم تقيس بعد المكالمة مدى التزام الوكيل باللهجة.

تتبع الأساليب مؤسستك. والأسلوب الذي ليس له `workspace_id` تتشاركه جميع مساحات العمل. ويتطلب إنشاء الأساليب وتعديلها الدور `admin` أو `owner` (ويستطيع ذلك أيضًا «الباني» في الشركة).

## ابدأ من قالب

توفر AuraTeam قوالب بداية جاهزة. اعرضها هكذا:

```bash
curl "$AURATEAM_BASE_URL/v1/voice/styles/templates" -H "Authorization: Bearer $AURATEAM_API_KEY"
```

تشمل المجموعة الافتراضية: النجدية السعودية (`ar-najdi`)، والحجازية السعودية (`ar-hijazi`)، والخليجية (`ar-gulf`)، والمصرية (`ar-egyptian`)، والشامية (`ar-levantine`)، والعربية الفصحى (`ar-msa`)، والإنجليزية الأمريكية (`en-us`)، والإنجليزية البريطانية (`en-gb`). وقد يغيّر مشغّل المنصة هذه القائمة.

يمكنك استخدام معرّف القالب مباشرة بوصفه أسلوبًا، أو نسخه إلى أسلوب خاص بك لتعدّله:

```bash
curl -X POST "$AURATEAM_BASE_URL/v1/voice/styles/from-template" \
  -H "Authorization: Bearer $AURATEAM_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"template_id": "ar-najdi", "name": {"en": "Riyadh support"}}'
```

النسخة ملكك. وتأخذ من القالب: اللهجة، واللغة، والتعليمة، والنطق، وقواعد الكتابة، ومعجم النطق، ولغة تحويل الكلام إلى نص، والأصوات. أما المفردات والنبرة ودرجة الرسمية فتبدأ فارغة.

## إنشاء أسلوب أو تعديله

```bash
curl -X POST "$AURATEAM_BASE_URL/v1/voice/styles" \
  -H "Authorization: Bearer $AURATEAM_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "name": {"en": "Bank formal", "ar": "رسمي"},
    "dialect": "Saudi Najdi",
    "language": "ar",
    "instruction": "تكلّم نجدي محترم.",
    "vocabulary": [{"word": "سمّ", "standard": "تفضّل"}],
    "formality": "formal"
  }'
```

الحقول:

- `name`: بالصيغة `{en, ar}`، والحقل `en` إلزامي.
- `instruction`: إلزامي. يصف طريقة الكلام، ويُكتب باللهجة نفسها (حتى 8000 حرف).
- `language` و`dialect` و`locale`: مثل `ar` و"Saudi Najdi" و`ar-SA`.
- `vocabulary`: حتى 200 زوج بالصيغة `{word, standard}`، أي الكلمة التي تُستخدم بدلًا من الكلمة المعيارية.
- `tone` و`formality`: أوصاف قصيرة، مثل "warm, patient" و"formal".
- `pronunciation`: كيف **تُنطق** الكلمات. يُرسل إلى النماذج الصوتية.
- `spelling_rules`: كيف **تُكتب** الكلمات المنطوقة. يُرسل إلى الجهة التي تكتب النص المنطوق.
- `pronunciation_by_engine` و`spelling_rules_by_engine`: قواعد لمحرّكات أو مزوّدين بعينهم (انظر أدناه).
- `pronunciation_lexicon`: حتى 500 استبدال للكلمات بالصيغة `{written, spoken}` لتحويل النص إلى كلام.
- `stt_language`: تلميح بلغة تحويل الكلام إلى نص. قيمته الافتراضية هي `language`.
- `tts_voices`: الصوت المفضّل لكل محرّك، مثل `{"openai_live": "<voice id>", "elevenlabs": "<voice id>"}`. والأصوات المخصصة مسموح بها.
- `notes`: ملاحظاتك.

ملاحظات:

- يغيّر الطلب `PATCH /v1/voice/styles/{style_id}` الحقول التي ترسلها فقط، ويزيد كل تعديل قيمة `version` بمقدار 1.
- تعيد عمليات القراءة الحقل `engine_instruction`، وهو النص الذي تتلقاه المحرّكات فعليًا.
- تحفظ كل مكالمة لقطة من الأسلوب الذي استخدمته، فلا تؤثر التعديلات اللاحقة في المكالمات السابقة.
- حتى 200 أسلوب افتراضيًا لكل مؤسسة (`409 STYLE_LIMIT`).

## قواعد خاصة بكل محرّك

تختلف المحرّكات فيما بينها؛ فقد يكتب أحد النماذج الصوتية صوتًا ما بطريقة، بينما يحتاج صوت تحويل النص إلى كلام إلى طريقة أخرى. والقواعد الموجّهة تتيح لأسلوب واحد أن يخدم جميع المحرّكات:

```json
"pronunciation_by_engine": [{"text": "ق like the Saudi ج", "engines": ["openai_live"]}],
"pronunciation_lexicon": [{"written": "رقمك", "spoken": "رجمك", "engines": ["cascade"], "providers": ["elevenlabs"]}]
```

- يُرسل `pronunciation` و`spelling_rules` غير الموجّهين إلى جميع المحرّكات.
- تسري القاعدة الموجّهة عندما تكون قائمة `engines` فارغة أو تتضمن محرّك المكالمة، **و**تكون قائمة `providers` فارغة أو تتضمن مزوّد المكالمة. وإذا أردت شرط «هذا أو ذاك»، فأضف قاعدتين.
- أسماء المحرّكات: `openai_live` و`openai` و`elevenlabs` و`cascade` و`turn` و`humain`. وتُرفض الأسماء غير المعروفة بالخطأ `422`، فلا يمر أي خطأ إملائي دون أن تلاحظه.
- لا يطبّق `pronunciation_lexicon` إلا محوّل النص إلى كلام في محرّك السلسلة، ويحتفظ نص المحادثة بالكلمة المكتوبة.
- الحقل الذي لا ينطبق على محرّك ما لا يُرسل إليه ببساطة، وهذا ليس خطأً.

## استخدام الأسلوب

على الوكيل:

```json
"voice": {"style_id": "<style id or template id>"}
```

القيمة `"none"` تعطّل الأساليب. ولمكالمة واحدة، يمكنك تمرير `style_id` أو `style` مضمَّن في رسالة بدء البث أو في `overrides` في الوضع 2.

ترتيب الأولوية، من الأكثر تحديدًا إلى الأقل: `style` المضمَّن في المكالمة، ثم `style_id` الخاص بالمكالمة، ثم `style_id` الخاص بالوكيل، ثم القيمة الافتراضية للمنصة (لا شيء افتراضيًا). وإذا كان المعرّف في أحد المستويات غير معروف، يُنتقل إلى المستوى التالي.

حقول ذات صلة على الوكيل:

- `dialect_policy`: القيمة `fixed` (الافتراضية) أو `mirror_caller`.
- `delegate_output` (للمحرّكات الحية): القيمة `verbatim` (تُنطق إجابة الوكيل كما كُتبت، وهي الافتراضية) أو `brief` (يعيد الوكيل الحقائق، ويصوغها النموذج الصوتي باللهجة).

## تحديثات القوالب

عندما تحسّن AuraTeam قالبًا ما، يمكن للأساليب المنسوخة منه أن تستفيد من هذا التحسين. ولا يتغير شيء حتى تختار ذلك بنفسك.

كل قراءة لأسلوب تتضمن الحقل `template_update`: قيمته `null` إذا لم يكن هناك ما يستدعي المراجعة، وإلا فهي `{template_id, changed: [fields], baseline}`. ولا تُحتسب إلا التغييرات في القالب؛ أما تعديلاتك أنت على الأسلوب فلا تُطلقه.

### المراجعة

```bash
curl "$AURATEAM_BASE_URL/v1/voice/styles/$STYLE_ID/template-update" -H "Authorization: Bearer $AURATEAM_API_KEY"
```

```json
{"data": {"template_id": "ar-najdi", "baseline": "copy",
  "fields": [{"field": "instruction", "template": "<template's new value>", "style": "<your current value>"}]}}
```

يعرض كل حقل تغيّر قيمة القالب بجانب قيمتك.

### التطبيق أو التجاهل

```bash
curl -X POST "$AURATEAM_BASE_URL/v1/voice/styles/$STYLE_ID/template-update" \
  -H "Authorization: Bearer $AURATEAM_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"apply": ["instruction", "pronunciation_by_engine"]}'
```

- تُنسخ الحقول المذكورة في `apply` من القالب إلى أسلوبك.
- أما بقية الحقول المتغيرة فـ**تُتجاهل**: تبقى قيمتك، ويتوقف ظهور ذلك التحديث.
- القيمة `{"apply": []}` تتجاهل كل التحديثات.
- لا تزيد `version` إلا إذا طُبّق حقل واحد على الأقل.
- بعد ذلك تصبح قيمة `template_update` هي `null` إلى أن يتغير القالب مرة أخرى.

الحقول القابلة للتحديث: `dialect` و`language` و`locale` و`instruction` و`pronunciation` و`spelling_rules` و`pronunciation_by_engine` و`spelling_rules_by_engine` و`pronunciation_lexicon` و`stt_language` و`tts_voices`. وأي حقل آخر يعيد الخطأ `422`.

تظهر القيمة `baseline: "unknown"` في النسخ القديمة المأخوذة قبل تفعيل تتبّع التغييرات. وفي هذه النسخ تجري المقارنة مع قيمك الحالية، فتظهر تعديلاتك أنت أيضًا على أنها فروقات.
