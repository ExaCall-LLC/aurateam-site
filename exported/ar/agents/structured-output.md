# المخرجات المنظَّمة

تجعل المخرجات المنظَّمة الوكيلَ يرد بكائن JSON يتبع مخططًا (JSON Schema) تحدده أنت، بدلًا من النص الحر. استخدمها عندما يقرأ نظام آخر الإجابة، كتصنيف طلب، أو استخراج حقول، أو تعبئة نموذج.

تعمل مع أي نموذج في الفهرس؛ إذ تحوّل المنصة مخططك إلى صيغة إخراج صارمة وتشغّل النموذج في وضع JSON، فتعمل حتى النماذج التي لا تدعم المخرجات المنظَّمة أصلًا.

## طريقتان لتحديد المخطط

- **على مستوى الوكيل:** عبر `config.output_schema`، فتعيد كل رسالة محادثة إلى الوكيل JSON.
- **على مستوى رسالة واحدة:** عبر `output_schema` في جسم الطلب `POST /v1/agents/{agent_id}/messages`، فيحل محل مخطط الوكيل في هذا التشغيل وحده.

لا تُستخدم المخرجات المنظَّمة أبدًا في المكالمات الصوتية.

## قواعد المخطط

المخطط كائن JSON Schema:

- يجب أن يكون المستوى الأعلى `"type": "object"` مع كائن `properties` غير فارغ.
- لا يتجاوز المخطط بعد تحويله إلى نص 20,000 حرف.
- المدعوم: `string` و`number` و`integer` و`boolean` و`array` و`object`، و`enum`، والكائنات المتداخلة، والمصفوفات محددة النوع (`items`)، والأنواع التي تقبل القيمة الفارغة مثل `["string", "null"]`، و`required`. ويُدعم التداخل حتى 4 مستويات.
- غير المدعوم (ويُتجاهَل): `anyOf` و`oneOf` و`$ref` و`pattern` و`minimum` والقيود المشابهة.
- الخصائص غير المدرجة في `required` اختيارية، وتعود بالقيمة `null` إذا لم يذكرها النموذج.
- الخاصية التي ليس لها `type` تُعامل على أنها نص (string).

يُرفض المخطط المخالف لهذه القواعد بالخطأ `422 VALIDATION_ERROR` على الحقل `output_schema` (أو `config.output_schema`). ويجري التحقق عند إنشاء الوكيل أو تعديله، ومع كل رسالة.

## مثال: رسالة واحدة

```bash
curl -X POST "$AURATEAM_BASE_URL/v1/agents/$AGENT_ID/messages" \
  -H "Authorization: Bearer $AURATEAM_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "message": "I was charged twice for my order",
    "stream": false,
    "output_schema": {
      "type": "object",
      "properties": {
        "intent": {"type": "string", "enum": ["refund", "billing", "other"]},
        "customer": {"type": "object", "properties": {"name": {"type": "string"}, "vip": {"type": "boolean"}}},
        "tags": {"type": "array", "items": {"type": "string"}}
      },
      "required": ["intent"]
    }
  }'
```

## قراءة النتيجة

### دون بث

يكون `data.content` هو كائن JSON بعد تحليله، وتكون قيمة `data.content_type` هي `"json"`:

```json
{
  "success": true,
  "data": {
    "run_id": "…",
    "session_id": "…",
    "content": {"intent": "billing", "customer": null, "tags": ["duplicate_charge"]},
    "content_type": "json",
    "status": "completed"
  }
}
```

إذا لم يُنتج النموذج كائنًا صالحًا، يكون `content` نصًا عاديًا ولا يظهر `content_type`. لذا تحقّق دائمًا من `content_type` قبل التحليل.

### مع البث

تنقل أحداث `content_delta` نص JSON أولًا بأول أثناء كتابته. ويحمل الحدث الأخير `run_end` حقلًا باسم `structured` يضم الكائن بعد تحليله:

```text
event: run_end
data: {"run_id": "…", "input_tokens": 412, "output_tokens": 38, "structured": {"intent": "billing", "customer": null, "tags": ["duplicate_charge"]}}
```

تكون قيمة `structured` هي `null` إذا لم تكن المخرجات JSON صالحًا، ولا يظهر الحقل أصلًا إذا انتهى التشغيل بخطأ.

## ممارسات جيدة

- اجعل المخططات صغيرة ومسطّحة؛ فكل مستوى إضافي يصعّب على النموذج الالتزام بها.
- استخدم `enum` للحقول التي يبني عليها نظامك منطقه.
- صِف ما تتوقعه في تعليمات الوكيل أيضًا؛ فالمخطط يضبط الشكل، والتعليمات تضبط المعنى.

## صفحات ذات صلة

- [إرسال رسالة](../getting-started/send-a-message.md)
- [إعداد الوكيل](configure-an-agent.md)
