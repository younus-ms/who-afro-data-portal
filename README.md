# بوابة صحة أفريقيا | WHO AFRO data portal

**أسئلة يجيبها:** أي البلدان تحسّنت؟ وأين يبقى نقص البيانات نفسه مشكلة؟
**Questions it answers:** Which countries improved, and where is missing data itself the finding?

> **البيانات غير مضمّنة في هذا المستودع** — ترخيص المصدر لا يسمح بإعادة توزيع البيانات. الكود وسكربتات البناء والتحليلات موجودة كاملة، وطريقة تنزيل البيانات من المصدر مشروحة في قسم تحديث البيانات أدناه.
> **The data is not included in this repository** — the source licence does not permit redistribution. The code, build scripts and analyses are complete; how to fetch the data yourself is described in the data-refresh section below.


## العربية

نزّل `WHO-AFRO-Offline.html` إلى جهازك، ثم افتحه بالنقر المزدوج في المتصفح. لا تحتاج إلى خادم أو اتصال بالإنترنت. إن عرض Google Drive معاينة بدلاً من تشغيل البرنامج، اختر **تنزيل** ثم افتح النسخة المحلية. اللغة الافتراضية العربية، ويمكن تغييرها إلى الإنجليزية من أعلى الشاشة. يحفظ المتصفح اللغة حيث يسمح بتخزين التفضيلات المحلية.

تضم لقطة **٢٦ ديسمبر ٢٠٢٦** ١٢ مؤشراً سنوياً و١٢٬١٧٩ قيمة وطنية صالحة و١٧٥ تحليلاً مرقّماً. الشاشات الست: نظرة عامة، السلاسل، المقارنة، المحاكاة، التحليلات، والمصادر والمنهج. افتح «شرح مبسط» عند أي عنصر. لا توجد حسابات دخول أو اتصالات خارجية داخل التطبيق. اكتب أو انسخ عناوين المصادر لدراستها خارج التطبيق.

ابدأ بمصر في العمر المتوقع عند الميلاد بصحة جيدة. لا تظهر مصر في الملفات الـ١١ الأخرى؛ السعودية والأردن وتركيا وليبيا غير مغطاة في اللقطة. تضم المقارنات الإقليمية بلدان إقليم أفريقيا الـ٤٧ فقط، وبقدر ما لها من قيم صالحة؛ حضور مصر في ملف العمر الصحي لا يجعلها عضواً في الإقليم. في نفس مجلد البيانات المفتوحة، يضم مشروع «صحة مصر (HDX)» ومشروع «منظمة الصحة العالمية» مؤشرات إضافية لمصر.

المحاكاة للأغراض التوضيحية: أدخل التغير السنوي والمدة والهدف. تعرض النتيجة الأمامية حساب نقطة النهاية، وتعرض العكسية التغير السنوي المطلوب للوصول إلى هدفك. لا تُخلط نتائج المحاكاة مع التقديرات المنشورة. الفجوات ليست أصفاراً، ولا تُعوّض بقيم تقديرية من التطبيق. النتائج وصفية وليست تفسيراً سببياً أو توصية طبية.

**الرخصة:** تسمّي سجلات مركز بيانات إقليم أفريقيا الرخصة `Creative Commons Attribution` بمعرّف `cc-by` من دون رقم إصدار محدد. رابطها يحيل إلى صفحة التعريف المفتوح التي تذكر الإصدار ٤٫٠ للبيانات. لا يعني ذلك تصريحاً تجارياً بأية حقوق منفصلة؛ يشترط معهد القياسات الصحية والتقييم عدم الاستخدام التجاري لتنزيلاته الخاصة بعبء المرض العالمي. راجع «المصادر والمنهج» قبل أي استخدام تجاري أو نشر لبيانات العمر الصحي.

## English

Download `WHO-AFRO-Offline.html` and double-click it in a desktop browser. If Google Drive shows a preview rather than running the app, choose **Download** and open the local copy. The app needs neither a server nor an internet connection. Arabic is the first-run default; choose English in the header. The browser remembers the setting if local preference storage is available.

The **26 December 2026 UTC** snapshot contains 12 selected annual indicators, 12,179 usable national values and 175 numbered analyses. It covers six screens: Overview, Series, Comparison, Simulation, Numbered analyses, and Sources and method. Expand **Plain explanation** beside any control or view. No login, request, external code, or live refresh is needed. Source addresses are shown as text so they can be checked outside the app.

Start with healthy life expectancy at birth for Egypt. Egypt is not in the other 11 files; Saudi Arabia, Jordan, Türkiye and Libya are not in the chosen snapshot. Regional benchmarks use only eligible values from the 47 World Health Organization African Region member countries. Egypt's life expectancy file is broader than that region. The sibling Egypt health indicators (World Health Organization via the Humanitarian Data Exchange) and World Health Organization Global Health Observatory projects cover more for Egypt.

For simulation, enter an assumed annual step, a horizon, and an end target. The forward result shows the scenario endpoint; the reverse result shows the constant annual step needed to reach the target. Forward and reverse calculations do not change the published history. Gaps stay gaps. Results are descriptive, not causal or clinical advice.

**Licence:** Individual WHO AFRO Regional Data Hub catalogue records state `Creative Commons Attribution` (`cc-by`) without a version. The linked Open Definition page points to 4.0 for data. That does not clear third-party rights: the Institute for Health Metrics and Evaluation lists its Global Burden of Disease downloads as non-commercial. Check the rights holder before commercial use or redistribution of the healthy life expectancy data. See Sources and method for the individual records and download paths.

## الملفات | Files

| File | الوصف / Description |
|---|---|
| `WHO-AFRO-Offline.html` | التطبيق المستقل / Standalone offline app |
| `WHO-AFRO-Source.zip` | السورس والملفات الأصلية والتجارب / Source, unchanged raw data and verification |
| `LOG.md` | سجل التحميل والتنظيف والاختبارات / Acquisition, cleaning and test record |
| `CODE-GUIDE.md` | شرح السورس وإعادة البناء / Code and rebuild guide |
| `screenshots/` | لقطات متصفح حقيقية بالعربية والإنجليزية / Real captures in Arabic and English |

## لينكس / Linux

```bash
bash run.sh
```

البيانات غير مضمّنة هنا، فالسكربت يتأكد من بايثون ويترجم سكربتات البناء ويطبع أمر البناء `python3 build.py` بعد تنزيل البيانات من المصدر.

```bash
bash run.sh
```

The data is not included, so the script checks python3, compiles the build scripts and prints the build command `python3 build.py` to run after fetching the data from the source.
