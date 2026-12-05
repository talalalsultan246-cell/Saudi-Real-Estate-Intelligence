# دليل SPSS المصور | خطوات التنفيذ والتحقق

إعادة عرض منظمة لمحتوى دليل المشروع الأصلي ذي 15 صفحة، مع جميع الصور الأصلية الـ16 المستخرجة منه. البرنامج IBM SPSS Statistics 26. [العودة للمشروع](../README.md) · [الدليل الأصلي PDF على Drive](https://drive.google.com/file/d/1t7yk2eH35LhH3hYvR4YjMj_iqoPtpH_W/view?usp=drivesdk).

## 1. البيانات وإعداد التواريخ

File > Open > Data: افتح نسخة SAV المصححة، وتحقق من 44 سجلًا، والمؤشرات Residential وCommercial وAgricultural. عرّف التواريخ عبر Data > Define Dates: البداية 2014Q1 والدورية 4. التصنيف Train = 36 وHold-out = 8، بما في ذلك 2024Q2.

![Original SPSS evidence 1](../assets/spss/01-data-editor.jpg)

![Original SPSS evidence 2](../assets/spss/02-define-dates.jpg)

## 2. التحليل الاستكشافي والانحدار

اعرض Sequence Charts، وافحص ACF وPACF للمستويات والفروق الأولى (الفحص الاستكشافي الموثق شمل السلسلة الكاملة وليس التدريب وحده). الارتباط لا يثبت الاستقرارية أو الموسمية. استخدم الانحدار الخطي على t<=36؛ R²: 0.619، 0.813، 0.921؛ Durbin-Watson: 0.071، 0.084، 1.527. لا تخلط جودة الملاءمة بالدقة خارج التدريب.

## 3. Expert Modeler وHolt-Winters Additive

Analyze > Forecasting > Create Traditional Models؛ انقل المؤشرات الثلاثة إلى Dependent Variables. استخدم Expert Modeler للنماذج التلقائية، أو Method = Exponential Smoothing، ثم Criteria > Winters Additive، دورية 4، Transformation = None.

![Original SPSS evidence 3](../assets/spss/03-time-series-modeler.jpg)

![Original SPSS evidence 4](../assets/spss/04-winters-additive-criteria.jpg)

استخدم Paste لمراجعة أوامر التنفيذ. اضبط DATE قبل USE/PREDICT، ثم احفظ Predicted وLCL/UCL والبواقي. مثال مبني على الدليل:
```spss
DATASET ACTIVATE DataSet1.
DATE Y 2014 Q 1.
USE 1 THRU 36.
PREDICT THRU END.
TSMODEL
 /MODELSUMMARY PRINT=[MODELFIT]
 /MODELSTATISTICS DISPLAY=YES MODELFIT=[SRSQUARE RSQUARE RMSE MAE MAPE NORMBIC]
 /MODELDETAILS PRINT=[PARAMETERS FORECASTS RESIDACF RESIDPACF]
 /SERIESPLOT OBSERVED FORECAST FIT FORECASTCI FITCI
 /SAVE PREDICTED(HWA_Pred) LCL(HWA_LCL) UCL(HWA_UCL) NRESIDUAL(HWA_Resid)
 /MODEL DEPENDENT=Residential Commercial Agricultural PREFIX='HWA'
 /EXSMOOTH TYPE=WINTERSADDITIVE TRANSFORM=NONE.
```
المثال أعيد كتابته من الدليل ولم يُعد تشغيله في هذه الجلسة.

![Original SPSS evidence 5](../assets/spss/05-native-syntax.jpg)

اقرأ Model Statistics ومعاملات النموذج وLjung–Box، ثم جدول Forecast وتأكد من ثمانية أرباع. حدود التنبؤ هنا تخص النموذج الأصلي ولا تنقل إلى نموذج آخر.

![Original SPSS evidence 6](../assets/spss/06-additive-model-statistics.jpg)

![Original SPSS evidence 7](../assets/spss/07-additive-forecast-table.jpg)

![Original SPSS evidence 8](../assets/spss/08-native-forecast-chart.jpg)

## 4. Holt-Winters Multiplicative

كرر الإعدادات مع PREFIX='HWM' وTYPE=WINTERSMULTIPLICATIVE. افحص Model Description، Model Statistics ومعاملات Alpha/Gamma/Delta والبواقي والتوقعات. غياب معنوية Delta وحده ليس اختبارًا رسميًا للموسمية.

![Original SPSS evidence 9](../assets/spss/09-multiplicative-model.jpg)

![Original SPSS evidence 10](../assets/spss/10-multiplicative-parameters.jpg)

![Original SPSS evidence 11](../assets/spss/11-multiplicative-forecast.jpg)

## 5. Classical Seasonal Decomposition

Analyze > Forecasting > Seasonal Decomposition؛ حدد القطاعات الثلاثة واختر Additive أو Multiplicative، دورية 4 ومتوسط متحرك ممركز. في Syntax استخدم USE 1 THRU 36 وTSET NEWVAR=ALL وSEASON VARIABLES=Residential Commercial Agricultural /MODEL=ADDITIVE أو MULTIPLICATIVE /MA=CENTERED /PERIOD=4.

![Original SPSS evidence 12](../assets/spss/12-decomposition-dialog.jpg)

![Original SPSS evidence 13](../assets/spss/13-additive-decomposition.jpg)

![Original SPSS evidence 14](../assets/spss/14-multiplicative-decomposition.jpg)

العوامل الجمعية بنقاط المؤشر، والضربية حول 100% في SPSS. افحص Original Series وSeasonal Factor وSeasonally Adjusted Series وTrend-Cycle وIrregular Component. التفكيك تشخيص وصفي، وليس نموذجًا تنبؤيًا مصنفًا دون قاعدة استقراء محددة.

## 6. التحقق من المخرجات

![Original SPSS evidence 15](../assets/spss/15-model-comparison.jpg)

![Original SPSS evidence 16](../assets/spss/16-decomposition-output.jpg)

| القطاع | Additive RMSE | Multiplicative RMSE |
|---|---:|---:|
| Residential | 4.8515 | 5.0787 |
| Commercial | 3.4206 | 2.4640 |
| Agricultural | 1.7631 | 1.7547 |

احسب الأخطاء من Actual ناقص Forecast خلال ثمانية أرباع، RMSE = الجذر التربيعي لمتوسط مربع الخطأ، MAE = متوسط مطلق الخطأ، MAPE = متوسط نسبة مطلق الخطأ × 100. لا تستخدم RMSE المطبوع للتدريب في ترتيب التنبؤ.

## 7. حفظ الملفات وإعادة التشغيل

احفظ SPV من Output Viewer > File > Save As، وSPS لكل نموذج، ونسخة SAV تضم القيم المتوقعة والبواقي ومكونات التفكيك. احتفظ بالأرشيف الأصلي. الدليل الأصلي يوثق أيضًا حزمة تنفيذ مساندة بملفات 00–08: فحص البيانات، ACF/PACF، الانحدار، Expert Modeler، Winters Additive/Multiplicative، Decomposition Additive/Multiplicative. تلك الحزمة الكاملة ليست ضمن المرفق النهائي الحالي. المسار في ملف التشغيل الرئيسي يتطلب تعديل CD ثم Run > All.

## 8. فحوص التشغيل والمشكلات

- 44 صفًا أصليًا؛ 36 للتقدير و8 للاختبار.
- ثلاثة نماذج لكل تشغيل موسمي؛ ثمانية توقعات لكل قطاع.
- خلو Output من أخطاء التنفيذ الحمراء.
- Season Length <= 1: نفذ DATE قبل USE/PREDICT وتحقق من الدورية.
- عدم فتح SAV: تحقق من CD ومسار الملف.
- تضارب أسماء Save: افتح نسخة نظيفة من البيانات، لا تعِد استخدام المتغيرات المشتقة.
- النماذج النهائية Lag Seasonal Trend وLog Time حُسبت في Python، وليست مخرجات SPSS أصلية.

هذه الصفحة تقدم الخطوات الأصلية والصور؛ لا تدعي أن جميع نماذج المشروع أعيد تشغيلها في هذا المستودع.