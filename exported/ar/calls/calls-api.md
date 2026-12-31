# واجهة المكالمات (Calls API)

تُحفظ كل مكالمة صوتية في **سجل مكالمة** يضم: من اتصل، وأي محرّك أجاب، ونص المحادثة، والتكلفة، والتسجيل، والتحليل. وتظهر المكالمات في القائمة وهي ما تزال جارية.

> تأتي المكالمات من نظامك الهاتفي أو من بوابتك، ويمكن لـ AuraTeam أيضًا أن تجريها: راجع [المكالمات الصادرة](../voice/outbound-calls.md). ويمكن لبوابة خاصة بك أن تطلب الأرقام أيضًا، ثم تبث المكالمة بعد الرد عليها إلى AuraTeam ([الوضع 1](../voice/mode-1-stream.md))، أو تديرها في [الوضع 2](../voice/mode-2-sessions.md). ويبيّن الحقل `direction` اتجاه المكالمة.

## عرض قائمة المكالمات

```bash
curl "$AURATEAM_BASE_URL/v1/voice/calls?agent_id=$AGENT_ID&started_from=2026-11-01T00:00:00Z&sentiment=negative" \
  -H "Authorization: Bearer $AURATEAM_API_KEY"
```

عوامل التصفية المتاحة:

- `agent_id` و`workspace_id`: لحصر النتائج في وكيل أو مساحة عمل محددة.
- `started_from` و`started_to`: أوقات بصيغة ISO (البداية مشمولة، والنهاية غير مشمولة).
- `sentiment`: إحدى القيم `positive` أو `neutral` أو `negative`.
- `frustration`: إحدى القيم `low` أو `moderate` أو `high`.
- `success`: إحدى القيم `true` أو `false` أو `unknown`.
- `delegate_output` و`dialect` و`style_id`: إعدادات الصوت التي استُخدمت في المكالمة.
- `usage_mark`: إحدى القيم `usage_missing` أو `usage_estimated` أو `usage_low`: مكالمات المتصفح على OpenAI المعلَّمة بشأن استهلاك الرموز ([تكلفة المكالمة](call-cost.md)).
- `page` و`limit` و`order`: قيمة `limit` هي 20 افتراضيًا و100 على الأكثر (إعداد في المنصة)، وتأتي الأحدث أولًا.

لا تطابق عوامل تصفية المشاعر والإحباط والنجاح إلا المكالمات التي اكتمل تحليلها. ومفتاح مساحة العمل لا يرى إلا مكالمات مساحته.

يتضمن كل عنصر في القائمة الحقول الموضحة أدناه، مع ملخص قصير في `analysis`. ولا يتضمن `transcript` و`variables` و`instructions` و`initiation` و`call_actions` و`briefing` و`avg_response_ms`: اقرأ المكالمة الواحدة للحصول عليها.

## جلب مكالمة واحدة

```bash
curl "$AURATEAM_BASE_URL/v1/voice/calls/$CALL_ID" -H "Authorization: Bearer $AURATEAM_API_KEY"
```

