# الأدوات وخوادم MCP

تمكّن الأدوات الوكيلَ من التنفيذ: البحث في الويب، واستدعاء أنظمتك، وقراءة الملفات. وللأدوات مصدران:

1. **نُسخ الأدوات**: نسخة مُعدّة من أداة في فهرس أدوات AuraTeam، مزوّدة ببيانات اعتمادك.
2. **خوادم MCP**: أي خادم بعيد يعمل ببروتوكول Model Context Protocol، سواء أكان خادمك أم خادمًا من فهرس MCP.

ويُربط كلاهما بالوكيل بالطريقة نفسها.

**المفاتيح.** استخدم مفتاح مساحة عمل أو مفتاح شركة. إنشاء نسخ الأدوات وخوادم MCP يحتاج النطاق `tools:write` ودور المالك أو المشرف أو الباني، وربطها بوكيل يحتاج `agents:write`.

## تصفّح فهرس الأدوات

- `GET /v1/tools`: عرض الأدوات (مع التصفية بـ `search` و`category` و`tool_type` و`provider` و`featured` و`tags`).
- `GET /v1/tools/{tool_id}` و`GET /v1/tools/{tool_id}/functions`: تفاصيل الأداة والدوال التي توفرها.
- `GET /v1/tools/categories`: الفئات مع عدد الأدوات في كل منها.

يدير مشغّل المنصة فهرس الأدوات، وبعض الأدوات لا يراها إلا مشرفو المؤسسة.

## إنشاء نسخة أداة

يُعدّ المالك أو المشرف أو الباني أداة لمساحة عمل:

```bash
curl -X POST "$AURATEAM_BASE_URL/v1/tool-instances" \
  -H "Authorization: Bearer $AURATEAM_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "tool_id": "<tool id>",
    "workspace_id": "'"$WORKSPACE_ID"'",
    "display_name": "Web search",
    "credential": "<the tool provider key>"
  }'
```

- `credential` / `credentials`: بيانات سرية تُخزَّن مشفّرة ولا تُعاد أبدًا.
- `params`: إعدادات الأداة، وتُتحقَّق وفق تعريف الأداة.
- `enabled_functions`: لتفعيل بعض الدوال فقط. إذا تُرك فارغًا تُستخدم الدوال الافتراضية للأداة.
- `instructions_override`: قائمة نصوص: إرشادات إضافية للوكيل حول طريقة استخدام هذه الأداة.

للتأكد من أن النسخة تُحمَّل بنجاح، استخدم `POST /v1/tool-instances/{instance_id}/probe`. يعيد الطلب `ok`، وعند الفشل يعيد `error_code` مثل `TOOL_DEP_MISSING` أو `TOOL_UNAVAILABLE`.

> أدوات HTTP API المخصصة (`custom_api`) غير متاحة بعد، وتعيد `501 TOOL_CUSTOM_API_NOT_IMPLEMENTED`.

## إضافة خادم MCP

اربط خادم MCP الخاص بك (للمالك أو المشرف أو الباني):

```bash
curl -X POST "$AURATEAM_BASE_URL/v1/mcp-servers" \
  -H "Authorization: Bearer $AURATEAM_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "display_name": "Internal CRM",
    "url": "https://mcp.example.com/mcp",
    "transport": "streamable-http",
    "workspace_id": "'"$WORKSPACE_ID"'",
    "headers": {"Authorization": "Bearer <token>"}
  }'
```

قيمة `transport` إما `sse` (القيمة الافتراضية) أو `streamable-http`. ويعرض `GET /v1/mcp-servers/{server_id}/tools` الأدوات التي يوفرها الخادم.

