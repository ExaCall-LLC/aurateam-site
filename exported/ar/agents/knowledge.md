# قواعد المعرفة والملفات

تحفظ قاعدة المعرفة مستنداتك ليبحث فيها الوكيل أثناء إعداد إجابته (التوليد المعزَّز بالاسترجاع). ارفع ملفًا، وأضفه إلى قاعدة معرفة، ثم اربط قاعدة المعرفة بالوكيل.

## 1. رفع ملف

```bash
curl -X POST "$AURATEAM_BASE_URL/v1/files?workspace_id=$WORKSPACE_ID" \
  -H "Authorization: Bearer $AURATEAM_API_KEY" \
  -F "file=@./pricing.pdf"
```

- الحد الأقصى للحجم 100 ميغابايت افتراضيًا، وما يتجاوزه يعيد (`413 FILE_TOO_LARGE`).
- لا تُخزَّن الملفات المكررة: رفع محتوى مطابق بايتًا ببايت يعيد الملف المخزَّن مع `deduplicated: true`.
- يتحقق `GET /v1/files/check-duplicate?checksum=<sha256>` من التكرار قبل الرفع، ويعرض `GET /v1/files/stats` الإجماليات.
- يعيد `GET /v1/files/{file_id}/download` رابط تنزيل مؤقتًا (صالحًا 15 دقيقة افتراضيًا؛ ويمكنك ضبط `expires_in` بين 60 و86400 ثانية).
- لا يمكن حذف ملف تستخدمه قاعدة معرفة (`409 FILE_IN_USE`).

## 2. إنشاء قاعدة معرفة

```bash
curl -X POST "$AURATEAM_BASE_URL/v1/knowledge-bases" \
  -H "Authorization: Bearer $AURATEAM_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"name": "Product docs", "workspace_id": "'"$WORKSPACE_ID"'"}'
```

- `workspace_id`: احذفه (مع مستدعٍ ذي صلاحية على مستوى المؤسسة) لإنشاء قاعدة معرفة تستخدمها جميع مساحات العمل.
- `chunk_strategy` (القيمة الافتراضية `fixed`): طريقة التقطيع، أو `recursive`.
- `chunk_size` (القيمة الافتراضية `512`): من 64 إلى 4096.
- `chunk_overlap` (القيمة الافتراضية `50`): يجب أن يكون أصغر من `chunk_size`.
- `embedding_model` (القيمة الافتراضية للمنصة).

لا يمكن تغيير إعدادات التقطيع والتضمين (embedding) بعد أن تحتوي قاعدة المعرفة على مستندات (`409 KB_HAS_DOCUMENTS`).

## 3. إضافة المستندات

```bash
curl -X POST "$AURATEAM_BASE_URL/v1/knowledge-bases/$KB_ID/documents" \
  -H "Authorization: Bearer $AURATEAM_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"file_id": "<file id>"}'
```

تُفهرَس المستندات في الخلفية على أحد العمّال، وتنتقل حالتها `status` من `pending` إلى `processing` ثم إلى `indexed` (أو `failed`). ولا يضيع المستند عند إعادة تشغيل الخادم أو نشر إصدار جديد: إذا توقف الخادم الذي يفهرسه، يفهرسه خادم آخر من البداية (وتُكتب أجزاؤه مرة واحدة فقط، لا مرتين). وإذا طُلبت إعادة الفهرسة أثناء فهرسة المستند، تحلّ محلها، ولا تكتب الفهرسة
السابقة شيئًا. وتُدعم الصيغ الشائعة مثل PDF وDOCX وXLSX وCSV وJSON وMarkdown والنص العادي. ولمعالجة مستند من جديد، استدعِ `POST /v1/knowledge-bases/{kb_id}/documents/{doc_id}/reindex`.

ويمكن أن يكون الموقع الإلكتروني مصدرًا أيضًا، فتصبح صفحاته مستندات تحتفظ بعناوينها. راجع [المواقع الإلكترونية مصدرًا للمعرفة](websites.md).

## 4. تجربة البحث

```bash
curl -X POST "$AURATEAM_BASE_URL/v1/knowledge-bases/$KB_ID/search" \
  -H "Authorization: Bearer $AURATEAM_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"query": "What does the Pro plan cost?", "limit": 5}'
```

يجمع البحث بين المطابقة بالمعنى (البحث المتجهي) والمطابقة بالكلمات المفتاحية. القيمة الافتراضية لـ `limit` هي 10 (والحد الأقصى 50).

## 5. الربط بالوكيل

```bash
curl -X POST "$AURATEAM_BASE_URL/v1/agents/$AGENT_ID/knowledge-bases" \
  -H "Authorization: Bearer $AURATEAM_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"kb_id": "'"$KB_ID"'"}'
```

عندما يكون `config.settings.search_knowledge` مفعّلًا (وهو كذلك افتراضيًا)، يحصل الوكيل على أداة `search_knowledge`. وفي المكالمات يتاح البحث نفسه للنموذج الصوتي. ويُقيَّد حجم كل نتيجة بحث تُقدَّم للوكيل للحفاظ على صِغر السياق.
