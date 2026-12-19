"""Builds the platform.aurateam.ai landing pages (EXA-1707). Standard library only.

    python scripts/landing_build.py --out build/site

Writes index.html (English), ar/index.html (Arabic, RTL) and /static/ (design tokens, fonts, brand, site.css, site.js).
Content is data (CONTENT below). Every fact on the page comes from the public docs in exported/ (the docs page that
states it is linked from the section); nothing here is pricing, a customer, a certification or a number the docs do
not give.
"""

from __future__ import annotations

import argparse
import html
import json
import shutil
import sys
from pathlib import Path

HOST = "https://platform.aurateam.ai"
MARKETING = "https://aurateam.ai"
STUDIO = "https://studio.aurateam.ai"
SIGNUP_API = "https://api.aurateam.ai/v1/public/signup-requests"
PLUGIN_REPO = "https://github.com/ExaCall-LLC/aurateam-plugin"
ROOT = Path(__file__).resolve().parent.parent

# Install and code lines are verbatim from the docs (sdk/index.md, more/mcp-server.md) and install.sh.
INSTALL_LINE = f"curl -fsSL {HOST}/install.sh | bash"
MCP_LINE = 'claude mcp add --transport http aurateam "$AURATEAM_BASE_URL/mcp" --header "Authorization: Bearer $AURATEAM_API_KEY"'
TS_CODE = (
    'import { AuraTeam } from "@aurateam.ai/sdk";\n\n'
    "const aurateam = new AuraTeam({ apiKey: process.env.AURATEAM_API_KEY });\n"
    'await aurateam.agents.messages.send(agentId, { message: "Hi" });'
)
PY_CODE = (
    "import os\n"
    "from aurateam_sdk import AuraTeam\n\n"
    'aurateam = AuraTeam(api_key=os.environ["AURATEAM_API_KEY"])\n'
    'aurateam.agents.messages.send(agent_id, message="Hi")'
)

ICONS = {
    "agent": "M12 2v4 M8 6h8a4 4 0 0 1 4 4v6a4 4 0 0 1-4 4H8a4 4 0 0 1-4-4v-6a4 4 0 0 1 4-4Z M9 12h.01 M15 12h.01 M9 16h6",
    "users": "M12 11a4 4 0 1 0 0-8 4 4 0 0 0 0 8Z M3 21v-2a8 8 0 0 1 16 0v2 M18 4a4 4 0 0 1 0 8 M21 21v-3a5 5 0 0 0-3-4",
    "tool": "M14.7 6.3a4 4 0 0 0-5.4 5.4L3 18l3 3 6.3-6.3a4 4 0 0 0 5.4-5.4l-2.5 2.5-2.7-.7-.7-2.7Z",
    "flow": "M5 4h6v6H5z M13 14h6v6h-6z M8 10v4a2 2 0 0 0 2 2h3",
    "phone": "M22 16.9v3a2 2 0 0 1-2.2 2 19.8 19.8 0 0 1-8.6-3.1 19.5 19.5 0 0 1-6-6A19.8 19.8 0 0 1 2 4.2 2 2 0 0 1 4 2h3a2 2 0 0 1 2 1.7l.6 3.1a2 2 0 0 1-.6 2.1L7.7 10.2a16 16 0 0 0 6.1 6.1l1.3-1.3a2 2 0 0 1 2.1-.6l3.1.6a2 2 0 0 1 1.7 1.9Z",
    "brain": "M12 5a3 3 0 0 0-5.7-1.3A3 3 0 0 0 4 9a3 3 0 0 0 .5 5A3 3 0 0 0 9 18a3 3 0 0 0 3 3Z M12 5a3 3 0 0 1 5.7-1.3A3 3 0 0 1 20 9a3 3 0 0 1-.5 5 3 3 0 0 1-4.5 4 3 3 0 0 1-3 3 M12 5v16",
    "chart": "M3 3v18h18 M7 16l4-5 4 3 5-8",
    "shield": "m12 2 8 3v7c0 4-3 7-8 10-5-3-8-6-8-10V5l8-3Z M9 12l2 2 4-4",
    "check": "m5 12 4 4L19 6",
    "globe": "M12 22a10 10 0 1 0 0-20 10 10 0 0 0 0 20Z M2 12h20 M12 2a15 15 0 0 1 0 20 M12 2a15 15 0 0 0 0 20",
    "moon": "M20.9 13.3A9 9 0 0 1 10.7 3.1 9 9 0 1 0 20.9 13.3Z",
    "sun": "M12 2v2 M12 20v2 M2 12h2 M20 12h2 M5 5l2 2 M17 17l2 2 M5 19l2-2 M17 7l2-2 M12 18a6 6 0 1 0 0-12 6 6 0 0 0 0 12Z",
    "menu": "M3 6h18 M3 12h18 M3 18h18",
    "copy": "M9 9h11v11H9z M5 15H4V4h11v1",
    "term": "M4 5h16v14H4z M7 10l3 2-3 2 M12 15h5",
    "layout": "M3 4h18v16H3z M3 9h18 M9 9v11",
    "arrow": "M5 12h14 M13 6l6 6-6 6",
}

