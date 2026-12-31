# ربط عميل AG-UI

[AG-UI](https://docs.ag-ui.com/introduction) معيار مفتوح لبثّ عمل الوكيل إلى الشاشة: النص أثناء كتابته، واستدعاءات الأدوات، والموافقات، والأخطاء. يشغّل `POST /v1/agents/{agent_id}/ag-ui` وكيلك ويبثّ أحداث AG-UI، فيستطيع أي عميل AG-UI (العميل الرسمي `@ag-ui/client` وCopilotKit وغيرهما) التحدث معه. هو التشغيل نفسه في [إرسال رسالة](../getting-started/send-a-message.md): تسجيل الدخول نفسه، وصلاحية `agents:run`، وقواعد مساحة العمل، والرصيد، والجلسات، والحواجز، و[موافقات الأدوات](tool-approvals.md). أما نقطة إرسال الرسائل الحالية فلا تتغيّر.

## الربط عبر `@ag-ui/client`

```bash
npm install @ag-ui/client
```

```javascript
import { HttpAgent } from "@ag-ui/client";

const agent = new HttpAgent({
  url: "https://api.aurateam.ai/v1/agents/AGENT_ID/ag-ui",
  headers: { Authorization: `Bearer ${process.env.AURATEAM_API_KEY}` },
  threadId: crypto.randomUUID(), // المحادثة
});

agent.addMessage({ id: crypto.randomUUID(), role: "user", content: "ماذا تستطيع أن تفعل؟" });
let interrupts = [];
agent.subscribe({
  onTextMessageContentEvent: ({ event }) => process.stdout.write(event.delta),
  onRunErrorEvent: ({ event }) => console.error(event.code, event.message),
  onRunFinishedEvent: ({ event }) => {
    // a tool waiting for approval ends the run with interrupts (see Approvals below)
    interrupts = event.outcome?.type === "interrupt" ? event.outcome.interrupts : [];
  },
});
await agent.runAgent();
```

احتفظ بمفتاح API على خادمك، ولا تضعه في صفحة ويب.

## المحادثات

`threadId` هو المحادثة: استخدم المعرّف نفسه مع كل رسالة فيتذكّر الوكيل الرسائل السابقة. المعرّف الجديد يبدأ محادثة جديدة (من 1 إلى 36 حرفًا). لا يمكنك استخدام محادثة شخص آخر؛ يكون الرد 404. أرسل رسالة المستخدم الجديدة فقط، فسجلّ المحادثة محفوظ على الخادم.

## ما تستقبله

| الحدث | المعنى |
|---|---|
| `RUN_STARTED` | بدأ التشغيل (مع `threadId` و`runId`) |
| `TEXT_MESSAGE_START` و`TEXT_MESSAGE_CONTENT` و`TEXT_MESSAGE_END` | الإجابة على دفعات |
| `REASONING_*` | تفكير النموذج، عند تفعيله فقط (`forwardedProps.expose_thinking` أو إعداد الوكيل) |
| `TOOL_CALL_START` و`TOOL_CALL_ARGS` و`TOOL_CALL_END` و`TOOL_CALL_RESULT` | أداة استخدمها الوكيل، مع مدخلاتها ونتيجتها (تُحجب الأسرار وما يشبه بيانات الاعتماد مثل `password=…`) |
| `RUN_FINISHED` | انتهى التشغيل. قيمة `outcome.type` هي `success`، أو `interrupt` عندما يجب أن يجيب شخص. ويحمل `usage` لاستهلاك الرموز |
| `RUN_ERROR` | فشل التشغيل أو حُجب (`code` و`message`) |
| `CUSTOM` | أداة تعذّر تحميلها (`name` قيمته `tool_load_warning`) |

## الخيارات

يقبل `forwardedProps` الحقول `variables` و`version` و`alias` و`expose_thinking` و`output_schema` و`attachments` بالمعنى نفسه في [إرسال رسالة](../getting-started/send-a-message.md). تُهمل أي قيم أخرى. أما `state` و`tools` و`context` فتُقبل وتُهمل حاليًا: الوكيل يشغّل أدواته الخاصة.

## الموافقات

عندما تحتاج أداة إلى موافقة شخص، ينتهي التشغيل بـ `RUN_FINISHED` مع `outcome.type = "interrupt"`. يذكر كل طلب اسم الأداة ومدخلاتها المحجوبة ووقت انتهاء صلاحيته. أجب على الخيط نفسه:

```javascript
await agent.runAgent({
  resume: interrupts.map((i) => ({ interruptId: i.id, status: "resolved", payload: { approved: true, note: "موافق" } })),
});
```

الإجابة على الموافقات تتطلب صلاحية الإجابة (`runs:write`) إضافةً إلى `agents:run`؛ وبدونها يكون الرد 403. يجب أن تكون قيمة `payload.approved` إما `true` أو `false`. والحالة `status: "cancelled"` ترفض الاستدعاء. وللأدوات التي تطلب قيمًا أو اختيارات، أضف `values` أو `selections` كما في [موافقات الأدوات](tool-approvals.md). بعدها يتابع التشغيل ويبثّ بقية الإجابة. وإذا تابع التشغيلَ عاملٌ في الخلفية ينتهي البث فورًا بـ `RUN_FINISHED` مع `result.continues_in_background = true`؛ تابعه عبر `GET /v1/runs/{run_id}/stream` (النطاق `runs:read`)، حيث `run_id` هو `result.platform_run_id` لا `runId` الذي أرسله عميلك.

## الأخطاء قبل بدء البث

المشكلات التي تُكتشف قبل بدء التشغيل تُرجع خطأً عاديًا برمز حالة (لا بثًّا): 401 لم تسجّل الدخول، 403 صلاحية ناقصة، 404 الوكيل أو المحادثة غير موجودين، 409 المحادثة مشغولة، 413 الطلب أكبر من الحد (الحد إعداد في المنصة)، 422 مدخلات غير صالحة، 429 طلبات كثيرة.

مثال: المجلد `examples/ag-ui-client/` في المستودع.
