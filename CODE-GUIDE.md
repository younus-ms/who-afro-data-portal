# شرح السورس | Source code guide

## تشغيل وإعادة بناء | Run and rebuild

**العربية:** افتح ملف التطبيق مباشرة. لتعديل السورس، فك الضغط ثم عدّل الملفات النصية وشغّل `python build.py` من مجلد المشروع. لا يجلب هذا الأمر بيانات جديدة؛ يستخدم اللقطة في `raw/`. اختبارات المتصفح اختيارية للتطوير وتتطلب Playwright ومتصفح Chromium. لا يحتاج التطبيق نفسه إلى Python أو Playwright.

**English:** Open the app directly. To modify the source, extract the archive, edit the text files and run `python build.py` from the project directory. The build reads `raw/` and does not fetch new data. The development-only browser checks use Playwright and Chromium. Python and Playwright are not app requirements.

```bash
python build.py
python -m pip install playwright
python -m playwright install chromium
python verify.py
```

`verify.py` uses system Chrome at `/opt/google/chrome/chrome` if it exists or Playwright's Chromium otherwise. Set `CHROME_EXECUTABLE` to use a different installed Chromium-based browser. The scripts write the rebuilt HTML, audit evidence, and screenshot files to `out/`. `python fetch.py` is an optional separate network step replacing local raw inputs with the current official files; use a copy of the source tree, inspect metadata changes, rerun the checks and confirm rights before distributing snapshots.

يستخدم الفحص متصفح Chrome المثبت إذا وجد أو Chromium الذي يثبّته Playwright. يمكن تحديد مسار مختلف بالمتغير `CHROME_EXECUTABLE`. يكتب البناء ملف التطبيق والتدقيق واللقطات في `out/`. الأمر `python fetch.py` اختياري ويحتاج الإنترنت ويستبدل المدخلات المحلية بالملفات الرسمية الحالية. شغّله في نسخة منفصلة ثم راجع تغيّر البيانات والرخص وأعد التحقق قبل أي توزيع.

## الدليل التفصيلي | How each part works

| File | العربية | English |
|---|---|---|
| `fetch.py` | يقرأ سجلات الكتالوج ويحمّل رابط المورد المسجّل حرفياً. يحفظ ملف القيم الأصلي وسجل JSON مع تاريخ التحميل والنسخة إن سُجلت والبصمة. | Uses the official catalogue record to fetch the exact listed resource URL. Saves unchanged CSV plus a metadata record with version when provided, date, and a checksum. |
| `raw/` | ١٢ ملف CSV كما نُزّلت و١٢ ملف تعريف. صفوف القيم الخالية تستمر موجودة في الملفات الأصلية. | Twelve source CSVs and twelve provenance records. Blank or flagged values remain untouched in the original files. |
| `indicators.py` | قاموس تعريفات المؤشرات والوحدات باللغتين، وأسماء البلدان وأولويتها، وقائمة أعضاء الإقليم. | Bilingual indicator definitions and units, country ordering and names, and the region's fixed membership list. |
| `build.py` | يقبل سجلات البلد والسنة المجردة ببعدَي الجنس والعمر الإجماليين. يستبعد السنوات قبل ٢٠٠٠ وخانات بلا قيمة والأصفار غير المؤكدة للجرعة الثانية للحصبة. يتحقق من تفرّد البلد والسنة، ثم يحسب البطاقات ويضمّن اللقطة في HTML. | Keeps annual single-country records for all sexes and ages. Excludes pre-2000 rows, blank values and unresolved leading second-dose measles zeros. Checks that country-year keys are unique, computes the numbered cards and embeds the snapshot. |
| `app.html` | هيكل الصفحة وسياسة تمنع الشبكة ومواضع إدراج التنسيق واللقطة والكود. | Document shell, network-blocking browser policy and placeholders for the stylesheet, data and application code. |
| `style.css` | نظام العرض والاستجابة للشاشة ودعم الاتجاه من اليمين لليسار والتباين. | Layout, responsive styling, right-to-left support and contrast. |
| `app.js` | يقرأ اللقطة محلياً، يرسم مخططات SVG يدوياً، يبدّل لغة العرض والشاشة ويطبّق اختيارات البلد والسنة. دوال المحاكاة الأمامية والعكسية مستقلة عن السجل المنشور. | Reads the local snapshot, draws SVG charts without libraries, handles routing, language and filters, and evaluates forward and reverse simulations without editing the historical series. |
| `verify.py` | يعيد قراءة CSV وإجراء الحساب من دون استدعاء برنامج البناء أو دوال التطبيق. يفتح البطاقات في متصفح حقيقي ويقارن النص المعروض بالقيم المستقلة. | Re-reads CSV and independently computes figures without using the build or app code. Opens analysis cards in a real browser and compares the displayed text with its own calculations. |
| `CHECKS.json` | سجل كل مقارنة رقمية بالمتصفح: اسم الحالة والقيمة المعروضة والقيمة المحسوبة. | Machine-readable cross-check log: labels, rendered values and independently computed results from the delivered snapshot. |

**العربية:** لإضافة مؤشر جديد، سجّل كوده في `fetch.py`، أضف تعريفه ونطاقه إلى `indicators.py`، وافحص الأعمدة والوحدات والفئات قبل البناء. لا تعدّل أرقام اختبارات العد فقط لإخفاء نقص. راجع قواعد الاختيار في `verify.py` وأضف مساراً اختبارياً جديداً إن غيّرت تحليلاً أو منطق محاكاة.

**English:** To add an indicator, register its code in `fetch.py`, define it in `indicators.py`, and inspect the downloaded columns, units and dimensions before building. Don't edit count assertions to hide missing cases. Revisit the independent checks and add a test path for any new analysis type or simulation rule.
