# سجل التدقيق

تسجّل AuraTeam الإجراءات المهمة أمنيًا في سجل التدقيق: تسجيلات الدخول، وإنشاء مفاتيح API وإلغاءها، وإضافة المستخدمين وحذفهم، وقراءة أسرار المشاريع وتغييرها، وملفات المشاريع، وصفحات المشروع، وعمليات الكتابة عبر MCP، وإيقاف نقاط خطافات الويب، وطلبات مفاتيح API التي رُفضت لنقص نطاق الصلاحية، والمكالمات التي رُفضت لأن المؤسسة بلغت حدّ [المكالمات المتزامنة](../limits.md#المكالمات-المتزامنة) (`voice.call_refused`)، أو لأن [الخدمة كانت مشغولة](../limits.md#عندما-تكون-الخدمة-مشغولة) (الإجراء نفسه والسبب `busy`). اقرأه عبر `GET /v1/audit`.

## من يستطيع قراءته

- الأشخاص الذين يحملون الدور `owner` أو `admin`.
- مفاتيح API التي تحمل الدور `admin` **و** النطاق `audit:read` (و`all:all` يشمله). لا تستطيع مفاتيح `member` قراءة السجل.
- المستدعي على مستوى المؤسسة (شخص أو مفتاح على مستوى المؤسسة) يقرأ سجل المؤسسة كله، ويمكنه حصره في مساحة عمل واحدة عبر `workspace_id`.
- **مفتاح مساحة العمل** لا يقرأ إلا إدخالات مساحته. ولا يرى أبدًا الإدخالات على مستوى المؤسسة (مثل تسجيلات الدخول) ولا إدخالات مساحة أخرى. وتسمية مساحة عمل أخرى تعيد `403`.

## الطلب

```bash
curl "$AURATEAM_BASE_URL/v1/audit?action=create&resource_type=api_key&limit=50" \
  -H "Authorization: Bearer $AURATEAM_API_KEY"
```

معاملات الاستعلام:

- `actor_id`: من قام بالإجراء: معرّف مستخدم أو مفتاح API أو وكيل.
- `actor_type`: إحدى القيم `user` أو `api_key` أو `agent` أو `platform_admin` أو `system`.
- `action`: مثل `login` و`login_failed` و`create` و`revoke` و`delete` و`scope_denied`.
- `resource_type`: مثل `api_key` و`user` و`project_secret` و`project_file` و`artifact`.
- `resource_id`: معرّف المورد المتأثر.
- `workspace_id`: إدخالات هذه المساحة فقط.
- `since` و`until`: نافذة زمنية: الإدخالات في `since` أو بعده وقبل `until`. بصيغة ISO 8601 مع المنطقة الزمنية، مثل `2026-11-25T10:00:00Z`.
- `limit`: حجم الصفحة. القيمة الافتراضية 50، والحد الأقصى 200 (إعدادا المنصة `audit.default_list_limit` و`audit.max_list_limit`).
- `cursor`: قيمة `next_cursor` من الصفحة السابقة.

تجتمع المرشحات كلها (و).

## الاستجابة

تأتي الإدخالات من الأحدث إلى الأقدم. يحمل كل إدخال `id` و`created_at` و`org_id` و`workspace_id` (فارغ للإجراءات على مستوى المؤسسة) و`action` و`resource_type` و`resource_id` و`actor_type` و`actor_id` و`details` (معلومات إضافية، وليست قيمة سرّ أبدًا).

يعتمد التنقل بين الصفحات على مؤشر (cursor). يحمل `pagination` القيم `limit` و`total` (عدد الإدخالات المطابقة للمرشحات) و`has_next`، و`next_cursor` ما دامت هناك صفحات تالية. مرّره في `cursor` للحصول على الصفحة التالية. والمؤشر الذي لم تُعِده هذه الواجهة يعيد `422`.

```json
{
  "success": true,
  "data": [
    {
      "id": "…",
      "created_at": "2026-11-25T10:02:11Z",
      "workspace_id": "…",
      "action": "create",
      "resource_type": "api_key",
      "resource_id": "…",
      "actor_type": "user",
      "actor_id": "…",
      "details": {"name": "support-backend", "role": "member", "scopes": ["agents:read", "agents:run"]}
    }
  ],
  "pagination": {"limit": 50, "total": 1, "has_next": false, "has_previous": false}
}
```

## ما يعرضه الإدخال

يعرض `audit:read` من فعل ماذا، وبأي مورد، ومتى، على مستوى المؤسسة (أو مساحة عمل المفتاح). ويحمل `details` معلومات عن الإجراء: أسماء مفاتيح API وأدوارها ونطاقاتها، ومسارات المشاريع والملفات، والأداة ومجموعة MCP المستخدمة، والنطاق والمسار لطلب مرفوض. ولا يحمل أبدًا قيمة سرّ أو مفتاحًا أو كلمة مرور. ويُختصر حقلان للقرّاء:

- `login_failed`: يُخفى البريد المكتوب فلا يظهر منه إلا الحرف الأول والنطاق (`j***@example.com`).
- إيقاف نقاط خطافات الويب: لا يظهر من العنوان إلا البروتوكول والمضيف (`https://hooks.example.com`).

تُسجَّل الطلبات المرفوضة (`scope_denied`) مرة واحدة لكل مفتاح ونطاق ومسار في الدقيقة (إعداد المنصة `audit.scope_denied_dedupe_seconds`)، حتى لا يُغرق مفتاحٌ يعيد المحاولة في حلقةٍ السجلَّ.

## قراءة سرّ من أسرار المشروع

كل قراءة لقيمة سرّ في مشروع تكتب إدخالًا واحدًا قبل أن تُعاد القيمة: `action` قيمته `secret_read`، و`resource_type` قيمته `project_secret`، و`resource_id` هو معرّف المشروع، والقارئ في `actor_type`/`actor_id` (`user` لمالك أو مسؤول سجّل دخوله، كمن يكشف القيمة في Studio؛ و`api_key` لمفتاح يحق له قراءة القيم: مفتاح يحمل `secrets:read`، أو مفتاح بدور `admin` يستطيع تغيير المشروع أيضًا). ويحمل `details` دائمًا الحقل `project` (المعرّف النصي للمشروع)، و`secret` (اسم السرّ، لا قيمته أبدًا)، و`via` (`rest`، وهو ما يستخدمه Studio أيضًا، أو `mcp`)، و`peer_label` (تسمية الجلسة، أو `null` إن لم تكن هناك جلسة). وكل كشف في Studio قراءةٌ جديدة وإدخال جديد.

ويكتب تعيين السرّ أو حذفه إدخالًا واحدًا كذلك (`secret_set` أو `secret_delete`، بنفس `resource_type` وبنفس حقول `details`)، والفاعل هو الشخص أو مفتاح API، فيظهر المفتاح الذي يحمل `secrets:write` بمعرّفه.

```bash
curl "$AURATEAM_BASE_URL/v1/audit?action=secret_read&resource_type=project_secret" \
  -H "Authorization: Bearer $AURATEAM_API_KEY"
```

## عناوين الاتصال الصوتي

قيمة `resource_type` هي `voice_address`، وقيمة `action` إحدى: `voice_address.created` أو `voice_address.updated` أو `voice_address.enabled` أو `voice_address.disabled` أو `voice_address.deleted`. يحمل `details` الحقول `kind` و`value` و`agent_id` و`enabled`، وعند التغيير `changed` (الحقول التي تغيّرت). وعندما يكون السبب تغيّرًا في الوكيل، تكون قيمة `details.reason` هي `agent_archived` أو `agent_restored` أو `agent_deleted` (ويُسجَّل `voice_address.disabled` للعنوان الذي كان مفعّلًا، و`voice_address.deleted` لعنوان SIP الذي يفقده الوكيل المحذوف)، وتكون `agent_id` هي ذلك الوكيل.

## القواعد التي تُعطى للوكيل

تكون `action` هي `agent.rules_setting` و`resource_type` هو `agent` عند تغيّر [الإعداد `rules` للوكيل](../agents/configure-an-agent.md) عبر الواجهة البرمجية (تحديث، أو إنشاء أو قالب بقيمة `mandatory_only`، أو مشاركة مع تجاوز). وتحمل `details` القيمتين `from` و`to` (`all` أو `mandatory_only`).

وتكون `action` هي `agent.workspace_remove` و`resource_type` هو `agent` عند إزالة وكيل مُشارَك من مساحة عمل (ومساحة العمل في السجل هي التي أُزيل منها).

## ملاحظات

- يُسجَّل إنشاء مفاتيح API وإلغاؤها في المعاملة نفسها التي يتم فيها التغيير: إذا تعذّرت كتابة الإدخال فلن يُنشأ المفتاح ولن يُلغى.
- الإدخالات المكتوبة قبل تسجيل مساحات العمل يكون `workspace_id` فيها فارغًا، فلا يراها إلا المستدعون على مستوى المؤسسة.
