# UK Rail SQL Playground (DEPI Round 5)

عرض تفاعلي محلي لمشروع تذاكر القطارات (يناير - أبريل 2024).
الموقع بيشتغل بدون إنترنت بعد أول تثبيت.

## التشغيل

```
pip install -r requirements.txt
streamlit run app.py
```

أول تشغيل بيبني الـ warehouse (DuckDB) من `railway_clean.csv`، بنفس أسماء الجداول
ونفس تقسيمة الـ star schema اللي في SQL Server.

## اللغة

الشاشة إنجليزي أولاً: أسماء المحطات، العناوين، أسماء الـ KPI وعناوين الرسومات إنجليزي،
وتحت كل واحد منهم سطر عربي قصير بخط أصغر. شرح كل رسمة (السؤال، الـ pivot، الاستنتاج،
ليه نوع الرسمة دي) إنجليزي العناوين وعربي الشرح، وكل لغة في سطر لوحدها.


## v4 (الشكل النهائي)

- حركة خفيفة: أرقام بتعد، رسومات بتظهر، قطر صغير في الهيرو، وقاطرة بتتحرك على خط المحطات.
- تخطيط للموبايل: القائمة بتتقفل لوحدها، والخطوط والأزرار بقت مناسبة للمس.
- نفس اللغة: إنجليزي الأول وسطر عربي تحت كل عنوان ورقم ورسمة.
- كل الأنيميشن CSS محلي، مفيش إنترنت مطلوب، وبيتوقف لو الجهاز طالب reduced motion.

## v5 (الحركة)

- كل بلوك بيدخل لوحده بتأخير صغير (staggered)، والمحطة بتزحف من ناحية المشي.
- الرسومات بتترسم من الشمال لليمين، والأرقام بتعد، والكروت بتلمع عند اللمس.
- خلفية الصفحة فيها تدرج بيتحرك ببطء، والقطار شغال على خط المحطات.
- كله CSS محلي، وبيتوقف تلقائيًا لو الجهاز طالب reduced motion.

## v6 (logos)

نسختين من نفس المشروع:

- `uk-rail-sql-playground-v6-online.zip`: فيها لوجوهات الأدوات الحقيقية (Python, SQL Server, Excel, Power BI, Tableau) جوه `assets/logos/`، فبتشتغل حتى لو النت قطع.
- `uk-rail-sql-playground-v6-offline.zip`: نفس الكود بدون مجلد اللوجوهات، فبيرسم علامات بسيطة بنفسه.

الموقع بيقرأ المجلد لو موجود، ومش محتاج أي إعداد. اللوجوهات من Wikimedia Commons ومستخدمة للعرض التعليمي فقط.

## المحطات

0 Start · 1 Data · 2 Tools · 3 Problems · 4 Handling · 5 Results · 6 Close

محطة الأدوات فيها 5 اختيارات: Python، SQL Server (Pipeline + Playground شغّال)،
Excel، Power BI، Tableau. التلاتة الأخيرة صفحات عرض من برّه الموقع.

## الملفات

- `app.py` — الموقع: المحطات، الرسومات، الـ playground، كل النصوص.
- `presets.py` — 13 سؤال جاهز، وكل واحد معاه السؤال والـ pivot والاستنتاج وليه نوع الرسمة دي.
- `load_data.py` — التنضيف وبناء الـ warehouse.
- `pipeline/` — سكربتات T-SQL الأصلية (staging، cleaning، star schema، analytics).
- `assets/` — صور القطار، محلية، مفيش hotlink.
- `railway_clean.csv` — الداتا النضيفة.

## ملاحظات

- الأرقام من ملف تدريبي بنفس شكل تذاكر القطار، مش أرقام National Rail الرسمية.
- مفيش رقم مربوط بعاصفة بعينها.
- لو عايز تغيّر أي نص، كله في `app.py` (المحطات) و`presets.py` (شرح الرسومات).

## Running it, and putting it online

Locally, from this folder:

```
pip install -r requirements.txt
streamlit run app.py
```

For a permanent public link (GitHub itself cannot run a Streamlit app, it only
stores the code):

1. Open https://share.streamlit.io and sign in with the same GitHub account.
2. New app -> pick the repository `yhmdy4115-ops/uk-rail-sql-playground`,
   branch `master`, main file `app.py`.
3. Deploy. Streamlit gives you a `*.streamlit.app` address that stays up.

## الصور والتراخيص
كل صور المحطات من ويكيميديا كومنز وأوبنفيرز بتراخيص حرة، والأسماء والتراخيص
مكتوبة في `assets/PHOTO_CREDITS.txt` وفي قسم مطوي في آخر صفحة Close.