- `id`: معرّف المكالمة (يظهر في خطافات الويب (webhooks) باسم `call_id`).
- `agent_id` و`workspace_id` و`session_id` و`end_user_id`: الجهة المعنية بالمكالمة ومكانها.
- `state`: إحدى القيم `in_progress`، أو `completed`، أو `failed` (لم يبدأ المحرّك إطلاقًا، راجع `error`)، أو `interrupted` (أُعيد تشغيل المنصة أثناء المكالمة، أو تعذّر حفظها عند انتهائها، ويُحتفظ بما حُفظ منها).
- `error`: سبب عدم بدء أو عدم اتصال المكالمة التي حالتها `failed`.
- `gateway_call_id`: معرّف المكالمة لدى بوابتك، إن وُجد.
- `engine` و`channel` و`direction` و`language` و`models`: طريقة سير المكالمة. وقيمة `channel` هي `voice_phone` أو `voice_stream` (مكالمة هاتفية، وأيهما يتوقف على المحرّك) أو `voice_browser` أو `voice_live`.
- `started_at` و`ended_at` و`duration_seconds`: التوقيت. تنتهي مدة المكالمة حين تنتهي عند الطرف الآخر: عندما يقفل الخط، أو، إذا أنهاها وكيلك أو AuraTeam، بعد سماع آخر كلماته وإنهاء المكالمة. ولا يُحتسب الوقت الذي يستغرقه إغلاق الاتصالات أو حفظ السجل. وعند انتهاء مهلة الخمول تنتهي المكالمة عند آخر نشاط من أي من الطرفين: آخر ما وصل من الطرف الآخر، أو آخر ما أُرسل إليه من صوت الوكيل. وقيمة `ended_at` هي `started_at` مضافًا إليها `duration_seconds` (وللمكالمة `interrupted` راجع `state`).
- `ended_by`: من أنهى المكالمة أو ما الذي أنهاها، مثل `hangup` أو `agent` أو `no_response` أو `max_duration` أو `idle_timeout` أو `engine_unavailable` أو `credit_exhausted`.
- `end_reason`: السبب الذي ذكره الوكيل حين أنهى المكالمة، أو سبب إنهاء المنصة لها (مثل نفاد الرصيد).
- `agent_version`: في المكالمات التي بدأت على [إصدار مختار أو على المسودة](../agents/versions.md#تجربة-إصدار-آخر-أو-المسودة-في-مكالمة-من-المتصفح) فقط: ‏`"draft"` أو رقم الإصدار.
- `resumed_from`: المكالمة التي تتابعها هذه، حين ضغط الوكيل أرقامًا أو شغّل صوتًا وعادت المكالمة (`ended_by: resumed` للجزء الأول). وإلا فارغ.
- `transfer_leg_seconds`: ثواني ساق التحويل الموصولة (من التسليم حتى نهايتها، وتشمل زمن الرنين)، وتُحتسب للفوترة. فارغ إن لم يكن هناك تحويل.
- `turns` و`avg_response_ms`: عدد أدوار المتصل، ومتوسط زمن الرد.
- `transcript`: بالصيغة `[{role, text, at, response_ms}]`؛ حيث `at` عدد الثواني منذ بداية المكالمة، و`response_ms` الزمن بين آخر كلمة قالها المتصل وأول صوت صدر عن الوكيل.
- `variables`: قيم المتغيرات العامة ومصدر كل منها.
- `initiation`: نتيجة webhook البدء الخاص بك.
- `instructions`: [تعليمات هذه المكالمة وحدها](../voice/outbound-calls.md#تعليمات-لمكالمة-واحدة) كما كُتبت.
- `briefing`: نص [إحاطة المكالمة](../voice/call-briefing.md) الذي أُعطي للوكيل بعينه.
- `call_action_summary`: عدد إجراءات المكالمة التي نُفّذت (`count` و`by_tool` و`tools`).
- `call_actions`: ما فعله الوكيل أثناء المكالمة: `transfers` و`messages` و`tickets` ([إجراءات المكالمة](../voice/call-actions.md)).
- `style` و`dialect` و`delegate_output`: لقطة من أسلوب التحدث الذي استُخدم.
- `cost`: راجع [تكلفة المكالمة](call-cost.md).
- `interrupted_charge`: للمكالمة التي انقطعت فقط: المبلغ `amount` والعملة `currency` المحتسبان من بدايتها حتى آخر لحظة محفوظة، وعدد الثواني المحتسبة `seconds`، و`added_at_end` إذا اكتملت بعد ذلك.
- `recording`: تفاصيل التسجيل، ويمكنك تنزيله عبر `GET /v1/voice/calls/{call_id}/recording`.
- `analysis`: راجع [التسجيلات والتحليل](../voice/recordings-and-analysis.md).

## إعادة تشغيل التحليل

استخدم `POST /v1/voice/calls/{call_id}/analyze`. راجع [التسجيلات والتحليل](../voice/recordings-and-analysis.md#إعادة-التحليل).

## حفظ مكالمة من المتصفح

المكالمات التي تجري عبر جلسات المتصفح المباشرة أو عبر المحرّك بالأدوار (Turn-based) لا تمر بمسار الصوت في AuraTeam. ولحفظها، أرسل المكالمة بعد انتهائها:

```bash
curl -X POST "$AURATEAM_BASE_URL/v1/agents/$AGENT_ID/voice/calls" \
  -H "Authorization: Bearer $AURATEAM_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "session_id": "<session_id from the browser session>",
    "engine": "elevenlabs",
    "started_at": "2026-11-24T09:38:57Z",
    "ended_by": "hangup",
    "transcript": [
      {"role": "assistant", "text": "Hello, how can I help?", "at": 0.5},
      {"role": "user", "text": "What time do you close?", "at": 3.1}
    ]
  }'
```

- الحقلان `session_id` و`started_at` إلزاميان. وتُحسب المدة من `started_at` حتى وقت إرسال هذا الطلب.
- ما رآه AuraTeam من المكالمة يغلب ما يقوله الطلب. إذا أخذت الجلسة بيانات اعتمادها من نقطة نهاية الجلسة الفورية، فالمحرّك هو الذي صدرت له، ويُحصر وقت البدء ضمن المدة التي كان يمكن لتلك البيانات أن تتصل خلالها. وبيانات الاعتماد التي انتهت صلاحيتها قبل وقت البدء الذي ترسله لا تُستخدم، فهي لم تبدأ تلك المكالمة. وكل بيانات اعتماد تغطي سجلًا واحدًا. ويحتفظ AuraTeam بقيد لكل بيانات اعتماد صدرت (جلستها ومعرّف المستخدم أو المفتاح المسجّل دخوله) إلى أن تنتهي مدة الاحتفاظ (30 يومًا افتراضيًا، وهو إعداد في المنصة)، حتى إن حُذف المستخدم أو المفتاح قبل ذلك. أما المكالمات المبنية على الأدوار فلا تبدأ بعد أول دور شغّله AuraTeam فيها (ويفصل بين مكالمتين سكون أطول من 3 دقائق، وهو إعداد في المنصة).
- أرسل `duration_seconds`، وهي المدة التي قاسها تطبيقك: يكون وقت البدء حينئذ وقت هذا الطلب ناقص تلك المدة، فلا تؤثر ساعة خاطئة على جهازك، ولا يُحتسب عليك أكثر من تلك المدة. لذا سجّل المكالمة بـ `session_id` نفسه الذي كان لبيانات الاعتماد أو للأدوار.
- وعلى مكالمات OpenAI Realtime بمفتاح AuraTeam إرسال استهلاك الرموز `usage` أيضًا: راجع [تكلفة المكالمة](call-cost.md).
- يجب أن يكون `engine` محرّك صوت (`openai` أو `openai_live` أو `openai_realtime` أو `elevenlabs` أو `turn` أو `cascade` أو `openrouter` أو `browser`)، وأي اسم آخر يُسجَّل على أنه `browser`.
- يقبل نص المحادثة ما يصل إلى 400 سطر.
- تعيد الاستجابة (`201`) معرّف التشغيل والمدة والتكلفة، ثم يُجرى التحليل بعد ذلك.

## إنهاء مكالمة جارية

`POST /v1/voice/calls/{call_id}/end`: راجع [التحكم في المكالمات](../voice/call-control.md). ولإلغاء مكالمة بدأتها أنت أو إنهائها استخدم `POST /v1/voice/outbound-calls/{id}/cancel` ([المكالمات الصادرة](../voice/outbound-calls.md)).

## تلقّي الإشعارات

بدلًا من الاستعلام المتكرر، اشترك في [webhooks الخاصة بالمكالمات](webhooks.md).
