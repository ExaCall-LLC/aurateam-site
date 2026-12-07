# البيئات المعزولة

البيئة المعزولة (sandbox) حاسوب معزول يستطيع الوكيل استخدامه لتنفيذ أوامر الطرفية، وتحرير الملفات، وكتابة الشيفرة، وتصفح الويب. والبيئات المعزولة معطّلة افتراضيًا، ويفعّلها مشغّل المنصة لمؤسستك (إعداد المؤسسة `features.sandbox_enabled`). ودون هذا التفعيل تعيد طلبات البيئة المعزولة `403 SANDBOX_DISABLED`.

## منح الوكيل بيئة معزولة

```bash
curl -X POST "$AURATEAM_BASE_URL/v1/agents/$AGENT_ID/sandbox" \
  -H "Authorization: Bearer $AURATEAM_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "template": "coding",
    "lifecycle": "per_session",
    "timeout_minutes": 120,
    "resources": {"cpu": 2, "memory_gb": 4},
    "setup_commands": ["pip install pandas"]
  }'
```

- `template` (القيمة الافتراضية `general`): القالب. `general` يوفر الطرفية والملفات ومتصفحًا، و`coding` يوفر الطرفية والملفات وتنفيذ الشيفرة وتحليل الشيفرة الذكي. اعرض القوالب عبر `GET /v1/sandbox-templates`.
- `lifecycle` (القيمة الافتراضية `per_session`): دورة الحياة. `per_session` بيئة معزولة لكل محادثة، و`persistent` بيئة يُعاد استخدامها عبر المحادثات.
- `timeout_minutes` (القيمة الافتراضية `60`): مدة الخمول قبل انتهاء صلاحية البيئة المعزولة (من 1 إلى 1440).
- `resources` (القيمة الافتراضية 2 CPU و4 غيغابايت): الطلبات الأكبر تُخفَّض إلى الحد الأقصى للمنصة (4 CPU و8 غيغابايت افتراضيًا).
- `setup_commands` (القيمة الافتراضية `[]`): أوامر تُنفَّذ عند بدء البيئة المعزولة.

تبدأ البيئة المعزولة تلقائيًا عندما يحتاج إليها الوكيل أول مرة، وتُضاف أدواتها إلى الوكيل. وإذا تعذّر بدؤها، يفشل التشغيل بالخطأ `SANDBOX_START_FAILED`. وفي المكالمات الصوتية تبدأ البيئة المعزولة مع بدء المكالمة، وتُحرَّر البيئة الخاصة بالجلسة عند انتهائها.

يعرض `GET /v1/agents/{agent_id}/sandbox` الإعدادات، وهي الكائن نفسه الموجود في `config.sandbox`.

## إدارة البيئات المعزولة مباشرة

- `POST /v1/sandboxes` ينشئ بيئة معزولة (`workspace_id` إلزامي، والحقول `template` و`agent_id` و`resources` و`timeout_minutes` اختيارية).
- `GET /v1/sandboxes?workspace_id=…` يعرضها (مع التصفية بـ `status` و`template` و`agent_id` و`session_id`).
- `GET /v1/sandboxes/{sandbox_id}` يعرض الحالة والخدمات الجاهزة (`shell` و`vscode` و`vnc`).
- `DELETE /v1/sandboxes/{sandbox_id}` يزيلها.

قيم الحالة: `creating` و`ready` و`active` و`stopped` و`failed` و`expired`. وأمام البيئة المعزولة الجديدة 90 ثانية لتصبح جاهزة.

## المتابعة أو تولّي التحكم

- `GET /v1/sandboxes/{sandbox_id}/connect` يعيد روابط محرر الشيفرة وسطح المكتب البعيد والطرفية ومعاينات المنافذ.
- `POST /v1/sandboxes/{sandbox_id}/ws-ticket?screen=vscode|vnc|terminal` يعيد تذكرة صالحة لاستخدام واحد مدة 60 ثانية، لفتح تلك الشاشات من المتصفح.

## الحدود

- الحد الأقصى افتراضيًا **10 بيئات معزولة عاملة لكل مؤسسة**، وما يتجاوز ذلك يعيد `429 SANDBOX_LIMIT_REACHED`. احذف البيئات التي لم تعد تحتاج إليها، أو انتظر انتهاء صلاحية البيئات الخاملة.
- إذا لم تكن البيئة جاهزة بعد: `400 SANDBOX_NOT_READY`.
