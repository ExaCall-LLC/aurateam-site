# استخدام AuraTeam من عملاء MCP

تعمل AuraTeam أيضًا **خادم MCP** بعيدًا. ويمكن للمساعدات وبيئات التطوير المتوافقة مع MCP أن تبحث في ذاكرتك وتكتب فيها، وتبحث في المعرفة، وتتحدث مع وكلائك، وتقرأ عمليات التشغيل، باستخدام مفتاح API من AuraTeam.

- نقطة النهاية: `POST /mcp` على مضيف واجهة AuraTeam البرمجية لديك (Streamable HTTP، JSON-RPC).
- المصادقة: `Authorization: Bearer <API key>` (أو رمز مستخدم). والترويسة `X-AuraTeam-End-User` اختيارية.
- الخادم مفعّل افتراضيًا.

مثال باستخدام عميل MCP يدعم خوادم HTTP:

```bash
claude mcp add --transport http aurateam "$AURATEAM_BASE_URL/mcp" --header "Authorization: Bearer $AURATEAM_API_KEY"
```

## الأدوات

- المنصة: `whoami`
- الذاكرة: `list_memory_spaces`، `list_memory_entries`، `search_memory`، `add_memory_entry`، `update_memory_entry`، `delete_memory_entry`، `supersede_memory_entry`، `memory_entry_history`، `bootstrap_context`
- المعرفة: `list_knowledge_bases`، `search_knowledge`، `list_kb_documents`، `add_text_document`، `delete_kb_document`
- الوكلاء: `list_agents`، `get_agent`، `send_message`، `list_sessions`
- المستندات التفاعلية: `artifact_list`، `artifact_publish`، `artifact_read`، `artifact_data_get`، `artifact_data_set`، `artifact_data_update`، `artifact_data_delete`، `artifact_data_query`، `artifact_data_batch`
- عمليات التشغيل: `list_runs`، `get_run`
- المشاريع: `project_list`، `project_open`، `project_update`، `doc_get`، `doc_save`، `memory_index`، `memory_search`، `memory_get`، `memory_save`، `memory_delete`، `secret_list`، `secret_get`، `peer_register` (راجع [المشاريع](projects.md))

## الوصول

- المفتاح الذي على مستوى المؤسسة يرى المؤسسة كلها، ومفتاح مساحة العمل يرى مساحته (إضافةً إلى قواعد المعرفة التي على مستوى المؤسسة، للقراءة فقط).
- لحصر المفتاح في مجموعات معينة، استخدم نطاقات الصلاحية `mcp:memory` و`mcp:knowledge` و`mcp:agents` و`mcp:runs` و`mcp:platform` و`mcp:projects` و`mcp:artifacts`. أما النطاقات `all:all` و`*` و`mcp:*` فتمنح الوصول إلى كل المجموعات. والمجموعات واسعة: `mcp:memory` يكتب في الذاكرة أيضًا، و`mcp:knowledge` يضيف مستندات، و`mcp:agents` يشغّل الوكلاء (وتبقى الكتابة خاضعة للأدوار ولإعداد أدوار الكتابة في MCP). ونطاقات REST (مثل `memory:read`) لا تفتح مجموعات MCP، ونطاقات `mcp:` لا تفتح مسارات REST. راجع [نطاقات الصلاحية](../getting-started/authentication.md#نطاقات-الصلاحية).
- تخضع عمليات الكتابة في الذاكرة لصلاحيات الوصول الممنوحة على المساحة.
- مفتاح المشروع (مفتاح API يحمل `project_id`) لا يرى إلا أدوات المشاريع و`whoami`، ولمشروعه فقط.

## الحدود

- 120 استدعاء أداة في الدقيقة لكل مفتاح أو مستخدم (`RATE_LIMIT_EXCEEDED`).
- تعيد القوائم 50 عنصرًا على الأكثر، وتُقتطع النتائج عند 20,000 حرف.

## الأخطاء

قبل بدء بروتوكول MCP، تستخدم الأخطاء الغلاف المعتاد: `401` لبيانات اعتماد غير صحيحة، و`404 MCP_DISABLED` إذا أوقفت منصتك خادم MCP.
