# الوضع 2: استخدم بيئة الصوت الخاصة بك

في الوضع 2، تشغّل بوابة الصوت الخاصة بك المحرّك وتنقل الصوت كله. أما AuraTeam فتجهّز الجلسة (التعليمات، والصوت، والأدوات، والافتتاحية، والحدود)، وتجيب عن استدعاءات الأدوات عبر وكيلك، وتحفظ سجل المكالمة، وتُجري التحليل.

استخدم الوضع 2 إذا كانت لديك بالفعل منظومة صوتية تديرها (مثل وكيل LiveKit أو خدمة SIP خاصة بك) وتريد أن تكون AuraTeam هي العقل المدبّر.

## الوصول

استخدم مفتاح API بنطاق الصلاحية `voice_gateway` (وتعمل كذلك المفاتيح القديمة التي تحمل `*`). والمفتاح الذي لا يحمل إلا `voice_gateway` لا يصل إلا إلى `/v1/voice/sessions`. المفاتيح ذات النطاق الافتراضي `all:all` مرفوضة، لأن الجلسة تتضمن تعليمات الوكيل كاملة. أنشئ مفتاحًا مخصصًا لهذا الغرض:

```bash
curl -X POST "$AURATEAM_BASE_URL/v1/api-keys" \
  -H "Authorization: Bearer $AURATEAM_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"name": "voice-gateway", "workspace_id": "'"$WORKSPACE_ID"'", "scopes": ["voice_gateway"]}'
```

## دورة حياة الجلسة

1. **التجهيز:** `POST /v1/voice/sessions`
2. **الأدوات:** `POST /v1/voice/sessions/{session_id}/tools/{name}` كلما استدعى المحرّك أداة.
3. **الحفظ المباشر:** `POST /v1/voice/sessions/{session_id}/events` مرة كل 10 ثوانٍ على الأقل.
4. **التسجيل** (اختياري): `POST /v1/voice/sessions/{session_id}/recording`
5. **الإنهاء:** `POST /v1/voice/sessions/{session_id}/complete`

تشغل الجلسة المجهَّزة إحدى خانات المكالمات المتزامنة في مؤسستك إلى أن تنهيها.

## 1. تجهيز الجلسة

```bash
curl -X POST "$AURATEAM_BASE_URL/v1/voice/sessions" \
  -H "Authorization: Bearer $GATEWAY_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "agent_id": "'"$AGENT_ID"'",
    "engine": "openai_realtime",
    "channel": "phone",
    "call_id": "call-7",
    "caller": {"number": "+966500000001", "name": "Sara"},
    "variables": {"plan": "gold"},
    "overrides": {"recording_notice": false}
  }'
```

> **أسماء المحرّكات تختلف في الوضع 2.** استخدم `openai_live` أو `openai_realtime` أو `elevenlabs` أو `cascade` أو `turn`. فمحرّك OpenAI Realtime هنا اسمه `openai_realtime` (وليس `openai`).

يمكن أن يضبط `overrides` الحقول `style_id` و`style` و`dialect_policy` و`delegate_output` و`voice` و`recording_notice` لهذه المكالمة. وهناك حقلان اختياريان في المستوى الأعلى: `direction` (‏`inbound` أو `outbound`) و`called_number`.

ولا تُفتح جلسة إذا لم يبقَ رصيد (`402 CREDIT_EXHAUSTED`) أو بُلغ حد المكالمات المتزامنة (`429 VOICE_CALL_LIMIT`).

تتضمن الاستجابة (`201`) كل ما تحتاجه بوابتك:

- `session_id` (معرّف المكالمة)، و`agent_session_id`، و`agent`، و`engine`.
- `instructions` و`model` و`voice` و`language` و`opening`، وكائن `session` بالصيغة الأصلية للمحرّك.
- `tools` (مخططات JSON) و`tool_names`.
- `waiting`، و`conversation` (سياسة مؤقتات الصمت)، و`recording`، و`loudness`، و`style`.
- `limits` (الحد الأقصى لمدة المكالمة بالثواني، ومهلة الخمول، والفاصل بين نقاط الحفظ، وغيرها).
- `credentials`: إما `sdk_ephemeral` (سرّ قصير الأجل محمَّل مسبقًا بالجلسة، لمحرّكي `elevenlabs` و`openai_realtime`)، وإما `gateway_key` (تستخدم بوابتك مفتاحها الخاص لدى المزوّد، لمحرّكات `openai_live` و`cascade` و`turn`). ولا تُعاد أبدًا مفاتيح المزوّدين المخزّنة لدى مؤسستك. التعليمات المركبة وسر العميل لخادمك فقط، فلا تمررها إلى المتصفح.
- `endpoints`: روابط الأدوات والأحداث والإنهاء.

## 2. الإجابة عن استدعاءات الأدوات

```bash
curl -X POST "$AURATEAM_BASE_URL/v1/voice/sessions/$SESSION_ID/tools/ask_agent" \
  -H "Authorization: Bearer $GATEWAY_KEY" \
  -H "Content-Type: application/json" \
  -d '{"arguments": {"question": "Where is my order?"}}'
```