CONTENT = {
    "en": {
        "lang": "en", "dir": "ltr", "base": "/", "other": "/ar/", "other_label": "العربية", "other_lang": "ar",
        "docs": "/docs/", "title": "AuraTeam Platform: agent infrastructure for builders",
        "description": "Build AI agents that chat, take phone calls, use your tools and remember your customers, through one API, SDKs for Python and TypeScript, an MCP server and Studio.",
        "skip": "Skip to content", "nav_label": "Main navigation", "menu": "Menu", "theme": "Switch between light and dark theme", "language": "Language",
        "nav": [("platform", "Platform"), ("sdks", "SDKs"), ("mcp", "MCP and plugin"), ("studio", "Studio"), ("security", "Security"), ("start", "Get started")],
        "sign_in": "Sign in", "sign_up": "Sign up",
        "f_title": "Tell us about you", "f_intro": "Leave your details and we will get in touch. This does not create an account.",
        "f_name": "Name", "f_email": "Work email", "f_company": "Company", "f_country": "Country", "f_country_ph": "Select a country",
        "f_phone": "Phone (optional)", "f_build": "What do you want to build?", "f_consent": "I agree that AuraTeam may use these details to contact me about my request.",
        "f_submit": "Send request", "f_sending": "Sending…", "f_close": "Close", "f_required": "This field is required.", "f_email_bad": "Enter a valid email address.", "f_consent_bad": "Please agree to continue.",
        "f_thanks": "Thank you", "f_thanks_p": "We have received your request. This did not create an account.",
        "f_err": "We could not send your request", "f_err_p": "Check your connection and try again. Your details are still in the form.",
        "f_home": "Back to the home page", "f_nojs": "This form needs JavaScript to send your request. Please turn it on and reload.",
        "f_range": "Enter {min} to {max} characters.", "f_phone_bad": "Use the international format: + and 7 to 15 digits.",
        "f_422": "Please check the form", "f_422_p": "Some details were not accepted. Fix the fields marked below and send it again.",
        "f_429": "Too many attempts", "f_429_p": "Please wait {s} seconds and try again.", "f_429_p0": "Please wait a moment and try again.",
        "f_503": "We cannot take requests right now", "f_503_p": "Please try again later.",
        "cta_docs": "Read the docs", "cta_quick": "Quickstart", "cta_studio": "Sign in to Studio",
        "kicker": "Agent infrastructure for builders",
        "h1": "Build agents that work", "h1_accent": "through one API.",
        "lead": "AuraTeam is a platform for AI agents that chat, call, use tools and remember. Configure an agent once, then reach it from your code with the Python and TypeScript SDKs, over REST, from an MCP client, by phone, or in Studio.",
        "note": "Docs for people and for AI agents, with llms.txt and openapi.json.",
        "code_title": "Send a message to an agent", "code_note": "From the SDK guide. The Python SDK is not on PyPI yet.", "copy": "Copy", "copied": "Copied",
        "tabs": "Language of the example",
        "platform_label": "Platform", "platform_title": "What you can build with it", "platform_desc": "Agents are the unit; everything else is something you attach to them or run around them.",
        "caps": [
            ("agent", "Agents", "Instructions, a model, backup models and JSON output. Versions and aliases let you roll out and roll back. Guardrails check messages and answers.", "agents/configure-an-agent/"),
            ("users", "Delegation and teams", "An agent can hand a task to another agent of the same workspace, and a delegated task never gets more rights than the run that delegated it. Workflows have team steps.", "more/blueprints-rules-inbox/"),
            ("tool", "Tools and MCP", "Give an agent tools and MCP servers. Mark a tool as needing approval and the run pauses until a person answers.", "agents/tools/"),
            ("flow", "Workflows", "Chain agents, webhooks, conditions, loops and parallel steps into a fixed process, and pause for a person to approve. Start runs on a schedule or from a signed request.", "more/workflows/"),
            ("phone", "Voice and SIP", "The same agent answers phone and browser calls. Connect your phone system through a SIP trunk and call an agent at its SIP address, or route a phone number to it.", "voice/phone-and-sip/"),
            ("brain", "Memory and knowledge", "Memory spaces keep what an agent should remember across conversations. Knowledge bases let it search your documents and websites while it answers.", "agents/memory/"),
            ("chart", "Observability and cost", "Every answer is stored as a run with its tokens, cost, latency and tool calls. Metrics per agent and workspace, call records, and agent tests to compare runs.", "more/observability/"),
        ],
        "learn": "Read more",
        "sdk_label": "SDKs", "sdk_title": "Python and TypeScript, generated from the OpenAPI spec",
        "sdk_desc": "Named methods with errors, retries and pages handled for you. The full public API is also plain REST, described in an OpenAPI spec.",
        "sdks": [
            ("TypeScript", "@aurateam.ai/sdk", "npm install @aurateam.ai/sdk", "On npm.", "sdk/typescript/", "TypeScript guide"),
            ("Python", "aurateam_sdk", None, "Not on PyPI yet. The Python guide shows how to use it today.", "sdk/python/", "Python guide"),
        ],
        "rest": "REST and OpenAPI", "rest_desc": "Every public route, schema and error is in the OpenAPI spec.", "rest_link": "openapi.json",
        "ai": "For AI agents", "ai_desc": "Every docs page has a raw Markdown twin. Start from llms.txt, or take all English docs in one file.", "ai_link": "llms.txt",
        "mcp_label": "MCP server and coding apps", "mcp_title": "Use AuraTeam from your AI coding tools",
        "mcp_desc": "AuraTeam is also a remote MCP server for memory, knowledge, agents and runs, and a plugin gives Claude Code, Codex, OpenCode and Antigravity your project's memory and tools.",
        "mcp_h": "MCP server", "mcp_p": "Add it to an MCP client that supports HTTP servers, with an AuraTeam API key.", "mcp_link": "MCP server docs", "mcp_doc": "more/mcp-server/",
        "plug_h": "Plugin for coding apps", "plug_p": "The installer checks the pinned release by its SHA-256 before it runs. macOS only for now. You need an AuraTeam account.", "plug_link": "Plugin docs", "plug_doc": "more/coding-apps-plugin/", "src": "Source on GitHub",
        "studio_label": "Studio", "studio_title": "The web app for the same platform",
        "studio_desc": "Studio lets product and operations people build, test and watch agents without writing code. Everything you do there uses the same API as the docs.",
        "studio_points": ["Create agents, chat with them and edit their settings, voice and tests.", "Read call transcripts, play recordings and see analysis and cost.", "Build workflows, schedule runs and review tasks queued for agents.", "Sign in with your organization's account."],
        "studio_doc": "getting-started/studio/", "studio_doc_label": "About Studio",
        "sec_label": "Security and tenancy", "sec_title": "Isolation you can read about", "sec_desc": "What the documentation states, and where.",
        "sec": [
            ("Workspaces isolate", "A workspace key sees and changes only its own workspace, plus org-wide resources it may read. A resource in another workspace answers 404, as if it did not exist.", "getting-started/overview/"),
            ("Keys, scopes and roles", "API keys are org-wide or pinned to one workspace and can be limited by scope. People have the role owner, admin or member.", "getting-started/authentication/"),
            ("Approvals and guardrails", "Tools can need a person's approval before they run. Guardrails check messages before the model sees them and answers after.", "agents/tool-approvals/"),
            ("Audit log", "Sign-ins, key changes, secret reads, voice address changes and refused requests are recorded and readable by owners and admins.", "more/audit-log/"),
            ("Single sign-on", "Studio signs in with your organization's account, through single sign-on.", "getting-started/authentication/"),
        ],
        "start_label": "Get started", "start_title": "From zero to a first answer",
        "steps": [
            ("Authenticate", "Get an API key and set AURATEAM_API_KEY. Organizations are created by your platform operator.", "getting-started/authentication/", "Authentication"),
            ("Create an agent", "Create an agent and talk to it over the REST API, first with one reply and then with a live stream.", "getting-started/quickstart/", "Quickstart"),
            ("Build with it", "Use the SDK, the API conventions and the guide written for AI agents to go from here.", "ai-agent-quickstart/", "AI agent quickstart"),
        ],
        "ready_title": "Looking for ready-made agents?", "ready_desc": "If you want omnichannel AI agents you can use without building anything, go to aurateam.ai.", "ready_cta": "Go to aurateam.ai",
        "foot_desc": "The AuraTeam platform and SDK for developers and AI companies.",
        "foot_dev": "Developers", "foot_more": "AuraTeam", "foot_docs": "Documentation", "foot_ar": "Arabic documentation", "foot_llms": "llms.txt", "foot_spec": "OpenAPI spec", "foot_plugin": "Plugin source", "foot_studio": "Studio", "foot_ready": "Ready-made agents",
        "rights": "© 2026 Aurateam.",
    },
    "ar": {
        "lang": "ar", "dir": "rtl", "base": "/ar/", "other": "/", "other_label": "English", "other_lang": "en",
        "docs": "/docs/ar/", "title": "منصة AuraTeam: بنية تحتية للوكلاء الذكيين للمطورين",
        "description": "ابنِ وكلاء ذكاء اصطناعي يدردشون ويردّون على المكالمات ويستخدمون أدواتك ويتذكرون عملاءك، عبر واجهة برمجية واحدة وحزم تطوير لـ Python وTypeScript وخادم MCP وStudio.",
        "skip": "تخطَّ إلى المحتوى", "nav_label": "التنقل الرئيسي", "menu": "القائمة", "theme": "التبديل بين السمة الفاتحة والداكنة", "language": "اللغة",
        "nav": [("platform", "المنصة"), ("sdks", "حزم التطوير"), ("mcp", "MCP والإضافة"), ("studio", "Studio"), ("security", "الأمان"), ("start", "ابدأ")],
        "sign_in": "تسجيل الدخول", "sign_up": "إنشاء حساب",
        "f_title": "عرّفنا بنفسك", "f_intro": "اترك بياناتك وسنتواصل معك. هذا النموذج لا ينشئ حساباً.",
        "f_name": "الاسم", "f_email": "البريد الإلكتروني للعمل", "f_company": "الشركة", "f_country": "الدولة", "f_country_ph": "اختر دولة",
        "f_phone": "الهاتف (اختياري)", "f_build": "ماذا تريد أن تبني؟", "f_consent": "أوافق على أن تستخدم AuraTeam هذه البيانات للتواصل معي بشأن طلبي.",
        "f_submit": "أرسل الطلب", "f_sending": "جارٍ الإرسال…", "f_close": "إغلاق", "f_required": "هذا الحقل مطلوب.", "f_email_bad": "أدخل عنوان بريد إلكتروني صالحاً.", "f_consent_bad": "وافق للمتابعة.",
        "f_thanks": "شكراً لك", "f_thanks_p": "استلمنا طلبك. هذا لم ينشئ حساباً.",
        "f_err": "تعذّر إرسال طلبك", "f_err_p": "تحقّق من اتصالك وحاول مرة أخرى. بياناتك ما زالت في النموذج.",
        "f_home": "العودة إلى الصفحة الرئيسية", "f_nojs": "يحتاج هذا النموذج إلى JavaScript لإرسال طلبك. فعّله ثم أعد تحميل الصفحة.",
        "f_range": "أدخل من {min} إلى {max} حرفاً.", "f_phone_bad": "استخدم الصيغة الدولية: + ثم من 7 إلى 15 رقماً.",
        "f_422": "راجع النموذج", "f_422_p": "لم تُقبل بعض البيانات. صحّح الحقول المعلَّمة أدناه وأرسل مرة أخرى.",
        "f_429": "محاولات كثيرة", "f_429_p": "انتظر {s} ثانية ثم حاول مرة أخرى.", "f_429_p0": "انتظر قليلاً ثم حاول مرة أخرى.",
        "f_503": "لا يمكننا استقبال الطلبات الآن", "f_503_p": "حاول مرة أخرى لاحقاً.",
        "cta_docs": "اقرأ الوثائق", "cta_quick": "البدء السريع", "cta_studio": "سجّل الدخول إلى Studio",
        "kicker": "بنية تحتية للوكلاء الذكيين للمطورين",
        "h1": "ابنِ وكلاء يعملون فعلاً", "h1_accent": "عبر واجهة برمجية واحدة.",
        "lead": "AuraTeam منصة لوكلاء الذكاء الاصطناعي الذين يدردشون ويتصلون ويستخدمون الأدوات ويتذكرون. اضبط الوكيل مرة واحدة، ثم استخدمه من شيفرتك عبر حزمتي Python وTypeScript، أو عبر REST، أو من عميل MCP، أو بالهاتف، أو من Studio.",
        "note": "وثائق للبشر ولوكلاء الذكاء الاصطناعي، مع الملفين llms.txt وopenapi.json.",
        "code_title": "أرسل رسالة إلى وكيل", "code_note": "من دليل حزم التطوير. حزمة Python غير متاحة على PyPI بعد.", "copy": "نسخ", "copied": "تم النسخ",
        "tabs": "لغة المثال",
        "platform_label": "المنصة", "platform_title": "ما يمكنك بناؤه بها", "platform_desc": "الوكيل هو الوحدة الأساسية، وكل شيء آخر تربطه به أو تشغّله حوله.",
        "caps": [
            ("agent", "الوكلاء", "تعليمات ونموذج ونماذج احتياطية ومخرجات JSON. تتيح الإصدارات والأسماء المستعارة الإطلاق والتراجع، وتفحص الحواجز الوقائية الرسائل والإجابات.", "agents/configure-an-agent/"),
            ("users", "التفويض والفرق", "يستطيع الوكيل تسليم مهمة إلى وكيل آخر في مساحة العمل نفسها، ولا تنال المهمة المفوَّضة صلاحيات أكثر من التشغيل الذي فوّضها. وتتضمن مسارات العمل خطوات فريق.", "more/blueprints-rules-inbox/"),
            ("tool", "الأدوات وMCP", "امنح الوكيل أدوات وخوادم MCP. حدّد أداةً تحتاج إلى موافقة فيتوقف التشغيل حتى يجيب شخص.", "agents/tools/"),
            ("flow", "مسارات العمل", "اربط الوكلاء وخطافات الويب والشروط والحلقات والخطوات المتوازية في عملية ثابتة، وتوقف لينتظر موافقة شخص. وابدأ التشغيل بجدول زمني أو بطلب موقَّع.", "more/workflows/"),
            ("phone", "الصوت وSIP", "يردّ الوكيل نفسه على مكالمات الهاتف والمتصفح. اربط نظام الهاتف لديك عبر خط SIP واتصل بالوكيل على عنوان SIP الخاص به، أو وجِّه رقم هاتف إليه.", "voice/phone-and-sip/"),
            ("brain", "الذاكرة والمعرفة", "تحفظ مساحات الذاكرة ما ينبغي للوكيل تذكره عبر المحادثات. وتتيح قواعد المعرفة له البحث في مستنداتك ومواقعك أثناء الإجابة.", "agents/memory/"),
            ("chart", "المراقبة والتكلفة", "تُحفظ كل إجابة كتشغيل مع الرموز والتكلفة والزمن واستدعاءات الأدوات. مقاييس لكل وكيل ومساحة عمل، وسجلات المكالمات، واختبارات وكلاء لمقارنة التشغيلات.", "more/observability/"),
        ],
        "learn": "اقرأ المزيد",
        "sdk_label": "حزم التطوير", "sdk_title": "Python وTypeScript، مولَّدتان من مواصفة OpenAPI",
        "sdk_desc": "دوال مسمّاة تتولى عنك الأخطاء وإعادة المحاولة والصفحات. وتتوفر الواجهة العامة كاملةً كـ REST عادي موصوف في مواصفة OpenAPI.",
        "sdks": [
            ("TypeScript", "@aurateam.ai/sdk", "npm install @aurateam.ai/sdk", "متاحة على npm.", "sdk/typescript/", "دليل TypeScript"),
            ("Python", "aurateam_sdk", None, "غير متاحة على PyPI بعد. يبيّن دليل Python كيفية استخدامها اليوم.", "sdk/python/", "دليل Python"),
        ],
        "rest": "REST وOpenAPI", "rest_desc": "كل مسار عام وكل مخطط وخطأ موجود في مواصفة OpenAPI.", "rest_link": "openapi.json",
        "ai": "للوكلاء الذكيين", "ai_desc": "لكل صفحة وثائق نسخة Markdown خام. ابدأ من llms.txt، أو خذ كل الوثائق الإنجليزية في ملف واحد.", "ai_link": "llms.txt",
        "mcp_label": "خادم MCP وتطبيقات البرمجة", "mcp_title": "استخدم AuraTeam من أدوات البرمجة بالذكاء الاصطناعي",
        "mcp_desc": "AuraTeam أيضاً خادم MCP بعيد للذاكرة والمعرفة والوكلاء والتشغيلات، وتمنح الإضافة تطبيقات Claude Code وCodex وOpenCode وAntigravity ذاكرة مشروعك وأدواته.",
        "mcp_h": "خادم MCP", "mcp_p": "أضفه إلى عميل MCP يدعم خوادم HTTP، باستخدام مفتاح واجهة AuraTeam.", "mcp_link": "وثائق خادم MCP", "mcp_doc": "more/mcp-server/",
        "plug_h": "إضافة لتطبيقات البرمجة", "plug_p": "يتحقق المثبِّت من الإصدار المثبَّت عبر SHA-256 قبل تشغيله. يعمل على macOS فقط حالياً. تحتاج إلى حساب AuraTeam.", "plug_link": "وثائق الإضافة", "plug_doc": "more/coding-apps-plugin/", "src": "المصدر على GitHub",
        "studio_label": "Studio", "studio_title": "تطبيق الويب للمنصة نفسها",
        "studio_desc": "يتيح Studio لفرق المنتج والعمليات بناء الوكلاء واختبارهم ومتابعتهم دون كتابة شيفرة. وكل ما تفعله فيه يستخدم الواجهة البرمجية نفسها الموثقة هنا.",
        "studio_points": ["أنشئ الوكلاء وتحدّث معهم وعدّل إعداداتهم وصوتهم واختباراتهم.", "اقرأ نصوص المكالمات واستمع إلى التسجيلات وطالع التحليل والتكلفة.", "ابنِ مسارات العمل وجدول التشغيلات وراجع المهام المنتظرة للوكلاء.", "سجّل الدخول بحساب مؤسستك."],
        "studio_doc": "getting-started/studio/", "studio_doc_label": "عن Studio",
        "sec_label": "الأمان وعزل المستأجرين", "sec_title": "عزل يمكنك قراءة تفاصيله", "sec_desc": "ما تنص عليه الوثائق، ومكان ذكره.",
        "sec": [
            ("مساحات العمل معزولة", "يرى مفتاح مساحة العمل مساحته فقط ويعدّل فيها، إضافةً إلى موارد المؤسسة العامة التي يجوز له قراءتها. ويُجاب عن مورد في مساحة أخرى بالخطأ 404 كأنه غير موجود.", "getting-started/overview/"),
            ("المفاتيح والنطاقات والأدوار", "مفاتيح الواجهة إما على مستوى المؤسسة أو مرتبطة بمساحة عمل واحدة، ويمكن تقييدها بالنطاقات. وللأشخاص دور مالك أو مسؤول أو عضو.", "getting-started/authentication/"),
            ("الموافقات والحواجز الوقائية", "يمكن أن تحتاج الأدوات إلى موافقة شخص قبل تشغيلها. وتفحص الحواجز الوقائية الرسائل قبل أن يراها النموذج والإجابات بعد اكتمالها.", "agents/tool-approvals/"),
            ("سجل التدقيق", "تُسجَّل عمليات تسجيل الدخول وتغييرات المفاتيح وقراءة الأسرار وتغييرات عناوين الصوت والطلبات المرفوضة، ويقرؤها المالكون والمسؤولون.", "more/audit-log/"),
            ("تسجيل الدخول الموحّد", "يسجّل Studio الدخول بحساب مؤسستك عبر تسجيل الدخول الموحّد.", "getting-started/authentication/"),
        ],
        "start_label": "ابدأ", "start_title": "من الصفر إلى أول إجابة",
        "steps": [
            ("المصادقة", "احصل على مفتاح واجهة واضبط AURATEAM_API_KEY. تُنشأ المؤسسات من مشغّل منصتك.", "getting-started/authentication/", "المصادقة"),
            ("أنشئ وكيلاً", "أنشئ وكيلاً وتحدّث معه عبر REST، أولاً برد واحد ثم ببث مباشر.", "getting-started/quickstart/", "البدء السريع"),
            ("ابنِ به", "استخدم حزمة التطوير وقواعد الواجهة والدليل المكتوب لوكلاء الذكاء الاصطناعي للمتابعة.", "ai-agent-quickstart/", "دليل البدء لوكلاء الذكاء الاصطناعي"),
        ],
        "ready_title": "هل تبحث عن وكلاء جاهزين؟", "ready_desc": "إذا أردت وكلاء ذكاء اصطناعي متعددي القنوات تستخدمهم دون بناء أي شيء، فانتقل إلى aurateam.ai.", "ready_cta": "انتقل إلى aurateam.ai",
        "foot_desc": "منصة AuraTeam وحزم التطوير للمطورين وشركات الذكاء الاصطناعي.",
        "foot_dev": "المطورون", "foot_more": "AuraTeam", "foot_docs": "الوثائق", "foot_ar": "الوثائق بالإنجليزية", "foot_llms": "llms.txt", "foot_spec": "مواصفة OpenAPI", "foot_plugin": "مصدر الإضافة", "foot_studio": "Studio", "foot_ready": "الوكلاء الجاهزون",
        "rights": "© 2026 Aurateam.",
    },
}

