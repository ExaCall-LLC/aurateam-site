# Error codes

Every error answer carries a stable `error.code`. Build your handling on the code, never on the message text. `error.params` gives the values the message was built from by name, and `error.i18n.ar` is the message in Arabic, so a screen can show it in either language. A code may have several messages; each is listed.

## Errors stored on runs and jobs

A run, workflow run, document, transcription or other background job that failed keeps its reason as text (for example `error` on a run, or in the `run.failed` event). Messages written for you stay as they are: a validation message, a model provider's refusal, a tool's own error. Any other failure reads `INTERNAL_ERROR: Something went wrong on our end (reference …)`, and a database failure reads `DATABASE_ERROR: A database operation failed (reference …)`. Quote the reference (the run, job or request id) to support. An error stored before this rule shows the same text without a reference.

## Codes

This page is generated from the code; it is not edited by hand.

| Code | Message (English) | Message (Arabic) |
|---|---|---|
| `ACCESS_DENIED` | The account that approved this sign-in can no longer use it | لم يعد بإمكان الحساب الذي وافق على تسجيل الدخول هذا استخدامه |
| `ACCESS_DENIED` | The sign-in was refused in the browser | رُفض تسجيل الدخول في المتصفح |
| `ACCESS_DENIED` | The workspace of this sign-in no longer exists | مساحة العمل الخاصة بتسجيل الدخول هذا لم تعد موجودة |
| `ACCOUNT_NOT_FOUND` | This account cannot connect a computer | لا يمكن لهذا الحساب ربط حاسوب |
| `ACTIVATION_CONFLICT` | This company already has another customer id at this phone provider. Change it with PUT /v1/companies/{company_id}/phone-account | لهذه الشركة معرّف عميل آخر لدى مزوّد الهاتف. غيّره عبر PUT /v1/companies/{company_id}/phone-account |
| `ACTIVATION_CONFLICT` | This company was already activated with another template or other agent values. Change the agent itself, or send the first request's values | سبق تفعيل هذه الشركة بقالب آخر أو بقيم وكيل أخرى. غيّر الوكيل نفسه، أو أرسل قيم الطلب الأول |
| `ACT_AS_FORBIDDEN` | Members always act as themselves: {what} needs an org owner or admin, or an API key | يتصرف الأعضاء دائمًا بصفتهم الشخصية: يتطلب {what} مالك المؤسسة أو مشرفها، أو مفتاح API |
| `AGENT_ALREADY_HIRED` | This agent is already hired into this project | هذا الوكيل مُستقدَم بالفعل إلى هذا المشروع |
| `AGENT_ALREADY_IN_WORKSPACE` | Agent is already available in this workspace | الوكيل متاح بالفعل في مساحة العمل هذه |
| `AGENT_CHANGED` | The agent changed since you read it. Reload it and apply your change again. | تغيّر الوكيل منذ قرأته. أعد تحميله ثم طبّق تغييرك من جديد. |
| `AGENT_HAS_WORKSPACE_RESOURCES` | The agent uses resources of its current workspace that the target workspace cannot see: detach them first | يستخدم الوكيل موارد من مساحة عمله الحالية لا تراها مساحة العمل الهدف: افصلها أولاً |
| `AGENT_NAME_EXISTS` | Agent named '{name}' already exists | يوجد وكيل باسم '{name}' بالفعل |
| `AGENT_NOT_ACTIVE` | This agent is not active | هذا الوكيل غير نشط |
| `AGENT_PAUSED` | Agent is not active | الوكيل غير نشط |
| `AGENT_RUN_FAILED` | Agent execution failed: {e} | فشل تنفيذ الوكيل: {e} |
| `AGENT_RUN_FAILED` | The message could not be started | تعذّر بدء الرسالة |
| `AGENT_RUN_FAILED` | The model stopped before the answer was finished. Try again. | توقف النموذج قبل أن تكتمل الإجابة. أعد المحاولة. |
| `AGENT_RUN_FAILED` | This run stopped because its next approval could not be prepared. Tools that already ran stay done; nothing is waiting for approval. | توقف هذا التشغيل لأن طلب الموافقة التالي تعذّر تجهيزه. ما نُفّذ من الأدوات يبقى منفَّذًا، ولا شيء بانتظار الموافقة. |
| `AGENT_SANDBOX_EXISTS` | This agent already has a sandbox ({existing}): use that one, or delete it first. | لدى هذا الوكيل بيئة معزولة بالفعل ({existing}): استخدمها، أو احذفها أولاً. |
| `ALIAS_REQUIRED` | The live alias always exists; move it instead | الاسم المستعار live موجود دائمًا؛ انقله بدلًا من إنشاء غيره |
| `ANOTHER_INVITATION_WAITING` | Another invitation is waiting at the organization: cancel it by naming it (waiting_invitation_id) | توجد دعوة أخرى قائمة لدى المؤسسة: ألغِها بتسميتها (waiting_invitation_id) |
| `ANSWERER_NOT_ALLOWED` | Only a person or an application answers an agent's request | لا يجيب عن طلب الوكيل إلا شخص أو تطبيق |
| `APPROVAL_EXPIRED` | The run waited too long for a decision and can no longer continue | انتظر التشغيل قرارًا لفترة طويلة جدًا ولم يعد بالإمكان متابعته |
| `APPROVAL_EXPIRED` | The run waited too long for approval and can no longer continue | انتظر التشغيل الموافقة وقتًا طويلًا ولم يعد بالإمكان متابعته |
| `ARTIFACT_RECORDS_FULL` | This artifact may hold at most {cap} records | لا يجوز أن يحتوي هذا العنصر على أكثر من {cap} سجلًّا |
| `ARTIFACT_RECORD_TOO_LARGE` | The record is {size} bytes; the limit is {cap} bytes | حجم السجل {size} بايت، والحد الأقصى {cap} بايت |
| `ARTIFACT_SERVING_MISCONFIGURED` | Pages cannot open: the serving host is not separate | تعذّر فتح الصفحات: مضيف التقديم غير منفصل |
| `ARTIFACT_TICKETS_UNAVAILABLE` | Page tickets are unavailable; retry shortly. | تذاكر الصفحات غير متاحة حاليًا، يُرجى إعادة المحاولة بعد قليل. |
| `ARTIFACT_TOO_LARGE` | The page is {size} bytes; the limit is {cap} bytes | حجم الصفحة {size} بايت، والحد الأقصى {cap} بايت |
| `ATTACHMENTS_TOO_LARGE` | Attachments total {total} bytes; the limit is {max_bytes} | إجمالي حجم المرفقات {total} بايت، والحد الأقصى {max_bytes} |
| `ATTACHMENT_NOT_SUPPORTED` | Attachment '{name}': {why} | المرفق '{name}': {why} |
| `ATTACHMENT_UNAVAILABLE` | Attachment '{filename}' could not be read | تعذّرت قراءة المرفق '{filename}' |
| `AUDIO_TOO_LARGE` | The audio is larger than {max_upload_bytes} bytes | حجم الملف الصوتي يتجاوز {max_upload_bytes} بايت |
| `AUDIO_TOO_LONG` | The recording is longer than {max_audio_seconds} seconds | التسجيل أطول من {max_audio_seconds} ثانية |
| `AUTHORIZATION_PENDING` | Nobody has approved this sign-in yet | لم يوافق أحد على تسجيل الدخول هذا بعد |
| `AUTOMATION_CALL_REFUSED` | This call cannot be made as it is set up | لا يمكن إجراء هذه المكالمة بهذا الإعداد |
| `AUTOMATION_LOOP` | The loop guard did not let this start: automations keep starting each other | منع حارس التكرار هذا البدء: الأتمتات تستمر في تشغيل بعضها |
| `BOT_ALREADY_CONNECTED` | This bot is already connected to an agent | هذا البوت مربوط بوكيل بالفعل |
| `BREAK_GLASS_DISABLED` | The break-glass account is not enabled | حساب الطوارئ (break-glass) غير مفعّل |
| `BREAK_GLASS_MISSING` | There is no break-glass account | لا يوجد حساب طوارئ (break-glass) |
| `BREAK_GLASS_WINDOW` | minutes: 1 to {limit} (identity.break_glass_max_minutes) | minutes: من 1 إلى {limit} (identity.break_glass_max_minutes) |
| `CALLER_ID_EXISTS` | This caller ID is already registered | معرّف المتصل هذا مسجّل بالفعل |
| `CALLER_ID_LIMIT` | A company may have up to 100 caller IDs | يجوز للشركة حتى 100 معرّف متصل |
| `CALLER_ID_OF_ANOTHER_COMPANY` | This caller ID is another company's number. If it is your own number, write it with its country code; else ask your administrator | معرّف المتصل هذا رقم شركة أخرى. إن كان رقمك أنت فاكتبه مع رمز الدولة، وإلا فاطلب من المسؤول |
| `CALLER_ID_OF_ANOTHER_COMPANY` | This would make a company show another company's number as caller ID ({named}). If it is your own number, write it with its country code | سيجعل هذا إحدى الشركات تُظهر رقم شركة أخرى معرّفًا للمتصل ({named}). إن كان رقمك أنت فاكتبه مع رمز الدولة |
| `CALL_HAS_NO_CALLER_TURNS` | The call has no caller turns to replay | لا تحتوي المكالمة على أدوار للمتصل لإعادة تشغيلها |
| `CALL_NOT_LIVE` | This call is not live (or is not one of this company's) | هذه المكالمة ليست جارية الآن (أو ليست من مكالمات هذه الشركة) |
| `CALL_RULES_UNAVAILABLE` | The agent's rules could not be read, so the call did not start. Try again. | تعذّرت قراءة قواعد الوكيل، فلم تبدأ المكالمة. أعد المحاولة. |
| `COMPANY_ALREADY_LINKED` | The company already has an active link under this provider | للشركة ارتباط نشط بالفعل لدى هذا المزوّد |
| `COMPANY_DELETING` | The company is being deleted | الشركة قيد الحذف |
| `COMPANY_HAS_MEMBERS` | The company has {count} local member(s) that linking removes for good: send remove_local_members: true to link anyway | في الشركة {count} من الأفراد المحليين الذين سيُحذفون نهائيًا عند الربط. أرسل remove_local_members: true لإتمام الربط |
| `COMPANY_HAS_MEMBERS` | The company has {count} local member(s) who would lose access: first link the tenant under Sign-in links, sharing the company only if they may be removed (remove_local_members) | في الشركة {count} من الأفراد المحليين الذين سيفقدون وصولهم: اربط المؤسسة أولًا من روابط تسجيل الدخول، ولا تشارك الشركة إلا إن جاز حذفهم (remove_local_members) |
| `COMPANY_KEYS_DISABLED` | API keys limited to a company are not switched on yet (companies.company_keys_enabled) | مفاتيح API المقيّدة بشركة غير مفعّلة بعد (companies.company_keys_enabled) |
| `COMPANY_KEY_NEEDED` | Ending a call needs a company key, not one limited to a workspace | إنهاء المكالمة يحتاج إلى مفتاح شركة وليس مفتاحًا مقيَّدًا بمساحة عمل |
| `COMPANY_MISMATCH` | This would put the resource in another company than its workspace's; moving between companies is not supported | سيضع هذا المورد في شركة غير شركة مساحة العمل التابع لها؛ والنقل بين الشركات غير مدعوم |
| `COMPANY_NOT_ACTIVE` | Company '{company_id}' is {status} | الشركة '{company_id}' {status} |
| `COMPANY_NOT_ACTIVE` | This company is not active | هذه الشركة غير نشطة |
| `COMPANY_NOT_ACTIVE` | This credential's company is {status} | حالة شركة بيانات الاعتماد هذه: {status} |
| `COMPANY_NOT_FOUND` | Company '{company_id}' not found in this organization | الشركة '{company_id}' غير موجودة في هذه المؤسسة |
| `COMPANY_NOT_READY` | This credential's company is still being set up | شركة بيانات الاعتماد هذه ما زالت قيد الإعداد |
| `COMPANY_SUSPENDED` | This credential's company is suspended | شركة بيانات الاعتماد هذه موقوفة |
| `CONSENT_ALREADY_RECORDED` | Consent for this voice is already recorded | تم تسجيل الموافقة على هذا الصوت مسبقًا |
| `CONVERSATIONAL_MODEL_UNRESOLVED` | Conversational workflow compiled without a resolved model; call resolve_conversational_llm() first. | جرى تصريف سير العمل الحواري دون نموذج محدَّد؛ استدعِ resolve_conversational_llm() أولًا. |
| `CREDENTIAL_DECRYPT_FAILED` | Failed to decrypt API key | تعذّر فك تشفير مفتاح API |
| `CREDIT_EXHAUSTED` | This organization's AuraTeam credit is being used by calls that are running now. Retry when they end, or top it up. | رصيد AuraTeam لهذه المؤسسة تستخدمه الآن مكالمات جارية. أعد المحاولة عند انتهائها، أو اشحن الرصيد. |
| `CREDIT_EXHAUSTED` | This organization's AuraTeam credit is used up. Top it up, or use your own provider keys. | نفد رصيد AuraTeam لهذه المؤسسة. اشحنه، أو استخدم مفاتيح المزوّدين الخاصة بك. |
| `CREDIT_UNAVAILABLE` | The credit balance could not be checked; retry shortly. | تعذّر التحقق من الرصيد؛ أعد المحاولة بعد قليل. |
| `DECRYPTION_FAILED` | Failed to decrypt setting — encryption key may have changed | تعذّر فك تشفير الإعداد؛ ربما تغيّر مفتاح التشفير |
| `DEFAULT_COMPANY_MISSING` | This organization has no default company | ليس لهذه المؤسسة شركة افتراضية |
| `DEFAULT_COMPANY_NOT_ACTIVATABLE` | Your own default company is not activated this way | لا تُفعَّل شركتك الافتراضية بهذه الطريقة |
| `DEVICE_LIMIT_REACHED` | You already have {live} connected devices (the most is {value}). Remove one in My devices first | لديك بالفعل {live} من الأجهزة المتصلة (الحد الأقصى {value}). أزل أحدها من «أجهزتي» أولًا |
| `DEVICE_NODES_DISABLED` |  |  |
| `DEVICE_OWNER_MUST_BE_PERSON` | A device acts as a person: sign in (or use your own login key) | يعمل الجهاز بصفة شخص: سجّل الدخول (أو استخدم مفتاح تسجيل الدخول الخاص بك) |
| `DOCKER_HOST_INCOMPLETE` | The Docker host provider has no complete TLS credential (CA, client cert and key); edit it under Providers in the admin portal. | مزوّد مضيف Docker لا يملك بيانات اعتماد TLS كاملة (CA وشهادة العميل والمفتاح)؛ عدّله ضمن «المزوّدون» في بوابة الإدارة. |
| `DOCKER_UNAVAILABLE` | Docker is not available: {e} | Docker غير متاح: {e} |
| `DOCUMENT_DAMAGED` | This file is damaged or not what it says it is. Save it again and upload the new copy. | هذا الملف تالف أو لا يطابق ما يصرّح به. احفظه من جديد وارفع النسخة الجديدة. |
| `DOCUMENT_FROM_SOURCE` | This document is a page of website source '{source_id}': it cannot be {action} on its own. Sync the source to refresh its pages, or delete the source to remove them. | هذا المستند صفحة من مصدر الموقع '{source_id}'، ولا يمكن {action} بمعزل عنه. زامن المصدر لتحديث صفحاته، أو احذف المصدر لإزالتها. |
| `DOCUMENT_NO_TEXT` | No text was found to index. Check that the file or page has text that can be selected, not only pictures, then add it again or sync the website again. | لم يُعثر على نص لفهرسته. تأكد من أن الملف أو الصفحة تحتوي على نص يمكن تحديده، لا صور فقط، ثم أضفه من جديد أو زامن الموقع من جديد. |
| `DOCUMENT_SERVER_BUSY` | The server did not have enough free memory to read this just now. It will be tried again automatically. | لم تتوفر في الخادم ذاكرة حرة كافية للقراءة الآن. ستُعاد المحاولة تلقائيًا. |
| `DOCUMENT_SERVER_BUSY_GAVE_UP` | The server did not have enough memory to read this, and has stopped trying for now. The next sync of the website tries it again; a file can be indexed again later. | لم تتوفر في الخادم ذاكرة كافية للقراءة، فتوقفت المحاولات الآن. تعيد المزامنة التالية للموقع المحاولة، ويمكن إعادة فهرسة الملف لاحقًا. |
| `DOCUMENT_TEXT_TOO_LARGE` | This file has more text than can be indexed at once. Split it into smaller files and upload them. | يحتوي هذا الملف على نص أكثر مما يمكن فهرسته دفعة واحدة. قسّمه إلى ملفات أصغر وارفعها. |
| `DOCUMENT_TOO_COMPLEX` | Reading this file needed more memory or time than allowed, so it was not indexed. Split it or save it as PDF or plain text. | تطلبت قراءة هذا الملف ذاكرة أو وقتًا أكثر من المسموح، فلم تتم فهرسته. قسّمه أو احفظه بصيغة PDF أو نص عادي. |
| `DOCUMENT_TOO_LARGE_UNPACKED` | This file is too large once opened. Split it or remove large pictures, then upload it again. | هذا الملف كبير جدًا بعد فك ضغطه. قسّمه أو أزل الصور الكبيرة ثم ارفعه من جديد. |
| `DOCUMENT_TOO_MANY_CHUNKS` | This has more text than one document can hold (over {limit} parts). Split the file or page, or use a larger part size for the knowledge base, then add it again or sync the website again. | يحتوي هذا على نص أكثر مما يتسع له مستند واحد (أكثر من {limit} جزءًا). قسّم الملف أو الصفحة، أو استخدم حجم أجزاء أكبر لقاعدة المعرفة، ثم أضفه من جديد أو زامن الموقع من جديد. |
| `DOCUMENT_TOO_MANY_PAGES` | This PDF has more than {limit} pages. Split it and upload the parts. | يتجاوز ملف PDF هذا {limit} صفحة. قسّمه وارفع الأجزاء. |
| `DOC_LIMIT` | This project holds the most instruction docs allowed (projects settings) | يضم هذا المشروع الحد الأقصى المسموح به من مستندات التعليمات (إعدادات المشاريع) |
| `DO_NOT_CALL_TENANT` | This number was added by your organization and cannot be removed here | أضافت مؤسستك هذا الرقم ولا يمكن إزالته من هنا |
| `DRAFT_CHANGED` | The draft has changed since it was checked, so nothing was published: read it again, then publish | تغيّرت المسودة بعد فحصها، فلم يُنشر شيء: اقرأها من جديد ثم انشر |
| `EMAIL_EXISTS` | Platform admin with email '{email}' already exists | يوجد مسؤول منصّة بالبريد الإلكتروني '{email}' بالفعل |
| `EMAIL_EXISTS` | User with email '{email}' already exists in this org | يوجد مستخدم بالبريد الإلكتروني '{email}' في هذه المؤسسة بالفعل |
| `ENCRYPTION_NOT_CONFIGURED` | ENCRYPTION_KEY is not set | لم يُضبط ENCRYPTION_KEY |
| `EVENT_RESERVED` | Reserved event(s), not emitted yet: {value} | أحداث محجوزة لم تُصدَر بعد: {value} |
| `EXPIRED_TOKEN` | The sign-in expired. Run `aurateam login` again | انتهت صلاحية تسجيل الدخول. شغّل `aurateam login` مرة أخرى |
| `EXTERNAL_REF_CONFLICT` | A company with external_ref '{external_ref}' already exists with another body | توجد شركة بالمعرّف الخارجي external_ref '{external_ref}' بمحتوى مختلف |
| `EXTERNAL_REF_EXISTS` | Another company already has external_ref '{ref}' | لدى شركة أخرى بالفعل external_ref '{ref}' |
| `EXTERNAL_REF_EXISTS` | Another company already has this external_ref | توجد شركة أخرى تستخدم external_ref هذا بالفعل |
| `FILE_CONTENT_MISSING` | The content of '{path}' is missing from storage | محتوى '{path}' مفقود من التخزين |
| `FILE_EMPTY` | The file is empty | الملف فارغ |
| `FILE_EMPTY` | Uploaded file is empty | الملف المرفوع فارغ |
| `FILE_IN_PROJECT` | '{filename}' is a project file; hire the agent into the project instead | '{filename}' ملف من ملفات المشروع؛ استقدم الوكيل إلى المشروع بدلًا من ذلك |
| `FILE_IN_PROJECT` | This file belongs to a project; only that project's knowledge base takes it | هذا الملف يخص مشروعًا؛ ولا تقبله إلا قاعدة المعرفة الخاصة بذلك المشروع |
| `FILE_IN_PROJECT` | This file belongs to a project; use /v1/projects/{project_id}/files (path '{path}') | هذا الملف ينتمي إلى مشروع. استخدم /v1/projects/{project_id}/files (المسار '{path}') |
| `FILE_IN_USE` | This file is indexed in one or more knowledge bases. Remove it from them first. | هذا الملف مفهرس في قاعدة معرفة واحدة أو أكثر. أزله منها أولًا. |
| `FILE_NAME_INVALID` | The file name holds control characters | يحتوي اسم الملف على محارف تحكم |
| `FILE_NOT_FOUND` |  |  |
| `FILE_PATH_CONFLICT` | '{clash}' is a file, not a folder | '{clash}' ملف وليس مجلدًا |
| `FILE_PATH_CONFLICT` | A parent of '{path}' is a file, not a folder | المجلد الأعلى لـ '{path}' ملف وليس مجلدًا |
| `FILE_PATH_IS_FOLDER` | '{path}' is a folder | '{path}' مجلد |
| `FILE_PATH_TAKEN` | '{clash}' already exists at the destination | '{clash}' موجود بالفعل في الوجهة |
| `FILE_PATH_TAKEN` | '{path}' already exists; pass overwrite=true to replace it | المسار '{path}' موجود بالفعل؛ مرّر overwrite=true لاستبداله |
| `FILE_PATH_TAKEN` | Another write to this path happened at the same time; try again | تمت كتابة أخرى على هذا المسار في الوقت نفسه؛ حاول مرة أخرى |
| `FILE_SIZE_MISMATCH` | The upload is not the {size} bytes announced for this link | حجم المرفوع ليس {size} بايت كما أُعلن لهذا الرابط |
| `FILE_TOO_LARGE` | File too large: exceeds the {limit} byte limit | الملف كبير جدًا: يتجاوز الحد البالغ {limit} بايت |
| `FILE_TOO_LARGE` | File too large: {count} bytes exceeds the {limit} byte limit | الملف كبير جدًا: {count} بايت يتجاوز الحد الأقصى البالغ {limit} بايت |
| `FILE_TOO_LARGE` | File too large: {size} bytes exceeds the {limit} byte limit | حجم الملف كبير جدًا: {size} بايت يتجاوز الحد المسموح به وهو {limit} بايت |
| `FILE_TOO_LARGE_INLINE` | Inline uploads take at most {cap} bytes; use file_upload_url for this file | الرفع المضمّن يقبل {cap} بايت كحد أقصى؛ استخدم file_upload_url لهذا الملف |
| `FILE_TYPE_MISMATCH` | The file's content is not of the announced type {mime_type} | محتوى الملف ليس من النوع المعلن {mime_type} |
| `FILE_UPLOAD_CONFLICT` | A concurrent upload of this file failed; retry the upload | فشل رفع متزامن لهذا الملف. أعد محاولة الرفع |
| `FILE_UPLOAD_DENIED` | You may no longer upload this file | لم يعد مسموحًا لك برفع هذا الملف |
| `FIRST_ADMIN_CHANGE_RUNNING` | Another change to the first admin is running: try again shortly | يجري الآن تغيير آخر للمشرف الأول: أعد المحاولة بعد قليل |
| `FOLDER_TOO_LARGE` | The folder holds more than {cap} files; delete smaller folders | يحتوي المجلد على أكثر من {cap} ملف؛ احذف مجلدات أصغر |
| `FOLDER_TOO_LARGE` | The folder holds more than {cap} files; move smaller folders | يضم المجلد أكثر من {cap} ملف؛ انقل مجلدات أصغر |
| `FORBIDDEN` | '{path}' was written by someone else; agents change only their own files | كتب '{path}' شخص آخر؛ ولا يغيّر الوكلاء إلا ملفاتهم الخاصة |
| `FORBIDDEN` | A company API key cannot list the organization's people; use a tenant key or sign in | لا يستطيع مفتاح API الخاص بالشركة عرض أفراد المؤسسة. استخدم مفتاحًا على مستوى المستأجر أو سجّل الدخول |
| `FORBIDDEN` | A company API key cannot {action}; use a tenant key or sign in | لا يمكن لمفتاح API الخاص بشركة أن {action}؛ استخدم مفتاح المستأجر أو سجّل الدخول |
| `FORBIDDEN` | A key limited to a company can only create keys limited to that company | لا يمكن لمفتاح مقيَّد بشركة إلا إنشاء مفاتيح مقيَّدة بالشركة نفسها |
| `FORBIDDEN` | A project key cannot rename its peer; register a new label | لا يمكن لمفتاح المشروع إعادة تسمية نظيره؛ سجّل تسمية جديدة |
| `FORBIDDEN` | A project key cannot start calls | لا يمكن لمفتاح المشروع بدء المكالمات |
| `FORBIDDEN` | A project key has no Organizer | ليس لمفتاح المشروع منظّم |
| `FORBIDDEN` | A project-restricted API key cannot add agents; use agents/register for itself | لا يستطيع مفتاح API المقيَّد بمشروع إضافة وكلاء. استخدم agents/register لتسجيل الوكيل نفسه |
| `FORBIDDEN` | A project-restricted API key cannot archive or reopen its project | لا يمكن لمفتاح API المقيّد بمشروع أن يؤرشف مشروعه أو يعيد فتحه |
| `FORBIDDEN` | A project-restricted API key cannot create projects | لا يمكن لمفتاح API مقيَّد بمشروع إنشاء مشاريع |
| `FORBIDDEN` | A project-restricted API key cannot delete projects | لا يمكن لمفتاح API المقيّد بمشروع حذف المشاريع |
| `FORBIDDEN` | A project-restricted API key cannot hire agents or change hires | لا يستطيع مفتاح API المقيَّد بمشروع توظيف وكلاء أو تغيير التوظيفات |
| `FORBIDDEN` | A project-restricted API key cannot rename its project's slug | لا يمكن لمفتاح API المقيّد بمشروع أن يغيّر slug مشروعه |
| `FORBIDDEN` | A tenant rule is changed from the tenant level | قاعدة المؤسسة تُغيَّر من مستوى المؤسسة |
| `FORBIDDEN` | A workspace API key can only act in its own workspace | لا يمكن لمفتاح API الخاص بمساحة العمل أن يعمل إلا داخل مساحة العمل نفسها |
| `FORBIDDEN` | A workspace API key can only create keys for its own workspace | لا يمكن لمفتاح API الخاص بمساحة عمل إنشاء مفاتيح إلا لمساحة العمل نفسها |
| `FORBIDDEN` | A workspace API key can only read its own workspace's calls | لا يستطيع مفتاح API الخاص بمساحة العمل إلا قراءة مكالمات مساحة العمل نفسها |
| `FORBIDDEN` | A workspace API key can only use its own workspace's styles | لا يمكن لمفتاح API الخاص بمساحة عمل استخدام سوى أنماط مساحة العمل نفسها |
| `FORBIDDEN` | A workspace API key can only use its own workspace's voices | لا يمكن لمفتاح API الخاص بمساحة العمل أن يستخدم إلا أصوات مساحة العمل نفسها |
| `FORBIDDEN` | A workspace API key cannot choose the default workspace | لا يمكن لمفتاح API الخاص بمساحة عمل اختيار مساحة العمل الافتراضية |
| `FORBIDDEN` | A workspace API key cannot {action}; use an org-scoped key or sign in | لا يستطيع مفتاح API الخاص بمساحة العمل تنفيذ الإجراء: {action}. استخدم مفتاحًا على مستوى المؤسسة أو سجّل الدخول |
| `FORBIDDEN` | Agents cannot pin memories | لا يمكن للوكلاء تثبيت الذكريات |
| `FORBIDDEN` | An API key cannot change a company's limits. An administrator signs in to change them. | لا يمكن لمفتاح API تغيير حدود الشركة. يسجّل مسؤول دخوله لتغييرها. |
| `FORBIDDEN` | An API key cannot change the organization's starting call limits. An owner or administrator signs in to change them. | لا يستطيع مفتاح API تغيير حدود البداية للمكالمات في المؤسسة. يسجّل المالك أو المسؤول دخوله ليغيّرها. |
| `FORBIDDEN` | An API key may only tighten the company's limits. A company administrator signs in and raises them with PATCH /v1/company/limits/outbound_calls. | لا يستطيع مفتاح API إلا تشديد حدود الشركة. يسجّل مسؤول الشركة دخوله ويرفعها عبر PATCH /v1/company/limits/outbound_calls. |
| `FORBIDDEN` | An org-wide knowledge base can only be changed with an org-scoped key | لا يمكن تغيير قاعدة معرفة على مستوى المؤسسة إلا بمفتاح على مستوى المؤسسة |
| `FORBIDDEN` | An org-wide {what} can only be changed by an org-wide caller | {what} على مستوى المؤسسة لا يغيّره إلا مستدعٍ على مستوى المؤسسة |
| `FORBIDDEN` | Attaching with '{access_mode}' needs your own {value} access to the space | يتطلب الإرفاق بالوضع '{access_mode}' أن تملك أنت صلاحية {value} على المساحة |
| `FORBIDDEN` | Cannot create a key with role '{role}' (higher than your own) | لا يمكن إنشاء مفتاح بالدور '{role}' (أعلى من دورك) |
| `FORBIDDEN` | Cannot delete blueprints owned by another organization | لا يمكن حذف المخططات الأساسية التي تملكها مؤسسة أخرى |
| `FORBIDDEN` | Cannot delete system blueprints | لا يمكن حذف المخططات الأساسية للنظام |
| `FORBIDDEN` | Cannot modify blueprints owned by another organization | لا يمكن تعديل المخططات الأساسية المملوكة لمؤسسة أخرى |
| `FORBIDDEN` | Cannot modify system blueprints | لا يمكن تعديل المخططات الأساسية للنظام |
| `FORBIDDEN` | Cannot modify system/platform skills | لا يمكن تعديل مهارات النظام أو المنصّة |
| `FORBIDDEN` | Changing an entry's status requires 'review' access to the space | تغيير حالة الإدخال يتطلب صلاحية 'review' على المساحة |
| `FORBIDDEN` | Changing projects needs one of these roles: {value} | تغيير المشاريع يتطلب أحد هذه الأدوار: {value} |
| `FORBIDDEN` | Changing roles needs an owner or admin (people or keys), not a project key | يتطلب تغيير الأدوار مالكًا أو مشرفًا (أشخاصًا أو مفاتيح)، وليس مفتاح مشروع |
| `FORBIDDEN` | Changing roles requires an admin or owner | تغيير الأدوار يتطلب مشرفًا أو مالكًا |
| `FORBIDDEN` | Changing this entry requires 'review' access, or 'write' access to your own entry | تغيير هذا الإدخال يتطلب صلاحية 'review'، أو صلاحية 'write' على إدخالك أنت |
| `FORBIDDEN` | Deleting a project needs an owner or admin | حذف المشروع يتطلب مالكًا أو مسؤولًا |
| `FORBIDDEN` | Deleting {what} needs an owner or admin (not a project key) | يتطلب حذف {what} مالكًا أو مشرفًا (وليس مفتاح مشروع) |
| `FORBIDDEN` | Hiring agents needs one of these roles: {value} | استقدام الوكلاء يتطلب أحد هذه الأدوار: {value} |
| `FORBIDDEN` | Insufficient permissions to edit '{category}.{key}' | الصلاحيات غير كافية لتعديل '{category}.{key}' |
| `FORBIDDEN` | Listing a project's messages needs an owner or admin (people or keys), not a project key | عرض رسائل المشروع يتطلب مالكًا أو مسؤولًا (أشخاصًا أو مفاتيح)، وليس مفتاح مشروع |
| `FORBIDDEN` | MCP write tools need one of these roles: {value} | تتطلب أدوات الكتابة في MCP أحد هذه الأدوار: {value} |
| `FORBIDDEN` | Memory '{name}' belongs to another author; save under a new name | الذكرى '{name}' تعود إلى كاتب آخر؛ احفظها باسم جديد |
| `FORBIDDEN` | Moving an agent needs an organization-wide caller, not a workspace key | نقل الوكيل يحتاج مستدعياً على مستوى المؤسسة، لا مفتاح مساحة عمل |
| `FORBIDDEN` | Only a signed-in person can do this, not an API key | لا يستطيع ذلك إلا شخص مسجّل الدخول، وليس مفتاح API |
| `FORBIDDEN` | Only an admin or owner changes a mandatory rule or makes a rule mandatory | المشرف أو المالك فقط يغيّر قاعدة إلزامية أو يجعل قاعدة إلزامية |
| `FORBIDDEN` | Only an admin or owner makes a rule mandatory | المشرف أو المالك فقط يجعل القاعدة إلزامية |
| `FORBIDDEN` | Only an org-wide caller (JWT or org API key) can move a skill between workspaces | لا ينقل مهارة بين مساحات العمل إلا مستدعٍ على مستوى المؤسسة (JWT أو مفتاح API للمؤسسة) |
| `FORBIDDEN` | Only an owner can change or remove an owner | لا يستطيع تغيير المالك أو إزالته إلا مالك |
| `FORBIDDEN` | Only an owner can grant the owner role | لا يستطيع منح دور المالك إلا مالك |
| `FORBIDDEN` | Only an owner or admin may change end_user_read (it exposes memory to end users) | لا يغيّر end_user_read إلا المالك أو المشرف (فهو يتيح للمستخدمين النهائيين الاطلاع على الذاكرة) |
| `FORBIDDEN` | Only its owner or an admin changes this subscription | لا يغيّر هذا الاشتراك إلا مالكه أو مسؤول |
| `FORBIDDEN` | Only the org name can be changed here; plan and status are set by a platform admin | يمكن تغيير اسم المؤسسة فقط من هنا؛ أما الخطة والحالة فيضبطهما مشرف المنصّة |
| `FORBIDDEN` | Only the platform administrator creates organizations | لا يُنشئ المؤسسات إلا مسؤول المنصّة |
| `FORBIDDEN` | Only the platform operator can loosen these limits: {value}. An organization may set starting values that are no looser than the platform's, and may not raise or remove a daily cost limit. | لا يوسّع هذه الحدود إلا مشغّل المنصّة: {value}. للمؤسسة أن تضع قيم بداية لا تتجاوز اتساع قيم المنصّة، وليس لها أن ترفع حدّ التكلفة اليومي أو تزيله. |
| `FORBIDDEN` | Pinning an entry requires 'review' access to the space | تثبيت إدخال يتطلب صلاحية 'review' على المساحة |
| `FORBIDDEN` | Platform admin tokens cannot access org routes | لا يمكن لرموز مسؤول المنصّة الوصول إلى مسارات المؤسسة |
| `FORBIDDEN` | Platform admin tokens cannot access sandbox proxies | لا يمكن لرموز مشرف المنصّة الوصول إلى وكلاء البيئة المعزولة |
| `FORBIDDEN` | Reading a secret value needs an owner/admin or an API key with the secrets:read scope | قراءة قيمة سرّ تتطلب مالكًا أو مشرفًا، أو مفتاح API بنطاق الصلاحية secrets:read |
| `FORBIDDEN` | Reconciling covers the whole organization: use an org-scoped key | التسوية تشمل المؤسسة كلها: استخدم مفتاحًا على مستوى المؤسسة |
| `FORBIDDEN` | Removing a tool that has an approval is for an organization owner or admin | إزالة أداة لها موافقة مخصّصة لمالك المؤسسة أو مديرها |
| `FORBIDDEN` | Requires '{perm}' access to memory space '{name}' | يتطلب '{perm}' الوصول إلى مساحة الذاكرة '{name}' |
| `FORBIDDEN` | Requires one of: {value} | يتطلب أحد هذه الأدوار: {value} |
| `FORBIDDEN` | Sending to a project's agents needs write access to it | الإرسال إلى وكلاء مشروع يتطلب صلاحية الكتابة عليه |
| `FORBIDDEN` | Setting project secrets needs one of these roles: {value} (or an API key with the {SECRETS_WRITE_SCOPE} scope) | تعيين أسرار المشروع يتطلب أحد هذه الأدوار: {value} (أو مفتاح API بنطاق الصلاحية {SECRETS_WRITE_SCOPE}) |
| `FORBIDDEN` | Sharing agents across workspaces needs an org-wide caller (JWT or org API key) | مشاركة الوكلاء بين مساحات العمل تتطلب مستدعيًا على مستوى المؤسسة (JWT أو مفتاح API للمؤسسة) |
| `FORBIDDEN` | System spaces are immutable | مساحات النظام غير قابلة للتعديل |
| `FORBIDDEN` | The break-glass account's password is set on the server only | كلمة مرور حساب الطوارئ (break-glass) تُضبط على الخادم فقط |
| `FORBIDDEN` | The organization's credit is for its owners and admins, and for keys of the whole organization | رصيد المؤسسة لمالكيها ومسؤوليها، ولمفاتيح المؤسسة كلها |
| `FORBIDDEN` | This API key belongs to another workspace | مفتاح API هذا يخص مساحة عمل أخرى |
| `FORBIDDEN` | This API key is restricted to one project: only /v1/projects and /mcp | مفتاح API هذا مقيَّد بمشروع واحد: /v1/projects و/mcp فقط |
| `FORBIDDEN` | This API key is restricted to one project: only the projects tools | مفتاح API هذا مقيّد بمشروع واحد: أدوات المشاريع فقط |
| `FORBIDDEN` | This action needs a platform admin who may change platform settings | يتطلب هذا الإجراء مشرف منصّة مخوّلًا بتغيير إعدادات المنصّة |
| `FORBIDDEN` | This endpoint requires a workspace API key | تتطلب نقطة النهاية هذه مفتاح API خاصًا بمساحة عمل |
| `FORBIDDEN` | This endpoint requires platform admin authentication | تتطلب نقطة النهاية هذه مصادقة مسؤول المنصّة |
| `FORBIDDEN` | This is for a signed-in person; API keys and agents have their own sessions | هذا مخصص لشخص مسجّل الدخول؛ لمفاتيح API والوكلاء جلساتها الخاصة |
| `FORBIDDEN` | This page may read its data but not change it | يمكن لهذه الصفحة قراءة بياناتها لكن لا يمكنها تغييرها |
| `FORBIDDEN` | Tool approval is set by an organization owner or admin | ضبط موافقة الأداة مخصّص لمالك المؤسسة أو مديرها |
| `FORBIDDEN` | Voice clean-up covers the whole organization: use an org-scoped key | تنظيف الصوت يشمل المؤسسة كلها: استخدم مفتاحًا على مستوى المؤسسة |
| `FORBIDDEN` | Voice gateways need an API key with the '{GATEWAY_SCOPE}' scope | تتطلب بوابات الصوت مفتاح API بنطاق الصلاحية '{GATEWAY_SCOPE}' |
| `FORBIDDEN` | Voice needs an admin API key or one with the voice:write scope | يتطلب الصوت مفتاح API لمشرف، أو مفتاحًا يملك نطاق الصلاحية voice:write |
| `FORBIDDEN` | Voice needs the voice:write permission in this context | تتطلب الميزة الصوتية صلاحية voice:write في هذا السياق |
| `FORBIDDEN` | You can no longer read project '{slug}': your access to it changed during this conversation. Carry on without it and say so. | لم يعد بإمكانك قراءة المشروع '{slug}': تغيّرت صلاحيتك عليه أثناء هذه المحادثة. تابع بدونه واذكر ذلك. |
| `FORBIDDEN` | You can no longer write to project '{slug}': your access to it changed during this conversation. Carry on without it and say so. | لم يعد بإمكانك الكتابة في المشروع '{slug}': تغيّرت صلاحيتك عليه أثناء هذه المحادثة. تابع بدونه واذكر ذلك. |
| `FORBIDDEN` | You cannot subscribe to this workspace's events: {why} | لا يمكنك الاشتراك في أحداث مساحة العمل هذه: {why} |
| `FORBIDDEN` | You may not start calls with this agent | لا يُسمح لك ببدء مكالمات بهذا الوكيل |
| `FORBIDDEN` | Your access is limited to a workspace or project, and this target is outside it | صلاحيتك محصورة في مساحة عمل أو مشروع، وهذا الهدف خارج نطاقها |
| `FORBIDDEN` | Your role may not run this operation | لا يسمح دورك بتنفيذ هذه العملية |
| `FORBIDDEN` | Your role may read page data but not change it (artifacts.data_write_roles) | يتيح لك دورك قراءة بيانات الصفحة دون تغييرها (artifacts.data_write_roles) |
| `FORBIDDEN` | Your role may read this page's data but not change it | يمكن لدورك قراءة بيانات هذه الصفحة لكن لا يمكنه تغييرها |
| `FORBIDDEN` | Your sign-in comes from the identity provider: password and email are set there | تسجيل دخولك قادم من مزوّد الهوية؛ وتُعيَّن كلمة المرور والبريد الإلكتروني هناك |
| `GATEWAY_IS_COMPANY_LEVEL` | The voice gateway belongs to the company: use a company key | بوابة الصوت تتبع الشركة: استخدم مفتاحًا على مستوى الشركة |
| `HUMAIN_BUSY` | HUMAIN has no free place for another call | لا يوجد لدى HUMAIN مكان شاغر لمكالمة أخرى |
| `HUMAIN_BUSY` | HUMAIN's limit is reached: too many requests or streams at once | بلغ حد HUMAIN: طلبات أو تدفقات كثيرة في وقت واحد |
| `HUMAIN_GREETING_TOO_LONG` | The greeting is too long to be recorded (about {seconds} seconds, at most {limit}): the agent will say it live. Shorten it to have it played at once. | التحية أطول من أن تُسجَّل (نحو {seconds} ثانية، والحد {limit}): سيقولها الوكيل مباشرة. اختصرها لتُشغَّل فورًا. |
| `HUMAIN_KEY_REJECTED` | The HUMAIN key was refused | رُفض مفتاح HUMAIN |
| `HUMAIN_NO_CREDIT` | The HUMAIN account has no credit left | لم يبقَ رصيد في حساب HUMAIN |
| `HUMAIN_PREPAID_REQUIRED` | The HUMAIN account needs prepaid credit to run voice agents | يحتاج حساب HUMAIN إلى رصيد مدفوع مسبقًا لتشغيل الوكلاء الصوتيين |
| `HUMAIN_SCOPE_MISSING` | The HUMAIN key is not allowed to run voice agents: tick agent when you create the key, or turn it on later on the key's page | لا يُسمح لمفتاح HUMAIN بتشغيل الوكلاء الصوتيين: حدّد صلاحية agent عند إنشاء المفتاح، أو فعّلها لاحقًا من صفحة المفتاح |
| `HUMAIN_SCOPE_MISSING` | The HUMAIN key lacks a permission: speech recognition and the voice (tts) must be allowed on the key | مفتاح HUMAIN تنقصه صلاحية: يجب أن يسمح المفتاح بالتعرّف على الكلام وبالصوت (tts) |
| `HUMAIN_TEXT_TOO_LONG` | The text is too long for one HUMAIN voice request | النص أطول من أن يُرسل إلى صوت HUMAIN في طلب واحد |
| `HUMAIN_TOO_MANY_TOOLS` | HUMAIN takes at most {limit} tools and this agent has {total}: {count} built in ({names}) and {own} of its own, with room for {places} of its own. Remove tools or choose another voice engine. | يقبل HUMAIN {limit} أداة على الأكثر، ولدى هذا الوكيل {total}: {count} مدمجة ({names}) و{own} خاصة به، والمتاح لأدواته {places}. احذف بعض الأدوات أو اختر محركًا صوتيًا آخر. |
| `HUMAIN_TOO_MANY_TOOLS` | This agent has more tools than HUMAIN takes | لدى هذا الوكيل أدوات أكثر مما يقبله HUMAIN |
| `HUMAIN_TOO_MANY_TOOLS` | This version has {total} tools and HUMAIN takes at most {limit}. Calls will not start on HUMAIN: they go to the fallback voice engine, or fail when there is none. Remove tools or choose another voice engine. | لدى هذا الإصدار {total} من الأدوات ويقبل HUMAIN {limit} على الأكثر. لن تبدأ المكالمات على HUMAIN: ستنتقل إلى محرّك الصوت البديل، أو تفشل إن لم يوجد. احذف بعض الأدوات أو اختر محركًا صوتيًا آخر. |
| `HUMAIN_UNAVAILABLE` | HUMAIN speech is unavailable | خدمة الكلام في HUMAIN غير متاحة |
| `HUMAIN_UNAVAILABLE` | The HUMAIN voice engine is unavailable | محرك HUMAIN الصوتي غير متاح |
| `IDEMPOTENCY_KEY_REUSED` | This Idempotency-Key was already used for another message | سبق استخدام Idempotency-Key هذا لرسالة أخرى |
| `IDEMPOTENCY_KEY_REUSED` | This Idempotency-Key was already used for another message; use a new key for a new message | استُخدم Idempotency-Key هذا بالفعل لرسالة أخرى؛ استخدم مفتاحًا جديدًا لرسالة جديدة |
| `IDEMPOTENCY_KEY_REUSED` | This Idempotency-Key was already used for another request; use a new key | استُخدم Idempotency-Key هذا بالفعل لطلب آخر؛ استخدم مفتاحًا جديدًا |
| `IDEMPOTENCY_KEY_REUSED` | This idempotency key was used before with another amount | استُخدم مفتاح التكرار هذا من قبل بمبلغ مختلف |
| `IDEMPOTENCY_KEY_REUSED` | This idempotency key was used for a different call | استُخدم مفتاح منع التكرار هذا لمكالمة مختلفة |
| `IDENTITY_UNAVAILABLE` | The sign-in service can't be reached; try again shortly | تعذّر الوصول إلى خدمة الدخول؛ أعد المحاولة بعد قليل |
| `IDP_ORG_ALREADY_LINKED` | That organization is already being set up for another tenant | يجري إعداد هذه المؤسسة لمؤسسة أخرى |
| `IDP_ORG_ALREADY_LINKED` | That organization is already linked to another tenant | هذه المؤسسة مرتبطة بمؤسسة أخرى بالفعل |
| `IDP_ORG_ALREADY_LINKED` | That organization or company is already linked | المؤسسة أو الشركة مرتبطة بالفعل |
| `IDP_ORG_ALREADY_LINKED` | That organization was linked before: link it from the tenant's sign-in links instead | سبق ربط هذه المؤسسة: اربطها من روابط تسجيل الدخول الخاصة بالمؤسسة |
| `INTERNAL_ERROR` | Something went wrong on our end. | حدث خطأ من جانبنا. |
| `INVALID_ALIAS` | An alias is 1-63 lower-case letters, digits or dashes, starting with a letter | الاسم المستعار مكوّن من 1 إلى 63 حرفًا لاتينيًا صغيرًا أو رقمًا أو شرطة، ويبدأ بحرف |
| `INVALID_CHUNK_CONFIG` | chunk_overlap ({merged_overlap}) must be less than chunk_size ({merged_size}) | يجب أن تكون قيمة chunk_overlap ({merged_overlap}) أقل من chunk_size ({merged_size}) |
| `INVALID_CREDENTIALS` | API key expired | انتهت صلاحية مفتاح API |
| `INVALID_CREDENTIALS` | Basic sign-in takes an AuraTeam API key as the password | يتطلب تسجيل الدخول الأساسي مفتاح API من AuraTeam ككلمة مرور |
| `INVALID_CREDENTIALS` | Invalid API key | مفتاح API غير صالح |
| `INVALID_CREDENTIALS` | Invalid email or password | البريد الإلكتروني أو كلمة المرور غير صحيحة |
| `INVALID_CREDENTIALS` | Invalid logout token | رمز تسجيل الخروج غير صالح |
| `INVALID_CREDENTIALS` | Invalid logout token: audience not accepted | رمز تسجيل خروج غير صالح: الجمهور المستهدف غير مقبول |
| `INVALID_CREDENTIALS` | Invalid logout token: carries a nonce | رمز تسجيل الخروج غير صالح: يحتوي على nonce |
| `INVALID_CREDENTIALS` | Invalid logout token: issuer not accepted | رمز تسجيل الخروج غير صالح: الجهة المُصدِرة غير مقبولة |
| `INVALID_CREDENTIALS` | Invalid logout token: names no person or session | رمز تسجيل الخروج غير صالح: لا يحدد شخصًا ولا جلسة |
| `INVALID_CREDENTIALS` | Invalid logout token: no back-channel logout event | رمز تسجيل خروج غير صالح: لا يوجد حدث تسجيل خروج عبر القناة الخلفية |
| `INVALID_CREDENTIALS` | Invalid logout token: no issue time | رمز تسجيل الخروج غير صالح: لا يحمل وقت إصدار |
| `INVALID_CREDENTIALS` | Invalid logout token: no key id | رمز تسجيل الخروج غير صالح: لا يحتوي على معرّف المفتاح |
| `INVALID_CREDENTIALS` | Invalid logout token: not a logout token | رمز تسجيل الخروج غير صالح: ليس رمز تسجيل خروج |
| `INVALID_CREDENTIALS` | Invalid logout token: signing algorithm not accepted | رمز تسجيل خروج غير صالح: خوارزمية التوقيع غير مقبولة |
| `INVALID_CREDENTIALS` | Invalid logout token: the key doesn't sign with this algorithm | رمز تسجيل الخروج غير صالح: المفتاح لا يوقّع بهذه الخوارزمية |
| `INVALID_CREDENTIALS` | Invalid logout token: too old | رمز تسجيل الخروج غير صالح: قديم جدًا |
| `INVALID_CREDENTIALS` | Invalid or expired page data token | رمز بيانات الصفحة غير صالح أو منتهي الصلاحية |
| `INVALID_CREDENTIALS` | Invalid or expired page ticket | تذكرة الصفحة غير صالحة أو منتهية الصلاحية |
| `INVALID_CREDENTIALS` | Invalid or expired token | الرمز غير صالح أو منتهي الصلاحية |
| `INVALID_CREDENTIALS` | Invalid or expired upload link | رابط الرفع غير صالح أو منتهي الصلاحية |
| `INVALID_CREDENTIALS` | Invalid token | الرمز غير صالح |
| `INVALID_CREDENTIALS` | Invalid token: client not accepted | رمز غير صالح: العميل غير مقبول |
| `INVALID_CREDENTIALS` | Invalid token: issuer not accepted | الرمز غير صالح: الجهة المُصدِرة غير مقبولة |
| `INVALID_CREDENTIALS` | Invalid token: missing org context | الرمز غير صالح: سياق المؤسسة مفقود |
| `INVALID_CREDENTIALS` | Invalid token: no key id | الرمز غير صالح: لا يحتوي على معرّف مفتاح |
| `INVALID_CREDENTIALS` | Invalid token: no subject | رمز غير صالح: لا يحتوي على موضوع |
| `INVALID_CREDENTIALS` | Invalid token: not an access token | الرمز غير صالح: ليس رمز وصول |
| `INVALID_CREDENTIALS` | Invalid token: signing algorithm not accepted | الرمز غير صالح: خوارزمية التوقيع غير مقبولة |
| `INVALID_CREDENTIALS` | Invalid token: the key doesn't sign with this algorithm | الرمز غير صالح: المفتاح لا يوقّع بهذه الخوارزمية |
| `INVALID_CREDENTIALS` | Invalid token: unknown signing key | رمز غير صالح: مفتاح التوقيع غير معروف |
| `INVALID_CREDENTIALS` | Invalid token: {e} | الرمز غير صالح: {e} |
| `INVALID_CREDENTIALS` | Missing Authorization header | ترويسة Authorization مفقودة |
| `INVALID_CREDENTIALS` | Missing node key | مفتاح العقدة مفقود |
| `INVALID_CREDENTIALS` | Missing or invalid credentials | بيانات الدخول مفقودة أو غير صالحة |
| `INVALID_CREDENTIALS` | Missing page data token | رمز بيانات الصفحة مفقود |
| `INVALID_CREDENTIALS` | Node keys are valid only at POST /v1/nodes/token | مفاتيح العُقد صالحة فقط عند POST /v1/nodes/token |
| `INVALID_CREDENTIALS` | Node tokens are valid only on the node endpoints | رموز العُقد (Node) صالحة فقط على نقاط نهاية العُقد |
| `INVALID_CREDENTIALS` | The person this API key belongs to can no longer use it | لم يعد بإمكان الشخص صاحب مفتاح API هذا استخدامه |
| `INVALID_CREDENTIALS` | The sandbox ticket is invalid, used or expired | تذكرة البيئة المعزولة غير صالحة أو سبق استخدامها أو انتهت صلاحيتها |
| `INVALID_CREDENTIALS` | This API key's project is archived | مشروع مفتاح API هذا مؤرشف |
| `INVALID_CREDENTIALS` | This credential's company no longer exists | شركة بيانات الاعتماد هذه لم تعد موجودة |
| `INVALID_CREDENTIALS` | Token expired | انتهت صلاحية الرمز |
| `INVALID_CREDENTIALS` | Token missing org_id | الرمز لا يحتوي على org_id |
| `INVALID_CREDENTIALS` | You no longer have access to this page | لم يعد لديك حق الوصول إلى هذه الصفحة |
| `INVALID_CREDENTIALS` | Your sign-in session has ended; sign in again | انتهت جلسة تسجيل دخولك؛ سجّل الدخول مرة أخرى |
| `INVALID_GRANT` | This sign-in is unknown or already used. Run `aurateam login` again | تسجيل الدخول هذا غير معروف أو سبق استخدامه. شغّل `aurateam login` مرة أخرى |
| `INVALID_LAST_EVENT_ID` | Last-Event-ID must be the id of a stream event you received (a whole number from 0) | يجب أن يكون Last-Event-ID معرّف حدث بثّ استلمته (عددًا صحيحًا يبدأ من 0) |
| `INVALID_ROLE` | role: must be one of admin, builder, member | role: يجب أن يكون أحد admin أو builder أو member |
| `INVALID_ROLE` | role: must be one of {value} | role: يجب أن يكون أحد القيم التالية: {value} |
| `INVALID_SCOPES` | activation.key.scopes: not available to an activation key: {value}. Available: {value2} | activation.key.scopes: غير متاح لمفتاح التفعيل: {value}. المتاح: {value2} |
| `INVALID_SCOPES` | scopes: API key scopes cannot be empty. Use ['all:all'] for full access or omit to default to all:all. | scopes: لا يمكن أن تكون نطاقات صلاحية مفتاح API فارغة. استخدم ['all:all'] للوصول الكامل أو احذفها لتصبح all:all افتراضيًا. |
| `INVALID_SCOPES` | scopes: a tenant-wide key holds governance scopes only (org, companies, api_keys, providers, audit). Make a key for a company, workspace or project to do work | scopes: يحمل المفتاح على مستوى المستأجر نطاقات الحوكمة فقط (org وcompanies وapi_keys وproviders وaudit). أنشئ مفتاحًا لشركة أو مساحة عمل أو مشروع لتنفيذ العمل |
| `INVALID_SCOPES` | scopes: a tenant-wide key holds governance scopes only; not allowed on it: {value} | scopes: يحمل المفتاح على مستوى المستأجر نطاقات الحوكمة فقط؛ غير مسموح بها عليه: {value} |
| `INVALID_SCOPES` | scopes: not in the scope catalogue (GET /v1/api-keys/scopes): {value} | scopes: غير موجودة في كتالوج نطاقات الصلاحية (GET /v1/api-keys/scopes): {value} |
| `INVALID_STATE` | Cannot cancel run in '{status}' state | لا يمكن إلغاء تشغيل في حالة '{status}' |
| `INVALID_STATE` | Run cannot be resumed (its job is {outcome}) | لا يمكن استئناف التشغيل (حالة مهمته: {outcome}) |
| `INVALID_STATE` | Run is not paused (status: {status}) | التشغيل غير متوقف مؤقتًا (الحالة: {status}) |
| `INVALID_STATE` | Run is not paused (status: {value}) | التشغيل ليس متوقفًا مؤقتًا (الحالة: {value}) |
| `INVALID_TRANSITION` | Cannot transition from '{status}' to '{new_status}' | لا يمكن الانتقال من '{status}' إلى '{new_status}' |
| `INVALID_VERSION` | version must be a positive number or 'draft' | يجب أن يكون version رقمًا موجبًا أو 'draft' |
| `INVITATION_ACCEPTED` | The first admin has already accepted | قبل المدير الأول الدعوة بالفعل |
| `INVITATION_PENDING` | An invitation is out: cancel it first | هناك دعوة مرسلة: ألغِها أولًا |
| `KB_HAS_DOCUMENTS` | Cannot change {value} on a knowledge base that already holds {document_count} document(s): existing chunks were built with the current settings and would no longer match. Reindex the knowledge base explicitly instead. | لا يمكن تغيير {value} في قاعدة معرفة تحتوي بالفعل على {document_count} مستند(ات): فقد بُنيت المقاطع الحالية بالإعدادات الحالية ولن تتطابق بعد التغيير. أعد فهرسة قاعدة المعرفة صراحةً بدلًا من ذلك. |
| `KB_IN_PROJECT` | This knowledge base belongs to a project; change it through the project's files (/v1/projects/{p}/files) | قاعدة المعرفة هذه تابعة لمشروع؛ عدّلها من خلال ملفات المشروع (/v1/projects/{p}/files) |
| `KB_SOURCE_LIMIT` | This knowledge base already has {cap} website sources (knowledge.website_max_sources_per_kb). Delete one first. | تضم قاعدة المعرفة هذه بالفعل {cap} مصدرًا من مواقع الويب (knowledge.website_max_sources_per_kb). احذف أحدها أولًا. |
| `KNOWLEDGE_EMBEDDING_FAILED` | The indexing service did not answer as expected. Add the file again or sync the website again later. | لم تستجب خدمة الفهرسة كما هو متوقع. أضف الملف من جديد أو زامن الموقع من جديد لاحقًا. |
| `KNOWLEDGE_INDEXING_FAILED` | This could not be indexed. Add the file again or sync the website again later; if it keeps failing, contact support. | تعذرت فهرسة هذا المحتوى. أضف الملف من جديد أو زامن الموقع من جديد لاحقًا، وإذا تكرر الفشل فتواصل مع الدعم. |
| `KNOWLEDGE_INDEXING_INTERRUPTED` | Indexing stopped before it finished. Add the file again or sync the website again. | توقفت الفهرسة قبل أن تكتمل. أضف الملف من جديد أو زامن الموقع من جديد. |
| `KNOWLEDGE_SEARCH_NOT_CONFIGURED` | Text indexing is not set up on this platform. Ask the platform administrator, then add the file again or sync the website again. | فهرسة النصوص غير مُعدّة في هذه المنصة. اطلب ذلك من مسؤول المنصة، ثم أضف الملف من جديد أو زامن الموقع من جديد. |
| `LINK_NOT_ACTIVE` | The link is already retired | الرابط متقاعد بالفعل |
| `LINK_NOT_CONFIRMED` | Confirm the tenant id and the organization id to link them | أكّد معرّف المؤسسة ومعرّف مؤسسة الدخول لربطهما |
| `LIVE_TICKET_INVALID` | A GPT-Live connect ticket (Bearer vlt_...) is required. | مطلوب تذكرة اتصال GPT-Live (Bearer vlt_...). |
| `LIVE_TICKET_INVALID` | The connect ticket is invalid, expired or already used. | تذكرة الاتصال غير صالحة أو منتهية أو سبق استخدامها. |
| `MCP_AUTH_FAILED` | The MCP server rejected the credentials (HTTP {status}). Check the key and try again | رفض خادم MCP بيانات الاعتماد (HTTP {status}). تحقق من المفتاح وحاول مرة أخرى |
| `MCP_CATALOG_SLUG_TAKEN` | Catalog slug '{value}' already exists | معرّف الفهرس '{value}' مستخدم بالفعل |
| `MCP_CREDENTIAL_REQUIRED` |  |  |
| `MCP_DISABLED` | The AuraTeam MCP server is turned off on this platform | خادم AuraTeam MCP متوقف على هذه المنصّة |
| `MCP_DISCOVERY_FAILED` | Could not list tools from the MCP server ({detail}) | تعذّر سرد الأدوات من خادم MCP ({detail}) |
| `MCP_DISCOVERY_TIMEOUT` | The MCP server at {url} did not answer within {value}s | لم يستجب خادم MCP على {url} خلال {value} ثانية |
| `MCP_NOT_A_PROVIDER_SERVER` | This MCP server is not a credential-provider connection | خادم MCP هذا ليس اتصالًا بمزوّد بيانات اعتماد |
| `MCP_OAUTH_NOT_SUPPORTED` | This MCP server needs OAuth sign-in, which is not available yet. Register it as a custom MCP server if you have a token it accepts | يتطلب خادم MCP هذا تسجيل دخول عبر OAuth وهو غير متاح بعد. سجّله كخادم MCP مخصص إن كان لديك رمز يقبله |
| `MCP_PROVIDER_NOT_CONFIGURED` |  |  |
| `MCP_PROVIDER_UNKNOWN` | Unknown credential provider '{name}'. Available: {value} | مزوّد بيانات الاعتماد '{name}' غير معروف. المتاح: {value} |
| `MCP_REGISTRY_SYNC_SKIPPED` |  |  |
| `MEMBER_EXISTS` | This person is already a member of the company | هذا الشخص عضو بالفعل في الشركة |
| `MEMORY_LIMIT` | This project holds the most memories allowed (projects settings) | يضم هذا المشروع الحد الأقصى المسموح به من الذكريات (إعدادات المشاريع) |
| `MESSAGING_DISABLED` | Peer messaging is turned off on this platform | المراسلة بين النظراء متوقفة على هذه المنصّة |
| `METADATA_TOO_LARGE` | metadata is larger than {MAX_METADATA_BYTES} bytes | حجم metadata أكبر من {MAX_METADATA_BYTES} بايت |
| `MISSING_SESSION` | This run cannot be resumed: it was created before runs could be resumed. Start a new run | لا يمكن استئناف هذا التشغيل: أُنشئ قبل أن يصبح استئناف التشغيل متاحًا. ابدأ تشغيلًا جديدًا |
| `MODEL_ACCESS_CHANGED` | The organization's AuraTeam model list changed since you read it. Reload it and apply it again. | تغيّرت قائمة نماذج AuraTeam للمؤسسة منذ قراءتك لها. أعد تحميلها ثم طبّق التغيير مرة أخرى. |
| `MODEL_ALREADY_EXISTS` | Model '{model_id}' already exists for this provider | النموذج '{model_id}' موجود بالفعل لدى هذا المزوّد |
| `MODEL_CONTENT_REFUSED` | The model refused this content. Change the request and try again. | رفض النموذج هذا المحتوى. عدّل الطلب وأعد المحاولة. |
| `MODEL_LISTS_CHANGED` | The model lists changed since you read them. Reload them and apply your change again. | تغيّرت قوائم النماذج منذ قراءتك لها. أعد تحميلها ثم طبّق تغييرك مرة أخرى. |
| `MODEL_NOT_AVAILABLE` | Model '{ref}' is an AuraTeam model: this organization uses only its own provider keys (org setting providers.key_source). Use '<provider type>/<model id>' instead. | النموذج '{ref}' نموذج من AuraTeam: تستخدم هذه المؤسسة مفاتيح المزوّدين الخاصة بها فقط (إعداد المؤسسة providers.key_source). استخدم '<provider type>/<model id>' بدلًا منه. |
| `MODEL_NOT_FOUND` | Model '{model_id}' is not available. Choose another model, or ask your platform administrator to add it. | النموذج '{model_id}' غير متاح. اختر نموذجًا آخر، أو اطلب من مسؤول المنصّة إضافته. |
| `MODEL_NOT_FOUND` | Model '{model_id}' is not available. This organization uses its own provider keys: name the provider as '<provider type>/<model id>' (e.g. 'anthropic/claude-sonnet-4-6'). | النموذج '{model_id}' غير متاح. تستخدم هذه المؤسسة مفاتيح المزوّدين الخاصة بها: اذكر المزوّد بالصيغة '<provider type>/<model id>' (مثل 'anthropic/claude-sonnet-4-6'). |
| `MODEL_PRICE_REQUIRED` | Model '{model_id}' has no price, so it cannot be switched on for customers. Set a price above 0, or set pricing.free to true to give it away on purpose. | لا يوجد سعر للنموذج '{model_id}'، لذا لا يمكن تفعيله للعملاء. حدّد سعرًا أكبر من 0، أو اضبط pricing.free على true لإتاحته مجانًا عن قصد. |
| `MODEL_RATE_LIMITED` | This model is receiving too many requests. Wait a moment and try again. | يتلقى هذا النموذج طلبات كثيرة جدًا. انتظر قليلًا ثم أعد المحاولة. |
| `MODEL_REQUEST_NOT_ACCEPTED` | This model can't accept a picture or file in this request. Send it in another format or a smaller size, or choose another model. | لا يقبل هذا النموذج صورة أو ملفًا في هذا الطلب. أرسله بصيغة أخرى أو بحجم أصغر، أو اختر نموذجًا آخر. |
| `MODEL_REQUEST_NOT_ACCEPTED` | This model can't accept the tool definitions of this request. Change the agent's tools or choose another model. | لا يقبل هذا النموذج تعريفات الأدوات في هذا الطلب. عدّل أدوات الوكيل أو اختر نموذجًا آخر. |
| `MODEL_REQUEST_TOO_LONG` | This request is too long for this model. Shorten it, start a new conversation or choose another model. | هذا الطلب أطول مما يقبله هذا النموذج. اختصره أو ابدأ محادثة جديدة أو اختر نموذجًا آخر. |
| `MODEL_TEMPORARILY_UNAVAILABLE` | This model is not available at the moment. Choose another model or try again later. | هذا النموذج غير متاح حاليًا. اختر نموذجًا آخر أو أعد المحاولة لاحقًا. |
| `NODE_KEY_REQUIRED` | This endpoint takes a node key (atn_…), not a user token or API key | تستقبل نقطة النهاية هذه مفتاح عقدة (atn_…) وليس رمز مستخدم أو مفتاح API |
| `NODE_OFFLINE` | Your device is not connected | جهازك غير متصل |
| `NODE_OWNER_MUST_BE_PERSON` | A developer node acts as a person: sign in to create one | تعمل عقدة المطوّر بصفة شخص: سجّل الدخول لإنشائها |
| `NODE_TOKENS_UNCONFIGURED` | Node tokens are not configured on this deployment | رموز العُقد غير مهيّأة في هذا النشر |
| `NOT_FOUND` | The resource this refers to was not found | لم يُعثر على المورد المشار إليه |
| `NO_CALLING_NUMBER` | No number to call from: name one of your company's numbers, give the agent a number, or ask your administrator to choose a default outbound number | لا يوجد رقم للاتصال منه: سمِّ أحد أرقام شركتك، أو أسند رقمًا إلى الوكيل، أو اطلب من المسؤول اختيار رقم افتراضي للمكالمات الصادرة |
| `NO_CODING_PERMISSIONS` | Your account holds none of the permissions a coding-app key needs: ask your organization's admin | لا يملك حسابك أيًّا من الصلاحيات التي يحتاجها مفتاح تطبيق البرمجة. اطلب من مسؤول مؤسستك |
| `NO_FIRST_ADMIN` | This tenant was created without a first admin | أُنشئت هذه المؤسسة بلا مدير أول |
| `NO_PENDING_INVITATION` | There is no pending invitation to cancel | لا توجد دعوة معلّقة لإلغائها |
| `NO_PENDING_INVITATION` | There is no pending invitation to resend | لا توجد دعوة معلّقة لإعادة إرسالها |
| `NO_TEST_SCENARIOS` | The agent has no active test scenarios to run | لا توجد للوكيل سيناريوهات اختبار نشطة لتشغيلها |
| `NUMBER_ALLOTMENT_DIFFERS` | This number is allotted with another outbound setting; change the allotment itself | هذا الرقم مخصَّص بإعداد مختلف للاتصال الصادر؛ غيّر التخصيص نفسه |
| `NUMBER_ALREADY_ALLOTTED` | This number is already allotted to an organization | هذا الرقم مخصَّص لمؤسسة بالفعل |
| `NUMBER_ASSIGNED` | Unassign this number from its company before deleting it | ألغِ إسناد هذا الرقم من شركته قبل حذفه |
| `NUMBER_DISABLED` | A disabled number cannot be the default outbound number | لا يجوز أن يكون الرقم المعطّل هو الرقم الافتراضي للمكالمات الصادرة |
| `NUMBER_EXISTS` | One of these numbers was just added to this trunk; try again | أُضيف أحد هذه الأرقام إلى هذا الخط للتو؛ حاول مرة أخرى |
| `NUMBER_EXISTS` | This number is already on the trunk | هذا الرقم موجود بالفعل على الخط |
| `NUMBER_EXISTS` | This number was just added; try again | أُضيف هذا الرقم للتو؛ حاول مرة أخرى |
| `NUMBER_FROM_PHONE_PROVIDER` | Calling out from a phone provider's number is not available yet | الاتصال الصادر من رقم مزوّد الهاتف غير متاح بعد |
| `NUMBER_FROM_PHONE_PROVIDER` | This number is already allotted from a phone provider's account and cannot be allotted by hand. Release that account first | هذا الرقم مخصّص بالفعل من حساب لدى مزوّد الهاتف ولا يمكن تخصيصه يدويًا. حرّر ذلك الحساب أولًا |
| `NUMBER_NOT_ACCEPTED` | This number could not be added | تعذّرت إضافة هذا الرقم |
| `NUMBER_NOT_ALLOTTED` | This number has not been allotted to your organization for calling out; ask the platform's support | لم تخصّص المنصة هذا الرقم لمؤسستك للاتصال الصادر؛ اطلب الدعم |
| `NUMBER_OF_ANOTHER_COMPANY` | Another company of your organization still holds this number. Unassign it there, then send the request again | لا تزال شركة أخرى في مؤسستك تحتفظ بهذا الرقم. ألغِ تعيينه هناك ثم أرسل الطلب من جديد |
| `NUMBER_OF_ANOTHER_COMPANY` | The phone provider lists this number for another company of your organization. Give it to that company, or move it to this company's customer at the provider | يدرج مزوّد الهاتف هذا الرقم لشركة أخرى في مؤسستك. امنحه لتلك الشركة، أو انقله لدى المزوّد إلى عميل هذه الشركة |
| `NUMBER_OF_ANOTHER_COMPANY` | This number belongs to another company at the phone provider | هذا الرقم يخص شركة أخرى لدى مزوّد الهاتف |
| `NUMBER_OF_ANOTHER_COMPANY` | This number is already in use. If yours is a different number, write it with its country code | هذا الرقم مستخدم بالفعل. إن كان رقمك رقمًا مختلفًا فاكتبه مع رمز الدولة |
| `NUMBER_OF_ANOTHER_COMPANY` | This number is already with {names}. If yours is a different number, write it with its country code | هذا الرقم لدى {names} بالفعل. إن كان رقمك رقمًا مختلفًا فاكتبه مع رمز الدولة |
| `NUMBER_OF_PHONE_PROVIDER` | This number belongs to a phone provider's account. Unassign it before changing it | هذا الرقم يخص حسابًا لدى مزوّد هاتف. ألغِ تعيينه قبل تغييره |
| `NUMBER_ROUTED_ELSEWHERE` | This number does not go where you saw it go at the phone provider. To move it here, send take_over with the destination_seen given now | هذا الرقم لا يتجه حيث رأيته لدى مزوّد الهاتف. لنقله إلى هنا، أرسل take_over بقيمة destination_seen المعطاة الآن |
| `OPENAPI_UNAVAILABLE` | The API description is not available on this server. | وصف الواجهة البرمجية غير متاح على هذا الخادم. |
| `ORGANIZATION_BROUGHT_IN` | Only the organization's own owners can delete or move it | لا يحذف المؤسسة أو ينقلها إلا مالكوها |
| `ORGANIZATION_CLOSED` | This organization is closed | هذه المؤسسة مغلقة |
| `ORGANIZATION_HAS_PARENT` | Another parent holds this organization in this app | تتبع هذه المؤسسة مؤسسة أمًّا أخرى في هذا التطبيق |
| `ORGANIZATION_NOT_BROUGHT_IN` | The organization could not be brought in | تعذّر إدخال المؤسسة إلى التطبيق |
| `ORGANIZATION_NOT_CLOSED` | Only an organization that is closed and not yet purged can be reopened. | لا يعاد فتح إلا مؤسسة مغلقة لم تُمحَ بياناتها بعد. |
| `ORGANIZATION_NOT_OFFERED` | This organization can't be brought into this app | لا يمكن إدخال هذه المؤسسة إلى هذا التطبيق |
| `ORGANIZATION_NOT_THE_PERSONS` | The search does not list this organization for the first admin's email | لا يُظهر البحث هذه المؤسسة لبريد المشرف الأول |
| `ORGANIZATION_OWNER_NOT_CONFIRMED` | Confirm that this organization belongs to the person first | أكّد أولًا أن هذه المؤسسة تخص الشخص |
| `ORGANIZATION_PICK_REPLACED` | The chosen organization was changed meanwhile | تغيّرت المؤسسة المختارة في الأثناء |
| `ORGANIZATION_PICK_UNFINISHED` | Finish linking the chosen sign-in organization first | أكمل ربط مؤسسة الدخول المختارة أولًا |
| `ORGANIZATION_RESERVED` | That organization is the platform's own and can't be a tenant's | هذه مؤسسة المنصّة نفسها ولا يمكن أن تكون لمؤسسة |
| `ORGANIZATION_SEARCH_NOT_CONFIGURED` | The organization search is not configured | البحث عن المؤسسات غير مُعدّ |
| `ORGANIZATION_SEARCH_REFUSED` | The organization search key may not do this | مفتاح البحث عن المؤسسات لا يملك صلاحية ذلك |
| `ORGANIZER_ACTION_NOT_ALLOWED` | A reminder needs a signed-in person to be told | التذكير يحتاج إلى شخص مسجّل الدخول ليُبلَّغ به |
| `ORGANIZER_ACTION_NOT_ALLOWED` | A run an automation started for itself cannot plan actions | لا يمكن لتشغيل بدأته أتمتة لنفسها أن يخطط إجراءات |
| `ORGANIZER_ACTION_NOT_ALLOWED` | Calls cannot be planned for this conversation | لا يمكن تخطيط مكالمات لهذه المحادثة |
| `ORGANIZER_ACTION_NOT_ALLOWED` | The API key this is for may not start runs (agents:run) | مفتاح API المعني لا يُسمح له ببدء التشغيلات (agents:run) |
| `ORGANIZER_ACTION_NOT_ALLOWED` | The person or API key this is for is not a member of the agent's company, or may no longer act | الشخص أو مفتاح API المعني ليس عضواً في شركة الوكيل، أو لم يعد مسموحاً له بالتصرف |
| `ORGANIZER_ACTION_NOT_ALLOWED` | The person or API key this is for may not start calls with this agent | الشخص أو مفتاح API المعني لا يُسمح له ببدء مكالمات بهذا الوكيل |
| `ORGANIZER_ACTION_NOT_ALLOWED` | The task is {status} | حالة المهمة: {status} |
| `ORGANIZER_FULL` | The Organizer is full here (organizer.{setting} is {most}) | المنظّم ممتلئ هنا (organizer.{setting} يساوي {most}) |
| `ORGANIZER_FULL` | This agent has too many repeating actions already (organizer.max_repeating_per_agent) | لدى هذا الوكيل إجراءات متكررة كثيرة بالفعل (organizer.max_repeating_per_agent) |
| `ORGANIZER_FULL` | Too many actions are planned already (organizer.max_pending_actions) | الإجراءات المخططة كثيرة بالفعل (organizer.max_pending_actions) |
| `ORGANIZER_OFF` | This agent has no Organizer | ليس لهذا الوكيل منظّم |
| `ORGANIZER_OFF` | This agent's Organizer is switched off | المنظّم متوقف لهذا الوكيل |
| `ORGANIZER_WAKE_CHAIN` | Woken runs have planned too many actions in a row without a person (organizer.max_wake_chain) | خططت التشغيلات الموقَظة إجراءات متتالية كثيرة دون تدخل شخص (organizer.max_wake_chain) |
| `OUTBOUND_AGENT_DISABLED` | This agent is not set up to place outbound calls | هذا الوكيل غير مُعدّ لإجراء مكالمات صادرة |
| `OUTBOUND_AGENT_MOVED` | The agent is no longer in this workspace | لم يعد الوكيل في مساحة العمل هذه |
| `OUTBOUND_ALREADY_BEING_PLACED` | This call is already being placed | يجري إجراء هذه المكالمة بالفعل |
| `OUTBOUND_ALREADY_RANG` | Not dialled again: the phone already rang | لن يُعاد طلب المكالمة: فقد رنّ الهاتف من قبل |
| `OUTBOUND_BUSY` | Calls can't be placed right now, so nothing was dialled; retry shortly | لا يمكن إجراء المكالمات الآن، فلم يُطلب أي رقم؛ أعد المحاولة بعد قليل. |
| `OUTBOUND_CALLER_ID_INVALID` | This caller ID cannot be used: set the number's or the trunk's caller ID to digits with the country code, or to a name with fewer than 7 digits | لا يمكن استخدام معرّف المتصل هذا: اضبط معرّف المتصل للرقم أو للخط على أرقام مع رمز الدولة، أو على اسم يحوي أقل من 7 أرقام |
| `OUTBOUND_CALLER_ID_NOT_ALLOWED` | This caller ID is not one of your company's numbers; name one of them | معرّف المتصل هذا ليس من أرقام شركتك؛ سمِّ أحدها |
| `OUTBOUND_CALLER_ID_NOT_ALLOWED` | This caller ID is not registered for your company; ask your administrator to add it | معرّف المتصل هذا غير مسجَّل لشركتك؛ اطلب من المسؤول إضافته |
| `OUTBOUND_CALLER_ID_REQUIRED` | Name a caller ID, or ask your administrator to set a default one for your company | سمِّ معرّف المتصل، أو اطلب من المسؤول تعيين معرّف افتراضي لشركتك |
| `OUTBOUND_CALLER_ID_TOO_LONG` | The caller ID of this number is longer than 32 characters | معرّف المتصل لهذا الرقم أطول من 32 حرفًا |
| `OUTBOUND_CALL_ALREADY_OPEN` | A call to this number is already open: {open_call} | توجد مكالمة مفتوحة إلى هذا الرقم: {open_call} |
| `OUTBOUND_COMPANY_NOT_ACTIVE` | This company is not active | هذه الشركة غير نشطة |
| `OUTBOUND_CONCURRENCY_LIMIT` | The organization's limit of {value} outbound calls at once is reached. An organization owner can change it. | بلغ حدّ المؤسسة البالغ {value} من المكالمات الصادرة في الوقت نفسه. يستطيع مالك المؤسسة تغييره. |
| `OUTBOUND_CONCURRENCY_LIMIT` | Your company's limit of {value} outbound calls at once is reached. A company administrator can change it. | بلغت شركتك حدّها البالغ {value} من المكالمات الصادرة في الوقت نفسه. يستطيع مسؤول الشركة تغييره. |
| `OUTBOUND_COST_LIMIT` | The organization's daily outbound cost limit of {value} USD is reached. An organization owner can change it. | بلغت المكالمات الصادرة حدّ المؤسسة اليومي للتكلفة وقدره {value} دولار. يستطيع مالك المؤسسة تغييره. |
| `OUTBOUND_COST_LIMIT` | Your company's daily outbound cost limit of {value} USD is reached. A company administrator can change it. | بلغت المكالمات الصادرة حدّ شركتك اليومي للتكلفة وقدره {value} دولار. يستطيع مسؤول الشركة تغييره. |
| `OUTBOUND_DELAYED_OUR_SIDE` | Delayed by a problem on our side. The call goes out once it's solved. | تأخرت المكالمة بسبب مشكلة عندنا. ستخرج بعد حلّها. |
| `OUTBOUND_DESTINATION_INVALID` | The destination for this trunk may hold only digits, +, * and #, up to 40 characters | لا تقبل وجهة هذا الخط إلا الأرقام و+ و* و#، حتى 40 حرفًا |
| `OUTBOUND_DESTINATION_INVALID` | The destination must be a phone number with its country code | يجب أن تكون الوجهة رقم هاتف مع رمز الدولة |
| `OUTBOUND_DESTINATION_INVALID` | The request body has no phone number at {path} | لا يوجد في نص الطلب رقم هاتف عند {path} |
| `OUTBOUND_DESTINATION_REFUSED` | Calls to this destination are not allowed | لا يُسمح بالاتصال بهذه الوجهة |
| `OUTBOUND_DESTINATION_REFUSED` | The organization does not allow calls to this destination. An organization owner can change that. | لا تسمح المؤسسة بالاتصال بهذه الوجهة. يستطيع مالك المؤسسة تغيير ذلك. |
| `OUTBOUND_DESTINATION_REFUSED` | This number cannot be called | لا يمكن الاتصال بهذا الرقم |
| `OUTBOUND_DESTINATION_REFUSED` | Your company does not allow calls to this destination. A company administrator can change that. | لا تسمح شركتك بالاتصال بهذه الوجهة. يستطيع مسؤول الشركة تغيير ذلك. |
| `OUTBOUND_DISABLED` | Outbound calls are not enabled on this platform | المكالمات الصادرة غير مفعّلة على هذه المنصّة |
| `OUTBOUND_DO_NOT_CALL` | This number is on the do-not-call list | هذا الرقم في قائمة عدم الاتصال |
| `OUTBOUND_EXPIRES_AT_INVALID` | expires_at must be in the next {hours} hours | يجب أن يكون expires_at خلال الساعات الـ{hours} القادمة |
| `OUTBOUND_INSTRUCTIONS_INVALID` | The call instructions hold a control character | تحتوي تعليمات المكالمة على رمز تحكّم |
| `OUTBOUND_INSTRUCTIONS_TOO_LONG` | The call instructions are longer than {limit} characters | تعليمات المكالمة أطول من {limit} حرف |
| `OUTBOUND_LINE_BUSY` | Every phone line is busy, so nothing was dialled; retry shortly | كل خطوط الهاتف مشغولة، فلم يُطلب أي رقم؛ أعد المحاولة بعد قليل |
| `OUTBOUND_MAX_CALL_SECONDS_TOO_SHORT` | The longest call must be at least {shortest} seconds | يجب ألا تقل أطول مدة للمكالمة عن {shortest} ثانية |
| `OUTBOUND_MISSED_OUR_SIDE` | Missed because of a problem on our side. | فاتت المكالمة بسبب مشكلة عندنا. |
| `OUTBOUND_NOT_AVAILABLE` | Outbound calls are not set up for this company yet | لم تُجهَّز المكالمات الصادرة لهذه الشركة بعد |
| `OUTBOUND_NOT_AVAILABLE` | Outbound calls are not set up on this platform yet | لم تُجهَّز المكالمات الصادرة على هذه المنصّة بعد |
| `OUTBOUND_ORGANIZER_NUMBER` | The called person's Organizer needs a destination with its country code | منظّم الشخص المتصَل به يحتاج إلى رقم وجهة مع رمز البلد |
| `OUTBOUND_OUTSIDE_HOURS` | The organization's calling hours do not allow a call at this time. An organization owner can change them. | ساعات الاتصال في المؤسسة لا تسمح بمكالمة الآن. يستطيع مالك المؤسسة تغييرها. |
| `OUTBOUND_OUTSIDE_HOURS` | Your company's calling hours do not allow a call at this time. A company administrator can change them. | ساعات الاتصال في شركتك لا تسمح بمكالمة الآن. يستطيع مسؤول الشركة تغييرها. |
| `OUTBOUND_PBX_NOT_ALLOWED` | A private phone system trunk can only call out through a route marked private to your organization | لا يستطيع خط نظام الهاتف الخاص الاتصال الصادر إلا عبر مسار مخصَّص لمؤسستك وحدها |
| `OUTBOUND_PHONE_LINE_PENDING` | Calling out from this phone provider's numbers is not available yet | الاتصال الصادر من أرقام مزوّد الهاتف هذا غير متاح بعد |
| `OUTBOUND_PROVIDER_ERROR` | The phone network could not end the call; it may still be running | تعذّر على شبكة الهاتف إنهاء المكالمة، وقد تكون لا تزال جارية |
| `OUTBOUND_PROVIDER_ERROR` | The phone network could not place the call; retry shortly | تعذّر على شبكة الهاتف إجراء المكالمة؛ أعد المحاولة بعد قليل |
| `OUTBOUND_RESULT_UNKNOWN` | It is not known whether the phone network placed this call; check the call before calling again | لا يُعرف إن كانت شبكة الهاتف قد أجرت هذه المكالمة؛ تحقّق من المكالمة قبل الاتصال مرة أخرى |
| `OUTBOUND_RIGHTS_LOST` | Save it again: it has no right to start calls on record | احفظه من جديد: لا يوجد له حق مسجّل في بدء المكالمات |
| `OUTBOUND_RIGHTS_LOST` | The person or API key of this call may no longer make it | لم يعد يحق لصاحب هذه المكالمة، شخصًا كان أو مفتاح API، أن يجريها |
| `OUTBOUND_ROUTER_UNREACHABLE` | The phone network did not answer; retry shortly | لم تستجب شبكة الهاتف؛ أعد المحاولة بعد قليل |
| `OUTBOUND_ROUTE_NOT_READY` | Calling out is still being set up for this company; retry in a minute | ما زال إعداد الاتصال الصادر جاريًا لهذه الشركة؛ أعد المحاولة بعد دقيقة |
| `OUTBOUND_SCHEDULE_CHANGED` | Canceled: its schedule was changed | أُلغيت: تغيّر الجدول الذي أنشأها |
| `OUTBOUND_SCHEDULE_DELETED` | Canceled: its schedule was deleted | أُلغيت: حُذف الجدول الذي أنشأها |
| `OUTBOUND_SCHEDULE_SWITCHED_OFF` | Canceled: its schedule was switched off | أُلغيت: أُوقف الجدول الذي أنشأها |
| `OUTBOUND_TRIGGER_CHANGED` | Canceled: its trigger was changed | أُلغيت: تغيّر المشغّل الذي أنشأها |
| `OUTBOUND_TRIGGER_DELETED` | Canceled: its trigger was deleted | أُلغيت: حُذف المشغّل الذي أنشأها |
| `OUTBOUND_TRIGGER_FIELD_MISSING` | The request body has no text or number at {path} | لا يوجد في نص الطلب نص أو رقم عند {path} |
| `OUTBOUND_TRIGGER_NUMBER_PBX` | A number taken from the request cannot go through a private phone system | لا يمكن أن يمر رقم مأخوذ من الطلب عبر نظام هاتف خاص |
| `OUTBOUND_TRIGGER_SWITCHED_OFF` | Canceled: its trigger was switched off | أُلغيت: أُوقف المشغّل الذي أنشأها |
| `OUTBOUND_TRUNK_MISCONFIGURED` | This call was not placed because of a problem on our side. We have been told about it | لم تُجرَ هذه المكالمة بسبب مشكلة من جانبنا، وقد أُبلغنا بها |
| `OUTBOUND_UNAVAILABLE` | Outbound calls are unavailable right now; retry shortly. | المكالمات الصادرة غير متاحة الآن؛ أعد المحاولة بعد قليل. |
| `OUTBOUND_VARIABLES_TOO_LARGE` | The call variables are too large | متغيرات المكالمة كبيرة جدًا |
| `PASSWORD_LOGIN_OFF_NEEDS_SSO` | Only a platform admin signed in through single sign-on can turn admin password sign-in off | لا يستطيع إيقاف تسجيل دخول مشرف المنصّة بكلمة المرور إلا مشرف منصّة سجّل دخوله عبر تسجيل الدخول الموحّد |
| `PASSWORD_LOGIN_OFF_NEEDS_SSO` | Only the organization's owner, signed in through single sign-on, can turn password sign-in off | لا يستطيع إيقاف تسجيل الدخول بكلمة المرور إلا مالك المؤسسة المسجّل دخوله عبر تسجيل الدخول الموحّد |
| `PASSWORD_LOGIN_UNLINKED_USERS` | {unlinked} password account(s) of this organization are not linked to single sign-on yet: each person signs in once with single sign-on first (or their account is removed) | {unlinked} من حسابات كلمة المرور في هذه المؤسسة غير مرتبطة بتسجيل الدخول الموحّد بعد. على كل شخص تسجيل الدخول مرة واحدة عبر تسجيل الدخول الموحّد أولًا (أو تُحذف حساباته) |
| `PAUSE_NOT_KEPT` | The run stopped for a person and could not be kept; run it again | توقف التشغيل لانتظار شخص ولم يمكن حفظه؛ شغّله من جديد |
| `PAYLOAD_TOO_LARGE` | The request body is larger than {cap} bytes | حجم نص الطلب أكبر من {cap} بايت |
| `PEER_INACTIVE` | The peer '{label}' was deactivated by an admin; it cannot register again | عطّل مشرف النظير '{label}'؛ ولا يمكنه التسجيل مرة أخرى |
| `PEER_LABEL_TAKEN` | A peer labelled '{label}' already exists in this project | يوجد نظير بالتسمية '{label}' في هذا المشروع بالفعل |
| `PEER_LIMIT` | This project holds the most peers and hired agents allowed (projects settings) | بلغ هذا المشروع الحد الأقصى المسموح به من النظراء والوكلاء الموظَّفين (إعدادات المشاريع) |
| `PERSON_ONLY` | A person acts with their own sign-in: send no {PEER_HEADER} | يعمل الشخص بتسجيل دخوله الخاص: لا ترسل {PEER_HEADER} |
| `PHONE_CUSTOMER_IN_USE` | Another company already has this customer id | معرّف العميل هذا مستخدم لدى شركة أخرى |
| `PHONE_KEY_EXISTS` | The key was just set; send it again to replace it | تم ضبط المفتاح للتو؛ أرسله مرة أخرى لاستبداله |
| `PHONE_KEY_IS_COMPANY_LEVEL` | This key belongs to the company: use a company key | هذا المفتاح يخص الشركة: استخدم مفتاح الشركة |
| `PLATFORM_ADMIN_APPROVAL_NEEDED` | Your sign-in is waiting for approval. A platform administrator on the list has to confirm that it is yours. | تسجيل دخولك بانتظار الموافقة. يجب أن يؤكد أحد مشرفي المنصّة المدرجين في القائمة أنه يخصك. |
| `PLATFORM_ADMIN_APPROVER_NEEDED` | Only an approved platform administrator can turn admin password sign-in off | لا يوقف دخول المشرفين بكلمة المرور إلا مشرف منصّة معتمد |
| `PLATFORM_ADMIN_APPROVER_NEEDED` | Only an approved platform administrator, or a password administrator, can approve somebody | لا يعتمد أحدًا إلا مشرف منصّة معتمد أو مشرف بكلمة مرور |
| `PLATFORM_ADMIN_BREAK_GLASS` | The emergency account is managed from the server's command line only | لا يُدار حساب الطوارئ إلا من سطر أوامر الخادم |
| `PLATFORM_ADMIN_DISABLED` | This platform admin account is disabled | حساب مشرف المنصّة هذا معطّل |
| `PLATFORM_ADMIN_ENTRY_EXISTS` | An entry with this email address or sign-in is already on the list: restore or approve it there | في القائمة قيد بعنوان البريد أو تسجيل الدخول هذا بالفعل: استعده أو اعتمده هناك |
| `PLATFORM_ADMIN_LAST` | Nobody could sign in and approve without a password. First approve an administrator's single sign-on | لن يبقى من يستطيع الدخول والاعتماد دون كلمة مرور: اعتمد أولًا تسجيل الدخول الموحّد لأحد المشرفين |
| `PLATFORM_ADMIN_LAST` | This is the last administrator who can sign in: add another one first | هذا آخر مشرف يستطيع تسجيل الدخول: أضف مشرفًا آخر أولًا |
| `PLATFORM_ADMIN_LIST_CHANGED` | The list changed since you read it: read it again, then repeat your change | تغيّرت القائمة منذ قرأتها: اقرأها من جديد ثم أعد التغيير |
| `PLATFORM_ADMIN_LIST_NEEDS_ENTRY` | To turn this on, sign in through single sign-on with an entry of your own on the administrators list | لتشغيل هذا الإعداد سجّل الدخول عبر تسجيل الدخول الموحّد بقيد خاص بك في قائمة المشرفين |
| `PLATFORM_ADMIN_LIST_REVIEW` | Turn this on from the Administrators screen, where you confirm who keeps access | شغّل هذا الإعداد من شاشة المشرفين حيث تؤكد من يحتفظ بالوصول |
| `PLATFORM_ADMIN_NOT_LISTED` | You are not on this platform's list of administrators. Ask a platform administrator to add you by your email address, which must be verified at sign-in. | لست ضمن قائمة مشرفي هذه المنصّة. اطلب من أحد مشرفي المنصّة إضافتك بعنوان بريدك الإلكتروني، ويجب أن يكون البريد موثَّقًا عند تسجيل الدخول. |
| `PLATFORM_ADMIN_OWN_PROPOSAL` | You cannot confirm your own sign-in: another administrator has to do it | لا يمكنك تأكيد تسجيل دخولك أنت: يجب أن يقوم بذلك مشرف آخر |
| `PLATFORM_ADMIN_POOL_UNKNOWN` | Which account pool this sign-in belongs to is not recorded yet: with the list off, have the person sign in once, then approve | لم يُسجَّل بعد إلى أي مجموعة حسابات ينتمي تسجيل الدخول هذا: أوقف القائمة واطلب من الشخص تسجيل الدخول مرة واحدة ثم اعتمده |
| `PLATFORM_ADMIN_REMOVED` | This entry is removed: restore it first | هذا القيد مُزال: استعده أولًا |
| `PLATFORM_ADMIN_SELF_REMOVAL` | You cannot remove yourself: another administrator has to do it | لا يمكنك إزالة نفسك: يجب أن يقوم بذلك مشرف آخر |
| `PLATFORM_ADMIN_SIGN_IN_NEEDS_ADMIN` | Another listed administrator, signed in with single sign-on, or the emergency account has to approve this sign-in | يجب أن يعتمد تسجيلَ الدخول هذا مشرف آخر مدرج دخل بتسجيل الدخول الموحّد، أو حساب الطوارئ |
| `PLATFORM_LINK_DEPENDS` | The platform admin sign-in works in this organization: move it first | دخول مشرف المنصّة يعمل داخل هذه المؤسسة: انقله أولًا |
| `PREFERENCE_LIMIT` | A person may keep at most {limit} preferences. | يجوز للشخص الاحتفاظ بـ {limit} تفضيلاً على الأكثر. |
| `PREFERENCE_TOO_LARGE` | A preference may hold at most {limit} bytes of JSON ({size} bytes). | يجوز أن يحمل التفضيل {limit} بايت من JSON على الأكثر (حجمه {size} بايت). |
| `PREFIX_REPLACEMENT_LIMIT` | This company has replaced technical prefixes or passwords too often today; try tomorrow | استبدلت هذه الشركة البادئات التقنية أو كلمات المرور مرات كثيرة اليوم؛ حاول غدًا |
| `PROJECT_ARCHIVED` | This project is archived | هذا المشروع مؤرشف |
| `PROJECT_FILE_LIMIT` | This project holds the most files allowed (files settings) | بلغ هذا المشروع الحد الأقصى المسموح به من الملفات (إعدادات files) |
| `PROJECT_LIMIT` | This workspace holds the most projects allowed (projects settings) | يضم مساحة العمل هذه الحد الأقصى المسموح به من المشاريع (إعدادات المشاريع) |
| `PROJECT_SLUG_TAKEN` | A project '{new}' already exists in this workspace | يوجد مشروع '{new}' في مساحة العمل هذه بالفعل |
| `PROJECT_SLUG_TAKEN` | A project '{slug}' already exists in this workspace | يوجد مشروع '{slug}' في مساحة العمل هذه بالفعل |
| `PROJECT_WRITE_CONFLICT` | Changed at the same time by another call; try again | غيّره طلب آخر في الوقت نفسه؛ حاول مرة أخرى |
| `PROJECT_WRITE_CONFLICT` | The {resource} '{name}' was created at the same time by another call; try again | أُنشئ {resource} '{name}' في الوقت نفسه بواسطة مكالمة أخرى؛ أعد المحاولة |
| `PROJECT_WRITE_DENIED` | This organization is not active | هذه المؤسسة غير نشطة |
| `PROJECT_WRITE_DENIED` | You no longer have write access to this project | لم تعد لديك صلاحية الكتابة في هذا المشروع |
| `PROVIDER_BINDING` | This identity provider cannot be linked to this company | لا يمكن ربط موفّر الهوية هذا بهذه الشركة |
| `PROVIDER_BINDING` | This sign-in provider can't be linked to this tenant | لا يمكن ربط مزوّد تسجيل الدخول هذا بهذه المؤسسة |
| `PROVIDER_CAPABILITY_MISMATCH` | Provider type '{provider_type}' does not support '{capability}'. | نوع المزوّد '{provider_type}' لا يدعم '{capability}'. |
| `PROVIDER_CHECKS_OFF` | The tenant is linked under another provider: turn on identity.provider_aware_checks first, or removed people stop being noticed | المؤسسة مرتبطة بمزوّد آخر: شغّل identity.provider_aware_checks أولًا، وإلا فلن يُلاحَظ من أُزيلوا |
| `PROVIDER_CLASS_MISSING` | The provider '{provider_type}' cannot be loaded on this platform. Ask your platform administrator | تعذّر تحميل المزوّد '{provider_type}' على هذه المنصّة. راجع مسؤول المنصّة |
| `PROVIDER_DEPENDENCY_MISSING` | The provider '{provider_type}' cannot be used: a component it needs is not installed on this platform. Ask your platform administrator | لا يمكن استخدام المزوّد '{provider_type}': أحد المكوّنات التي يحتاجها غير مثبّت على هذه المنصّة. راجع مسؤول المنصّة |
| `PROVIDER_HAS_MODELS` | Provider still has {model_count} model(s). Delete the models first. | لا يزال لدى المزوّد {model_count} نموذج(نماذج). احذف النماذج أولًا. |
| `PROVIDER_HAS_NO_MODELS` | Provider type '{type}' is not an LLM provider; it has no model catalog. | نوع المزوّد '{type}' ليس مزوّد نماذج لغوية؛ وليس له كتالوج نماذج. |
| `PROVIDER_IS_ORG_OWNED` | This is an organization's own provider key: the model catalog lives on platform rows only. | هذا مفتاح مزوّد خاص بمؤسسة: كتالوج النماذج يوجد في صفوف المنصّة فقط. |
| `PROVIDER_KEY_SOURCE_INVALID` | Org setting providers.key_source is '{source}' (expected one of: {value}). | قيمة إعداد المؤسسة providers.key_source هي '{source}' (القيم المتوقعة: {value}). |
| `PROVIDER_KEY_SOURCE_IN_USE` | This organization's key source is '{source}': set providers.key_source to 'managed' before turning off own provider keys. | مصدر المفاتيح لهذه المؤسسة هو '{source}': اضبط providers.key_source على 'managed' قبل إيقاف مفاتيح المزوّدين الخاصة. |
| `PROVIDER_NOT_ACTIVE` | This identity provider is not active | مزوّد الهوية هذا غير نشط |
| `PROVIDER_NOT_ACTIVE` | This sign-in provider is not active | مزوّد تسجيل الدخول هذا غير نشط |
| `PROVIDER_NOT_CONFIGURED` | The voice pipeline needs an active STT and TTS provider (admin portal). | يحتاج خط الصوت إلى مزوّد STT ومزوّد TTS نشطين (بوابة الإدارة). |
| `PROVIDER_NOT_LLM` | Provider '{provider_type}' is not an LLM provider (capabilities: {value}); it cannot back an agent model. | المزوّد '{provider_type}' ليس مزوّد نماذج لغوية (القدرات: {value})، ولا يمكنه دعم نموذج وكيل. |
| `PROVIDER_OWN_KEYS_NOT_ALLOWED` | This organization may not use its own provider keys (org setting providers.own_keys_allowed, set by a platform admin): key source must stay 'managed'. | لا يجوز لهذه المؤسسة استخدام مفاتيح المزوّدين الخاصة بها (إعداد المؤسسة providers.own_keys_allowed الذي يضبطه مشرف المنصّة): يجب أن يبقى مصدر المفاتيح 'managed'. |
| `PROVIDER_TEST_FAILED` | Docker host check failed: {e} | فشل فحص مضيف Docker: {e} |
| `PROVIDER_TEST_FAILED` | Storage check failed for bucket '{bucket}': {detail} | فشل فحص التخزين للحاوية '{bucket}': {detail} |
| `PROVIDER_TEST_NOT_SUPPORTED` | Provider type '{type}' has no connection test. | ليس لنوع المزوّد '{type}' اختبار اتصال. |
| `PUBLIC_API_URL_NOT_CONFIGURED` | Microsoft cannot be given an address: the platform's public https address is not set | لا يمكن إعطاء Microsoft عنوانًا: عنوان المنصة العام (https) غير مضبوط |
| `QUEUE_FULL` | Too many queued runs for this organization (runtime.max_queue_depth_per_org) | عدد عمليات التشغيل في الطابور كبير جدًا لهذه المؤسسة (runtime.max_queue_depth_per_org) |
| `QUEUE_FULL` | Too many runs are waiting; try again later | هناك عدد كبير من عمليات التشغيل في الانتظار؛ أعد المحاولة لاحقًا |
| `RATE_LIMIT_EXCEEDED` | '{to}' already has {open_count} unread messages; the sender must wait | لدى '{to}' بالفعل {open_count} رسالة غير مقروءة؛ على المرسل الانتظار |
| `RATE_LIMIT_EXCEEDED` | '{to}' already has {open_count} unread messages; wait | لدى '{to}' بالفعل {open_count} من الرسائل غير المقروءة. انتظر |
| `RATE_LIMIT_EXCEEDED` | '{to}' already has {waiting} unread messages; the sender must wait | لدى '{to}' بالفعل {waiting} من الرسائل غير المقروءة؛ على المرسل الانتظار |
| `RATE_LIMIT_EXCEEDED` | Rate limit exceeded ({limit}/min). Retry after {retry_after}s | تم تجاوز حد الطلبات ({limit}/دقيقة). أعد المحاولة بعد {retry_after} ثانية |
| `RATE_LIMIT_EXCEEDED` | Rate limit exceeded ({limit}/min). Retry after {ttl}s | تم تجاوز حد الطلبات ({limit}/دقيقة). أعد المحاولة بعد {ttl} ثانية |
| `RATE_LIMIT_EXCEEDED` | Sign-in codes cannot be checked right now. Try again in a minute. | يتعذر التحقق من رموز تسجيل الدخول حاليًا. حاول مرة أخرى بعد دقيقة. |
| `RATE_LIMIT_EXCEEDED` | The organization's limit of {value} outbound calls a minute is reached. An organization owner can change it. | بلغ حدّ المؤسسة البالغ {value} من المكالمات الصادرة في الدقيقة. يستطيع مالك المؤسسة تغييره. |
| `RATE_LIMIT_EXCEEDED` | This credential sent {value} messages in the last minute; wait | أرسلت بيانات الاعتماد هذه {value} من الرسائل خلال الدقيقة الأخيرة؛ انتظر قليلًا |
| `RATE_LIMIT_EXCEEDED` | This session already holds the most inbox long-polls allowed; wait for one to end | تحتفظ هذه الجلسة بالحد الأقصى المسموح به من طلبات الاستطلاع الطويل لصندوق الوارد؛ انتظر حتى ينتهي أحدها |
| `RATE_LIMIT_EXCEEDED` | This session sent {value} messages in the last minute; wait | أرسلت هذه الجلسة {value} رسالة خلال الدقيقة الأخيرة؛ انتظر |
| `RATE_LIMIT_EXCEEDED` | Too many device enrolments ({limit}/hour) | عدد كبير جدًا من تسجيلات الأجهزة ({limit} في الساعة) |
| `RATE_LIMIT_EXCEEDED` | Too many node requests from this address ({limit}/min) | عدد طلبات العقدة من هذا العنوان كبير جدًا ({limit}/دقيقة) |
| `RATE_LIMIT_EXCEEDED` | Too many node token requests from this address ({limit}/min) | طلبات رموز العُقد من هذا العنوان كثيرة جدًا ({limit}/دقيقة) |
| `RATE_LIMIT_EXCEEDED` | Too many requests from your address. Try again later. | عدد الطلبات من عنوانك كبير جدًا. حاول مرة أخرى لاحقًا. |
| `RATE_LIMIT_EXCEEDED` | Too many requests to the sign-in service; try again later | طلبات كثيرة إلى خدمة تسجيل الدخول؛ أعد المحاولة لاحقًا |
| `RATE_LIMIT_EXCEEDED` | Too many sign-in attempts. Try again in a minute. | محاولات تسجيل دخول كثيرة جدًا. حاول مرة أخرى بعد دقيقة. |
| `RATE_LIMIT_EXCEEDED` | Too many sign-ins are open. Try again in a few minutes. | عدد كبير جدًا من عمليات تسجيل الدخول المفتوحة. حاول مرة أخرى بعد بضع دقائق. |
| `RATE_LIMIT_EXCEEDED` | Too many sign-ins from your address are waiting for approval. Approve one, or try again in a few minutes. | هناك عدد كبير جدًا من عمليات تسجيل الدخول من عنوانك بانتظار الموافقة. وافق على إحداها، أو حاول مرة أخرى بعد بضع دقائق. |
| `RATE_LIMIT_EXCEEDED` | Too many token requests for this {scope} ({limit}/min) | طلبات الرموز كثيرة جدًا لهذا الـ {scope} ({limit}/دقيقة) |
| `RATE_LIMIT_EXCEEDED` | Too many wrong node keys from this address: wait before trying again | مفاتيح عُقد خاطئة كثيرة جدًا من هذا العنوان: انتظر قبل المحاولة مرة أخرى |
| `RATE_LIMIT_EXCEEDED` | Your company's limit of {value} outbound calls a minute is reached. A company administrator can change it. | بلغت شركتك حدّها البالغ {value} من المكالمات الصادرة في الدقيقة. يستطيع مسؤول الشركة تغييره. |
| `REALTIME_UPSTREAM_ERROR` | GPT-Live could not be reached ({__name__}). | تعذّر الوصول إلى GPT-Live ({__name__}). |
| `REALTIME_UPSTREAM_ERROR` | GPT-Live rejected the session ({status_code}): {detail} | رفض GPT-Live الجلسة ({status_code}): {detail} |
| `REALTIME_UPSTREAM_ERROR` | GPT-Live returned no session id or SDP answer. | لم يُرجع GPT-Live معرّف جلسة ولا إجابة SDP. |
| `REALTIME_UPSTREAM_ERROR` | {provider} could not be reached ({__name__}). | تعذّر الوصول إلى {provider} ({__name__}). |
| `REALTIME_UPSTREAM_ERROR` | {provider} rejected the session ({status_code}): {detail} | رفض {provider} الجلسة ({status_code}): {detail} |
| `RECORDING_EXPIRED` | The recording was deleted when its retention ended | حُذف التسجيل عند انتهاء مدة الاحتفاظ به |
| `RECORDING_NOT_FOUND` | This call has no stored recording | لا يوجد تسجيل محفوظ لهذه المكالمة |
| `REPOINT_ALREADY_UNDONE` | This change was undone already | سبق التراجع عن هذا التغيير |
| `REPOINT_BLOCKED` | Nothing was changed: {codes}. Run a dry run to see each row. | لم يتغيّر شيء: {codes}. شغّل التجربة دون تغيير لترى كل سطر. |
| `REPOINT_CONFLICT` | Nothing was changed: the rows changed while it ran. Run it again. | لم يتغيّر شيء: تغيّرت الأسطر أثناء التنفيذ. أعد المحاولة. |
| `REQUEST_NOT_OPEN` | Step '{step_id}' was already answered | تمت الإجابة عن الخطوة '{step_id}' بالفعل |
| `REQUEST_NOT_OPEN` | Step '{step_id}' was already answered differently | سبقت الإجابة عن الخطوة '{step_id}' إجابة مختلفة |
| `REQUEST_NOT_OPEN` | The question was asked in an earlier attempt of the run | طُرح السؤال في محاولة سابقة من التشغيل |
| `REQUEST_NOT_OPEN` | The request expired | انتهت صلاحية الطلب |
| `REQUEST_NOT_OPEN` | The request is {value} | حالة الطلب: {value} |
| `REQUEST_NOT_OPEN` | The request was already answered | سبقت الإجابة عن الطلب |
| `REQUEST_NOT_OPEN` | The request was already answered, expired or cancelled | سبقت الإجابة عن الطلب أو انتهت صلاحيته أو أُلغي |
| `REQUEST_NOT_OPEN` | The request's run is no longer waiting for it | لم يعد تشغيل الطلب ينتظره |
| `REQUEST_NOT_OPEN` | The request's workflow run is no longer waiting for it | لم يعد تشغيل سير العمل الخاص بالطلب ينتظره |
| `REQUEST_NOT_OPEN` | The run is over | انتهى التشغيل |
| `REQUEST_NOT_OPEN` | The step's request expired | انتهت صلاحية طلب الخطوة |
| `REQUEST_NOT_OPEN` | The step's request is {value} | حالة طلب الخطوة: {value} |
| `REQUEST_NOT_OPEN` | Tool call {cid} was already answered differently through /v1/requests | سبقت الإجابة عن استدعاء الأداة {cid} بشكل مختلف عبر /v1/requests |
| `REQUEST_TOO_LARGE` | Request body exceeds the {limit} byte limit for this endpoint. | يتجاوز جسم الطلب الحد المسموح به لهذه النقطة وهو {limit} بايت. |
| `RESOURCE_NOT_FOUND` | API key '{key_id}' not found | لم يُعثر على مفتاح API '{key_id}' |
| `RESOURCE_NOT_FOUND` | Agent '{agent_id}' not found | الوكيل '{agent_id}' غير موجود |
| `RESOURCE_NOT_FOUND` | Agent '{agent_id}' not found in this company | الوكيل '{agent_id}' غير موجود في هذه الشركة |
| `RESOURCE_NOT_FOUND` | Agent '{agent_id}' not found in this project's workspace | الوكيل '{agent_id}' غير موجود في مساحة عمل هذا المشروع |
| `RESOURCE_NOT_FOUND` | Agent '{id}' not found | الوكيل '{id}' غير موجود |
| `RESOURCE_NOT_FOUND` | Agent is not assigned to this workspace | الوكيل غير معيَّن لمساحة العمل هذه |
| `RESOURCE_NOT_FOUND` | Allotment '{allocation_id}' not found | التخصيص '{allocation_id}' غير موجود |
| `RESOURCE_NOT_FOUND` | Artifact '{slug}' not found | القطعة '{slug}' غير موجودة |
| `RESOURCE_NOT_FOUND` | Artifact not found | الأداة المنتجة (Artifact) غير موجودة |
| `RESOURCE_NOT_FOUND` | Blueprint '{blueprint_id}' not found | المخطط الأساسي '{blueprint_id}' غير موجود |
| `RESOURCE_NOT_FOUND` | Blueprint '{template_id}' not found | المخطط الأساسي '{template_id}' غير موجود |
| `RESOURCE_NOT_FOUND` | Caller ID '{caller_id}' not found | معرّف المتصل '{caller_id}' غير موجود |
| `RESOURCE_NOT_FOUND` | Change {change_id} not found | التغيير {change_id} غير موجود |
| `RESOURCE_NOT_FOUND` | Company '{company_id}' not found | لم يُعثر على الشركة '{company_id}' |
| `RESOURCE_NOT_FOUND` | Company '{company_id}' not found in this organization | الشركة '{company_id}' غير موجودة في هذه المؤسسة |
| `RESOURCE_NOT_FOUND` | Company not found | الشركة غير موجودة |
| `RESOURCE_NOT_FOUND` | Connection '{connection_id}' not found | الاتصال '{connection_id}' غير موجود |
| `RESOURCE_NOT_FOUND` | Custom voice not found | الصوت المخصص غير موجود |
| `RESOURCE_NOT_FOUND` | Do-not-call entry '{entry_id}' not found | الرقم '{entry_id}' غير موجود في قائمة عدم الاتصال |
| `RESOURCE_NOT_FOUND` | Document '{document_id}' not found in knowledge base '{kb_id}' | المستند '{document_id}' غير موجود في قاعدة المعرفة '{kb_id}' |
| `RESOURCE_NOT_FOUND` | Endpoint '{endpoint_name}' not found on tool '{name}' | لم يُعثر على نقطة النهاية '{endpoint_name}' في الأداة '{name}' |
| `RESOURCE_NOT_FOUND` | Event type '{name}' ({api_version}) not found | نوع الحدث '{name}' ({api_version}) غير موجود |
| `RESOURCE_NOT_FOUND` | File '{file_id}' not found | الملف '{file_id}' غير موجود |
| `RESOURCE_NOT_FOUND` | Function '{function_name}' not found on tool '{tool_id}' | الدالة '{function_name}' غير موجودة في الأداة '{tool_id}' |
| `RESOURCE_NOT_FOUND` | Identity provider {provider_id} not found | مزوّد الدخول {provider_id} غير موجود |
| `RESOURCE_NOT_FOUND` | Inbox item '{item_id}' not found | لم يُعثر على عنصر الوارد '{item_id}' |
| `RESOURCE_NOT_FOUND` | Instruction doc '{name}' not found in this project | مستند التعليمات '{name}' غير موجود في هذا المشروع |
| `RESOURCE_NOT_FOUND` | Knowledge base '{kb_id}' is not attached to agent '{agent_id}' | قاعدة المعرفة '{kb_id}' غير مرفقة بالوكيل '{agent_id}' |
| `RESOURCE_NOT_FOUND` | Knowledge base '{kb_id}' not found | قاعدة المعرفة '{kb_id}' غير موجودة |
| `RESOURCE_NOT_FOUND` | Knowledge base '{kb_id}' not found in this agent's workspace | لم يُعثر على قاعدة المعرفة '{kb_id}' في مساحة عمل هذا الوكيل |
| `RESOURCE_NOT_FOUND` | Link not found | الرابط غير موجود |
| `RESOURCE_NOT_FOUND` | MCP catalog entry '{slug}' not found | عنصر كتالوج MCP '{slug}' غير موجود |
| `RESOURCE_NOT_FOUND` | MCP server '{server_id}' not found | خادم MCP '{server_id}' غير موجود |
| `RESOURCE_NOT_FOUND` | Member '{user_id}' not found | لم يُعثر على العضو '{user_id}' |
| `RESOURCE_NOT_FOUND` | Memory '{name}' not found in this project | الذكرى '{name}' غير موجودة في هذا المشروع |
| `RESOURCE_NOT_FOUND` | Memory entry '{entry_id}' not found | عنصر الذاكرة '{entry_id}' غير موجود |
| `RESOURCE_NOT_FOUND` | Memory space '{space_id}' not found | مساحة الذاكرة '{space_id}' غير موجودة |
| `RESOURCE_NOT_FOUND` | Memory space '{space}' not found (use list_memory_spaces for ids and names) | لم يُعثر على مساحة الذاكرة '{space}' (استخدم list_memory_spaces للاطلاع على المعرّفات والأسماء) |
| `RESOURCE_NOT_FOUND` | Message '{reply_to}' not found | الرسالة '{reply_to}' غير موجودة |
| `RESOURCE_NOT_FOUND` | Model '{model_id}' has no source | النموذج '{model_id}' بلا مصدر |
| `RESOURCE_NOT_FOUND` | Model '{model_id}' not found | النموذج '{model_id}' غير موجود |
| `RESOURCE_NOT_FOUND` | Model source not found | لم يُعثر على مصدر النموذج |
| `RESOURCE_NOT_FOUND` | No allowed source entry of ours for '{clean}' | لا يوجد لدينا إدخال مصدر مسموح به لـ '{clean}' |
| `RESOURCE_NOT_FOUND` | No caller ID exception on '{row_id}' | لا يوجد استثناء لمعرّف المتصل على '{row_id}' |
| `RESOURCE_NOT_FOUND` | No earlier version '{version_id}' of '{clean}' | لا توجد نسخة أقدم '{version_id}' من '{clean}' |
| `RESOURCE_NOT_FOUND` | No file '{clean}' in project '{slug}' | لا يوجد ملف '{clean}' في المشروع '{slug}' |
| `RESOURCE_NOT_FOUND` | No file or folder '{path}' in project '{slug}' | لا يوجد ملف أو مجلد '{path}' في المشروع '{slug}' |
| `RESOURCE_NOT_FOUND` | No file or folder '{source}' in project '{slug}' | لا يوجد ملف أو مجلد '{source}' في المشروع '{slug}' |
| `RESOURCE_NOT_FOUND` | No sign-in is waiting for this code: it may have expired. Run `aurateam login` again | لا يوجد تسجيل دخول ينتظر هذا الرمز: ربما انتهت صلاحيته. شغّل `aurateam login` مرة أخرى |
| `RESOURCE_NOT_FOUND` | No trace stored for run '{run_id}' (not traced, still being written, or expired) | لا يوجد تتبّع محفوظ للتشغيل '{run_id}' (لم يُتتبَّع، أو ما زال قيد الكتابة، أو انتهت صلاحيته) |
| `RESOURCE_NOT_FOUND` | Node '{node_id}' not found | لم يُعثر على العقدة '{node_id}' |
| `RESOURCE_NOT_FOUND` | Node '{node}' not found | العقدة '{node}' غير موجودة |
| `RESOURCE_NOT_FOUND` | Organization '{invited_org_id}' not found | لم يُعثر على المؤسسة '{invited_org_id}' |
| `RESOURCE_NOT_FOUND` | Organization '{org_id}' not found | المؤسسة '{org_id}' غير موجودة |
| `RESOURCE_NOT_FOUND` | Organization not found | المؤسسة غير موجودة |
| `RESOURCE_NOT_FOUND` | Organization {org_id} not found | المؤسسة {org_id} غير موجودة |
| `RESOURCE_NOT_FOUND` | Outbound call '{call_id}' not found | المكالمة الصادرة '{call_id}' غير موجودة |
| `RESOURCE_NOT_FOUND` | Peer '{peer_id}' not found in this project | النظير '{peer_id}' غير موجود في هذا المشروع |
| `RESOURCE_NOT_FOUND` | Person '{asked}' not found | لم يُعثر على الشخص '{asked}' |
| `RESOURCE_NOT_FOUND` | Person '{user_id}' not found | الشخص '{user_id}' غير موجود |
| `RESOURCE_NOT_FOUND` | Person '{wanted}' not found | الشخص '{wanted}' غير موجود |
| `RESOURCE_NOT_FOUND` | Person not found | الشخص غير موجود |
| `RESOURCE_NOT_FOUND` | Phone account '{account_id}' not found | حساب الهاتف '{account_id}' غير موجود |
| `RESOURCE_NOT_FOUND` | Phone number '{number_id}' is not assigned to this company | رقم الهاتف '{number_id}' غير مُسند إلى هذه الشركة |
| `RESOURCE_NOT_FOUND` | Phone number '{number_id}' not found | رقم الهاتف '{number_id}' غير موجود |
| `RESOURCE_NOT_FOUND` | Phone operator '{operator}' not found | مزوّد الهاتف '{operator}' غير موجود |
| `RESOURCE_NOT_FOUND` | Phone trunk '{trunk_id}' not found | خط الهاتف '{trunk_id}' غير موجود |
| `RESOURCE_NOT_FOUND` | Platform admin '{admin_id}' not found | لم يُعثر على مسؤول المنصّة '{admin_id}' |
| `RESOURCE_NOT_FOUND` | Platform admin '{entry_id}' not found | لم يُعثر على مسؤول المنصّة '{entry_id}' |
| `RESOURCE_NOT_FOUND` | Preference '{key}' not found | لم يُعثر على التفضيل '{key}' |
| `RESOURCE_NOT_FOUND` | Project '{project_id}' not found in this company | المشروع '{project_id}' غير موجود في هذه الشركة |
| `RESOURCE_NOT_FOUND` | Project '{project_id}' not found in this organization | المشروع '{project_id}' غير موجود في هذه المؤسسة |
| `RESOURCE_NOT_FOUND` | Project '{project_id}' not found in this workspace | المشروع '{project_id}' غير موجود في مساحة العمل هذه |
| `RESOURCE_NOT_FOUND` | Project '{project}' is not one you may {value}: {value2} | المشروع '{project}' ليس من المشاريع التي يُسمح لك بـ{value}: {value2} |
| `RESOURCE_NOT_FOUND` | Project '{ref}' not found | المشروع '{ref}' غير موجود |
| `RESOURCE_NOT_FOUND` | Project not found | المشروع غير موجود |
| `RESOURCE_NOT_FOUND` | Prompts page '{page}' not found | صفحة الموجّهات '{page}' غير موجودة |
| `RESOURCE_NOT_FOUND` | Provider '{provider_id}' not found | المزوّد '{provider_id}' غير موجود |
| `RESOURCE_NOT_FOUND` | Record '{collection}/{doc_id}' not found | لم يُعثر على السجل '{collection}/{doc_id}' |
| `RESOURCE_NOT_FOUND` | Record '{collection}/{doc_id}' not found (ops[{i}]) | السجل '{collection}/{doc_id}' غير موجود (ops[{i}]) |
| `RESOURCE_NOT_FOUND` | Reference '{ref_id}' not found | المرجع '{ref_id}' غير موجود |
| `RESOURCE_NOT_FOUND` | Request '{request_id}' not found | الطلب '{request_id}' غير موجود |
| `RESOURCE_NOT_FOUND` | Resource not found | لم يُعثر على المورد |
| `RESOURCE_NOT_FOUND` | Role '{slug}' not found in this project | لم يُعثر على الدور '{slug}' في هذا المشروع |
| `RESOURCE_NOT_FOUND` | Routing rule not found | قاعدة التوجيه غير موجودة |
| `RESOURCE_NOT_FOUND` | Rule '{rule_id}' not found | القاعدة '{rule_id}' غير موجودة |
| `RESOURCE_NOT_FOUND` | Run '{id}' not found | التشغيل '{id}' غير موجود |
| `RESOURCE_NOT_FOUND` | Run '{run_id}' not found | لم يُعثر على التشغيل '{run_id}' |
| `RESOURCE_NOT_FOUND` | Sandbox '{sandbox_id}' not found | البيئة المعزولة '{sandbox_id}' غير موجودة |
| `RESOURCE_NOT_FOUND` | Schedule '{schedule_id}' not found | الجدول الزمني '{schedule_id}' غير موجود |
| `RESOURCE_NOT_FOUND` | Script '{script_id}' not found | النص البرمجي '{script_id}' غير موجود |
| `RESOURCE_NOT_FOUND` | Secret '{name}' not found in this project | لم يُعثر على السر '{name}' في هذا المشروع |
| `RESOURCE_NOT_FOUND` | Session '{new_id}' not found | الجلسة '{new_id}' غير موجودة |
| `RESOURCE_NOT_FOUND` | Session '{session_id}' not found | الجلسة '{session_id}' غير موجودة |
| `RESOURCE_NOT_FOUND` | Session '{value}' not found | الجلسة '{value}' غير موجودة |
| `RESOURCE_NOT_FOUND` | Setting '{category}.{key}' not found | لم يُعثر على الإعداد '{category}.{key}' |
| `RESOURCE_NOT_FOUND` | Sign-in provider not found | مزوّد تسجيل الدخول غير موجود |
| `RESOURCE_NOT_FOUND` | Sign-up request '{request_id}' not found | لم يُعثر على طلب التسجيل '{request_id}' |
| `RESOURCE_NOT_FOUND` | Skill '{skill_id}' not found | المهارة '{skill_id}' غير موجودة |
| `RESOURCE_NOT_FOUND` | Skill '{skill_id}' not found in this agent's workspace | المهارة '{skill_id}' غير موجودة في مساحة عمل هذا الوكيل |
| `RESOURCE_NOT_FOUND` | Skill '{value}' not found in this agent's workspace | المهارة '{value}' غير موجودة في مساحة عمل هذا الوكيل |
| `RESOURCE_NOT_FOUND` | Skill not attached to this agent | المهارة غير مرفقة بهذا الوكيل |
| `RESOURCE_NOT_FOUND` | Source '{source_id}' not found in knowledge base '{kb_id}' | المصدر '{source_id}' غير موجود في قاعدة المعرفة '{kb_id}' |
| `RESOURCE_NOT_FOUND` | Speaking style not found | أسلوب التحدث غير موجود |
| `RESOURCE_NOT_FOUND` | Step '{step_id}' is not paused in this run | الخطوة '{step_id}' ليست متوقفة مؤقتًا في هذا التشغيل |
| `RESOURCE_NOT_FOUND` | Style template '{template_id}' not found | لم يُعثر على قالب الأسلوب '{template_id}' |
| `RESOURCE_NOT_FOUND` | Subscription '{subscription_id}' not found | الاشتراك '{subscription_id}' غير موجود |
| `RESOURCE_NOT_FOUND` | Subscription '{value}' not found | الاشتراك '{value}' غير موجود |
| `RESOURCE_NOT_FOUND` | Test run '{run_id}' not found | تشغيل الاختبار '{run_id}' غير موجود |
| `RESOURCE_NOT_FOUND` | Test scenario '{scenario_id}' not found | لم يُعثر على سيناريو الاختبار '{scenario_id}' |
| `RESOURCE_NOT_FOUND` | Test scenario '{value}' not found | سيناريو الاختبار '{value}' غير موجود |
| `RESOURCE_NOT_FOUND` | Test template '{template_id}' not found | قالب الاختبار '{template_id}' غير موجود |
| `RESOURCE_NOT_FOUND` | This company has no call control webhook | لا يوجد للشركة webhook للتحكم في المكالمات |
| `RESOURCE_NOT_FOUND` | This company has no phone account | لا يوجد حساب هاتف لهذه الشركة |
| `RESOURCE_NOT_FOUND` | This person cannot be reached through this connection | لا يمكن الوصول إلى هذا الشخص عبر هذا الاتصال |
| `RESOURCE_NOT_FOUND` | This project has no knowledge base yet | ليس لهذا المشروع قاعدة معرفة بعد |
| `RESOURCE_NOT_FOUND` | This project no longer exists | هذا المشروع لم يعد موجودًا |
| `RESOURCE_NOT_FOUND` | This style has no starter template (or the template no longer exists) | ليس لهذا النمط قالب بداية (أو لم يعد القالب موجودًا) |
| `RESOURCE_NOT_FOUND` | This take is not ready | هذه التجربة غير جاهزة |
| `RESOURCE_NOT_FOUND` | This voice has no ready {provider} version | ليس لهذا الصوت نسخة {provider} جاهزة |
| `RESOURCE_NOT_FOUND` | This voice has no such take | ليس لهذا الصوت تجربة بهذا الوصف |
| `RESOURCE_NOT_FOUND` | This voice has no {provider} version | ليس لهذا الصوت نسخة لدى {provider} |
| `RESOURCE_NOT_FOUND` | Tool '{tool_id}' not found | الأداة '{tool_id}' غير موجودة |
| `RESOURCE_NOT_FOUND` | Tool attachment '{agent_tool_link_id}' not found | مرفق الأداة '{agent_tool_link_id}' غير موجود |
| `RESOURCE_NOT_FOUND` | Tool catalog entry for instance '{instance_id}' not found | لم يُعثر على عنصر فهرس الأدوات لنسخة الأداة '{instance_id}' |
| `RESOURCE_NOT_FOUND` | Tool catalog entry for instance '{source_id}' not found | إدخال كتالوج الأدوات للنسخة '{source_id}' غير موجود |
| `RESOURCE_NOT_FOUND` | Tool instance '{instance_id}' not found | نسخة الأداة '{instance_id}' غير موجودة |
| `RESOURCE_NOT_FOUND` | Tool instance '{tool_instance_id}' not found | نسخة الأداة '{tool_instance_id}' غير موجودة |
| `RESOURCE_NOT_FOUND` | Tool link not found | لم يُعثر على رابط الأداة |
| `RESOURCE_NOT_FOUND` | Transcription '{transcription_id}' not found | النص المفرَّغ '{transcription_id}' غير موجود |
| `RESOURCE_NOT_FOUND` | Transfer target '{target_id}' not found | هدف التحويل '{target_id}' غير موجود |
| `RESOURCE_NOT_FOUND` | Trigger '{trigger_id}' not found | المشغّل '{trigger_id}' غير موجود |
| `RESOURCE_NOT_FOUND` | Trunk '{trunk_id}' not found | خط الربط '{trunk_id}' غير موجود |
| `RESOURCE_NOT_FOUND` | Unknown tool '{name}' | أداة غير معروفة '{name}' |
| `RESOURCE_NOT_FOUND` | User '{user_id}' not found | المستخدم '{user_id}' غير موجود |
| `RESOURCE_NOT_FOUND` | Version {version} of '{name}' not found | الإصدار {version} من '{name}' غير موجود |
| `RESOURCE_NOT_FOUND` | Version {wanted} of artifact '{slug}' not found | الإصدار {wanted} من العنصر '{slug}' غير موجود |
| `RESOURCE_NOT_FOUND` | Voice address '{address_id}' not found | لم يُعثر على عنوان الصوت '{address_id}' |
| `RESOURCE_NOT_FOUND` | Voice call not found | المكالمة الصوتية غير موجودة |
| `RESOURCE_NOT_FOUND` | Voice gateway '{gateway_id}' not found | بوابة الصوت '{gateway_id}' غير موجودة |
| `RESOURCE_NOT_FOUND` | Voice session '{id}' not found | جلسة الصوت '{id}' غير موجودة |
| `RESOURCE_NOT_FOUND` | Voice session '{session_id}' not found | لم يُعثر على جلسة الصوت '{session_id}' |
| `RESOURCE_NOT_FOUND` | Webhook '{webhook_id}' not found | الـ webhook '{webhook_id}' غير موجود |
| `RESOURCE_NOT_FOUND` | Workflow '{workflow_id}' not found | سير العمل '{workflow_id}' غير موجود |
| `RESOURCE_NOT_FOUND` | Workflow run '{run_id}' not found | تشغيل سير العمل '{run_id}' غير موجود |
| `RESOURCE_NOT_FOUND` | Workspace '{target_workspace_id}' not found | لم يُعثر على مساحة العمل '{target_workspace_id}' |
| `RESOURCE_NOT_FOUND` | Workspace '{workspace_id}' not found | لم يُعثر على مساحة العمل '{workspace_id}' |
| `RESOURCE_NOT_FOUND` | Workspace '{workspace_id}' not found in this company | مساحة العمل '{workspace_id}' غير موجودة في هذه الشركة |
| `RESOURCE_NOT_FOUND` | Workspace '{workspace_id}' not found in this organization | مساحة العمل '{workspace_id}' غير موجودة في هذه المؤسسة |
| `RESOURCE_NOT_FOUND` | Workspace not found | مساحة العمل غير موجودة |
| `RESOURCE_NOT_FOUND` | You have no device | ليس لديك جهاز |
| `RESOURCE_NOT_FOUND` | {value} '{id}' not found | لم يُعثر على {value} '{id}' |
| `RESOURCE_NOT_FOUND` | {value} '{row_id}' not found | {value} '{row_id}' غير موجود |
| `RESOURCE_NOT_FOUND` | {what} '{ident}' not found | {what} '{ident}' غير موجود |
| `RESOURCE_NOT_FOUND` | {what} '{ident}' not found in this agent's workspace | {what} '{ident}' غير موجود في مساحة عمل هذا الوكيل |
| `RESOURCE_NOT_FOUND` | {what} '{row_id}' not found | لم يُعثر على {what} '{row_id}' |
| `ROLE_HELD` | The role '{slug}' is held by an online session ({session_id}); pass force to take it | الدور '{slug}' بيد جلسة متصلة ({session_id})؛ مرّر force للاستيلاء عليه |
| `ROLE_NOT_CLAIMABLE` | This credential may not claim the role '{slug}' | لا يجوز لبيانات الاعتماد هذه المطالبة بالدور '{slug}' |
| `ROLE_UNKNOWN` | Role '{slug}' does not exist in this project (roles: role_list) | الدور '{slug}' غير موجود في هذا المشروع (الأدوار: role_list) |
| `ROLE_UNKNOWN` | Role '{value}' does not exist in project '{named}' | الدور '{value}' غير موجود في المشروع '{named}' |
| `ROLE_UNKNOWN` | Role '{value}' does not exist in project '{slug}' | الدور '{value}' غير موجود في المشروع '{slug}' |
| `ROUTING_BACKUP_NEEDS_CONSENT` | AuraTeam's account is billed to this organization: switch on 'Allow AuraTeam as backup' (setting providers.allow_aurateam_backup) before AuraTeam joins an order or a rule. | حساب AuraTeam يُحاسَب على هذه المؤسسة: فعّل 'Allow AuraTeam as backup' (الإعداد providers.allow_aurateam_backup) قبل إدراج AuraTeam في ترتيب أو قاعدة. |
| `ROUTING_BACKUP_NOT_ALLOWED` | Allow AuraTeam as backup (org setting providers.allow_aurateam_backup) is on: turn it off before the key source becomes 'own' (own keys only: AuraTeam can never be a backup). | الإعداد «السماح بـ AuraTeam كاحتياطي» (إعداد المؤسسة providers.allow_aurateam_backup) مفعّل: عطّله قبل أن يصبح مصدر المفاتيح 'own' (مفاتيحك الخاصة فقط: لا يمكن أن تكون AuraTeam احتياطيًا أبدًا). |
| `ROUTING_BACKUP_NOT_ALLOWED` | This organization uses only its own provider keys (org setting providers.key_source is 'own'): AuraTeam cannot be a backup. Set the key source to 'mixed' first. | تستخدم هذه المؤسسة مفاتيح مزوّديها الخاصة فقط (إعداد المؤسسة providers.key_source هو 'own')، لذا لا يمكن أن تكون AuraTeam احتياطية. اضبط مصدر المفاتيح على 'mixed' أولًا. |
| `ROUTING_BACKUP_NOT_ALLOWED` | This organization uses only its own provider keys: AuraTeam cannot be one of its sources. | تستخدم هذه المؤسسة مفاتيح المزوّدين الخاصة بها فقط: لا يمكن أن تكون AuraTeam أحد مصادرها. |
| `ROUTING_CHANGED` | This routing setting changed since you read it. Reload it and apply your change again. | تغيّر إعداد التوجيه هذا منذ قراءتك له. أعد تحميله ثم طبّق التغيير مرة أخرى. |
| `ROUTING_RULE_LIMIT` | At most {MAX_RULES} custom rules. | الحد الأقصى {MAX_RULES} قاعدة مخصصة. |
| `ROUTING_RULE_NAME_TAKEN` | A rule named {name} already exists. | توجد قاعدة باسم {name} بالفعل. |
| `ROUTING_RULE_TARGET_TAKEN` | The rule {other} already decides this {kind}. | القاعدة {other} تحدد بالفعل هذا الـ {kind}. |
| `ROUTING_SOURCE_EXISTS` | {native_model_id} is already a source of a model for that provider. | {native_model_id} مصدر بالفعل لنموذج لدى ذلك المزوّد. |
| `ROUTING_TEST_NOT_METERED` | Create a workspace first: a Test of AuraTeam's account is recorded as a run. | أنشئ مساحة عمل أولًا: يُسجَّل اختبار حساب AuraTeam كتشغيل. |
| `ROUTING_TEST_UNAVAILABLE` | Routing Tests are unavailable right now. | اختبارات التوجيه غير متاحة حاليًا. |
| `RULE_OVERRIDES_MANDATORY` | A mandatory rule titled '{title}' exists at a broader level; a lower level cannot override it | توجد قاعدة إلزامية بعنوان '{title}' في مستوى أعلى؛ ولا يمكن لمستوى أدنى تجاوزها |
| `RUN_NOT_CONTINUABLE` | This run cannot be continued through the approvals API | لا يمكن متابعة هذا التشغيل عبر واجهة API الخاصة بالموافقات |
| `RUN_NOT_CONTINUABLE` | This run cannot be continued through the requests API | لا يمكن متابعة هذا التشغيل عبر واجهة الطلبات |
| `RUN_NOT_PAUSED` | The run has no approval waiting for an answer | ليس في التشغيل موافقة بانتظار الإجابة |
| `RUN_NOT_PAUSED` | The run has no paused tool calls to answer | ليس في التشغيل استدعاءات أدوات متوقفة مؤقتًا للإجابة عنها |
| `RUN_NOT_PAUSED` | The run is not waiting for a decision about an uncertain effect | التشغيل لا ينتظر قرارًا بشأن أثر غير مؤكد |
| `RUN_NOT_PAUSED` | The run is {status}: its tool calls were already answered | التشغيل {status}: سبق الرد على استدعاءات أدواته |
| `RUN_NOT_PAUSED` | The run is {value}: its tool calls were already answered | حالة التشغيل {value}: سبقت الإجابة عن استدعاءات أدواته |
| `RUN_NOT_PAUSED` | The run's pending tool calls changed; read them again | تغيّرت استدعاءات الأدوات المعلّقة في التشغيل. اقرأها مرة أخرى |
| `RUN_NOT_PAUSED` | The run's session has ended; its paused tool calls cannot be answered | انتهت جلسة التشغيل؛ ولا يمكن الرد على استدعاءات الأدوات المتوقفة مؤقتًا |
| `RUN_NOT_PAUSED` | The run's tool calls can no longer be answered | لم يعد بالإمكان الرد على استدعاءات أدوات التشغيل |
| `RUN_NOT_PAUSED` | The run's tool calls were already answered | سبقت الإجابة عن استدعاءات أدوات التشغيل |
| `RUN_NOT_PAUSED` | The workflow run cannot be continued (its job is {status}) | لا يمكن متابعة تشغيل سير العمل (حالة مهمته: {status}) |
| `RUN_STORAGE_UNAVAILABLE` | Workflow storage is unavailable; the workflow was not started | تخزين سير العمل غير متاح؛ لم يبدأ سير العمل |
| `SANDBOX_DISABLED` | Sandboxes are not enabled for this organization (org setting features.sandbox_enabled, set by a platform admin) | البيئات المعزولة غير مفعّلة لهذه المؤسسة (إعداد المؤسسة features.sandbox_enabled، يضبطه مشرف المنصّة) |
| `SANDBOX_EXEC_FAILED` | Node.js execution failed: {e} | فشل تنفيذ Node.js: {e} |
| `SANDBOX_EXEC_FAILED` | Python execution failed: {e} | فشل تنفيذ Python: {e} |
| `SANDBOX_EXEC_FAILED` | Shell execution failed: {e} | فشل تنفيذ أمر الطرفية: {e} |
| `SANDBOX_FILE_FAILED` | File read failed: {e} | فشلت قراءة الملف: {e} |
| `SANDBOX_FILE_FAILED` | File write failed: {e} | فشلت كتابة الملف: {e} |
| `SANDBOX_LIMIT_REACHED` | This organization already has {active} active sandboxes (limit {limit}). Delete one or wait for one to expire; GET /v1/sandboxes lists them. | لدى هذه المؤسسة بالفعل {active} من البيئات المعزولة النشطة (الحد {limit}). احذف إحداها أو انتظر انتهاء صلاحية إحداها؛ وتعرضها GET /v1/sandboxes. |
| `SANDBOX_NOT_READY` | Sandbox is '{status}', must be 'ready' or 'active' | حالة البيئة المعزولة '{status}'، ويجب أن تكون 'ready' أو 'active' |
| `SANDBOX_NOT_READY` | Sandbox is {status}, not available for proxy | البيئة المعزولة {status} وغير متاحة للوكيل العكسي (proxy) |
| `SANDBOX_NO_URL` | Sandbox has no REST API URL | ليس للبيئة المعزولة عنوان REST API |
| `SANDBOX_NO_URL` | Sandbox has no REST API URL in connection_info | ليس للبيئة المعزولة عنوان REST API في connection_info |
| `SANDBOX_NO_URL` | Sandbox has no connection URL | ليس للبيئة المعزولة عنوان اتصال |
| `SANDBOX_PORT_FAILED` | Docker did not assign a host port for sandbox | لم يخصّص Docker منفذًا على المضيف للبيئة المعزولة |
| `SANDBOX_TICKETS_UNAVAILABLE` | Sandbox tickets are unavailable; retry shortly. | تذاكر البيئة المعزولة غير متاحة؛ أعد المحاولة بعد قليل. |
| `SCHEDULE_DISABLED` | The schedule is switched off; enable it first | الجدول الزمني متوقف. فعّله أولًا |
| `SCHEDULE_LIMIT` | This workspace has the most schedules it may have. | بلغت مساحة العمل هذه الحد الأقصى المسموح به من الجداول الزمنية. |
| `SCHEDULE_TARGET_UNAVAILABLE` | The schedule cannot run: {value} | تعذّر تشغيل الجدول الزمني: {value} |
| `SCHEDULE_TOO_SOON` | The schedule already fired this second | أُطلق الجدول الزمني بالفعل في هذه الثانية |
| `SCHEDULE_TOO_SOON` | The schedule fired less than {gap} seconds ago | أُطلق الجدول الزمني قبل أقل من {gap} ثانية |
| `SDP_TOO_LARGE` | The SDP offer is larger than voice.openai_live_max_sdp_bytes. | عرض SDP أكبر من voice.openai_live_max_sdp_bytes. |
| `SECRET_LIMIT` | This project holds the most secrets allowed (projects settings) | يضم هذا المشروع الحد الأقصى المسموح به من الأسرار (إعدادات المشاريع) |
| `SESSION_BUSY` | A background run ({busy}) of this conversation is still going; wait for it, or send this message with background: true to queue it behind | ما زال تشغيل في الخلفية ({busy}) لهذه المحادثة جاريًا؛ انتظر انتهاءه، أو أرسل هذه الرسالة مع background: true لوضعها في الطابور بعده |
| `SESSION_BUSY` | A message of this conversation is still being answered | ما زالت إحدى رسائل هذه المحادثة قيد الإجابة |
| `SESSION_BUSY` | A message of this conversation is still being answered; send this one when it has finished | لا تزال إحدى رسائل هذه المحادثة قيد الإجابة؛ أرسل هذه الرسالة بعد انتهائها |
| `SESSION_PAUSED` | A run of this conversation waits for approval: answer it (POST /v1/runs/{run_id}/approvals) or cancel it first | هناك تشغيل لهذه المحادثة ينتظر الموافقة: أجب عنه (POST /v1/runs/{run_id}/approvals) أو ألغِه أولًا |
| `SESSION_PAUSED` | Another person's run of this conversation waits for approval; it is not expired by this run | تشغيل شخص آخر لهذه المحادثة ينتظر الموافقة؛ ولن تنتهي صلاحيته بهذا التشغيل |
| `SESSION_REQUIRED` | Pass `session`: the token peer_register returned (register first) | مرّر `session`: الرمز الذي أعادته peer_register (سجّل أولًا) |
| `SESSION_REQUIRED` | Send your session token in the {PEER_HEADER} header | أرسل رمز جلستك في الترويسة {PEER_HEADER} |
| `SETTING_DEFAULT_NOT_PENDING` | This setting is not waiting for confirmation | هذا الإعداد لا ينتظر تأكيداً |
| `SETTING_DEFAULT_REFUSED` | Today's default cannot be applied while the other settings are as they are | لا يمكن تطبيق القيمة الافتراضية الحالية والإعدادات الأخرى على حالها |
| `SETTING_DEFAULT_STALE` | The value or the default is no longer what was listed | القيمة أو القيمة الافتراضية لم تعد كما عُرضت |
| `SETTING_EXISTS` | Setting '{category}.{key}' already exists for this org | الإعداد '{category}.{key}' موجود بالفعل لهذه المؤسسة |
| `SHARED_LINK` | The link to the tenant's own org is managed by the operator | رابط مؤسسة المستأجر نفسه يديره المشغّل |
| `SIGNED_URL_INVALID` | This download link is invalid or has expired | رابط التنزيل هذا غير صالح أو منتهي الصلاحية |
| `SIGNUP_CLOSED` | Sign-up is closed right now. | التسجيل مغلق حاليًا. |
| `SIGNUP_REQUEST_DUPLICATE` | This email has another open request | لهذا البريد طلب آخر مفتوح |
| `SIGNUP_REQUEST_INVITED` | An invited request cannot go back to new | لا يعود الطلب المدعو إلى حالة جديد |
| `SIGNUP_UNAVAILABLE` | Sign-up is not available right now. Try again later. | التسجيل غير متاح حاليًا. حاول مرة أخرى لاحقًا. |
| `SIGN_IN_LINK_RETIRED` | The tenant's sign-in link was retired: link it again under Sign-in links first | أُلغي ربط تسجيل الدخول للمؤسسة: أعد ربطها من روابط تسجيل الدخول أولًا |
| `SIP_IDENTIFIERS_EXHAUSTED` | No free SIP identifier could be made; try again later | تعذّر إنشاء معرّف SIP متاح؛ حاول مرة أخرى لاحقًا |
| `SKILL_IN_USE_ELSEWHERE` | {users} agent(s) outside the target workspace use this skill; detach it from them first | {users} وكيل خارج مساحة العمل المستهدفة يستخدم هذه المهارة؛ افصلها عنهم أولًا |
| `SKILL_NAME_EXISTS` | Skill '{name}' already exists | المهارة '{name}' موجودة بالفعل |
| `SLOW_DOWN` | Ask less often | قلّل عدد الطلبات |
| `SLUG_EXISTS` | Blueprint with slug '{agent_slug}' already exists | يوجد بالفعل مخطط أساسي بالمعرّف النصي '{agent_slug}' |
| `SLUG_EXISTS` | Organization with slug '{slug}' already exists | توجد مؤسسة بالمعرّف المختصر '{slug}' بالفعل |
| `SLUG_EXISTS` | Workspace with slug '{slug}' already exists | توجد مساحة عمل بالمعرّف النصي '{slug}' بالفعل |
| `SPACE_ALREADY_ATTACHED` | This memory space is already attached to the agent | مساحة الذاكرة هذه مرفقة بالوكيل بالفعل |
| `SPACE_NAME_EXISTS` | Space '{name}' already exists | المساحة '{name}' موجودة بالفعل |
| `SPEAKER_ROLES_DISABLED` | Speaker roles are not enabled for this organization | أدوار الأطراف المتكلمة غير مفعّلة لهذه المؤسسة |
| `SPEAKER_ROLES_MODEL_NOT_AVAILABLE` | The speaker-role model has no price in the catalogue | ليس لنموذج أدوار الأطراف المتكلمة سعر في الكتالوج |
| `SPEAKER_ROLES_MODEL_NOT_AVAILABLE` | The speaker-role model is not available; try again later | نموذج أدوار الأطراف المتكلمة غير متاح. حاول مرة أخرى لاحقًا |
| `SPEAKER_ROLES_PENDING` | Transcription '{transcription_id}' is already being labelled; read it, then ask again if needed | النص المفرَّغ '{transcription_id}' قيد وضع التسميات بالفعل؛ اقرأه، ثم اطلب مجددًا عند الحاجة |
| `SPEAKER_ROLES_QUEUE_FULL` | Too many speaker-role labellings are waiting; try again shortly | هناك عدد كبير من طلبات تحديد أدوار الأطراف المتكلمة في الانتظار؛ أعد المحاولة بعد قليل |
| `STORAGE_PROVIDER_INCOMPLETE` | The file storage provider '{provider_id}' has no bucket; edit it under Providers. | مزوّد تخزين الملفات '{provider_id}' ليس له حاوية؛ عدّله ضمن «المزوّدون». |
| `STORAGE_UNAVAILABLE` | File storage settings could not be loaded (the platform database is unreachable); try again shortly. | تعذّر تحميل إعدادات تخزين الملفات (قاعدة بيانات المنصّة لا يمكن الوصول إليها). حاول مرة أخرى بعد قليل. |
| `STYLE_LIMIT` | This organization has reached its speaking-style limit | بلغت هذه المؤسسة الحد الأقصى لأساليب التحدث |
| `SUBSCRIPTION_LIMIT` | This organization has as many subscriptions as it may (subscriptions.max_per_org) | بلغت هذه المؤسسة الحد الأقصى المسموح به من الاشتراكات (subscriptions.max_per_org) |
| `SUBSCRIPTION_LIMIT` | This workspace has as many subscriptions as it may (subscriptions.max_per_workspace) | بلغت مساحة العمل هذه الحد الأقصى للاشتراكات (subscriptions.max_per_workspace) |
| `SUBSCRIPTION_NOT_EDITABLE` |  |  |
| `SUBSCRIPTION_NOT_LIVE` | Subscription '{subscription_id}' is {value} | الاشتراك '{subscription_id}' {value} |
| `SUBSCRIPTION_NOT_LIVE` | Subscription '{value}' is {value2} | الاشتراك '{value}' حالته {value2} |
| `TEAM_STEP_FAILED` | Team step '{node_name}' failed: {value} | فشلت خطوة الفريق '{node_name}': {value} |
| `TEAM_STEP_TIMEOUT` | Team step '{node_name}' did not finish within {timeout} s | لم تنتهِ خطوة الفريق '{node_name}' خلال {timeout} ثانية |
| `TELEPHONY_PROVIDER_UNSUPPORTED` | No telephony adapter '{key}' (setting voice.telephony_provider); available: {value} | لا يوجد محوّل اتصالات هاتفية '{key}' (الإعداد voice.telephony_provider). المتاح: {value} |
| `TELEPHONY_PROVIDER_UNSUPPORTED` | The telephony provider '{key}' has no SIP trunk support (available: {value}) | مزوّد الاتصالات الهاتفية '{key}' لا يدعم خطوط SIP trunk (المتاح: {value}) |
| `TELEPHONY_STREAM_URL_NOT_CONFIGURED` | Calls can't be connected: set voice.telephony_stream_base_url to AuraTeam's public wss:// address | تعذّر ربط المكالمات: اضبط voice.telephony_stream_base_url على عنوان AuraTeam العام wss:// |
| `TEMPLATE_INVALID` | The template is not a valid agent config: {value}. Save it again with these fields corrected | القالب ليس إعداد وكيل صالحًا: {value}. احفظه من جديد بعد تصحيح هذه الحقول |
| `TEMPLATE_NOT_PORTABLE` | The template uses things the new company can't use: {value}. Remove them from the template | يستخدم القالب ما لا يحق للشركة الجديدة استخدامه: {value}. أزِله من القالب |
| `TEMPORARILY_UNAVAILABLE` | This could not be loaded just now. Please try again in a moment. | تعذّر التحميل الآن. أعد المحاولة بعد لحظات. |
| `TENANT_ALREADY_LINKED` | The tenant has a link to another organization of this provider: retire it first | للمؤسسة ربط بمؤسسة أخرى لدى هذا المزوّد: ألغِه أولًا |
| `TEST_RUN_FINISHED` | The run is already {status} | حالة التشغيل بالفعل {status} |
| `TEST_SCENARIO_LIMIT` | An agent may have at most {value} test scenarios | يُسمح للوكيل بما لا يزيد على {value} من سيناريوهات الاختبار |
| `TEST_TEMPLATE_INVALID` | The template does not fit the scenario schema: {exc} | القالب لا يطابق مخطط السيناريو: {exc} |
| `TOOL_ADMIN_ONLY` | Tool '{name}' is restricted to organization admins and owners | الأداة '{name}' مقصورة على مشرفي المؤسسة ومالكيها |
| `TOOL_CREDENTIAL_UNKNOWN` |  |  |
| `TOOL_CUSTOM_API_NOT_IMPLEMENTED` | Custom REST API tools are a planned feature — blocked pending workspace scoping on the Tool catalog. | أدوات REST API المخصصة ميزة مخطط لها، وهي معلّقة بانتظار تحديد نطاق مساحات العمل في كتالوج الأدوات. |
| `TOOL_ENDPOINT_NAME_EXISTS` | Endpoint '{value}' already exists on tool '{name}' | توجد نقطة النهاية '{value}' بالفعل في الأداة '{name}' |
| `TOOL_FUNCTIONS_EMPTY` | Enable at least one function of tool '{value}' | فعّل دالة واحدة على الأقل من الأداة '{value}' |
| `TOOL_FUNCTION_UNKNOWN` | Tool '{value}' has no function(s): {value2} | الأداة '{value}' ليس لها الدوال: {value2} |
| `TOOL_INVALID_CUSTOM_API_SPEC` | Endpoint '{name}' has invalid param location '{loc}' | نقطة النهاية '{name}' فيها موضع معامل غير صالح '{loc}' |
| `TOOL_INVALID_CUSTOM_API_SPEC` | Endpoint '{name}' path must start with '/' | يجب أن يبدأ مسار نقطة النهاية '{name}' بـ '/' |
| `TOOL_INVALID_CUSTOM_API_SPEC` | Endpoint name '{name}' must match ^[A-Za-z][A-Za-z0-9_]{0,63}$ | يجب أن يطابق اسم نقطة النهاية '{name}' النمط ^[A-Za-z][A-Za-z0-9_]{0,63}$ |
| `TOOL_INVALID_CUSTOM_API_SPEC` | Endpoint name is required | اسم نقطة النهاية مطلوب |
| `TOOL_LOAD_FAILED` |  |  |
| `TOOL_NAME_EXISTS` | Tool '{value}' already exists | الأداة '{value}' موجودة بالفعل |
| `TOOL_NOT_CUSTOM_API` | Tool '{name}' is not a custom_api tool | الأداة '{name}' ليست أداة custom_api |
| `TOOL_NOT_MANUALLY_ATTACHABLE` | Tool '{name}' is auto-attached by the platform; it cannot be instantiated manually. | الأداة '{name}' تُرفق تلقائيًا من المنصّة؛ ولا يمكن إنشاء نسخة منها يدويًا. |
| `TOOL_NOT_MANUALLY_ATTACHABLE` | Tool '{name}' is auto-attached; it cannot be attached manually. | الأداة '{name}' تُرفق تلقائيًا؛ ولا يمكن إرفاقها يدويًا. |
| `TOOL_PARAM_INVALID` |  |  |
| `TOOL_PARAM_REQUIRED` | Tool '{value}' needs: {value2} | تحتاج الأداة '{value}' إلى: {value2} |
| `TOOL_PARAM_UNKNOWN` |  |  |
| `TOOL_PLATFORM_ONLY` | Tool '{name}' is managed by the platform and cannot be added by organization users | الأداة '{name}' تديرها المنصّة ولا يمكن لمستخدمي المؤسسة إضافتها |
| `TOOL_SECRET_IN_OVERRIDE` |  |  |
| `TOOL_UNAVAILABLE` | Tool '{name}' is not available on this platform: {reason} | الأداة '{name}' غير متاحة على هذه المنصّة: {reason} |
| `TOO_MANY_ALIASES` | An agent may have at most {cap} aliases; remove one or move an existing one | يمكن أن يكون للوكيل {cap} اسمًا مستعارًا على الأكثر؛ احذف أحدها أو انقل اسمًا موجودًا |
| `TOO_MANY_ATTACHMENTS` | At most {max_count} attachments per message | الحد الأقصى {max_count} مرفقات لكل رسالة |
| `TOO_MANY_COMPUTERS` | You already have {limit} connected computers: disconnect one (Settings → Connected computers) first | لديك بالفعل {limit} من الحواسيب المتصلة. افصل أحدها أولًا (الإعدادات ← الحواسيب المتصلة) |
| `TOO_MANY_NUMBERS` | Add up to {value} numbers at a time | أضف حتى {value} رقمًا في المرة الواحدة |
| `TOO_MANY_UPLOADS` | This organization already has {places} uploads running; retry when one has finished. | لدى هذه المؤسسة {places} عمليات رفع جارية بالفعل؛ أعد المحاولة بعد انتهاء إحداها. |
| `TOO_MANY_UPLOADS` | You already have {own} uploads running (the limit for one person or key); retry when one has finished. | لديك بالفعل {own} عمليات رفع جارية (الحد للشخص أو المفتاح الواحد)؛ أعد المحاولة بعد انتهاء إحداها. |
| `TRANSCRIPTION_NOT_LABELLABLE` | Transcription '{transcription_id}' has no finished segments to label (status: {status}) | لا يحتوي النص المفرَّغ '{transcription_id}' على مقاطع مكتملة لوضع التسميات عليها (الحالة: {status}) |
| `TRANSCRIPTION_NOT_QUEUED` | The transcription could not be queued; try again | تعذّر وضع النسخ النصي في الطابور؛ أعد المحاولة |
| `TRANSCRIPTION_QUEUE_FULL` | Too many transcriptions are waiting; try again shortly | هناك عدد كبير جدًا من عمليات النسخ النصي بالانتظار؛ حاول مرة أخرى بعد قليل |
| `TRANSFERS_NOT_ENABLED` | A transfer to '{name}' will be refused during calls: transfers to SIP addresses are not switched on for this platform yet | ستُرفض التحويلة إلى '{name}' أثناء المكالمات: التحويل إلى عناوين SIP غير مفعَّل على هذه المنصّة بعد |
| `TRANSFERS_NOT_ENABLED` | A transfer to '{name}' will be refused during calls: transfers to extensions are not switched on for this platform yet | ستُرفض التحويلة إلى '{name}' أثناء المكالمات: التحويل إلى الأرقام الداخلية غير مفعَّل على هذه المنصّة بعد |
| `TRANSFERS_NOT_ENABLED` | A transfer to '{name}' will be refused during calls: transfers to phone numbers are not switched on for this platform yet | ستُرفض التحويلة إلى '{name}' أثناء المكالمات: التحويل إلى أرقام الهاتف غير مفعَّل على هذه المنصّة بعد |
| `TRANSFERS_NOT_ENABLED` | A transfer to '{name}' will be refused during calls: transfers to queues are not switched on for this platform yet | ستُرفض التحويلة إلى '{name}' أثناء المكالمات: التحويل إلى قوائم الانتظار غير مفعَّل على هذه المنصّة بعد |
| `TRANSFER_TARGET_EXISTS` | A transfer target with this name already exists | يوجد هدف تحويل بهذا الاسم بالفعل |
| `TRANSFER_TARGET_LIMIT` | This company has reached its limit of transfer targets | بلغت هذه الشركة حدّها من أهداف التحويل |
| `TRANSFER_TARGET_NOT_ALLOWED` | A transfer to '{name}' will be refused during calls: the platform does not allow this destination | ستُرفض التحويلة إلى '{name}' أثناء المكالمات: المنصة لا تسمح بهذه الوجهة |
| `TRIGGER_CHANGED` | The trigger was changed while this request arrived; send it again | تغيّر المشغّل أثناء وصول هذا الطلب؛ أرسله من جديد |
| `TRIGGER_LIMIT` | This workspace has the most triggers it may have. | بلغت مساحة العمل هذه الحد الأقصى المسموح به من المشغّلات. |
| `TRIGGER_REPLAYED` | This signed request was already received | سبق استلام هذا الطلب الموقَّع |
| `TRIGGER_TARGET_UNAVAILABLE` | The trigger cannot run now | لا يمكن تشغيل المشغّل الآن |
| `TRUNKS_ARE_COMPANY_LEVEL` | SIP trunks belong to the company: use a company-level key | خطوط SIP تتبع الشركة: استخدم مفتاحًا على مستوى الشركة |
| `TRUNKS_NOT_AVAILABLE` | SIP trunks are not available on this platform yet | خطوط SIP trunk غير متاحة على هذه المنصّة بعد |
| `TRUNKS_NOT_AVAILABLE` | The phone network is not available yet; try again shortly | شبكة الهاتف غير متاحة بعد؛ حاول مرة أخرى بعد قليل |
| `TRUNK_ADDRESS_IN_USE` | Another trunk already receives calls from this address | هناك خط آخر يستقبل المكالمات من هذا العنوان بالفعل |
| `TRUNK_CREDENTIALS_NOT_CHANGED` | The password could not be replaced; the old one still works | تعذّر استبدال كلمة المرور؛ ما زالت القديمة صالحة |
| `TRUNK_CREDENTIALS_UNCONFIRMED` | The password could not be confirmed at the telephony provider; replace the password again to fix it | تعذّر تأكيد كلمة المرور لدى مزوّد الاتصالات الهاتفية؛ أعد تعيين كلمة المرور لإصلاح ذلك |
| `TRUNK_HAS_ASSIGNED_NUMBERS` | Unassign this trunk's numbers from their companies before deleting it | ألغِ إسناد أرقام هذا الخط من شركاتها قبل حذفه |
| `TRUNK_HAS_NO_PASSWORD` | Only a trunk with a username and password has a password | لا تملك كلمة مرور إلا الخطوط التي لها اسم مستخدم وكلمة مرور |
| `TRUNK_HAS_NO_PREFIX` | A trunk with a username and password has no technical prefix | لا تحتوي خطوط trunk ذات اسم المستخدم وكلمة المرور على بادئة تقنية |
| `TRUNK_LIMIT` | A company can have at most {value} trunks | يمكن أن يكون للشركة {value} خطوط trunk على الأكثر |
| `TRUNK_LIMIT` | A tenant can have at most {value} phone trunks | يمكن أن يكون للجهة {value} خطوط هاتف كحدّ أقصى |
| `TRUNK_NAME_IN_USE` | A phone trunk with this name already exists | يوجد خط هاتف بهذا الاسم بالفعل |
| `TRUNK_NAME_TAKEN` | Another trunk of this company has that name | لدى جذع (trunk) آخر في هذه الشركة هذا الاسم |
| `TRUNK_NUMBER_LIMIT` | A trunk can hold at most {value} numbers | يمكن أن يحمل الخط {value} رقمًا كحدّ أقصى |
| `TRUNK_PASSWORD_NOT_SET` | The new password could not be set in the phone network; the old one still works | تعذّر ضبط كلمة المرور الجديدة في شبكة الهاتف؛ وما زالت القديمة صالحة |
| `TRUNK_REMOVAL_FAILED` | The telephony provider could not remove the trunk; try again | تعذّر على مزوّد الاتصالات الهاتفية إزالة الخط؛ حاول مرة أخرى |
| `TRUNK_REMOVE_FAILED` | The trunk could not be removed from the phone network; try again | تعذّر حذف الخط من شبكة الهاتف؛ حاول مرة أخرى |
| `TRUNK_USERNAME_IN_USE` | Try again | حاول مرة أخرى |
| `UNAUTHORIZED` | Provide Authorization header, ?token= query param, or valid proxy session cookie | قدّم ترويسة Authorization أو معامل الاستعلام ?token= أو ملف تعريف ارتباط جلسة وسيط صالحًا |
| `UNKNOWN_PROVIDER_TYPE` | Provider type '{provider_type}' is not in the registry. Known types: {known}. | نوع المزوّد '{provider_type}' غير موجود في السجل. الأنواع المعروفة: {known}. |
| `UPLOAD_TIMEOUT` | The upload did not finish within {seconds} seconds | لم يكتمل الرفع خلال {seconds} ثانية |
| `UPLOAD_URLS_UNAVAILABLE` | Upload links are unavailable; retry shortly. | روابط الرفع غير متاحة حاليًا، يُرجى إعادة المحاولة بعد قليل. |
| `UPLOAD_URLS_UNAVAILABLE` | Upload links need the API's public address: its administrator sets PUBLIC_API_URL. | روابط الرفع تحتاج إلى العنوان العام لـ API: يضبط مسؤول المنصة PUBLIC_API_URL. |
| `VALIDATION_ERROR` | A tool link names exactly one tool instance or MCP server, of a known source type | يجب أن يسمّي ربط الأداة نسخة أداة واحدة أو خادم MCP واحداً بالضبط، من نوع مصدر معروف |
| `VALIDATION_ERROR` | Bad session start: {exc} | بداية جلسة غير صالحة: {exc} |
| `VALIDATION_ERROR` | Invalid tool approval | موافقة الأداة غير صالحة |
| `VALIDATION_ERROR` | Invalid tools | الأدوات غير صالحة |
| `VALIDATION_ERROR` | agent_turn needs text | يتطلب agent_turn نصًا |
| `VALIDATION_ERROR` | audio_b64 is required (or opening: true) | audio_b64 مطلوب (أو opening: true) |
| `VALIDATION_ERROR` | kind must be one of: {value} | يجب أن تكون قيمة kind إحدى: {value} |
| `VALIDATION_ERROR` | month must be YYYY-MM, for example 2026-12 | يجب أن يكون الشهر بصيغة YYYY-MM، مثل 2026-12 |
| `VALIDATION_ERROR` | session_id must be 1-36 characters. | يجب أن يتكون session_id من 1 إلى 36 حرفًا. |
| `VALIDATION_ERROR` | {count} validation error(s) | {count} من أخطاء التحقق |
| `VOICE_ADDRESS_TAKEN` |  |  |
| `VOICE_BUSY` | Calls can't be taken right now; retry shortly | لا يمكن استقبال المكالمات الآن؛ أعد المحاولة بعد قليل. |
| `VOICE_CALL_CAP` | Too many concurrent voice calls for this organization. | عدد المكالمات الصوتية المتزامنة لهذه المؤسسة كبير جدًا. |
| `VOICE_CALL_LIMIT` | Too many concurrent calls for this organization. | عدد المكالمات المتزامنة كبير جدًا لهذه المؤسسة. |
| `VOICE_CAPACITY_UNAVAILABLE` | The capacity cannot be read right now; retry | تعذّرت قراءة السعة الآن؛ أعد المحاولة. |
| `VOICE_CLONING_DISABLED` | Cloned voices are off on this platform (voice.custom_voice_cloning_enabled) | الأصوات المستنسخة معطّلة على هذه المنصّة (voice.custom_voice_cloning_enabled) |
| `VOICE_ENGINE_STREAM_ONLY` | HUMAIN runs over /v1/agents/{agent_id}/voice/stream. | يعمل HUMAIN عبر /v1/agents/{agent_id}/voice/stream. |
| `VOICE_ENGINE_STREAM_ONLY` | The pipeline engine runs over /v1/agents/{agent_id}/voice/stream. | يعمل محرّك السلسلة عبر /v1/agents/{agent_id}/voice/stream. |
| `VOICE_ENGINE_UNKNOWN` | Unknown realtime voice engine '{LIVE_ENGINE}'. | محرّك الصوت المباشر '{LIVE_ENGINE}' غير معروف. |
| `VOICE_ENGINE_UNKNOWN` | Unknown realtime voice engine '{chosen}'. | محرّك الصوت الفوري '{chosen}' غير معروف. |
| `VOICE_ENGINE_UNKNOWN` | Unknown realtime voice engine '{engine}'. | محرّك الصوت اللحظي '{engine}' غير معروف. |
| `VOICE_ENGINE_UNKNOWN` | Voice engine '{value}' is not offered. | المحرّك الصوتي '{value}' غير متاح. |
| `VOICE_LIMIT` | This organization has reached its custom voice limit | بلغت هذه المؤسسة حد الأصوات المخصصة |
| `VOICE_MODEL_NOT_ALLOWED` | voice.{field} '{wanted}' is not an exposed model with the {value} capability on an active voice-turn provider (GET /v1/voice/catalog lists the allowed ids). | voice.{field} '{wanted}' ليس نموذجًا مُتاحًا بقدرة {value} لدى مزوّد نشط لأدوار الصوت (يعرض GET /v1/voice/catalog المعرّفات المسموح بها). |
| `VOICE_NOT_SHAREABLE` | Voice '{voice}' lives on the platform's {value} account. This engine is run with the gateway's own provider key, so the voice is sent only to a voice gateway authorised for that account (gateway_id of a voice_gateway provider listing it in voice_accounts). Use an engine the SDK mints credentials for (elevenlabs, openai_realtime) or a stock voice. | الصوت '{voice}' موجود على حساب {value} الخاص بالمنصّة. يعمل هذا المحرّك بمفتاح المزوّد الخاص بالبوابة، لذا لا يُرسل الصوت إلا إلى بوابة صوت مخوّلة لذلك الحساب (gateway_id لمزوّد voice_gateway يدرجه في voice_accounts). استخدم محرّكًا تُصدر له SDK بيانات اعتماد (elevenlabs، openai_realtime) أو صوتًا قياسيًا. |
| `VOICE_NO_SOURCE_LEFT` | No source is left to serve this call. | لم يبقَ مصدر لخدمة هذه المكالمة. |
| `VOICE_PROVIDER_CAPABILITY` |  |  |
| `VOICE_PROVIDER_ERROR` |  |  |
| `VOICE_RECORDING_DISABLED` | Recording is off for this call: no recording is stored. | التسجيل متوقف في هذه المكالمة: لا يُحفظ أي تسجيل. |
| `VOICE_SAMPLE_QUALITY` |  |  |
| `VOICE_SESSION_ENDED` | The voice session has ended. | انتهت الجلسة الصوتية. |
| `VOICE_SESSION_ENDED` | Voice session '{session_id}' has ended ({value}). | انتهت جلسة الصوت '{session_id}' ({value}). |
| `VOICE_TICKETS_UNAVAILABLE` | Voice tickets are unavailable; retry shortly. | تذاكر الصوت غير متاحة؛ أعد المحاولة بعد قليل. |
| `VOICE_TOOL_NOT_FOUND` | Tool '{name}' is not offered on this session (tools: {value}). | الأداة '{name}' غير متاحة في هذه الجلسة (الأدوات: {value}). |
| `VOICE_TOOL_NOT_FOUND` | Tool '{name}' is not offered on this session. | الأداة '{name}' غير متاحة في هذه الجلسة. |
| `VOICE_TOOL_NOT_FOUND` | Unknown tool '{name}'. | الأداة '{name}' غير معروفة. |
| `WAIT_LIMIT` | This run waits for as many things as it may (max_active_per_run) | ينتظر هذا التشغيل أكبر عدد مسموح به من الأمور (max_active_per_run) |
| `WEBHOOK_EXISTS` | This agent already has an initiation webhook; update that one. | لدى هذا الوكيل webhook بدء بالفعل. حدّث ذلك الموجود. |
| `WEBHOOK_LIMIT` | This workspace has the most webhook endpoints it may have. | بلغت مساحة العمل هذه الحد الأقصى المسموح به من نقاط نهاية webhook. |
| `WEBHOOK_TEST_NOT_RECORDED` | The test event could not be recorded; try again | تعذّر تسجيل حدث الاختبار؛ أعد المحاولة |
| `WEBSITE_ADDRESS_NOT_ALLOWED` | This address may not be read: it is internal or blocked by the security policy. Use a public address. | لا يُسمح بقراءة هذا العنوان: فهو داخلي أو محظور بسياسة الأمان. استخدم عنوانًا عامًا. |
| `WEBSITE_PAGE_HTTP_ERROR` | The website answered this page with HTTP {status}. Check that the page exists and is open to everyone, then sync the website again. | أجاب الموقع عن هذه الصفحة بالرمز HTTP {status}. تأكد من أن الصفحة موجودة ومتاحة للجميع، ثم زامن الموقع من جديد. |
| `WEBSITE_PAGE_OFF_HOST` | This address is not on a host the source may read. Add the host to the source if it should be read. | هذا العنوان ليس على مضيف مسموح للمصدر بقراءته. أضف المضيف إلى المصدر إن كانت قراءته مطلوبة. |
| `WEBSITE_PAGE_TIMEOUT` | The website took too long to answer for this page. Sync the website again later. | تأخر الموقع كثيرًا في الرد على هذه الصفحة. زامن الموقع من جديد لاحقًا. |
| `WEBSITE_PAGE_TOO_LARGE` | This page is larger than a website source reads, so it was skipped. Upload it as a file instead. | هذه الصفحة أكبر مما يقرؤه مصدر موقع، فتم تجاوزها. ارفعها كملف بدلًا من ذلك. |
| `WEBSITE_READ_FAILED` | The website could not be read. Check the address and that the site is up, then sync again. | تعذرت قراءة الموقع. تحقق من العنوان ومن أن الموقع يعمل، ثم زامن من جديد. |
| `WEBSITE_READ_TOO_SLOW` | Reading the website took longer than allowed. Choose a smaller part of the site, then sync again. Pages indexed before are kept. | استغرقت قراءة الموقع وقتًا أطول من المسموح. اختر جزءًا أصغر من الموقع ثم زامن من جديد. تبقى الصفحات المفهرسة سابقًا. |
| `WEBSITE_TOO_MANY_REQUESTS` | Reading this website needed more requests than allowed before any page could be read. Choose a smaller part of the site, then sync again. Pages indexed before are kept. | تطلبت قراءة هذا الموقع طلبات أكثر من المسموح قبل قراءة أي صفحة. اختر جزءًا أصغر من الموقع ثم زامن من جديد. تبقى الصفحات المفهرسة سابقًا. |
| `WEBSITE_UNSUPPORTED_TYPE` | This kind of content cannot be read. Only web pages, PDF and plain text are read. | لا يمكن قراءة هذا النوع من المحتوى. تُقرأ صفحات الويب وملفات PDF والنص العادي فقط. |
| `WORKFLOW_ON_REJECT_NOT_AVAILABLE` | Step '{value}' has on_reject set to else_branch, which a step does not have, so runs fail: choose 'skip' or 'cancel' | الخطوة '{value}' ضُبط فيها on_reject على else_branch وليس للخطوة هذا الفرع، لذا يفشل تشغيلها: اختر 'skip' أو 'cancel' |
| `WORKSPACE_NOT_FOUND` | Workspace '{workspace_id}' not found in this organization | مساحة العمل '{workspace_id}' غير موجودة في هذه المؤسسة |
| `WORKSPACE_NOT_FOUND` | Workspace '{workspace}' not found in this organization | لم يُعثر على مساحة العمل '{workspace}' في هذه المؤسسة |
