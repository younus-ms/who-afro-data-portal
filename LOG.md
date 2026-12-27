# سجل المشروع | Project log

## 2026-12-26 UTC · Source, coverage and method

- Reviewed the supplied Disease Prevention and Control portal and legacy catalogue. The legacy catalogue was reachable, but all 105 CKAN records tested either omitted licensing fields or stated “License not specified”. Used the official WHO AFRO Regional Data Hub catalogue's resource CSVs instead, keeping the same WHO regional publisher. No alternative data publisher supplied replacement figures. The app identifies original upstream contributors where the portal does so.
- Confirmed the active regional catalogue labels the 12 selected records `Creative Commons Attribution` (`cc-by`). The linked generic licence entry references 4.0 for data but the records do not name a version. The app distinguishes this from upstream third-party terms, particularly the non-commercial terms listed by the Institute for Health Metrics and Evaluation for Global Burden of Disease downloads. No broader third-party commercial clearance was verified.
- Data: 16,354 original CSV rows; 12,179 eligible values; starts at year 2000 by explicit snapshot design. The selected files reach 2025, with different final years by indicator. Only single national, annual, all-sex and all-age rows were used. No multi-country aggregation rows were used; the regional median is not a population-weighted rate. Counts of cases are summed only for the explicitly labelled concentration calculation, and only among reporting African Region member countries.
- Egypt's only indicator is healthy life expectancy at birth, 2000–2023. Its data file has 52 countries; 47 are WHO African Region members and five are separately covered non-member countries (Egypt, Morocco, Sudan, Djibouti, and Somalia). The app never includes the latter five in regional benchmarks. Saudi Arabia, Jordan, Türkiye and Libya are not covered by the chosen files.

## تصحيحات البيانات | Data checks and fixes

| Check | النهج | Handling |
|---|---|---|
| `dpc9011` displays `PERCENT` in the CSV | عُرضت الوحدة بالسنوات وفق تعريف الكتالوج، وبقي ملف المصدر دون تعديل. | Corrected the display to **years**, as the catalogue's definition and unit state. No raw value changed. |
| `dpc0112` description calls the first dose “three doses” | استُخدم تعريف الجرعة الأولى من سجل منظمة الصحة العالمية، وأُبقيت القيم كما وردت. | Used **first dose**, as the title, series code and WHO indicator definition state. No raw value changed. |
| `dpc0099` regional denominator description | استُخدم تعريف منظمة الصحة العالمية لرمز المؤشر نفسه: لكل ألف معرّض للخطر، مع ذكر تعارض الكتالوج. | The regional catalogue says total population; global WHO metadata for the identical `MALARIA_EST_INCIDENCE` code specifies **population at risk**. The app uses the latter, flags the mismatch and preserves numeric values. |
| `dpc0117` pre-positive zeros | استُبعد ٧٣٥ صفراً من تحليل تغطية الجرعة الثانية لأن الملف لا يميّز ما قبل إطلاق الجرعة من الصفر الحقيقي. | Removed 735 ambiguous zeros from the analytical snapshot; every one preceded that country's first positive value or had no positive counterpart. Kept them in unchanged raw CSV. Rollout status not independently verified for each country. |
| `dpc0099` Algeria 2009 | بقي الصفر كما ورد؛ ليس مستحيلاً في هذا المؤشر. | Preserved the published isolated zero. Zero estimated malaria incidence is possible and available evidence does not establish that the value is a data error. Confirmed cases are a different metric. |
| `mch6203` 2024 and `dpc0100` blanks | خانات صريحة غير رقمية بقيت فجوات. | All 47 maternal mortality rows for 2024 have blank values. The confirmed-case file has 667 blank national year values. None was treated as zero or interpolated. |
| Years before 2000 | حُددت بداية اللقطة مع الحفاظ على الملفات الأصلية. | 2,726 historical rows from the maternal and neonatal downloads are outside the app's 2000-onward window. Raw files preserve them. |

## نتائج الاختبار | Verification results

- Chromium 159.0.8154.58, offline context, loaded via a local `file:` URL. Twelve screen openings across two languages, and all 175 analysis panels and their explanation controls opened and closed in each language (350 total). Exercised all control types on all six screens in both languages, all 12 indicators in Series and Simulation, each section filter, search, missing-value comparison, setup/invalid simulation paths, and language persistence on reload. Zero JavaScript errors, zero error-level console messages, zero external network requests.
- 410 independent comparisons of printed figures against computations from raw CSV: 350 analysis results, 6 overview values, 2 series figures, 4 comparison differences, 48 forward/reverse simulation results. These are 205 distinct checks repeated in each language. `CHECKS.json` in the source archive logs each country, year, indicator, verified computation and displayed result. Checked from the rendered DOM, not the embedded expected result fields.
- Captured 14 real Chromium screenshots. The visual pass found overlapping Arabic chart labels and horizontal crop on a narrow screen; corrected chart text direction and rebuilt the SVG geometry to fit mobile. Confirmed the revised Arabic comparison and mobile line chart visually. Confirmed the English charts, computed result cards, and sources layout are legible.

**أمثلة تحقّق:** العمر الصحي في مصر ٢٠٢٣ = ٦٠٫٢٦٤٧٠٨ سنة؛ فرق مصر عن المغرب في ٢٠٢٣ = −٢٫٧٢٤٦٢٤ سنة؛ تغطية الجرعة الثالثة للقاح الثلاثي في جنوب أفريقيا ٢٠٢٥ = ٦٥٪. أرقام المصدر في الملفات الأصلية؛ المعروض مُدوّر حتى ست منازل.

## Provenance links | مراجع المنهج

- Portal: https://dataportal.afro.who.int/
- Legacy regional membership and catalogue: https://idataportal.afro.who.int/location/ and https://idataportal.afro.who.int/dataset
- Same regional publisher's official data hub and guide: https://data.afro.who.int/guides/getting-started
- Creative Commons licence reference and terms: https://opendefinition.org/licenses/cc-by/ and https://creativecommons.org/licenses/by/4.0/
- Institute for Health Metrics and Evaluation Global Burden of Disease downloads: https://ghdx.healthdata.org/gbd-2023
- WHO official first-dose definition: https://www.who.int/data/gho/indicator-metadata-registry/imr-details/3092
- WHO official malaria incidence definition for `MALARIA_EST_INCIDENCE`: https://data.who.int/indicators/i/B868307/442CEA8
- Exact resource URLs, metadata API paths and file fingerprints: Sources and method in the app, and `raw/*.json` in the source archive.
