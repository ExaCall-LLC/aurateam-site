# التسجيلات وتحليل المكالمات

## التسجيلات

تُسجَّل المكالمات افتراضيًا في ملف واحد ثنائي القناة (ستيريو): المتصل في القناة اليسرى والوكيل في اليمنى. ولا يُسجَّل صوت الوكيل الذي لم يسمعه المتصل (لأن مقاطعةً قطعته).

المكالمات التي تُحفظ لها تسجيلات:

- كل مكالمة تمر عبر بث الصوت في AuraTeam، على كل محرّكات البث (Eleven Realtime وOpenAI Realtime وGPT-Live وHUMAIN ومحرّك السلسلة Pipeline): المكالمات الهاتفية، ومكالمات الاختبار من Studio، واتصالات البث من تطبيقك.
- مكالمات الوضع 2، إذا رفعت بوابتك الملف.
- لا تُسجَّل: جلسات المتصفح المباشرة (يتصل المتصفح بالمزوّد مباشرة، عبر WebRTC مثلًا، فلا يصل الصوت إلى AuraTeam أصلًا)، والمكالمات القائمة على الأدوار (turn-based).

### إعدادات الوكيل

الإعداد `config.voice.recording`:

- `enabled`: القيمة `false` تعطّل التسجيل لهذا الوكيل. ولا يستطيع الوكيل تفعيل التسجيل إذا كانت المنصة قد عطّلته.
- `retention_days`: مدة الاحتفاظ بالتسجيلات. الافتراضي 90 يومًا، والحد الأقصى 365 (وتُرفض القيمة الأعلى بالخطأ `422`). وكلاهما إعداد في المنصة.
- `notice_enabled`: الإعلان عن التسجيل في بداية المكالمة (معطّل افتراضيًا).
- `notice`: نص الإعلان (حتى 500 حرف).

التنبيه الافتراضي هو "This call may be recorded for quality and training purposes." متبوعًا بنسخة عربية. وبعض القوانين تشترط مثل هذا التنبيه، فتحقّق مما ينطبق عليك. ويمكن لمكالمة بعينها تفعيل التنبيه أو تعطيله عبر `recording_notice` في رسالة البدء (مثلًا إذا كان نظام الهاتف لديك قد أعلن عن التسجيل مسبقًا).

### تنزيل تسجيل

```bash
curl "$AURATEAM_BASE_URL/v1/voice/calls/$CALL_ID/recording" -H "Authorization: Bearer $AURATEAM_API_KEY"
```

تتضمن الاستجابة رابطًا مؤقتًا `url`، ومدة صلاحيته `expires_in` بالثواني (5 دقائق افتراضيًا)، إلى جانب تفاصيل التسجيل: `format` و`content_type` و`sample_rate` و`channels` و`duration_seconds` و`size_bytes` و`retention_days` و`truncated` و`expires_at` (موعد حذف التسجيل نفسه، لا موعد توقف الرابط). والصيغة الافتراضية هي Ogg/Opus (`audio/ogg`)؛ واعتمد دائمًا على `content_type` المُعاد.

- `404 RECORDING_NOT_FOUND`: لا يوجد تسجيل لهذه المكالمة.
- `410 RECORDING_EXPIRED`: حُذف التسجيل بانتهاء مدة الاحتفاظ به.

## تحليل المكالمة

بعد كل مكالمة، تقرأ AuraTeam نص المحادثة وتكتب تحليلًا له. والتحليل مفعّل افتراضيًا ويعمل على جميع المحرّكات.

تجد النتيجة في `analysis` ضمن استجابة `GET /v1/voice/calls/{call_id}`:

- `status`: القيمة `completed`، أو `failed` (انتهاء المهلة أو خطأ في النموذج)، أو `skipped` (لا يوجد نص مفرَّغ).
- `error`: سبب الحالة `failed` أو `skipped`.
- `summary`: جملتان أو ثلاث: سبب الاتصال، وما حدث، وما الخطوة التالية.
- `sentiment`: القيمة `positive` أو `neutral` أو `negative`.
- `frustration`: القيمة `low` أو `moderate` أو `high`.
- `success` و`success_reason`: هل حققت المكالمة هدفها، ولماذا.
- `data`: حقولك المخصصة (انظر أدناه).
- `dialect_adherence` و`dialect_reason`: درجة من 0 إلى 100 عندما تستخدم المكالمة أسلوب تحدث بلهجة.
- `model` و`cost` و`analyzed_at`: كيف أُنتج التحليل ومتى.

### تخصيص التحليل

الإعداد `config.voice.analysis`:

```json
"analysis": {
  "enabled": true,
  "summary_instructions": "One sentence on the reason for the call and one on the outcome.",
  "success_criteria": "The caller booked an appointment or was told the next available date.",
  "data_fields": [
    {"name": "appointment_date", "description": "The booked date, if any", "type": "string"},
    {"name": "follow_up_needed", "description": "Whether a human must call back", "type": "boolean"}
  ]
}
```

- `data_fields`: حتى 20 حقلًا في المجموع افتراضيًا. يتكوّن `name` من أحرف لاتينية صغيرة وأرقام وشرطات سفلية، وقيمة `type` هي `string` أو `number` أو `integer` أو `boolean`.
- `model`: معرّف النموذج المستخدم في التحليل. إذا تُرك فارغًا يُستخدم نموذج التحليل الخاص بالمنصة، وإلا فنموذج الوكيل.
- `accent_judge`: تقييم لكنة الوكيل أيضًا بالاستماع إلى التسجيل.

### إعادة التحليل

```bash
curl -X POST "$AURATEAM_BASE_URL/v1/voice/calls/$CALL_ID/analyze" -H "Authorization: Bearer $AURATEAM_API_KEY"
```

يعيد هذا الطلب تشغيل التحليل بإعدادات الوكيل الحالية، حتى لو كان التحليل التلقائي معطّلًا (افتراضيًا حتى 30 مرة في الدقيقة لكل مؤسسة). ويُرسل كل تحليل [webhook `call.analyzed`](../calls/webhooks.md).

يمكنك تصفية قائمة المكالمات حسب `sentiment` و`frustration` و`success`. راجع [واجهة المكالمات](../calls/calls-api.md).
