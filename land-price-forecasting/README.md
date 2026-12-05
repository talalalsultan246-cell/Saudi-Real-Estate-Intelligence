# مشروع التنبؤ الإداري | مؤشرات أسعار الأراضي في المملكة العربية السعودية

**طلال بن إبراهيم السلطان | Business Forecasting · Statistical Modeling · Predictive Analytics**

[English version](README_EN.md) · [دليل SPSS المصور الكامل](docs/SPSS-guide.md)

## 01 | الملخص التنفيذي

يقدم المشروع دراسة كمية تطبيقية لتقييم نماذج التنبؤ بمؤشرات أسعار الأراضي السكنية والتجارية والزراعية في السعودية. تطورت الدراسة من مقارنة أولية لخمس طرق إلى 30 مواصفة لكل قطاع، مع تشغيل نموذجين موسميين إضافيين في SPSS والتحقق العددي المستقل في Python وExcel. يركز المشروع على اختيار النموذج بناء على دقة التنبؤ الفعلية خارج العينة، لا على تعقيد النموذج أو ارتفاع معامل التحديد داخل التدريب.

**44 ربعًا لكل قطاع · 132 قيمة مستهدفة · 36 تدريبًا · 8 اختبارًا · 90 مواصفة مقارنة عبر القطاعات الثلاثة، بالإضافة إلى تشغيلات Holt-Winters الأصلية.**

![السلاسل التاريخية من البيانات الأصلية](assets/historical-indices.svg)

## 02 | مصادر البيانات وتصميم التقييم

