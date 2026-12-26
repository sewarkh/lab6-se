# نص فيديو المناقشة — 5 إلى 8 دقائق

النص بالعربية مع أسماء نقاط التحقق الإنجليزية كما تظهر في المتطلبات. مدته المستهدفة قرابة 6 دقائق ونصف عند القراءة بهدوء. استبدل `[الاسم]` و`[الرقم الجامعي]` ببياناتك أنت. اعرض كل نتيجة خمس ثوانٍ على الأقل. لا تعرض أرقام benchmark أو endpoint أو trace على أنها حقيقية ما لم تكن قد شغّلتها فعلاً.

## Checkpoint 0 — Identity (0:00–0:30)

**قل:** «السلام عليكم. أنا [الاسم]، رقمي الجامعي [الرقم الجامعي]. هذا عرض مشروع AI381 Lab 6، بتاريخ [التاريخ]. سأشرح بنية المشروع، الاختبارات التي شغّلتها، وحدود التشغيل التي تحققت منها.»

ابدأ بصفحة ملفك في منصة JUST، واترك الاسم والرقم ظاهرين خمس ثوانٍ على الأقل. أظهر وجهك وصوتك، ثم انتقل إلى المشروع.

## Checkpoint 1 — Local vLLM and benchmark (0:30–1:25)

**قل:** «المشروع يجهّز vLLM على CPU لتقديم Qwen3-0.6B من خلال API متوافق مع OpenAI. ملف `llm/Dockerfile.vllm` يحمّل أوزان النموذج أثناء بناء الصورة، ثم يشغّلها بوضع offline. يصل العميل إلى النموذج عبر gateway على المنفذ 8001، والـgateway يجمع زمن الطلب وعدد tokens ووقت أول token.»

«أداة `llm/benchmark.py` تنفذ warm-up ثم تختبر concurrency واحداً وأربعة، وتسجل median وworst TTFT وaggregate tokens per second. في هذه البيئة لم أتمكن من تشغيل Docker engine، لذلك لا توجد قياسات فعلية ولا أدّعي أن vLLM أو `/v1/models` كانا يعملان. تقرير `reports/benchmark_status.json` يوضح ذلك. عندما تتوفر بيئة Docker، يجب تشغيل benchmark وحفظ الناتج قبل تعبئة جدول التكلفة.»

اعرض Docker Compose config الناجح، ثم اعرض تقرير الحالة، لا أرقاماً تجريبية.

## Checkpoint 2 — Cloud deployment and cost (1:25–2:10)

**قل:** «مسار النشر موجود في `.github/workflows/llm-deploy.yml`. يبني صورة vLLM، يرفعها إلى GHCR، ثم يستخدم GitHub OIDC لتسجيل الدخول إلى Azure Container Apps بمواصفات 2 vCPU و4 GiB وminimum replicas صفر. بعد النشر ينتظر `/v1/models` ويشغّل benchmark على endpoint.»

«لم أنفذ النشر في هذه البيئة: Azure CLI وGitHub CLI وOIDC secrets غير متاحة، لذلك لا يوجد public endpoint ولا cloud benchmark. لم أضف رابطاً غير متحقق. في `COST.md` توجد المعادلة والتقدير التوضيحي منفصلين عن القياس؛ لا نحسب تكلفة لكل مليون token قبل توفر throughput حقيقي وسعر المنطقة الفعلي.»

اعرض ملف workflow و`COST.md`، واذكر صراحةً إن لم تنفذ النشر.

## Checkpoint 3 — RAG agent and ML tool (2:10–3:05)

**قل:** «الـRAG agent يسترجع مستندات تدريبية خيالية بالعربية والإنجليزية باستخدام TF-IDF على character n-grams، لذلك لا يحتاج embedding model خارجي. يرسل السياق إلى LLM ويطلب إجابة بلغة السؤال مع اسم المصدر. عند السؤال عن احتمال مغادرة عميل محدد، يمكن للنموذج طلب tool اسمها `predict_churn`. الكود يتحقق من حقول العميل ونطاقاتها قبل إرسال الطلب إلى FastAPI `/predict`.»

