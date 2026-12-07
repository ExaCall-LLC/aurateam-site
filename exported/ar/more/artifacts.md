# المستندات التفاعلية (Artifacts): صفحات المشروع وبياناتها المشتركة

**المستند التفاعلي** صفحة HTML تابعة لمشروع: سجلّ متابعة أو لوحة مؤشرات أو قائمة مهام. ينشره الوكلاء (عبر MCP)
والأشخاص (عبر الواجهة البرمجية)، ويفتحه كل أعضاء المشروع من AuraTeam Studio. يحتفظ كل مستند بجميع إصداراته،
وبقاعدة بيانات صغيرة خاصة به من **المجموعات** (سجلات JSON) تقرؤها الصفحة وتكتب فيها.

## نشر صفحة

```bash
curl -X POST "$AURATEAM_BASE_URL/v1/projects/chief-sa/artifacts" \
  -H "Authorization: Bearer $AURATEAM_API_KEY" -H "Content-Type: application/json" \
  -d '{"slug": "ledger", "title": "Ledger", "html": "<!doctype html><html><head></head><body>…</body></html>"}'
```

أول نشر لمعرّف (slug) يُنشئ المستند، وكل نشر بعده يضيف إصدارًا جديدًا. اعرض الإصدارات عبر
`GET …/artifacts/ledger/versions`، واستعد إصدارًا قديمًا عبر `POST …/versions/{n}/restore` (يصبح أحدث إصدار، ولا
يضيع شيء). أما `DELETE …/artifacts/ledger` فيؤرشف الصفحة: لا تعود تُعرض، ونشر المعرّف نفسه مرة أخرى يعيدها.

## استخدام البيانات في الصفحة

أضف المساعد واستخدم `aura.data`:

```html
<script src="/_sdk/artifact.js"></script>
<script>
  const { items } = await aura.data.query("rows", { where: { status: "open" }, limit: 100 });
  await aura.data.set("rows", "r1", { title: "First", status: "open" });   // إنشاء أو استبدال
  await aura.data.update("rows", "r1", { status: "done" });               // دمج الحقول
  await aura.data.delete("rows", "r1");
  await aura.data.batch([{ op: "set", collection: "rows", doc_id: "r2", data: { title: "Second" } }]);
</script>
```

تخبر `aura.canWrite()` الصفحةَ هل يحق لمن يشاهدها تغيير البيانات (الإعداد `artifacts.data_write_roles`)، ومن
يملك القراءة فقط يحصل على `403` عند الكتابة. والسجلات نفسها متاحة عبر الواجهة البرمجية
(`/v1/projects/{project}/artifacts/{artifact}/data/{collection}/…`) وعبر أدوات MCP (`artifact_data_*`).

## كيف تُعرض الصفحات (الأمان)

الصفحات محتوى غير موثوق، لذلك لا تعمل أبدًا على عنوان Studio ولا على عنوان الواجهة البرمجية. يطلب Studio تذكرة
تُستخدم مرة واحدة (`POST …/artifacts/{a}/view-ticket`) ويعرض الصفحة من `apps.aurateam.ai` داخل إطار معزول.
تحصل الصفحة على مفتاح قصير العمر لا يفتح إلا مجموعاتها هي، ويجدّده المساعد عبر Studio. ويمكن للصفحة تحميل
المكتبات من شبكات التوزيع المذكورة في `artifacts.extra_sources`، ولا يمكنها إرسال البيانات إلا إلى AuraTeam.

## أدوات MCP

`artifact_list`، `artifact_publish`، `artifact_read`، `artifact_data_get`، `artifact_data_set`،
`artifact_data_update`، `artifact_data_delete`، `artifact_data_query`، `artifact_data_batch` (مجموعة الأدوات
`artifacts`، ويمكن لمفاتيح المشاريع استخدامها).

## الحدود

حجم الصفحة وحجم السجل وعدد السجلات لكل مستند وحجم الدفعة وحجم الصفحة الواحدة من النتائج كلها إعدادات منصة ضمن
الفئة `artifacts` (انظر [الإعدادات](../settings.md)).