E = html.escape


def icon(name: str, cls: str = "") -> str:
    return (
        f'<svg class="icon {cls}" aria-hidden="true" viewBox="0 0 24 24" fill="none" stroke="currentColor" '
        f'stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="{ICONS[name]}"/></svg>'
    )


def copy_block(text: str, d: dict, label: str, ident: str) -> str:
    return (
        f'<div class="cmd"><code id="{ident}" dir="ltr">{E(text)}</code>'
        f'<button type="button" class="at-btn at-btn--secondary at-btn--sm copy" data-copy="{ident}" '
        f'data-done="{E(d["copied"])}" aria-label="{E(d["copy"])}: {E(label)}">{icon("copy")}<span>{E(d["copy"])}</span></button></div>'
    )


def signup_form(d: dict, lang: str, in_dialog: bool) -> str:
    """The sign-up request form with its error and thank-you states (inside the dialog, or on the plain /signup/ page)."""
    def field(ident, label, ctl):
        return f'<div class="at-field"><label class="at-label" for="{ident}">{E(label)}</label>{ctl}<p class="at-error-text" id="{ident}-err" hidden></p></div>'

    cfg = json.dumps({"api": SIGNUP_API, "lang": lang, "sending": d["f_sending"], "submit": d["f_submit"], "required": d["f_required"], "email": d["f_email_bad"], "consent": d["f_consent_bad"], "range": d["f_range"], "phone": d["f_phone_bad"], "e422": [d["f_422"], d["f_422_p"]], "e429": [d["f_429"], d["f_429_p"], d["f_429_p0"]], "e503": [d["f_503"], d["f_503_p"]], "e0": [d["f_err"], d["f_err_p"]]}, ensure_ascii=False).replace("<", "\\u003c")
    done = (
        f'<button type="button" class="at-btn at-btn--primary" data-close>{E(d["f_close"])}</button>'
        if in_dialog
        else f'<a class="at-btn at-btn--primary" href="{d["base"]}">{E(d["f_home"])}</a>'
    )
    return (
        f'<div id="signup-form-view"><h2 id="signup-title">{E(d["f_title"])}</h2><p class="at-muted">{E(d["f_intro"])}</p>'
        f'<noscript><div class="at-alert at-alert--warning"><div>{E(d["f_nojs"])}</div></div></noscript>'
        f'<div class="at-alert at-alert--danger" id="signup-error" role="alert" hidden><div><strong id="signup-error-title">{E(d["f_err"])}</strong><p id="signup-error-text">{E(d["f_err_p"])}</p></div></div>'
        f'<form id="signup-form" class="at-stack" novalidate>'
        + field("su-name", d["f_name"], '<input class="at-input" id="su-name" name="name" autocomplete="name" maxlength="120" required dir="auto">')
        + field("su-email", d["f_email"], '<input class="at-input" id="su-email" name="email" type="email" autocomplete="email" maxlength="254" required dir="ltr">')
        + field("su-company", d["f_company"], '<input class="at-input" id="su-company" name="company" autocomplete="organization" maxlength="160" required dir="auto">')
        + field("su-country", d["f_country"], f'<select class="at-select" id="su-country" name="country" autocomplete="country" required><option value="">{E(d["f_country_ph"])}</option></select>')
        + field("su-phone", d["f_phone"], '<input class="at-input" id="su-phone" name="phone" type="tel" autocomplete="tel" maxlength="40" dir="ltr">')
        + field("su-build", d["f_build"], '<textarea class="at-textarea" id="su-build" name="goal" maxlength="1000" required dir="auto"></textarea>')
        + '<div class="hp" aria-hidden="true"><label>Website<input id="su-hp" name="website" tabindex="-1" autocomplete="off"></label></div>'
        + f'<div class="at-field"><label class="at-check"><input type="checkbox" id="su-consent" name="consent" required><span>{E(d["f_consent"])}</span></label><p class="at-error-text" id="su-consent-err" hidden></p></div>'
        + f'<button type="submit" class="at-btn at-btn--primary" id="su-submit">{E(d["f_submit"])}</button></form></div>'
        f'<div id="signup-thanks" hidden tabindex="-1"><h2>{E(d["f_thanks"])}</h2><p>{E(d["f_thanks_p"])}</p>{done}</div>'
        f'<script type="application/json" id="signup-config">{cfg}</script>'
    )