المصدر: مؤشرات GASTAT التاريخية بسنة أساس 2014، المتاحة من KAPSARC، ومطابقة النسخة المؤرشفة [هنا](https://github.com/civillizard/Saudi-Real-Estate-Data/blob/main/kapsarc/KAPSARC-RE-Price-Index-2014base.csv). المقياس نقاط مؤشر وليس قيمة بالريال. سجل الاستخراج الأصلي غير متاح.

| المرحلة | الفترة | العدد لكل قطاع |
|---|---|---:|
| التدريب | 2014Q1–2022Q4 | 36 |
| الاختبار من نقطة أصل ثابتة | 2023Q1–2024Q4 | 8 |
| التوقعات بعد إعادة التقدير | 2025Q1–2026Q4 | 8 |

نُفذت التنبؤات الثمانية دون تحديث بالقيم الفعلية اللاحقة؛ وتستخدم النماذج التكرارية تنبؤاتها السابقة. قيس الخطأ بـ RMSE وMAE وMAPE.

## 03 | تطور النماذج من المقارنة الأولية إلى الموسعة

| المرحلة | العدد التراكمي لكل قطاع | الإضافة |
|---|---:|---|
| المقارنة الأولية | 5 | Naive، Seasonal Naive، MA(4)، الانحدار الخطي، Expert Modeler |
| توسيع المقارنة المرجعية | 7 | قواعد إضافية ومزج التوقعات |
| التمهيد والمتوسطات | 17 | متوسطات متحركة وقواعد التمهيد الأسي |
| تحويلات الزمن | 23 | أشكال الاتجاه والتحويلات ومنها Log time |
| الانحدار المتعدد | 30 | القيم المتأخرة، الموسم، الاتجاه، التراكيب المتعددة |
| أدلة إضافية أصلية | خارج ترتيب الثلاثين | Holt-Winters Additive وMultiplicative، والتفكيك الموسمي بوصفه تحليل مكونات |

التعداد مواصفات مقارنة وليس بالضرورة 30 صيغة دالية فريدة. لا تُنسب الحسابات المستقلة في Python إلى SPSS.

## 04 | التنفيذ الفعلي داخل IBM SPSS Statistics 26

الصور التالية مقتطفات أصلية من دليل المشروع المصور؛ ليست تصاميم محاكية.

### تجهيز البيانات والتواريخ الربع سنوية

![Original SPSS evidence 1](assets/spss/01-data-editor.jpg)

![Original SPSS evidence 2](assets/spss/02-define-dates.jpg)

### إنشاء النماذج وضبط الموسمية

من Analyze > Forecasting > Create Traditional Models، اختيار Exponential Smoothing ثم Winters Additive بدورية 4، وحصر التقدير في 36 مشاهدة.

![Original SPSS evidence 3](assets/spss/03-time-series-modeler.jpg)

![Original SPSS evidence 4](assets/spss/04-winters-additive-criteria.jpg)

### مراجعة Syntax ونتائج Holt-Winters

![Original SPSS evidence 5](assets/spss/05-native-syntax.jpg)

![Original SPSS evidence 6](assets/spss/06-additive-model-statistics.jpg)

![Original SPSS evidence 7](assets/spss/07-additive-forecast-table.jpg)

### الرسم التنبؤي الأصلي

![Original SPSS evidence 8](assets/spss/08-native-forecast-chart.jpg)

### النموذج الضربي والتفكيك الموسمي

![Original SPSS evidence 9](assets/spss/09-multiplicative-model.jpg)

![Original SPSS evidence 10](assets/spss/10-multiplicative-parameters.jpg)

![Original SPSS evidence 11](assets/spss/11-multiplicative-forecast.jpg)

![Original SPSS evidence 12](assets/spss/12-decomposition-dialog.jpg)

![Original SPSS evidence 13](assets/spss/13-additive-decomposition.jpg)

![Original SPSS evidence 14](assets/spss/14-multiplicative-decomposition.jpg)

![Original SPSS evidence 15](assets/spss/15-model-comparison.jpg)

![Original SPSS evidence 16](assets/spss/16-decomposition-output.jpg)

[الدليل التفصيلي لجميع الخطوات، وضبط الإعدادات، وحفظ المخرجات ومعالجة المشكلات](docs/SPSS-guide.md)

## 05 | مقارنة النماذج القديمة والموسعة

RMSE على ثمانية أرباع من نقطة الأصل نفسها (الأقل أفضل). الأرقام الأصلية من التقرير والعرض النهائي.

| Forecasting method | Residential | Commercial | Agricultural |
|---|---:|---:|---:|
| Naive | 3.8648 | 1.9101 | 1.2841 |
| Seasonal Naive | 3.8302 | 1.8917 | 1.2184 |
| Recursive MA(4) | 3.8462 | 1.8569 | 1.2240 |
| Linear time trend | 10.2330 | 7.2894 | 1.7850 |
| Native SPSS Expert Modeler | 4.1340 | 2.7126 | 1.7701 |
| Native Holt-Winters Additive | 4.8515 | 3.4206 | 1.7631 |
| Native Holt-Winters Multiplicative | 5.0787 | 2.4640 | 1.7547 |
| Expanded comparison leader | **2.541828** | **1.744493** | **1.218033** |

**Expert Modeler:** اختار ARIMA(1,1,0) للسكني، وSARIMA(0,2,0)(0,0,1)₄ للتجاري، وHolt للزراعي. لم تضمن إحصاءات الملاءمة المرتفعة داخل التدريب تفوقًا خارجه. كانت قيم Ljung–Box للنماذج التسعة الأصلية أعلى من 0.05؛ لا يعني ذلك إثبات استقلال البواقي أو التفوق التنبؤي.

## 06 | النماذج النهائية والنتائج

| القطاع | النموذج | RMSE | MAE | MAPE |
|---|---|---:|---:|---:|
| سكني | Lag Seasonal Trend | 2.541828 | 1.622732 | 1.7834% |
| تجاري | Lag Seasonal Trend | 1.744493 | 0.990880 | 1.1542% |
| زراعي | Log Time | 1.218033 | 1.080167 | 1.1066% |

![مقارنة الخطأ مع النموذج المرجعي](assets/selected-vs-naive.svg)

انخفض RMSE مقابل Naive بنحو 34.2% للسكني، و8.7% للتجاري، و5.1% للزراعي. أما الفرق بين Log Time وSeasonal Naive للزراعي فهو نحو 0.0306% فقط؛ لا يثبت تفوقًا عمليًا. وفي التحليل التكميلي للمؤشر العام، تصدر Naive (RMSE = 1.956825).

## 07 | التوقعات والتفسير الإداري

| القطاع | 2025Q1 | 2026Q4 |
|---|---:|---:|
| سكني | 94.966 | 109.849 |
| تجاري | 88.303 | 98.747 |
| زراعي | 96.969 | 96.806 |

هذه توقعات تاريخية المنشأ من نهاية 2024 وليست تحديثًا للسوق في 2026. معاملات التأخر بعد إعادة التقدير للسكني والتجاري أكبر من الواحد، لذا تُقرأ المسارات بحذر كسيناريوهات مرجعية ولا تعد حدود ثقة. فترة اختبار واحدة أُعيد استخدامها، وتبقى بعض البواقي مرتبطة، ولم تُعاير فترات تنبؤ للنماذج النهائية.

## 08 | الملفات والأدلة

- [بيانات المؤشرات](python/quarterly_data.csv) · [كود المقارنة](python/reproduce_advanced_models.py) · [التحقق من النماذج المختارة](python/verify_selected_models.py).
- [جداول المقارنة المساندة](python/model_comparison.csv) · [تنبؤات الاختبار](python/forecast_values_test.csv) · [أوامر SPSS](spss/syntax/).
- [دليل SPSS المصور على GitHub](docs/SPSS-guide.md).
- [ملف الدليل الأصلي PDF والمرفقات](https://drive.google.com/file/d/1t7yk2eH35LhH3hYvR4YjMj_iqoPtpH_W/view?usp=drivesdk) (بحسب صلاحية الوصول).
- [سجل التحقق وحدود إعادة الإنتاج](docs/selected-model-verification.md).

**صاحب العرض المهني: طلال بن إبراهيم السلطان.** دراسة تطبيقية مشتركة في أصلها؛ حفظت حقوق التأليف في الوثائق الأصلية. لا تُنشر الأرقام الجامعية أو النسخ الكاملة ذات المعرفات الشخصية هنا. الرسومان المتجهان أعيد إنشاؤهما من البيانات والنتائج، ولقطات SPSS مستخرجة من الدليل الأصلي.
