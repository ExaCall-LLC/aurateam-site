# إعداد الوكيل

الوكيل إعدادات محفوظة تجمع تعليماته ونموذجه وإعداداته والموارد التي يحق له استخدامها. وتدير الوكلاء عبر نقاط النهاية التالية:

- `POST /v1/agents`: إنشاء وكيل (الحقلان `name` و`workspace_id` إلزاميان).
- `GET /v1/agents` و`GET /v1/agents/{agent_id}`: قراءة الوكلاء (مع التصفية حسب `status` و`workspace_id` و`search`).
- `PATCH /v1/agents/{agent_id}`: تعديل `name` أو `description` أو `status` (`active` أو `paused` أو `archived`) أو `config`.
- `DELETE /v1/agents/{agent_id}`: أرشفة الوكيل (للمشرف أو المالك)، وتُزال معه بيئاته المعزولة (sandboxes) العاملة.

يجب أن يكون اسم الوكيل فريدًا، وإلا تحصل على الخطأ (`409 AGENT_NAME_EXISTS`).

## الكائن `config`

- `instructions`: تعليمات النظام للوكيل، ويمكن أن تتضمن `{{variables}}`.
- `model_id`: معرّف النموذج من `GET /v1/models`. إذا تُرك فارغًا يُستخدم النموذج الافتراضي للمنصة. راجع [النماذج والمزوّدون](models-and-providers.md).
- `backup_models`: نماذج تُجرَّب عند تعطّل النموذج الأساسي. راجع [النماذج الاحتياطية](backup-models.md).
- `output_schema`: يُلزم الوكيل بالرد دائمًا بـ JSON على هذا الشكل. راجع [المخرجات المنظَّمة](structured-output.md).
- `settings`: سلوك التشغيل. راجع [الإعدادات](#الإعدادات).
- `memory_spaces`: الذاكرة التي يقرأ منها الوكيل ويكتب فيها. راجع [الذاكرة](memory.md).
- `skills`: معرّفات المهارات (ويمكن ربطها أيضًا بشكل منفصل). راجع [المهارات](skills.md).
- `sandbox`: حاسوب معزول خاص بالوكيل. راجع [البيئات المعزولة](sandboxes.md).
- `voice`: كل ما يتعلق بالمكالمات. راجع [نظرة عامة على الصوت](../voice/overview.md).
- `variables` و`variables_unknown`: العناصر النائبة وطريقة التعامل مع القيم الناقصة. راجع [المتغيرات](#المتغيرات).
- `timezone`: منطقة زمنية بصيغة IANA، مثل `Asia/Riyadh`. إذا تُرك فارغًا تُستخدم قيمة `preferences.timezone` الخاصة بالمؤسسة، وإلا فتوقيت UTC.

لا تُربط الأدوات وقواعد المعرفة عبر `config`، بل عبر نقاط نهاية خاصة بها. راجع [الأدوات](tools.md) و[المعرفة](knowledge.md).

## تعديل الوكيل

> **مهم:** الطلب `PATCH /v1/agents/{agent_id}` **يستبدل** `config` بالكامل. والحقول التي لا ترسلها تعود إلى قيمها الافتراضية (فمثلًا تصبح `memory_spaces` فارغة وتُمحى `instructions`). الاستثناء الوحيد هو `sandbox`، إذ يُحتفظ به إن لم ترسله.

الطريقة الآمنة للتعديل:

```bash
# 1. Read the current config
curl "$AURATEAM_BASE_URL/v1/agents/$AGENT_ID" -H "Authorization: Bearer $AURATEAM_API_KEY" > agent.json

# 2. Edit data.config in agent.json, then send the complete config back
curl -X PATCH "$AURATEAM_BASE_URL/v1/agents/$AGENT_ID" \
  -H "Authorization: Bearer $AURATEAM_API_KEY" \
  -H "Content-Type: application/json" \
  -d "{\"config\": $(jq '.data.config' agent.json)}"
```

لا يؤثر استبدال الإعدادات في الأدوات والمهارات وقواعد المعرفة المربوطة عبر نقاط النهاية الخاصة بها. أما مساحات الذاكرة فتقع داخل `config`، ولذلك تتأثر به.

تعرض الأمثلة القصيرة في هذا التوثيق الحقول المتعلقة بالموضوع فقط. أما في التعديلات الفعلية فأرسل الإعدادات كاملة.

كل تعديل تحفظه يصبح إصدارًا جديدًا من الوكيل، ويستخدمه التشغيل التالي (ما لم يكن وضع النشر للوكيل `manual`). وللرجوع إلى إصدار سابق انظر [الإصدارات والأسماء المستعارة والرجوع إلى إصدار سابق](versions.md).

## الإعدادات

يتحكم `config.settings` في سلوك كل تشغيل:

- `add_history_to_context` (القيمة الافتراضية `true`): تضمين الأدوار السابقة من الجلسة.
- `num_history_runs` (القيمة الافتراضية `5`): عدد عمليات التشغيل السابقة التي تُضمَّن.
- `markdown` (القيمة الافتراضية `true`): السماح بتنسيق Markdown في الردود.
- `add_datetime_to_context` (القيمة الافتراضية `true`): إخبار الوكيل بالتاريخ والوقت الحاليين.
- `enable_agentic_memory` (القيمة الافتراضية `true`): منح الوكيل أدوات الذاكرة عند ربط مساحات ذاكرة به.
- `search_knowledge` (القيمة الافتراضية `true`): منح الوكيل أداة للبحث في المعرفة عند ربط قواعد معرفة به.
- `expose_thinking` (القيمة الافتراضية `false`): بث خطوات تفكير النموذج في صورة أحداث `thinking_delta`.
- `trace_runs` (القيمة الافتراضية `false`): حفظ تتبّع لكل تشغيل (راجع [التتبّع](../more/observability.md#التتبّع)).
- `inspect_requests` (القيمة الافتراضية `false`): تسجيل طلبات النموذج كما أُرسلت بالضبط في كل تشغيل (راجع [فاحص الطلبات](../more/observability.md#فاحص-الطلبات)).
- `tool_call_limit` (القيمة الافتراضية `25`): الحد الأقصى لاستدعاءات الأدوات في التشغيل الواحد (من 1 إلى 200).
- `max_tool_calls_from_history` (القيمة الافتراضية `5`): عدد استدعاءات الأدوات السابقة التي تبقى في السياق (من 0 إلى 100).

لا يوجد على مستوى الوكيل إعداد `temperature` أو `max_tokens` للمحادثة.

## المتغيرات

استخدم العناصر النائبة `{{name}}` في التعليمات وفي نصوص الوكيل الأخرى، وعرّفها في `config.variables`:

```json
"variables": [
  {"name": "company", "default": "Acme", "description": "Company name"},
  {"name": "plan", "default": null}
]
```

- يمكنك تعريف ما يصل إلى 100 متغير، ويجب أن تطابق أسماؤها النمط `^[A-Za-z_][A-Za-z0-9_]{0,63}$` وأن تكون فريدة.
- أرسل القيم مع كل رسالة في `variables`، أو مع كل مكالمة (راجع [متغيرات المكالمة](../voice/call-variables.md)).
- تُدرَج القيم بوصفها بيانات لا تعليمات.
- المتغيرات التي تبدأ أسماؤها بـ `secret__` لا تصل إلى النموذج أبدًا. استخدمها لبيانات اعتماد الأدوات في عناوين URL أو الترويسات.
- يحدد `variables_unknown` ما يحدث للعنصر النائب الذي لا قيمة له: `empty` (يُحذف، وهي القيمة الافتراضية)، أو `keep` (يبقى النص `{{name}}` كما هو)، أو `refuse` (يُرفض الاستدعاء).

## إيقاف الوكيل مؤقتًا

اضبط `status` على `paused`. عندها تفشل الرسائل بالخطأ `AGENT_PAUSED` حتى تعيده إلى `active`.

## مشاركة الوكيل مع مساحة عمل أخرى

يستطيع المستدعي ذو الصلاحية على مستوى المؤسسة إتاحة وكيل في مساحة عمل أخرى:

```bash
curl -X POST "$AURATEAM_BASE_URL/v1/workspaces/$OTHER_WORKSPACE_ID/agents" \
  -H "Authorization: Bearer $AURATEAM_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"agent_id": "'"$AGENT_ID"'"}'
```

يعرض `GET /v1/workspaces/{workspace_id}/agents` الوكلاء المشترَكين، ويلغي `DELETE /v1/workspaces/{workspace_id}/agents/{agent_id}` المشاركة.

## البدء من قالب

يمكنك إنشاء الوكلاء من [المخططات الأساسية (blueprints)](../more/blueprints-rules-inbox.md#المخططات-الأساسية-blueprints)، وتظهر باسم «القوالب» في الاستوديو (Studio).