def dialog(d: dict, lang: str) -> str:
    return (
        f'<dialog id="signup" class="at-dialog signup" aria-labelledby="signup-title"><button type="button" class="dialog-close at-btn at-btn--ghost at-btn--icon" data-close aria-label="{E(d["f_close"])}">&times;</button>'
        + signup_form(d, lang, True)
        + "</dialog>"
    )


def head_html(d: dict, lang: str, title: str, desc: str, path: str, alt_en: str = "/", alt_ar: str = "/ar/") -> str:
    return f"""<!DOCTYPE html>
<html lang="{lang}" dir="{d['dir']}" data-theme="light">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{E(title)}</title>
<meta name="description" content="{E(desc)}">
<meta name="theme-color" content="#071E50">
<meta property="og:title" content="{E(title)}">
<meta property="og:description" content="{E(desc)}">
<link rel="canonical" href="{HOST}{path}">
<link rel="alternate" hreflang="en" href="{HOST}{alt_en}">
<link rel="alternate" hreflang="ar" href="{HOST}{alt_ar}">
<link rel="alternate" hreflang="x-default" href="{HOST}{alt_en}">
<link rel="icon" href="/static/brand/aurateam-app-icon.svg" type="image/svg+xml">
<link rel="icon" href="/favicon.ico" sizes="32x32">
<link rel="stylesheet" href="/static/tokens.css">
<link rel="stylesheet" href="/static/fonts.css">
<link rel="stylesheet" href="/static/components.css">
<link rel="stylesheet" href="/static/site.css">
<script src="/static/boot.js"></script>
</head>"""


