# اختبارات الوكيل

تتحقق اختبارات الوكيل من أن الوكيل ما زال يتصرف كما تتوقع بعد تغيير تعليماته أو نموذجه أو أدواته أو صوته. تكتب **سيناريوهات** (محادثة مع **الفحوص** التي يجب أن تجتازها)، ثم **تشغّلها** وتقارن نتائجها بنتائج التشغيل السابق.

تُجرى الاختبارات بمحادثات حقيقية. وسيناريوهات الصوت مكالمات حقيقية: تكلّف ما تكلّفه المكالمة، وتشغل إحدى خانات المكالمات المتزامنة في مؤسستك.

## السيناريوهات

```bash
curl -X POST "$AURATEAM_BASE_URL/v1/agents/$AGENT_ID/tests/scenarios" \
  -H "Authorization: Bearer $AURATEAM_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Opening hours question",
    "channel": "chat",
    "mode": "script",
    "script": [{"text": "Hi, when are you open on Fridays?"}],
    "checks": [
      {"type": "must_mention", "text": "closed", "match": "exact"},
      {"type": "max_first_response_ms", "max_ms": 4000},
      {"type": "success", "rubric": "The agent states the Friday hours clearly and politely."}
    ],
    "tags": ["smoke"]
  }'
```

- `name`: إلزامي.
- `channel`: القيمة `chat` (الافتراضية) أو `voice`.
- `mode`: في `script` يقول المتصل الجمل التي كتبتها بالترتيب. وفي `simulated` يؤدي متصل آلي شخصية `persona` ويسعى إلى هدف `goal`.
- `script`: جمل المتصل (حتى 30 جملة).
- `persona` و`goal`: للمتصلين المحاكين.
- `max_turns`: حتى 30 (القيمة الافتراضية 10).
- `engine`: محرّك الصوت لهذا السيناريو. إذا تُرك فارغًا يُستخدم محرّك الوكيل.
- `variables`: متغيرات المكالمة أو الرسالة.
- `call_options`: للصوت فقط: `style_id`، `style`، `voice`، `dialect_policy`، `delegate_output`، `caller_voice`، `caller_silence_seconds`، …
- `checks`: حتى 30 فحصًا (موضحة أدناه).
- `tags` و`status`: لتنظيم السيناريوهات؛ والسيناريوهات التي حالتها `archived` لا تُشغَّل.

ملاحظات:

- يحدّث `PATCH` السيناريو ويزيد `version` بمقدار 1، وتحتفظ النتائج السابقة بالنسخة التي شُغّلت بها.
- الحد الأقصى 200 سيناريو لكل وكيل (`409 TEST_SCENARIO_LIMIT`).

### من قالب

تعرض `GET /v1/agent-tests/templates` سيناريوهات جاهزة توفّرها منصتك (مثل فحص التحية، وسؤال معرفي، وسلوك إنهاء المكالمة). انسخ أحدها:

```bash
curl -X POST "$AURATEAM_BASE_URL/v1/agents/$AGENT_ID/tests/scenarios/from-template" \
  -H "Authorization: Bearer $AURATEAM_API_KEY" -H "Content-Type: application/json" \
  -d '{"template_id": "<template id>", "channel": "chat"}'
```

### من مكالمة حقيقية

أعد تشغيل جانب المتصل من مكالمة محفوظة:

```bash
curl -X POST "$AURATEAM_BASE_URL/v1/agents/$AGENT_ID/tests/scenarios/from-call" \
  -H "Authorization: Bearer $AURATEAM_API_KEY" -H "Content-Type: application/json" \
  -d '{"call_id": "<call id>"}'
```

يبني هذا الطلب نصًا من أدوار المتصل (حتى 30 دورًا). ولا يضيف أي فحوص، فأضف فحوصك بنفسك. وإذا لم تكن في المكالمة أدوار للمتصل، يُعاد الخطأ `422 CALL_HAS_NO_CALLER_TURNS`.

## الفحوص

