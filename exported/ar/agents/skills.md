# المهارات

المهارة إجراء مكتوب لا يحمّله الوكيل إلا عند الحاجة إليه، مثل «طريقة معالجة طلب استرداد». وتُبقي المهارات تعليمات الوكيل الرئيسية قصيرة؛ إذ يرى الوكيل اسم كل مهارة ووصفها فقط، ثم يقرأ نصها الكامل عند الطلب.

## إنشاء مهارة

ينشئ المالكون والمشرفون والبانون المهارات (النطاق `skills:write`، بمفتاح مساحة عمل أو شركة):

```bash
curl -X POST "$AURATEAM_BASE_URL/v1/skills" \
  -H "Authorization: Bearer $AURATEAM_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "refund-policy",
    "description": "How to handle refund requests",
    "instructions": "1. Confirm the order id. 2. Check the purchase date. 3. …",
    "workspace_id": "'"$WORKSPACE_ID"'"
  }'
```

لإنشاء مهارة مشتركة بين جميع مساحات عمل الشركة، أرسل `"workspace_id": null` بمفتاح شركة. وإغفال الحقل يعيد `422`. ومفتاح مساحة العمل ينشئ المهارة في مساحته دائمًا.

## إضافة ملفات مرجعية وسكربتات

- المراجع: `POST /v1/skills/{skill_id}/references` مع `{"path": "policy.md", "content": "…"}`. وللتعديل استخدم `PATCH`، وللحذف `DELETE /v1/skills/{skill_id}/references/{ref_id}`.
- السكربتات: `POST /v1/skills/{skill_id}/scripts` مع `{"path": "…", "content": "…"}`. تُقدَّم السكربتات إلى الوكيل نصًا، والمهارة نفسها لا تشغّلها.

## الربط بالوكيل

```bash
curl -X POST "$AURATEAM_BASE_URL/v1/agents/$AGENT_ID/skills" \
  -H "Authorization: Bearer $AURATEAM_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"skill_id": "<skill id>"}'
```

يحتاج الربط إلى النطاق `agents:write`. ولفصل مهارة: `DELETE /v1/agents/{agent_id}/skills/{skill_id}`.

يمكنك أيضًا إدراج معرّفات المهارات في `config.skills`، ويُجمع المصدران معًا وقت التشغيل.

وقت التشغيل يحصل الوكيل على ثلاث أدوات: `get_skill_instructions` و`get_skill_reference` و`get_skill_script`.