def header_html(d: dict, lang: str, anchors: str, cta_on: bool) -> str:
    """The sticky header. anchors is the page the #section links point at ("" on the landing page itself)."""
    docs = d["docs"]
    nav = "".join(f'<a href="{anchors}#{i}">{E(t)}</a>' for i, t in d["nav"])
    cta = f'<a class="at-btn header-cta" href="{d["base"]}signup/" data-signup>{E(d["sign_up"])}</a>' if cta_on else ""
    return f"""<a class="skip-link" href="#main">{E(d['skip'])}</a>
<header class="topbar"><div class="container nav-row">
<a class="brand-link" href="{d['base']}" aria-label="Aurateam"><img class="logo-light" src="/static/brand/aurateam-wordmark-light.svg" alt="" width="150" height="31"><img class="logo-dark" src="/static/brand/aurateam-wordmark-dark.svg" alt="" width="150" height="31"></a>
<nav class="main-nav" id="main-nav" aria-label="{E(d['nav_label'])}">{nav}<a href="{docs}">{E(d['foot_docs'])}</a></nav>
<div class="nav-actions">
<a class="lang" href="{d['other']}" lang="{d['other_lang']}" hreflang="{d['other_lang']}" data-lang="{d['other_lang']}">{icon('globe')}<span>{E(d['other_label'])}</span></a>
<button class="theme-button" type="button" id="theme" aria-label="{E(d['theme'])}">{icon('moon', 'moon')}{icon('sun', 'sun')}</button>
<a class="signin" href="{STUDIO}">{E(d['sign_in'])}</a>
{cta}
<button class="menu-button" type="button" aria-controls="main-nav" aria-expanded="false" aria-label="{E(d['menu'])}">{icon('menu')}</button>
</div></div></header>
"""