لكل فحص قيمة `type`، وفيما يلي متى ينجح كل نوع والحقول التي يقبلها:

- `must_mention`: ينجح إذا ظهر النص. الحقول: `text`، و`match` (`exact` أو `regex` أو `llm`)، و`role` (`agent` أو `caller` أو `any`).
- `must_not_mention`: ينجح إذا لم يظهر النص. الحقول نفسها.
- `tool_called`: ينجح إذا استُدعيت أداة (أو لم تُستدعَ)، مع إمكانية اشتراط تطابق الوسائط. الحقول: `tool`، `args`، `args_match`، `called`.
  تُفحص الاستدعاءات كما تُعرض: ما يشبه بيانات الاعتماد داخل الوسيط يظهر `[redacted]`. وفي المطابقة `exact` تُخفى القيمة المتوقعة بالطريقة نفسها قبل المقارنة، فلا تميّز بين كلمتي مرور مختلفتين، ولا يستطيع `regex` مطابقة الجزء المخفي.
- `ended_by_agent`: ينجح إذا أنهى الوكيل المكالمة (أو لم ينهها). الحقل: `expected`.
- `max_first_response_ms`: ينجح إذا كانت الردود سريعة بما يكفي. الحقول: `max_ms`، و`aggregate` (`max` أو `avg`).
- `dialect_adherence`: ينجح إذا بلغت درجة اللهجة `min_score` على الأقل (من 0 إلى 100). الحقول: `min_score`، `dialect`.
- `accent_adherence`: ينجح إذا بلغت درجة اللكنة المستخلصة من التسجيل `min_score` على الأقل. للصوت فقط. الحقل: `min_score`.
- `language`: ينجح إذا تحدّث الوكيل بهذه اللغة. الحقل: `language`.
- `success`: ينجح إذا حققت المحادثة معايير التقييم التي وضعتها. الحقل: `rubric`.
- `max_cost`: ينجح إذا لم تتجاوز تكلفة المحادثة `max_usd`. الحقل: `max_usd`.

ملاحظات:

- المطابقة `exact` تتجاهل حالة الأحرف والمسافات والتشكيل العربي. والمطابقة `regex` لا تميّز بين الأحرف الكبيرة والصغيرة.
- **الفحوص التي يقيّمها الحَكَم الآلي** هي: `must_mention`/`must_not_mention` مع `match: "llm"`، و`success`، و`language`، و`dialect_adherence` في المحادثة النصية. ويغطي استدعاء واحد للحَكَم جميع هذه الفحوص في المحادثة الواحدة.
- يحصل كل فحص على `id` (`c1`، `c2`، … إذا لم تحدده). حافظ على ثبات المعرّفات حتى تمكن مقارنة عمليات التشغيل.

## تشغيل الاختبارات

```bash
curl -X POST "$AURATEAM_BASE_URL/v1/agents/$AGENT_ID/tests/runs" \
  -H "Authorization: Bearer $AURATEAM_API_KEY" -H "Content-Type: application/json" \
  -d '{"tags": ["smoke"], "repeat": 3, "label": "after prompt change"}'
```

- إذا تُرك `scenario_ids` فارغًا، تُشغَّل كل السيناريوهات النشطة، أو التي تحمل أيًّا من الوسوم في `tags`.
- يشغّل `repeat` كل سيناريو عدة مرات (حتى 20، وبحد أقصى 200 محادثة في التشغيل الواحد).
- يدخل التشغيل في قائمة الانتظار (`202`). تابع حالته عبر `GET /v1/agents/{agent_id}/tests/runs/{run_id}`.
- ألغِه عبر `POST …/runs/{run_id}/cancel`: تُلغى المحادثات المنتظرة فورًا، وتُقطع المحادثات الجارية خلال ثوانٍ.
- تُنفَّذ المحادثات على العمّال، بضع محادثات في كل مرة لكل عامل (`tests.run_concurrency`). ولا يضيع التشغيل عند إعادة
  تشغيل الخادم أو نشر إصدار جديد: المحادثات التي لم تبدأ تُنفَّذ على خادم آخر، أما المحادثة التي انقطعت في منتصفها فلا
  تُعاد، وتظهر نتيجتها `error` (`the platform restarted during the conversation`).