الأدوات ومعاملاتها ومن يستخدمها:

- `search_knowledge` (المعامل `query`): تستخدمها المحرّكات الفورية والمحرّك بالأدوار.
- `ask_agent` (المعامل `question`): تستخدمها المحرّكات الفورية والمحرّك بالأدوار.
- `mcp_…` (معاملات الأداة نفسها): أدوات [MCP](mcp-tools-in-calls.md) الخاصة بالوكيل، وتظهر في `tool_names` للجلسة.
- `calculate` (المعامل `expression`): متاحة عندما يفعّل الوكيل الآلة الحاسبة.
- `delegate` (المعامل `message`، واختياريًا `heard`: كلام المتصل): في GPT-Live، تعيد إجابة الوكيل مقسَّمة إلى `parts`.
- `agent_turn` (المعامل `text`): في محرّك السلسلة، وهي مرحلة الوكيل.
- `waiting_line` (كلها اختيارية: `caller` و`query` و`tool` و`prior` و`index`): عبارة انتظار مولَّدة.
- `end_call` (المعاملان `reason` و`farewell`): عندما ينهي الوكيل المكالمة.
- `transfer_call` و`send_dtmf` و`play_audio` و`take_message` و`open_ticket` (معاملاتها كما في مخطط الأداة ضمن `tools`): [إجراءات المكالمة](call-actions.md) الخاصة بالوكيل. والخطوة التي على بوابتك تنفيذها يأتي جوابها بـ `action` (‏`transfer` أو `dtmf` أو `play`) و`control_event`. ولا تعمل `send_dtmf` و`play_audio` إلا مع `gateway_id` مسجَّل لهما، وإلا أعادتا `ok: false`.

أرسل `"stream": true` لتستقبل أحداث Server-Sent Events: ‏`progress` (ما يُقال أثناء الانتظار)، ولأداة `agent_turn` أيضًا `delta` و`tool_start` و`tool_end` (‏`{"text": …}`)، ثم `result` أو `error` (‏`{code, message}`). وتعيد الأداة غير المتاحة الخطأ `404 VOICE_TOOL_NOT_FOUND`. أما البحث الذي يفشل فيعيد `ok: false` مع عبارة اعتذار قصيرة ينطقها المحرّك.

## 3. حفظ التقدّم

```json
{"events": [
  {"type": "transcript", "role": "assistant", "text": "Ahlan.", "at": 0.4},
  {"type": "transcript", "role": "user", "text": "Hi", "at": 1.2},
  {"type": "barge_in", "at": 1.0},
  {"type": "transcript", "role": "assistant", "text": "How can I help?", "at": 1.9, "response_ms": 640}
]}
```

حتى 200 حدث في الطلب الواحد. أنواع الأحداث: `transcript` و`barge_in` و`metrics` و`dtmf` و`call`. والحقل `at` هو عدد الثواني منذ بدء المكالمة. وإذا لم يصل أي شيء عن المكالمة (أحداث، أو طلب أداة، أو التسجيل) لمدة 300 ثانية افتراضيًا (`limits.stale_after_seconds`)، تُوسَم المكالمة بالحالة `interrupted` وتُحتسب تكلفتها. ويظل بإمكانك رفع التسجيل ثم إرسال `complete` مرة واحدة: عندها تُحفظ المكالمة مكتملة ويُحتسب الفرق فقط. أما الأحداث وطلبات الأدوات للمكالمة المنقطعة فتعود بالخطأ `409 VOICE_SESSION_ENDED`. وعند وسم المكالمة ترسل الويب هوك `call.ended` مع `state: "interrupted"` و`result_unknown: true`، وإكمالها يرسل `call.ended` واحدًا آخر، وهو الصحيح. أرسل `duration_seconds` مع `complete`؛ فبدونه تنتهي المكالمة عند آخر لحظة يؤرّخها الحقل `at` في أحداثها، وإلا فعند آخر طلب منك. والمكالمة المنقطعة تُحتسب فقط حتى أحدث قيمة `at` أرسلتها (أو آخر طلب أداة)، لذا أرسل `at` مع أحداثك.

## 4. رفع التسجيل (اختياري)

ارفع التسجيل بطلب multipart في الحقل `file` (بقناتين: المتصل في اليسرى والوكيل في اليمنى؛ بصيغة WAV أو Ogg/Opus أو MP3 أو WebM)، مع الحقل الاختياري `duration_seconds`. ارفعه قبل إنهاء الجلسة. وإذا كان التسجيل معطّلًا لهذه المكالمة، يصلك الخطأ `409 VOICE_RECORDING_DISABLED`.

## 5. الإنهاء

```json
{"ended_by": "hangup", "duration_seconds": 12.5}
```

الحقول الاختيارية: `usage` (استهلاك الرموز في المحرّك، ليُحتسب سعر الرموز في المحرّكات الفورية)، و`error` (يَسِم المكالمة بالفشل)، و`silence_actions` (أعداد `check_in` و`hold_check_in` و`end`)، و`conversation_stats` (أعداد `noise_turns_dropped` و`vad_counted` و`response_resets`، و`vad_failing`: القيمة 1 إذا كان التفريغ النصي معطّلًا في النهاية)، و`loudness`، و`transcript`، و`recording_url`. ويؤدي الإنهاء إلى حفظ المكالمة وتكلفتها، وبدء التحليل، وتحرير خانة المكالمة.