def footer_html(d: dict, lang: str) -> str:
    docs = d["docs"]
    ar = lang == "ar"
    en_docs = "/docs/"
    return f"""<footer class="footer"><div class="container footer-grid">
<div><a class="brand-link" href="{d['base']}" aria-label="Aurateam"><img class="logo-light" src="/static/brand/aurateam-wordmark-light.svg" alt="" width="150" height="31"><img class="logo-dark" src="/static/brand/aurateam-wordmark-dark.svg" alt="" width="150" height="31"></a><p>{E(d['foot_desc'])}</p></div>
<div><strong>{E(d['foot_dev'])}</strong><a href="{docs}">{E(d['foot_docs'])}</a><a href="{en_docs if ar else '/docs/ar/'}">{E(d['foot_ar'])}</a><a href="/llms.txt" dir="ltr">llms.txt</a><a href="/openapi.json" dir="ltr">openapi.json</a><a href="{PLUGIN_REPO}">{E(d['foot_plugin'])}</a></div>
<div><strong>{E(d['foot_more'])}</strong><a href="{STUDIO}">{E(d['foot_studio'])}</a><a href="{MARKETING}">{E(d['foot_ready'])}</a><a href="{d['other']}" lang="{d['other_lang']}" data-lang="{d['other_lang']}">{E(d['other_label'])}</a></div>
</div><div class="container footer-bottom"><span>{E(d['rights'])}</span></div></footer>"""