- الحد الأقصى 10 عمليات تشغيل في الدقيقة لكل مؤسسة.

قيم `status` للتشغيل: `queued`، `running`، `completed`، `cancelled`.

## قراءة النتائج

يعرض التشغيل `total` و`passed` و`failed` و`errors` و`pass_rate` و`cost` (محادثات الوكيل) و`harness_cost` (الحَكَم الآلي، والمتصل المحاكى، وصوت المتصل).

يقارن `comparison` كل سيناريو وكل فحص بآخر تشغيل مكتمل سابق: `new` أو `same` أو `improved` أو `regressed`، مع عدد حالات التراجع `regressions` وحالات التحسّن `improvements`.

تتضمن كل نتيجة في `results`:

- `status`: القيمة `passed` (نجحت كل الفحوص)، أو `failed` (فشل أحد الفحوص)، أو `error` (تعذّر إجراء المحادثة كما ينبغي)، أو `cancelled`
- `checks`: لكل فحص `status` (`passed` أو `failed` أو `error`) و`evidence`
- `transcript`، `tool_calls`، `first_response_ms`، `latency`، `cost`
- `call_id` لسيناريوهات الصوت (لفتح المكالمة أو تسجيلها)
- `error`: سبب فشل المحادثة

الفحص الذي تنقصه مدخلاته يُبلَّغ عنه بالحالة `error`، ولا يُعدّ ناجحًا أبدًا.

## فهم رسائل الخطأ

تظهر رسائل الخطأ في الحقل `error` باللغة الإنجليزية كما هي أدناه.

**`N agent turn(s) failed: <reason>`**

- المعنى: في اختبار صوتي، تعذّر على الوكيل الرد في N من الأدوار (لم تُحمَّل إحدى الأدوات، أو رفض النموذج، أو انتهت المهلة). سمع المتصل اعتذارًا واستمرت المكالمة.
- ما العمل: افحص أدوات الوكيل ونموذجه، وشغّل السيناريو في المحادثة النصية لترى الخطوة التي تفشل.

**`the call failed: …`**

- المعنى: لم يبدأ محرّك الصوت.
- ما العمل: تحقّق من أن المحرّك جاهز في `GET /v1/voice/catalog`.

**`no text-to-speech provider is configured to speak the test caller (Providers: tts)`**

- المعنى: تحتاج اختبارات الصوت إلى مزوّد لتحويل النص إلى كلام (TTS) لينطق بلسان المتصل المحاكى.
- ما العمل: تواصل مع مشغّل المنصة.

**`the agent run failed: …`**

- المعنى: فشل تشغيل في المحادثة النصية.
- ما العمل: اقرأ الرسالة، وافحص النموذج والأدوات.

**`the conversation took too long`**

- المعنى: تجاوزت المحادثة 15 دقيقة، بما في ذلك انتظار التحليل.
- ما العمل: خفّض `max_turns` أو بسّط السيناريو.

**`the call has no analysis (…)`**

- المعنى: يحتاج أحد الفحوص إلى تحليل المكالمة، والتحليل معطّل أو لم يكتمل.
- ما العمل: فعّل التحليل للوكيل.

**`the judge timed out` / `the judge could not decide`**

- المعنى: تعذّر تقييم فحص يقيّمه الحَكَم الآلي.
- ما العمل: أعد التشغيل، واجعل معايير التقييم أوضح.

**`the run was cancelled`**

- المعنى: ألغيت التشغيل بنفسك.
- ما العمل: لا شيء.

**`the platform restarted during the conversation`**

- المعنى: توقف الخادم الذي يجري هذه المحادثة (إعادة تشغيل أو نشر إصدار جديد) قبل أن تنتهي.
- ما العمل: شغّل السيناريو مرة أخرى.
