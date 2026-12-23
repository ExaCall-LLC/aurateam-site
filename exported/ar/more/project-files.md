# ملفات المشروع ومعرفة المشروع

لكل مشروع **ملفاته** الخاصة (شجرة مجلدات: `docs/spec.md` و`data/export.csv` …) و**قاعدة معرفة** خاصة به تُغذّى من هذه
الملفات. يستخدمها الأشخاص من AuraTeam Studio أو عبر الواجهة البرمجية، ويستخدمها الوكلاء الخارجيون (Claude Code وCodex)
عبر MCP بمفتاح المشروع، ويستخدمها وكلاء AuraTeam المعيَّنون في المشروع كأدوات.

## الرفع والعرض والنقل والحذف

```bash
curl -X POST "$AURATEAM_BASE_URL/v1/projects/crf/files" -H "Authorization: Bearer $AURATEAM_API_KEY" \
  -F file=@spec.md -F path=docs/spec.md
curl "$AURATEAM_BASE_URL/v1/projects/crf/files?folder=docs/" -H "Authorization: Bearer $AURATEAM_API_KEY"
curl -X POST "$AURATEAM_BASE_URL/v1/projects/crf/files/move" -H "Authorization: Bearer $AURATEAM_API_KEY" \
  -H "Content-Type: application/json" -d '{"from_path": "docs/", "to_path": "archive/docs/"}'
curl -X DELETE "$AURATEAM_BASE_URL/v1/projects/crf/files?path=archive/docs/spec.md" \
  -H "Authorization: Bearer $AURATEAM_API_KEY"
```

- يوجد المجلد ما دام يحتوي ملفًا؛ رفع ملف إلى `a/b/c.md` يُنشئ `a/` و`a/b/`.
- يُرفض المسار الموجود ما لم تُرسل `overwrite=true`. ويُحتفظ بالملف المستبدَل: راجع `GET …/files/versions?path=`.
  ويُحتفظ بالملف المحذوف بالطريقة نفسها.
- الملفات الكبيرة: اطلب رابط رفع (`POST …/files/upload-url {"path": "data/big.zip"}`) ثم أرسل المحتوى إليه بطريقة `PUT`.
  الرابط يعمل مرة واحدة وتنتهي صلاحيته. ويمكن لمتصفح على أي موقع إرسال `PUT` إليه (دون مفتاح ودون ملفات تعريف الارتباط)، فتستطيع صفحتك إرسال الملف بنفسها. أما التنزيل فعبر `GET …/files/download?path=` (رابط تنتهي صلاحيته).

## المعرفة

تُضاف إلى قاعدة معرفة المشروع عند رفعها ملفاتُ الأنواع المذكورة في إعداد **إضافة ملفات المشروع إلى المعرفة** (Markdown
والنصوص وPDF وWord وCSV وJSON افتراضيًا)، ويمكنك حصر ذلك في مجلدات مثل `kb/`. أضف أي ملف أو أزله بـ
`POST …/files/index {"path": "…", "index": true}`. اعرض الحالة بـ `GET …/knowledge` وابحث بـ
`POST …/knowledge/search {"query": "…"}` (وفي MCP: `project_search_knowledge`).
وأضف موقعًا إلكترونيًا بـ `POST …/knowledge/sources {"url": "https://…"}`: راجع [المواقع الإلكترونية مصدرًا للمعرفة](../agents/websites.md).

## من يحق له ماذا

- كل من يستطيع فتح المشروع يقرأ ملفاته. أما تغييرها فيحتاج دورًا ضمن **أدوار الكتابة** في المشاريع.
- مفتاح المشروع لا يصل إلا إلى مشروعه.
- وكيل AuraTeam المعيَّن يقرأ ملفات المشاريع المعيَّن فيها، ولا يكتب إلا إذا سمح تعيينه بالكتابة، ولا يكتب أبدًا أثناء
  خدمة مستخدم نهائي، ولا يغيّر إلا الملفات التي كتبها بنفسه. ومع بيئة معزولة (sandbox) يمكنه نسخ ملف إليها وحفظ النتائج
  في المشروع، دون أن تحصل البيئة المعزولة على مفاتيح التخزين.

الحدود والإعدادات: [الحدود](../limits.md)، الإعدادات ← الملفات ← ملفات المشروع.