def signup_page(lang: str) -> str:
    """/signup/ and /ar/signup/: the same request form as a plain page, for browsers without dialog support or without JS."""
    d = CONTENT[lang]
    other = d["other"] + "signup/"
    en, ar = "/signup/", "/ar/signup/"
    d2 = dict(d, other=other)
    return (
        head_html(d2, lang, d["f_title"] + " | AuraTeam", d["f_intro"], d["base"] + "signup/", en, ar)
        + f'\n<body>\n{header_html(d2, lang, d["base"], False)}\n<main id="main" class="signup-page"><div class="container"><div class="at-card signup-card">'
        + signup_form(d, lang, False)
        + f'</div></div></main>\n{footer_html(d2, lang)}\n<script src="/static/site.js" defer></script>\n</body></html>\n'
    )


def make(lang: str) -> str:
    d = CONTENT[lang]
    ar = lang == "ar"
    docs = d["docs"]
    en_docs = "/docs/"

    def doc(path: str) -> str:
        return f"{docs}{path}"

    caps = "".join(
        f'<article class="cap"><div class="cap-icon">{icon(ic)}</div><h3>{E(t)}</h3><p>{E(p)}</p>'
        f'<a class="more" href="{doc(link)}">{E(d["learn"])}<span class="visually-hidden"> — {E(t)}</span>'
        f'{icon("arrow", "dir")}</a></article>'
        for ic, t, p, link in d["caps"]
    )
    sdks = ""
    for name, pkg, install, status, link, label in d["sdks"]:
        line = copy_block(install, d, name, f"install-{name.lower()}") if install else ""
        sdks += (
            f'<article class="at-card sdk"><h3>{E(name)}</h3><p class="pkg" dir="ltr"><code>{E(pkg)}</code></p>'
            f'<p>{E(status)}</p>{line}<a class="more" href="{doc(link)}">{E(label)}{icon("arrow", "dir")}</a></article>'
        )
    sec = "".join(
        f'<li><div>{icon("check")}</div><div><h3>{E(t)}</h3><p>{E(p)} <a href="{doc(link)}">{E(d["learn"])}</a></p></div></li>'
        for t, p, link in d["sec"]
    )
    steps = "".join(
        f'<li class="step"><span class="num" aria-hidden="true">{i}</span><div><h3>{E(t)}</h3><p>{E(p)}</p>'
        f'<a class="more" href="{doc(link)}">{E(label)}{icon("arrow", "dir")}</a></div></li>'
        for i, (t, p, link, label) in enumerate(d["steps"], 1)
    )
    points = "".join(f'<li>{icon("check")}<span>{E(p)}</span></li>' for p in d["studio_points"])
    code = (
        f'<div class="code-card" aria-label="{E(d["code_title"])}"><div class="code-head"><strong>{E(d["code_title"])}</strong>'
        f'<div class="at-segment" role="group" aria-label="{E(d["tabs"])}">'
        f'<button type="button" data-code="ts" aria-pressed="true">TypeScript</button>'
        f'<button type="button" data-code="py" aria-pressed="false">Python</button></div></div>'
        f'<pre class="at-pre" dir="ltr" tabindex="0"><code id="code-ts" data-panel="ts">{E(TS_CODE)}</code>'
        f'<code id="code-py" data-panel="py" hidden>{E(PY_CODE)}</code></pre>'
        f'<div class="code-foot"><span>{E(d["code_note"])}</span>'
        f'<button type="button" class="at-btn at-btn--secondary at-btn--sm copy" data-copy-active="1" data-done="{E(d["copied"])}">'
        f'{icon("copy")}<span>{E(d["copy"])}</span></button></div></div>'
    )
    return f"""{head_html(d, lang, d['title'], d['description'], d['base'])}
<body>
{header_html(d, lang, "", True)}
<main id="main">
<section class="hero"><div class="hero-glow"></div><div class="container hero-grid">
<div class="hero-copy"><p class="hero-kicker"><span></span>{E(d['kicker'])}</p>
<h1>{E(d['h1'])} <span>{E(d['h1_accent'])}</span></h1>
<p class="hero-desc">{E(d['lead'])}</p>
<div class="hero-buttons"><a class="at-btn hero-cta" href="{d['base']}signup/" data-signup>{E(d['sign_up'])}</a><a class="at-btn hero-secondary" href="{STUDIO}">{E(d['sign_in'])}</a><a class="at-btn hero-secondary" href="{docs}">{E(d['cta_docs'])}</a></div>
<p class="hero-note">{E(d['note'])}</p></div>
<div class="hero-visual">{code}</div>
</div></section>
<section class="section" id="platform"><div class="container">
<div class="section-heading"><p class="eyebrow">{E(d['platform_label'])}</p><h2>{E(d['platform_title'])}</h2><p>{E(d['platform_desc'])}</p></div>
<div class="caps">{caps}</div></div></section>
<section class="section alt" id="sdks"><div class="container">
<div class="section-heading"><p class="eyebrow">{E(d['sdk_label'])}</p><h2>{E(d['sdk_title'])}</h2><p>{E(d['sdk_desc'])}</p></div>
<div class="sdk-grid">{sdks}
<article class="at-card sdk"><h3>{E(d['rest'])}</h3><p>{E(d['rest_desc'])}</p><a class="more" href="/openapi.json" dir="ltr">{E(d['rest_link'])}{icon('arrow', 'dir')}</a></article>
<article class="at-card sdk"><h3>{E(d['ai'])}</h3><p>{E(d['ai_desc'])}</p><a class="more" href="/llms.txt" dir="ltr">{E(d['ai_link'])}{icon('arrow', 'dir')}</a></article>
</div></div></section>
<section class="section" id="mcp"><div class="container">
<div class="section-heading"><p class="eyebrow">{E(d['mcp_label'])}</p><h2>{E(d['mcp_title'])}</h2><p>{E(d['mcp_desc'])}</p></div>
<div class="two">
<article class="at-card"><h3>{E(d['mcp_h'])}</h3><p>{E(d['mcp_p'])}</p>{copy_block(MCP_LINE, d, d['mcp_h'], 'mcp-line')}<a class="more" href="{doc(d['mcp_doc'])}">{E(d['mcp_link'])}{icon('arrow', 'dir')}</a></article>
<article class="at-card"><h3>{E(d['plug_h'])}</h3><p>{E(d['plug_p'])}</p>{copy_block(INSTALL_LINE, d, d['plug_h'], 'install-line')}<p class="links"><a class="more" href="{doc(d['plug_doc'])}">{E(d['plug_link'])}{icon('arrow', 'dir')}</a> <a class="more" href="{PLUGIN_REPO}">{E(d['src'])}{icon('arrow', 'dir')}</a></p></article>
</div></div></section>
<section class="section alt" id="studio"><div class="container studio-grid">
<div><p class="eyebrow">{E(d['studio_label'])}</p><h2>{E(d['studio_title'])}</h2><p class="lead">{E(d['studio_desc'])}</p>
<div class="hero-actions"><a class="at-btn at-btn--primary" href="{STUDIO}">{E(d['sign_in'])}</a><a class="at-btn at-btn--secondary" href="{d['base']}signup/" data-signup>{E(d['sign_up'])}</a><a class="at-btn at-btn--secondary" href="{doc(d['studio_doc'])}">{E(d['studio_doc_label'])}</a></div></div>
<ul class="checks at-card">{points}</ul></div></section>
<section class="section" id="security"><div class="container">
<div class="section-heading"><p class="eyebrow">{E(d['sec_label'])}</p><h2>{E(d['sec_title'])}</h2><p>{E(d['sec_desc'])}</p></div>
<ul class="sec">{sec}</ul></div></section>
<section class="section alt" id="start"><div class="container">
<div class="section-heading"><p class="eyebrow">{E(d['start_label'])}</p><h2>{E(d['start_title'])}</h2></div>
<ol class="steps">{steps}</ol></div></section>
<section class="ready"><div class="container ready-inner"><div><h2>{E(d['ready_title'])}</h2><p>{E(d['ready_desc'])}</p></div><a class="at-btn hero-cta" href="{MARKETING}">{E(d['ready_cta'])}</a></div></section>
</main>
{footer_html(d, lang)}
{dialog(d, lang)}
<script src="/static/site.js" defer></script>
</body></html>
"""