يجوز أن يحوي العنوان وقيم الترويسات `{{variables}}`، مثل `"headers": {"Authorization": "Bearer {{secret__tool_token}}"}`. وتُملأ لكل محادثة، في المحادثة النصية وفي [المكالمات الصوتية](../voice/mcp-tools-in-calls.md#المتغيرات-في-عنوان-الخادم-وترويساته). سمِّ بيانات الاعتماد `secret__…` كي لا يراها أي نموذج. ولا تُقبل في المضيف أو المنفذ إلا القيم التي تضعها مؤسستك: راجع [المتغيرات في عناوين الأدوات](../voice/call-variables.md#المتغيرات-في-عناوين-الأدوات).

### من اتصال qLink

تُربط تطبيقات الأعمال (Zoho Desk وZoho CRM وHubSpot) عبر qLink وتُستخدم كخادم MCP بالمرجع: راجع [تطبيقات الأعمال عبر qLink](mcp-connections.md).

### من فهرس MCP

يعرض `GET /v1/mcp/catalog` خوادم MCP المنشورة (مع التصفية بـ `category` و`search` و`auth_type` و`featured`). ولربط أحدها بمساحة عمل:

```bash
curl -X POST "$AURATEAM_BASE_URL/v1/mcp/catalog/<slug>/connect" \
  -H "Authorization: Bearer $AURATEAM_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"workspace_id": "'"$WORKSPACE_ID"'", "credentials": {"token": "<token>"}}'
```

## الربط بالوكيل

```bash
curl -X POST "$AURATEAM_BASE_URL/v1/agents/$AGENT_ID/tools" \
  -H "Authorization: Bearer $AURATEAM_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"source_type": "tool_instance", "source_id": "<instance id>", "instructions_override": ["Search before answering pricing questions."]}'
```

- قيمة `source_type` إما `tool_instance` أو `mcp_server`.
- يعرض `GET /v1/agents/{agent_id}/tools` الأدوات المربوطة، ولتعديل ربط أو إزالته استخدم `PATCH` أو `DELETE /v1/agents/{agent_id}/tools/{link_id}` (وإزالة ربط يحمل `approval` تتطلب مالك المؤسسة أو مديرها).
- يمكنك أيضًا إرسال الأدوات المربوطة مع الوكيل نفسه، في الحقل `config.tools` عند `POST /v1/agents` أو `PATCH /v1/agents/{agent_id}`: قائمة من العناصر `{source_type, source_id, params_override?, instructions_override?, approval?}`. القائمة **تستبدل** أدوات الوكيل المربوطة بعد الفحوص نفسها التي يجريها `POST .../tools` (يجب أن تكون الأداة أو خادم MCP موجودًا في مساحة عمل الوكيل نفسها، وإن رُفض عنصر واحد فلا يُحفظ شيء). القائمة الفارغة `[]` تزيل كل الأدوات، وإغفال `tools` في `PATCH` يُبقيها كما هي. ويعرض `GET /v1/agents/{agent_id}` الأدوات المربوطة فعليًا في `config.tools`، فما تقرؤه هو ما يمكنك إرساله مرة أخرى. وداخل كل عنصر، أي مفتاح تُغفله يبقى على قيمته الحالية في الربط (`approval` و`params_override` و`instructions_override`)، ولمسح قيمة أرسل `null`. تغيير `approval` أو مسحه، أو إزالة ربط يحمل `approval`، يتطلب مالك المؤسسة أو مديرها (وإلا 403)، أما إعادة إرسال ما قرأته دون تغيير فمقبولة دائمًا. ولا يُستبدل إلا ما تعرضه القراءة من الأدوات المربوطة. وفي وضع النشر اليدوي يرافق تغيير `approval` الحقل `publish_warning`: أي أنه في المسودة حتى تنشره.
- لمعاينة الإرشادات بالضبط كما سيراها الوكيل، استخدم `POST /v1/tools/{tool_id}/guidance-preview`.
- لجعل بعض الاستدعاءات تنتظر موافقة شخص، اضبط الحقل `approval` على الربط. راجع [موافقات الأدوات](tool-approvals.md).

## سلوك ينبغي معرفته

- إذا تعذّر تحميل أداة مربوطة، يفشل التشغيل بالخطأ `TOOL_LOAD_FAILED`؛ فالوكيل لا يعمل أبدًا دونها بصمت.
- يحدد `config.settings.tool_call_limit` الحد الأقصى لاستدعاءات الأدوات في كل تشغيل (القيمة الافتراضية 25).
- يمكن للوكيل الذي لديه أدوات كثيرة من التطبيقات المتصلة (MCP) أن يحمّلها عند الحاجة: اضبط `config.settings.tool_definitions_budget_chars`. عندما يزيد حجم تعريفات أدواته على هذا العدد من الأحرف، يرى الوكيل أسماء التطبيقات المتصلة، ويستعرض أسماء أدواتها ويحمّل ما يحتاجه قبل استدعائه. القيمة `0` ترسل كل التعريفات في كل مرة، وتركها فارغة يعني قيمة المنصة (وهي متوقفة ما لم يضبطها مشغّل المنصة). أول استعمال لأداة قد يحتاج طلبين إضافيين إلى النموذج (الاستعراض ثم التحميل)، لذا ينتظر المتصل في المكالمة الهاتفية وقتًا أطول لتلك الإجابة. ويُحسب كل منهما استدعاء أداة ضمن `tool_call_limit`.
- افتراضيًا لا تصل الأدوات إلا إلى عناوين الإنترنت العامة، ويتحكم مشغّل المنصة في ذلك.
