# دليل البدء السريع لوكلاء الذكاء الاصطناعي

كل ما يحتاجه وكيل ذكاء اصطناعي أو مطوّر لتثبيت حزمة AuraTeam SDK وإجراء أول استدعاء. كل خطوة أمر أو بضعة أسطر يمكن
تشغيلها كما هي. لا تقرأ الصفحات الأخرى إلا حين تشير إليها خطوة.

- **حزمة TypeScript:** `@aurateam.ai/sdk` على npm (Node 20.3 أو أحدث). استخدم هذه الحزمة.
- **حزمة Python:** لا يمكن تثبيتها بعد (`aurateam-sdk` غير منشورة)، فلا تُضِفها إلى اعتمادياتك. من Python استدعِ واجهة
  REST عبر HTTP.
- **واجهة REST:** `https://api.aurateam.ai`، وكل المسارات تحت `/v1`. المواصفة المقروءة آليًا:
  [https://platform.aurateam.ai/openapi.json](https://platform.aurateam.ai/openapi.json) (المسارات العامة فقط).

## ١. التثبيت

```bash
npm install @aurateam.ai/sdk
```

## ٢. الحصول على مفتاح API

ينشئ شخصٌ المفتاح مرة واحدة، ثم يقرؤه الوكيل من متغيرات البيئة.

1. سجّل الدخول إلى AuraTeam Studio واختر الشركة التي تعمل فيها. ينشئ المفتاحَ **مسؤولُ الشركة** (أو يعطيك إياه مشغّل
   المنصة).
2. افتح **Settings → API keys** وأنشئ مفتاحًا:
   - **من يستخدم هذا المفتاح:** **مساحة عمل واحدة**. هذا هو مفتاح بناء الوكلاء وتشغيلهم.
   - **الدور:** **عضو**. وهو يكفي لكل خطوة في هذه الصفحة.
3. في النطاقات أوقف **وصول كامل** (فمسؤول الشركة لا يستطيع منحه) واختر `workspaces:read` و`agents:read`
   و`agents:write` و`agents:run`. الاستدعاء الذي يحتاج نطاقًا لا يملكه المفتاح يُجاب بـ `403 INSUFFICIENT_SCOPE` وتذكر
   الرسالة اسم النطاق.

   **مفتاح المؤسسة** لإدارة المؤسسة فقط: كل استدعاء في هذه الصفحة يُجاب بـ `403 TENANT_GOVERNS_ONLY`. و**مفتاح
   الشركة** لا يعمل إلا حيث فعّل مشغّل المنصة مفاتيح الشركات. ويعرض Studio الدورين «عضو» و«مسؤول». أما المفتاح الذي يجب
   أن يؤرشف الوكلاء أيضًا فيحتاج إلى الدور `builder`، ويُنشأ مثل هذا المفتاح عبر الواجهة البرمجية
   (`POST /v1/api-keys` مع `"role": "builder"`).
4. انسخ المفتاح (يبدأ بـ `at_`). **يظهر مرة واحدة فقط.** احفظه في مدير أسرار ثم صدِّره:

```bash
export AURATEAM_API_KEY="at_..."
# اختياري: عنوان الواجهة. الافتراضي https://api.aurateam.ai
# export AURATEAM_BASE_URL="https://api.aurateam.ai"
```

لا تضع المفتاح في كود يعمل عند العميل ولا في مستودع ولا في موجّه (prompt).

## ٣. أول استدعاء: عرض الوكلاء

```typescript
import { AuraTeam } from "@aurateam.ai/sdk";

const aurateam = new AuraTeam(); // يقرأ AURATEAM_API_KEY (و AURATEAM_BASE_URL)

const agents = await aurateam.agents.list({ limit: 20 }); // يحتاج النطاق agents:read
for (const agent of agents.data) console.log(agent.id, agent.name);
```

احفظه باسم `first-call.mjs` ثم شغّل `node first-call.mjs`. الرمز `401` يعني أن المفتاح مفقود أو خاطئ. و`403` مع
`INSUFFICIENT_SCOPE` يعني أن المفتاح ينقصه نطاق، و`TENANT_GOVERNS_ONLY` يعني أنك استخدمت مفتاح مؤسسة.

## ٤. إرسال رسالة إلى وكيل

أضف هذا إلى الملف نفسه. يستخدم أول وكيل نشط لديك، وينشئ وكيلًا إن لم يكن لديك وكيل نشط (وهي حال الحساب الجديد).

```typescript
let agent = agents.data.find((a) => a.status === "active");
if (!agent) {
  const workspaces = await aurateam.workspaces.list(); // يحتاج النطاق workspaces:read
  agent = await aurateam.agents.create({
    name: "Support agent",
    workspace_id: workspaces.data[0].id,
    config: { instructions: "Answer briefly." },
  }); // يحتاج النطاق agents:write
}

const reply = await aurateam.agents.messages.send(agent.id, {
  message: "Hello! What can you do?",
}); // يحتاج النطاق agents:run
console.log(reply.content);
```

يعرض [البدء السريع في دليل TypeScript](sdk/typescript.md#quickstart) المسار كاملًا: الإنشاء ثم المحادثة ثم العرض ثم
الأرشفة.

## الأخطاء

كل خطأ HTTP يرمي صنفًا فرعيًا من `APIStatusError` فيه `status` و`code` (نص مثل `RESOURCE_NOT_FOUND`) و`message`
و`fields` و`requestId` و`retryAfter`.

```typescript
import { NotFoundError, PermissionDeniedError, RateLimitError } from "@aurateam.ai/sdk";

try {
  await aurateam.agents.get("agt_does_not_exist");
} catch (err) {
  if (err instanceof NotFoundError) console.log("not found", err.code);
  else if (err instanceof PermissionDeniedError) console.log("missing scope:", err.message);
  else if (err instanceof RateLimitError) console.log("retry in", err.retryAfter, "seconds");
  else throw err;
}
```

| الصنف | الحالة |
|---|---|
| `BadRequestError` | 400 |
| `AuthenticationError` | 401 |
| `PermissionDeniedError` | 403 |
| `NotFoundError` | 404 (مورد مؤسسة أخرى يُجاب عنه أيضًا بـ 404) |
| `ConflictError` | 409 |
| `GoneError` | 410 |
| `PayloadTooLargeError` | 413 |
| `UnprocessableEntityError` | 422 (`err.fields` يسرد الحقول غير الصالحة) |
| `FailedDependencyError` | 424 |
| `RateLimitError` | 429 |
| `InternalServerError` | 5xx |

الطلب الذي لم يصله ردّ يرمي `APIConnectionError`، وانتهاء المهلة يرمي `APITimeoutError`.

## إعادة المحاولة

يعيد العميل المحاولة تلقائيًا، بحد أقصى `maxRetries` مرات (الافتراضي 2)، بتأخير متصاعد، أو بالقيمة التي يرسلها
الخادم في `Retry-After` بالضبط. وإذا كانت `Retry-After` أطول من 60 ثانية فإنه يرمي الخطأ، وتخبرك `err.retryAfter`
بمدة الانتظار.

- تُعاد طلبات GET وPUT وDELETE عند أعطال الشبكة وانتهاء المهلة والرموز 408 و429 و502 و503 و504.
- تُعاد طلبات POST وPATCH فقط حين يكون مؤكدًا أن الطلب لم يُنفَّذ (فشل الاتصال، أو `429` مع `Retry-After`). ولا يُرسَل
  طلب POST مرتين بعد انتهاء المهلة.
- مسار POST المُعلَّم بأنه idempotent (يقبل `Idempotency-Key`) يُعاد كما يُعاد GET. لا مسار معلَّم هكذا حتى الآن، فاعتبر كل
  طلب POST يُرسَل مرة واحدة على الأكثر، وأضف idempotency من جانبك حيث يهم ذلك.

```typescript
const patient = new AuraTeam({ maxRetries: 4, timeout: 120_000 });
const once = aurateam.withOptions({ maxRetries: 0 }); // نسخة بإعدادات أخرى
```

## الترقيم (Pagination)

تعيد استدعاءات القوائم كائن `Page`. المصفوفة `page.data` هي هذه الصفحة، و`for await` يمر على كل الصفحات بالمرشحات
نفسها.

```typescript
const page = await aurateam.agents.list({ limit: 50 });
for await (const agent of page) console.log(agent.name); // كل الوكلاء، صفحة بعد صفحة
```

قيمة `limit` من 1 إلى 1000، و`page` تبدأ من 1؛ وأي قيمة خارج ذلك تعطي `422`. أما القوائم بالمؤشر (cursor) فيمرر
العميل المؤشر عنك.

## إلى أين بعد ذلك

- [دليل SDK](sdk/index.md) و[دليل TypeScript](sdk/typescript.md): خيارات العميل، والمصادقة لكل مسار، والمستخدمون
  النهائيون، والاستجابات الخام. (هذه الصفحات بالإنجليزية.)
- [المصادقة والوصول](getting-started/authentication.md): رموز المستخدمين، ومفاتيح API، والنطاقات، والأدوار.
- [اتفاقيات API](getting-started/api-conventions.md): غلاف الاستجابة، ورموز الأخطاء، والترقيم.
- [مواصفة OpenAPI](https://platform.aurateam.ai/openapi.json): كل مسار عام وكل مخطط طلب واستجابة.
- يسرد [llms.txt](https://platform.aurateam.ai/llms.txt) كل الصفحات بصيغة Markdown خام، و
  [llms-full.txt](https://platform.aurateam.ai/llms-full.txt) كل الوثائق الإنجليزية في ملف واحد.