«اختبارات المشروع تغطي الاسترجاع باللغتين، رفض prompt injection، التحقق من arguments، وتمرير استدعاء الأداة عبر fake client. اختبارات FastAPI تغطي health وpredict وmetrics. لم أتحقق من اتصال حي بين LLM وFastAPI في هذه الجلسة، لذا لا أصف استدعاءً حياً على أنه حدث.»

اعرض `llm/agent.py` واختبارات `llm/tests/test_agent.py`.

## Checkpoint 4 — MLflow tracing (3:05–3:45)

**قل:** «تم إعداد `setup_tracing()` لربط التطبيق بخادم MLflow، ولفّ retrieval وagent وtool spans، كما يستخدم MLflow OpenAI autolog لتسجيل مكالمات النموذج ومعلومات الاستخدام التي يعيدها الخادم. لكن MLflow package والخادم ونموذج حي لم يكونوا متاحين هنا، لذلك لم تظهر trace فعلية ولم ألتقط screenshots أو token counts. هذا الجزء يحتاج تشغيل الخدمات ثم توثيق trace حقيقية فيها Retrieval وLLM وTool.»

اعرض دالة tracing في الكود، ولا تعرض trace غير موجودة.

## Checkpoint 5 — Evaluation and CI gate (3:45–4:35)

**قل:** «ملف `golden.jsonl` يحتوي 22 سؤالاً فريداً، منها ستة بالعربية، ويغطي RAG والرفض واستخدام الأداة. `run_eval.py` يحسب exact match وLLM-as-judge، ويخرج برمز فشل إذا نزل أي score مفعّل عن threshold. أضفت اختباراً مباشراً للبوابة يثبت أن انخفاض أي score يفشل، وأن وضع no-judge يعتمد على exact match.»

«شغّلت الاختبارات ونجح 35 اختباراً. التقييم الحي لم يُشغّل لعدم وجود endpoint؛ لذلك درجات exact وjudge غير متوفرة. تقرير `reports/llm_eval_status.json` يميز بين تحقق من المنطق ونتيجة تقييم فعلية.»

اعرض نتيجة pytest الفعلية ومجموعة الأسئلة واختبار threshold.

## Checkpoint 6 — Guardrails and monitoring (4:35–5:25)

**قل:** «قبل إرسال السؤال للنموذج، guardrails ترفض النص الأطول من 600 حرف، وأنماط PII الأساسية مثل البريد والبطاقة والهاتف والرقم الوطني، وبعض عبارات prompt injection بالإنجليزية والعربية. هذه قواعد توضيحية وليست منتج حماية كاملاً. الاختبارات تتحقق من حالات الرفض.»

«الـgateway يعرّض Prometheus metrics للطلبات والـtokens والـlatency وTTFT. ملف Grafana dashboard فيه لوحتا LLM tokens per second وp95 latency، وملف values يضيف scrape target. تحققت من صياغة الإعدادات فقط؛ لم أشغّل Minikube أو Grafana، لذلك لا توجد رسوم live.»

اعرض اختبارات guardrails وملف dashboard JSON.

## Checkpoint 7 — Reflection and close (5:25–6:15)

**قل:** «درّبت أيضاً نموذج churn الأساسي من البيانات المرفقة. التشغيل الفعلي أعطى AUC قدره 0.798 وF1 قدره 0.495 على split التدريب المحدد. الاختبارات وruff وcompileall وتهيئة Docker Compose مرت بنجاح. التحذير الوحيد في pytest متعلق بتغيير مستقبلي في تكامل Starlette وhttpx.»

«التصميم يفصل نموذج churn عن نموذج اللغة: FastAPI يبقى مسؤولاً عن prediction، وvLLM مسؤول عن التوليد، والـagent ينسق الاسترجاع والأداة. لكن قبل اعتبار التسليم مكتمل التشغيل أحتاج إلى بيئة Docker فعالة وبيانات OIDC لإثبات benchmark والنشر وtrace والتقييم الحي. لم أختلق قياسات أو endpoint. شكراً لكم.»

## Final file

سجّل فيديو MP4 بدقة 720p ومدّة من 5 إلى 8 دقائق. سمّه `StudentID_FirstName_LastName_Lab6.mp4` ببياناتك الفعلية، ثم أرسله في Teams ضمن مقرر AI381 MLOPs حسب مسار التسليم المحدد من الدكتور. احتفظ بوجهك وصوتك ظاهرين، وقل اسم كل Checkpoint بوضوح.