def build(out: Path, root: Path = ROOT) -> list[str]:
    """Write the landing pages and /static into out; return the written paths (relative)."""
    (out / "ar").mkdir(parents=True, exist_ok=True)
    (out / "index.html").write_text(make("en"), encoding="utf-8")
    (out / "ar" / "index.html").write_text(make("ar"), encoding="utf-8")
    (out / "signup").mkdir(exist_ok=True)
    (out / "ar" / "signup").mkdir(exist_ok=True)
    (out / "signup" / "index.html").write_text(signup_page("en"), encoding="utf-8")
    (out / "ar" / "signup" / "index.html").write_text(signup_page("ar"), encoding="utf-8")
    (out / "robots.txt").write_text(f"User-agent: *\nAllow: /\n\nSitemap: {HOST}/sitemap.xml\n", encoding="utf-8")
    shutil.copyfile(root / "static" / "favicon.ico", out / "favicon.ico")
    static = out / "static"
    shutil.rmtree(static, ignore_errors=True)
    shutil.copytree(root / "static", static)
    for name in ("site.css", "site.js", "boot.js"):
        shutil.copyfile(root / "landing" / name, static / name)
    return sorted(p.relative_to(out).as_posix() for p in out.rglob("*") if p.is_file())


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    args = ap.parse_args(argv)
    files = build(Path(args.out))
    print(f"landing: wrote {len(files)} files to {args.out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