الحقل `duration_seconds` هو مدة المكالمة. وتُحتسب رسوم المنصة على الأقل منها ومن الاستهلاك الذي يبلّغ عنه مزوّد الصوت (قيمة `billed_seconds` في GPT-Live) إن وُجد. أرسل الزمن من بداية المكالمة حتى أقفل الطرف الآخر الخط، أو حتى أنهيتَها أنت، دون وقت إغلاق الاتصالات أو رفع التسجيل. وقيمة `ended_at` هي بداية الجلسة مضافًا إليها هذه القيمة. وإذا لم ترسله امتدت المدة حتى وصول طلب `/complete`، لذلك أرسله دائمًا. وفي GPT-Live تُستخدم `usage.openai_live.billed_seconds` أيضًا لتسعير محرّك الصوت عندما تكون قيمة `usage_confirmed` صحيحة، ولا يُخصم منك أي وقت للمحرّك يتجاوز `duration_seconds`.

## مسؤوليات بوابتك

- تشغيل مؤقتات الصمت الموضّحة في `conversation`، والإبلاغ عمّا حدث في `silence_actions`. راجع [سلوك المحادثة](conversation.md).
- نطق عبارات المنصة كما تحدّدها الجلسة. يحتوي `conversation.lines` على كل عبارة (`check_in` و`hold_check_in` و`end`)، ولكل منها في المحرّكات الفورية كائن `say` فيه أحداث المحرّك التي تُرسل بالترتيب. ويحتوي جواب `end_call` على `farewell_say`، وتحمل أحداث `progress` المتدفقة `say` أيضًا.
- **يتجاهل Eleven Realtime تعليمات `response.create`.** في هذا المحرّك تكون قيمة `say.via` هي `caller_note`: أرسل العبارة عنصرًا نصيًا من المستخدم (ملاحظة بين قوسين)، ثم `response.create` دون أدوات، ولا ترسلها أبدًا في `response.create` مع `instructions`. أما OpenAI Realtime فيتلقى `response_instructions`.
- إذا كانت قيمة `conversation.drop_noise_turns` هي true، فاحذف أدوار المتصل المفرَّغة دون كلمات: احذف العنصر (`conversation.item.delete`)، ولا ترسل `response.cancel` (مع مسح الصوت المنتظر) إلا إذا كان المحرّك يجيب عن ذلك الدور نفسه (طابِق `item_id`)، لا عن دور لاحق.
- ابدأ عدّاد الصمت كما يحدّد `conversation.check_in_from`، وطبّق `conversation.vad_fallback` إذا تعطّل التفريغ النصي. وفي محرّك السلسلة اختر العبارة الثابتة من `conversation.lines` بلغة آخر دور للمتصل.
- إغلاق الخط عندما تجيب `end_call` بالقيمة `action: "hangup"`.
- تطبيق إعدادات `loudness` على صوت الوكيل.

## الأصوات المخصصة في الوضع 2

مع محرّكات `gateway_key`، تحتاج بوابتك إلى معرّف الصوت لدى المزوّد. ولا تعيده AuraTeam إلا لبوابة سجّلها مشغّل المنصة لحساب ذلك المزوّد (`gateway_id`). وإلا فسيصلك الخطأ `409 VOICE_NOT_SHAREABLE`؛ وفي هذه الحالة استخدم محرّكًا من نوع `sdk_ephemeral`.

## عندما يتعذّر فتح المحرّك

يختار التوجيه المصدر عند تركيب الجلسة. إذا لم تستطع بوابتك فتح المحرّك بالبيانات التي أُعطيت لها فاستدعِ `POST /v1/voice/sessions` من جديد مع `failed_source` (قيمة `routing.source` في الإجابة: ‏`aurateam` أو `own:<provider id>`، وليس حساب AuraTeam أبداً) و`failed_session_id` (قيمة `session_id` التي تعذّر فتحها؛ تُنهى كمكالمة فاشلة وتُحرَّر خانتها). تحصل على المصدر التالي الذي لم يُعطَ بعد، أو `503 VOICE_NO_SOURCE_LEFT` إذا لم يبقَ مصدر؛ وإذا لم يكن `failed_source` مما أُعطي للمكالمة فالرد `422`. و`routing.price_per_minute` في الإجابة هو سعر الكتالوج للمصدر، ويسجّله سجل تشغيل المكالمة مع الدقائق التي خدمها. راجع [التوجيه في الصوت الفوري](routing.md). وإذا بدأت مكالمات كثيرة جدًا في اللحظة نفسها فقد يرد هذا الطلب بـ `503 VOICE_BUSY` مع ترويسة `Retry-After`: لم يُفتح شيء، فأعد المحاولة ([عندما تكون الخدمة مشغولة](../limits.md#عندما-تكون-الخدمة-مشغولة)).
