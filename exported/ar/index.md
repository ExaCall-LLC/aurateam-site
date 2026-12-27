[English](../en/index.md)

# توثيق AuraTeam

تتيح لك AuraTeam بناء وكلاء ذكاء اصطناعي يجرون المحادثات، ويردّون على المكالمات الهاتفية، ويستخدمون أدواتك، ويتذكّرون عملاءك، وتصل إليهم جميعًا عبر واجهة API واحدة.

## البدء

- [نظرة عامة على المنصة](getting-started/overview.md)
- [المصادقة والوصول](getting-started/authentication.md)
- [البدء السريع: وكيلك الأول](getting-started/quickstart.md)
- [إرسال رسالة](getting-started/send-a-message.md)
- [أعراف واجهة API](getting-started/api-conventions.md)
- [الاستوديو (Studio)](getting-started/studio.md)

## الوكلاء

- [إعداد الوكيل](agents/configure-an-agent.md)
- [نظّم وكلاءك وابحث عنهم](agents/organize-and-find-agents.md)
- [النماذج والمزوّدون](agents/models-and-providers.md)
- [النماذج الاحتياطية](agents/backup-models.md)
- [توجيه النماذج](agents/model-routing.md)
- [المخرجات المنظَّمة](agents/structured-output.md)
- [ضوابط الحماية](agents/guardrails.md)
- [الأدوات وخوادم MCP](agents/tools.md)
- [تطبيقات الأعمال عبر qLink (اتصالات MCP)](agents/mcp-connections.md)
- [موافقات الأدوات وعمليات التشغيل المعلّقة](agents/tool-approvals.md)
- [ربط عميل AG-UI](agents/ag-ui.md)
- [المهارات](agents/skills.md)
- [قواعد المعرفة والملفات](agents/knowledge.md)
- [المواقع الإلكترونية مصدرًا للمعرفة](agents/websites.md)
- [الذاكرة](agents/memory.md)
- [البيئات المعزولة](agents/sandboxes.md)
- [الإصدارات والأسماء المستعارة والرجوع إلى إصدار سابق](agents/versions.md)
- [المنظّم: المهام والمتابعات](agents/organizer.md)

## الصوت

- [نظرة عامة على الصوت](voice/overview.md)
- [الوضع 1: بث الصوت إلى AuraTeam](voice/mode-1-stream.md)
- [الوضع 2: استخدام بيئة الصوت الخاصة بك](voice/mode-2-sessions.md)
- [التوجيه في الصوت الفوري](voice/routing.md)
- [التحكم في المكالمات: تطبيقك يقرّر مصير كل مكالمة واردة](voice/call-control.md)
- [الافتتاحيات وسلوك المحادثة](voice/conversation.md)
- [اللغات والتبديل بينها](voice/languages.md)
- [أساليب التحدث وقوالب البداية](voice/speaking-styles.md)
- [الأصوات المخصصة](voice/custom-voices.md)
- [متغيرات المكالمة وwebhook البدء](voice/call-variables.md)
- [سرعة الأدوار الصوتية ومستوى الصوت](voice/turn-speed.md)
- [التسجيلات وتحليل المكالمات](voice/recordings-and-analysis.md)
- [أرقام الهاتف وعناوين SIP: الاتصال بوكيل](voice/phone-and-sip.md)
- [اتصالات الهاتف: اختر كيف تصل المكالمات إلى AuraTeam](voice/phone-connections.md)
- [إجراءات المكالمة: التحويل، وأخذ رسالة، وفتح تذكرة](voice/call-actions.md)
- [لوحة المفاتيح والأصوات أثناء المكالمة: كيف تعمل](voice/keypad-and-sounds.md)
- [أدوات MCP في المكالمات](voice/mcp-tools-in-calls.md)
- [إحاطة المكالمة: ما يعرفه وكيلك عن كل مكالمة](voice/call-briefing.md)
- [كيف تبدأ المكالمة الهاتفية: الرنين، تحية فورية، صوت قصير](voice/call-start.md)
- [إجراءات المكالمة في المتصفح: الإنهاء ولوحة المفاتيح والانتظار والتحويل والأصوات](voice/browser-actions.md)
- [المكالمات الصادرة: ابدأ مكالمة من تطبيقك](voice/outbound-calls.md)
- [أرقام الهاتف والتوجيه: الـtrunks والأرقام وإسنادها](voice/phone-numbers.md)
- [الاتصال بقائمة هاتفية: الوكيل يضغط المفاتيح](voice/phone-menus.md)

## المكالمات

- [واجهة API للمكالمات](calls/calls-api.md)
- [تكلفة المكالمة](calls/call-cost.md)
- [خطافات الويب (Webhooks)](calls/webhooks.md)

## الأتمتة والأحداث

- [الرصيد: رصيدك المدفوع مسبقًا](more/credit.md)
- [الجداول الزمنية](more/schedules.md)
- [المشغّلات الواردة](more/triggers.md)
- [الاشتراكات: إذا وقع حدث، ابدأ تشغيلًا](more/subscriptions.md)
- [التفريغ الصوتي: من التسجيلات إلى نصوص](more/transcriptions.md)
- [سجل الأحداث](more/event-log.md)
- [رموز الأخطاء](more/error-codes.md)

## الجودة

- [اختبارات الوكيل](testing/agent-tests.md)

## ميزات أخرى

- [المراقبة وتتبّع الأخطاء (عمليات التشغيل، والتشغيل في الخلفية، والتتبّع، وفاحص الطلبات)](more/observability.md)
- [سير العمل](more/workflows.md)
- [استخدام AuraTeam من عملاء MCP](more/mcp-server.md)
- [المشاريع: مقرّ مشترك لجلسات الوكلاء](more/projects.md)
- [المستندات التفاعلية: صفحات المشروع وبياناتها](more/artifacts.md)
- [ملفات المشروع ومعرفة المشروع](more/project-files.md)
- [المراسلة بين الوكلاء: من يعمل الآن ورسائل بين الجلسات](more/peer-messaging.md)
- [إضافة AuraTeam لتطبيقات البرمجة](more/coding-apps-plugin.md)
- [المخططات الأساسية والقواعد وصندوق المهام](more/blueprints-rules-inbox.md)
- [سجل التدقيق](more/audit-log.md)
- [العُقد ومفاتيح المطوّرين](more/nodes.md)
- [الشركات: تجميع مساحات العمل لكل عميل](more/companies.md)
- [أفراد الشركة: من يعمل في الشركة وبأي دور](more/company-members.md)
- [إعداد مؤسسة جديدة: المستأجِر والشركة والوكيل التجريبي ومؤسسة الدخول ودعوة المدير الأول بإجراء واحد](more/tenant-onboarding.md)
- [طلبات التسجيل: النموذج العام يحفظ الطلب ولوحة الإدارة تعرضه](more/signup-requests.md)
- [مشرفو المنصّة: قائمة بمن يجوز لهم فتح بوابة الإدارة](more/platform-admins.md)
- [القيم الافتراضية المتغيّرة: لوحة الإدارة تعرضها وتبدّل ما تؤكده](more/changed-defaults.md)
- [روابط مؤسسات الدخول بالشركة: ربط مؤسسة عميل في مستأجِر الدخول بشركته](more/company-sign-in-links.md)

## المراجع

- [الإعدادات: المنصة والمؤسسة والوكيل](settings.md)
- [الحدود والحصص](limits.md)
- [حل المشكلات](troubleshooting.md)
- [المسرد](glossary.md)
- [دليل حزم SDK (Python وTypeScript، بالإنجليزية)](../en/sdk/index.md)
