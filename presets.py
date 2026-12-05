# Ready-made questions: each runs on the star schema (DuckDB dialect).
PRESETS = [
    {
        "label": "الإيراد حسب فئة التذكرة",
        "chart": "bar",
        "sql": """SELECT
    tp.ticket_class,
    COUNT(*)              AS tickets,
    SUM(f.price)          AS revenue
FROM fact_journeys f
JOIN dim_ticket_payment tp ON tp.ticket_payment_key = f.ticket_payment_key
GROUP BY tp.ticket_class
ORDER BY revenue DESC;""",
        "explain": {
            "q": "الإيراد بييجي منين؟ فئة التذكرة الأولى ولا الستاندرد؟",
            "pivot": "fact_journeys مربوطة بـ dim_ticket_payment، وتجميع SUM(price) و COUNT(*) حسب ticket_class.",
            "insight": "First Class هي 9.7% بس من التذاكر (3,058 من 31,653) لكنها جايبة 20.1% من الإيراد (£149,399 من £741,921). التذكرة الغالية أقل في العدد لكن وزنها في الإيراد ضعف وزنها في العدد.",
            "why": "Bar chart لأننا بنقارن فئتين بس، والمقارنة بين طول عمودين أسرع حاجة للعين. اللون البرتقالي على الأعلى إيراد.",
        },
    },
    {
        "label": "أعلى 10 خطوط في الإيراد",
        "chart": "barh",
        "y": "revenue",
        "sql": """SELECT
    dep.station_name || ' -> ' || arr.station_name AS route,
    SUM(f.price) AS revenue,
    COUNT(*)     AS journeys
FROM fact_journeys f
JOIN dim_station dep ON dep.station_key = f.departure_station_key
JOIN dim_station arr ON arr.station_key = f.arrival_station_key
GROUP BY route
ORDER BY revenue DESC
LIMIT 10;""",
        "explain": {
            "q": "أنهي خطوط (محطة قيام لمحطة وصول) بتجيب أكبر إيراد؟",
            "pivot": "fact_journeys مربوطة بـ dim_station مرتين (مرة للقيام ومرة للوصول)، وتجميع SUM(price) حسب الخط، ترتيب تنازلي وأول 10.",
            "insight": "Kings Cross -> York لوحده جايب £183,193 يعني 24.7% من إيراد الشركة كله من 3,922 رحلة. أعلى 5 خطوط كلها بتوصل أو تطلع من لندن.",
            "why": "Bar chart أفقي (horizontal) عشان أسماء الخطوط طويلة وتتقري مرتاحة على محور Y، والترتيب التنازلي يخلي الأهم فوق.",
        },
    },
    {
        "label": "حالة الرحلات (في المعاد / متأخرة / ملغاة)",
        "chart": "donut",
        "sql": """SELECT
    js.journey_status,
    COUNT(*) AS journeys,
    ROUND(100.0 * COUNT(*) / SUM(COUNT(*)) OVER (), 1) AS pct
FROM fact_journeys f
JOIN dim_journey_status js ON js.journey_status_key = f.journey_status_key
GROUP BY js.journey_status
ORDER BY journeys DESC;""",
        "explain": {
            "q": "الخدمة ماشية قد إيه كويس؟ نسبة الرحلات اللي في معادها مقابل المتأخرة والملغاة.",
            "pivot": "fact_journeys مربوطة بـ dim_journey_status، و COUNT(*) حسب journey_status مع نسبة مئوية من الإجمالي.",
            "insight": "86.8% من الرحلات في معادها (27,481)، 7.2% متأخرة (2,292)، و5.9% ملغاة (1,880). يعني مشكلة الشركة الأساسية مش الإلغاء، لكن جودة المعاد.",
            "why": "Donut لأن السؤال عن نسب من كل واحد (parts of a whole) بمجموع 100%. متستخدمش بار هنا لأن البار بيقارن قيم مستقلة مش حصص.",
        },
    },
    {
        "label": "أسباب التأخير مترتبة",
        "chart": "bar",
        "sql": """SELECT
    js.reason_for_delay,
    COUNT(*) AS delayed_journeys
FROM fact_journeys f
JOIN dim_journey_status js ON js.journey_status_key = f.journey_status_key
WHERE f.is_delayed = 1
GROUP BY js.reason_for_delay
ORDER BY delayed_journeys DESC;""",
        "explain": {
            "q": "الرحلات المتأخرة بتحصل ليه؟ أنهي سبب بيتكرر أكتر؟",
            "pivot": "fact_journeys متفلترة على is_delayed = 1، مربوطة بـ dim_journey_status، و COUNT(*) حسب reason_for_delay مترتبة تنازلي.",
            "insight": "Weather هو أكبر سبب (927 رحلة)، بعده Technical Issue (472) وSignal Failure (451) وStaffing (355) وTraffic (87). الجو سبب خارجي مش في إيد الشركة، لكن Technical وSignal وStaffing أسباب داخلية مجموعها 1,278 رحلة، يعني الجزء اللي الشركة تقدر تتحكم فيه أكبر من أي سبب لوحده.",
            "why": "Bar chart مترتب تنازلي عشان الترتيب نفسه يحكي القصة (الأكبر فوق/أول واحد)، وأعلى عمود متلون برتقاني عشان العين تروح له أول حاجة.",
        },
    },
    {
        "label": "الحوادث حسب السبب (متأخرة + ملغاة)",
        "chart": "bar",
        "y": "incidents",
        "keep_order": True,
        "sql": """SELECT
    s.reason_for_delay     AS reason,
    COUNT(*)               AS incidents,
    SUM(CASE WHEN f.is_cancelled = 1 THEN 1 ELSE 0 END) AS cancelled,
    SUM(CASE WHEN f.is_delayed   = 1 THEN 1 ELSE 0 END) AS delayed
FROM fact_journeys f
JOIN dim_journey_status s ON s.journey_status_key = f.journey_status_key
WHERE s.reason_for_delay <> 'None / No Delay'
GROUP BY 1
ORDER BY incidents DESC;""",
        "explain": {
            "q": "أنهي سبب بيعمل أكتر حوادث: تأخير أو إلغاء؟",
            "pivot": "نعدّ كل صف اتأخر أو اتلغى (1,880 ملغاة + 2,292 متأخرة) ونقسمهم على reason_for_delay، مرتّبين تنازلي.",
            "insight": "الطقس الأول بـ 1,372 حادثة، لكن الإشارات والطواقم والأعطال مع بعض = 2,486 حادثة، يعني 59.6% من كل الحوادث. الإشارات لوحدها 970، أعلى من أي سبب داخلي تاني.",
            "why": "Bar مترتب لأننا بنقارن 5 فئات والترتيب هو الرسالة، وأعلى عمود برتقاني.",
        },
    },
    {
        "label": "داخل إيدنا مقابل خارج إيدنا",
        "chart": "donut",
        "colors": {"داخل إيدنا": "#E88B1A", "خارج إيدنا": "#7FB3E8"},
        "sql": """SELECT
    CASE WHEN s.reason_for_delay IN ('Signal Failure','Staffing','Technical Issue')
         THEN 'داخل إيدنا' ELSE 'خارج إيدنا' END AS bucket,
    COUNT(*) AS incidents
FROM fact_journeys f
JOIN dim_journey_status s ON s.journey_status_key = f.journey_status_key
WHERE s.reason_for_delay <> 'None / No Delay'
GROUP BY 1
ORDER BY incidents DESC;""",
        "explain": {
            "q": "الحوادث اللي بتوقف القطر: كام واحدة منها كانت في إيد الشركة فعلاً؟",
            "pivot": "كل صف ليه سبب واحد في dim_journey_status، فبنقسم الخمس أسباب لمجموعتين: Signal Failure و Staffing و Technical Issue (داخل إيدنا) مقابل Weather و Traffic (خارج إيدنا)، ونعدّ الحوادث في كل مجموعة.",
            "insight": "2,486 حادثة من 4,172 (59.6%) سببها حاجة الشركة تقدر تتحكم فيها، و1,686 بس (40.4%) خارج إيدها. يعني أغلب اللي بيوقف القطر مش عاصفة، هو صيانة وإشارات وطواقم.",
            "why": "Donut لأنه جزء من كل واحد، والمقارنة بين نصين بس. البرتقالي على الحصة اللي بنقدر نتحرك فيها عشان العين تروحلها الأول.",
        },
    },
    {
        "label": "دقايق التأخير لكل سبب",
        "chart": "barh",
        "y": "delay_minutes",
        "sql": """SELECT
    s.reason_for_delay        AS reason,
    SUM(f.delay_minutes)      AS delay_minutes,
    COUNT(*)                  AS incidents
FROM fact_journeys f
JOIN dim_journey_status s ON s.journey_status_key = f.journey_status_key
WHERE s.reason_for_delay <> 'None / No Delay'
GROUP BY 1
ORDER BY delay_minutes DESC;""",
        "explain": {
            "q": "لما نحسب الوقت الضايع مش عدد الحوادث، الصورة بتتغير؟",
            "pivot": "نفس التقسيم، بس بنجمع delay_minutes بدل ما نعدّ الصفوف، ونرتب تنازلي.",
            "insight": "الطقس خارج إيدنا هو أكبر مستهلك للوقت (40,642 دقيقة من 96,753) رغم إنه 1,372 حادثة بس. الإشارات 23,367 دقيقة، الطواقم 18,169، والأعطال 11,761. الازدحام آخر حاجة بـ 2,814.",
            "why": "Bar أفقي لأن الأسماء طويلة والترتيب هو الرسالة: بنشوف مين الأول بسرعة، والبرتقالي على الأكبر.",
        },
    },
    {
        "label": "متوسط سعر التذكرة حسب أيام الحجز المسبق",
        "chart": "line",
        "sql": """SELECT
    f.lead_time_days,
    ROUND(AVG(f.price), 2) AS avg_price,
    COUNT(*)               AS tickets
FROM fact_journeys f
GROUP BY f.lead_time_days
HAVING COUNT(*) >= 30
ORDER BY f.lead_time_days;""",
        "explain": {
            "q": "الحجز بدري بيوفر قد إيه؟ علاقة سعر التذكرة بعدد الأيام قبل السفر.",
            "pivot": "تجميع AVG(price) و COUNT(*) من fact_journeys حسب lead_time_days (الفرق بالأيام بين تاريخ الشراء وتاريخ الرحلة)، مع استبعاد الأيام اللي فيها أقل من 30 تذكرة عشان المتوسط ميبقاش مضلل.",
            "insight": "اللي بيشتري يوم السفر نفسه بيدفع في المتوسط £30.70، واللي بيحجز قبلها بيوم أو أكتر بيدفع حوالي £16 لـ £19. يعني قرار الشراء في آخر يوم بيكلف الراكب تقريبا الضعف.",
            "why": "Line chart لأن المحور الأفقي متغير مستمر مترتب (عدد الأيام)، والخط بيبين الاتجاه والقفزة عند اليوم صفر أحسن من أعمدة منفصلة.",
        },
    },
    {
        "label": "الإيراد الشهري",
        "chart": "line",
        "sql": """SELECT
    d.month_year,
    SUM(f.price) AS revenue,
    COUNT(*)     AS journeys
FROM fact_journeys f
JOIN dim_date d ON d.date_key = f.journey_date_key
GROUP BY d.month_year
ORDER BY d.month_year;""",
        "explain": {
            "q": "الإيراد بيزيد ولا بيقل عبر شهور المشروع (يناير لأبريل 2024)؟",
            "pivot": "fact_journeys مربوطة بـ dim_date على journey_date_key، وتجميع SUM(price) حسب month_year مترتب زمنيا.",
            "insight": "يناير أعلى شهر (£199,618)، فبراير أقل شهر (£159,374، وده متوقع لأنه أقصر شهر)، ومارس وأبريل رجعوا فوق الـ £187 ألف. مفيش اتجاه نازل؛ البيزنس مستقر مع هبوط موسمي في فبراير.",
            "why": "Line chart لأنه بيبين التغير عبر الزمن (trend)، وده الاستخدام الطبيعي للخط: محور X زمني.",
        },
    },
    {
        "label": "الرحلات حسب ساعة اليوم",
        "chart": "bar",
        "keep_order": True,
        "sql": """SELECT
    HOUR(f.departure_time) AS departure_hour,
    COUNT(*) AS journeys
FROM fact_journeys f
GROUP BY departure_hour
ORDER BY departure_hour;""",
        "explain": {
            "q": "الركاب بيسافروا امتى في اليوم؟ أنهي ساعات فيها ضغط؟",
            "pivot": "استخراج الساعة من departure_time في fact_journeys وتجميع COUNT(*) حسب الساعة، مترتبة من أول اليوم لآخره.",
            "insight": "قمتين واضحتين: الساعة 6 الصبح (3,112 رحلة) ومن 5 لـ 6 العشية (2,888 و3,113). ده نمط المواصلات اليومية للشغل، يعني الضغط التشغيلي متركز في فترتين معروفتين.",
            "why": "Bar chart بمحور زمني مرتب (ساعات اليوم 0-23) لأن كل ساعة فئة منفصلة، والأعمدة بتخلي القمتين يظهروا فورا.",
        },
    },
    {
        "label": "الشراء أونلاين مقابل المحطة",
        "chart": "bar",
        "sql": """SELECT
    tp.purchase_type,
    COUNT(*)     AS tickets,
    SUM(f.price) AS revenue
FROM fact_journeys f
JOIN dim_ticket_payment tp ON tp.ticket_payment_key = f.ticket_payment_key
GROUP BY tp.purchase_type
ORDER BY revenue DESC;""",
        "explain": {
            "q": "الركاب بيشتروا تذاكرهم منين أكتر: أونلاين ولا من المحطة؟",
            "pivot": "fact_journeys مربوطة بـ dim_ticket_payment، وتجميع COUNT(*) و SUM(price) حسب purchase_type.",
            "insight": "الأونلاين متقدم في الاتنين: 18,521 تذكرة (58.5%) وإيراد £382,754 (51.6%). لكن الفجوة في الإيراد أصغر من الفجوة في العدد، يعني تذاكر المحطة متوسط سعرها أعلى (لأنها غالبا شراء يوم السفر الأغلى).",
            "why": "Bar chart بفئتين، نفس منطق مقارنة الفئات: أطول عمود يكسب، والعين بتقارن فورا.",
        },
    },
    {
        "label": "نسبة التأخير حسب الخط",
        "chart": "barh",
        "sql": """SELECT
    dep.station_name || ' -> ' || arr.station_name AS route,
    COUNT(*) AS journeys,
    ROUND(100.0 * SUM(f.is_delayed) / COUNT(*), 1) AS delay_pct
FROM fact_journeys f
JOIN dim_station dep ON dep.station_key = f.departure_station_key
JOIN dim_station arr ON arr.station_key = f.arrival_station_key
GROUP BY route
HAVING COUNT(*) >= 400
ORDER BY delay_pct DESC
LIMIT 10;""",
        "explain": {
            "q": "أنهي خطوط بتتأخر أكتر كنسبة من رحلاتها (مش كعدد)؟",
            "pivot": "fact_journeys مربوطة بـ dim_station مرتين، SUM(is_delayed)/COUNT(*) حسب الخط، مع شرط 400 رحلة على الأقل عشان النسبة تبقى معبرة، ترتيب تنازلي.",
            "insight": "Liverpool Lime Street -> London Euston نسبة التأخير فيه 71.1% من رحلاته، رقم استثنائي مقارنة بباقي الخطوط اللي كلها تحت 8%. ده خط محتاج تدخل عاجل، مش مشكلة عامة في الشبكة.",
            "why": "Bar chart أفقي مترتب تنازلي عشان أسماء الخطوط الطويلة، والخط المشكلة بيبان في الأول مباشرة.",
        },
    },
    {
        "label": "استخدام الـ Railcard",
        "chart": "bar",
        "y": "tickets",
        "sql": """SELECT
    tp.railcard,
    COUNT(*)     AS tickets,
    SUM(f.price) AS revenue
FROM fact_journeys f
JOIN dim_ticket_payment tp ON tp.ticket_payment_key = f.ticket_payment_key
GROUP BY tp.railcard
ORDER BY tickets DESC;""",
        "explain": {
            "q": "قد إيه من الركاب بيستخدموا كارت خصم (Railcard) وأنهي نوع؟",
            "pivot": "fact_journeys مربوطة بـ dim_ticket_payment، وتجميع COUNT(*) و SUM(price) حسب railcard (القيمة الفاضية اتوحدت لـ 'None' في التنضيف).",
            "insight": "ثلث الركاب تقريبا عندهم Railcard: Adult (4,846) وDisabled (3,089) وSenior (2,800)، يعني 10,735 تذكرة من 31,653 بخصومات. الباقي (20,918) بيدفع السعر الكامل.",
            "why": "Bar chart مترتب تنازلي لمقارنة 4 فئات، أسهل من دونات هنا لأن الفئات مش بتكمل بعض لـ 100% بشكل مهم، المهم ترتيبها.",
        },
    },
]
