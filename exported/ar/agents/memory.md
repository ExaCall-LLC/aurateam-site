# الذاكرة

تتيح الذاكرة للوكلاء تذكّر الحقائق عبر المحادثات: تفضيلات العميل، والقرارات السابقة، وتفاصيل الحساب. وتُحفظ الذاكرة في **مساحات الذاكرة** التي تربطها بالوكلاء.

## مساحات الذاكرة

```bash
curl -X POST "$AURATEAM_BASE_URL/v1/memory/spaces" \
  -H "Authorization: Bearer $AURATEAM_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"name": "Customer preferences", "workspace_id": "'"$WORKSPACE_ID"'", "scope": "per_user"}'
```

- `scope` (القيم `per_user` أو `per_agent` أو `per_workspace` أو `global`، والقيمة الافتراضية `global`): صاحب هذه الذاكرة.
- `inject_policy` (القيم `always` أو `index` أو `recall` أو `never`، والقيمة الافتراضية `index`): سياسة الإدراج، أي طريقة وصول المُدخلات إلى الوكيل (موضّحة أدناه).
- `inject_budget_tokens` (القيمة الافتراضية 400): الحد الأقصى للرموز التي يمكن أن تضيفها هذه المساحة إلى التشغيل.
- `access_grants` (قائمة عناصر `{principal_type, principal_id, permissions}`): من يحق له `read` أو `write` أو `review`. و`principal_type` هو `role` أو `user` أو `agent` أو `end_user`، و`principal_id` بقيمة `*` = أي أحد. اتركه للقيمة الافتراضية للمنصة؛ و`[]` = المديرون فقط. ويدير مالكو المؤسسة ومشرفوها جميع المساحات.
- `settings.retention` (القيم `permanent` أو `session` أو `30d` أو `90d` أو `custom`، والقيمة الافتراضية `permanent`): مدة الاحتفاظ بالمُدخلات. ومع `custom` أرسل أيضًا `settings.custom_retention_days`.

`workspace_id` مطلوب ما لم تستخدم مفتاح مساحة عمل. إنشاء مساحة يحتاج النطاق `memory:write` ودور المالك أو المشرف أو الباني (مفتاح مساحة عمل أو شركة)، والبحث يحتاج `memory:read`، والربط بوكيل يحتاج `agents:write`.

سياسات الإدراج:

- `always`: تُضاف المُدخلات المثبّتة إلى كل تشغيل، إلى جانب فهرس الموضوعات والاستدعاء.
- `index`: تظهر المُدخلات في فهرس موضوعات مختصر، وتُستدعى المُدخلات ذات الصلة مع كل رسالة.
- `recall`: لا تُضاف إلا المُدخلات المتعلقة بالرسالة الحالية.
- `never`: لا يُعثر على المُدخلات إلا عندما يبحث الوكيل في الذاكرة.

## المُدخلات

- الإضافة: `POST /v1/memory/spaces/{space_id}/entries` مع `content`، وحقول اختيارية: `tags` و`confidence` (من 0 إلى 1) و`level` (`core` أو `active` أو `stored`) و`pinned` و`valid_from`/`valid_to`.
- التعديل المباشر: `PATCH …/entries/{entry_id}` (مع الاحتفاظ بالسجل: `GET …/entries/{entry_id}/history`).
- استبدال حقيقة تغيّرت: `POST …/entries/{entry_id}/supersede`. ويبقى المُدخل القديم قابلًا للاستعلام عن تلك الفترة الماضية باستخدام `as_of`.
- تأكيد أن حقيقة ما لا تزال صحيحة: `POST …/entries/{entry_id}/verify`.
- البحث: `POST /v1/memory/search` (عبر جميع المساحات) أو `POST /v1/memory/spaces/{space_id}/search`.
- معاينة ما سيراه الوكيل: `GET /v1/memory/bootstrap?agent_id=…`.

## ربط مساحة بالوكيل

```bash
curl -X POST "$AURATEAM_BASE_URL/v1/agents/$AGENT_ID/memory/spaces" \
  -H "Authorization: Bearer $AURATEAM_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"space_id": "<space id>", "access": "read_write"}'
```

قيمة `access` هي `read_write` (القيمة الافتراضية) أو `read_only` أو `write_only`. ويجب أن تكون المساحة في مساحة عمل الوكيل.

## الذاكرة التي يديرها الوكيل

عند ربط مساحة وتفعيل `config.settings.enable_agentic_memory` (وهو مفعّل افتراضيًا)، يحصل الوكيل على أداتين: `search_memory` و`save_memory`، ويقرر بنفسه متى يبحث عن معلومة ومتى يدوّنها. أما الوكيل الذي لا ترتبط به مساحة ذاكرة (أو أُوقف هذا الإعداد عنده) فلا يُطلب منه البحث في ذاكرته.

## التعلّم التلقائي

في التعلّم التلقائي تقرأ المنصة كل محادثة منتهية في الخلفية وتحفظ الحقائق المفيدة منها، دون أن يتأخر الرد.

فعّله لكل مساحة بضبط `learning_mode` على `automatic` داخل `config.memory_spaces` الخاص بالوكيل. ويمكنك اختياريًا استخدام `learning_instructions` لتخبر المنصة بما تحتفظ به وأين:

```json
"memory_spaces": [
  {
    "space_id": "<space id>",
    "access": "read_write",
    "learning_mode": "automatic",
    "learning_instructions": "Keep the customer's language, preferred contact time and product interests."
  }
]
```

> نقطة نهاية الربط السابقة لا تحفظ إلا `space_id` و`access`. لتفعيل التعلّم، عدّل `config` الوكيل كاملًا (راجع [إعداد الوكيل](configure-an-agent.md#تعديل-الوكيل)).

يختار مشغّل المنصة النموذج الذي يستخرج الحقائق، ويعمل عبر مزوّدي المنصة.

## ميزانية ذاكرة ثابتة

لا تُبطئ الذاكرة عمليات التشغيل مع مرور الوقت. فكل تشغيل يتلقى قدرًا ثابتًا وصغيرًا من الذاكرة (نحو 2,000 رمز إجمالًا)، سواء ضمّت المساحة عشرة مُدخلات أو عشرة آلاف. وتتقاسم المُدخلات المثبّتة وفهرس الموضوعات والمُدخلات المستدعاة هذه الميزانية.

## القواعد

قواعد المؤسسة ومساحة العمل (سياسات يجب على كل وكيل اتباعها) ميزة مرتبطة بالذاكرة. راجع [القواعد](../more/blueprints-rules-inbox.md#القواعد).
