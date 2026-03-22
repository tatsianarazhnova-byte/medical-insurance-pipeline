-- ср выплаты по регионам
SELECT 
    region,
    ROUND(AVG(charges)::NUMERIC, 2) AS avg_charges,
    COUNT(*) AS total_patients
FROM staging.insurance
GROUP BY region
ORDER BY avg_charges DESC;

-- разница в выплатах у не/курящих 
SELECT 
    smoker,
    COUNT(*) AS total,
    ROUND(AVG(charges)::NUMERIC, 2) AS avg_charges,
    ROUND(MAX(charges)::NUMERIC, 2) AS max_charges,
    ROUND(MIN(charges)::NUMERIC, 2) AS min_charges
FROM staging.insurance
GROUP BY smoker
ORDER BY avg_charges DESC;

--выплаты по возрастам (разница)
SELECT 
    CASE
        WHEN age BETWEEN 18 AND 25 THEN '18-25'
        WHEN age BETWEEN 26 AND 35 THEN '26-35'
        WHEN age BETWEEN 36 AND 45 THEN '36-45'
        WHEN age BETWEEN 46 AND 55 THEN '46-55'
        ELSE '55+'
    END AS age_group,
    COUNT(*) AS total,
    ROUND(AVG(charges)::NUMERIC, 2) AS avg_charges
FROM staging.insurance
GROUP BY age_group
ORDER BY avg_charges DESC;

--10 топ страх случаев
SELECT 
    age,
    sex,
    bmi,
    smoker,
    region,
    charges
FROM staging.insurance
ORDER BY charges DESC
LIMIT 10;

--влияние BMI на выплаты
SELECT 
    CASE
        WHEN bmi < 18.5 THEN 'Недовес'
        WHEN bmi BETWEEN 18.5 AND 24.9 THEN 'Норма'
        WHEN bmi BETWEEN 25 AND 29.9 THEN 'Лишний вес'
        ELSE 'Ожирение'
    END AS bmi_category,
    COUNT(*) AS total,
    ROUND(AVG(charges)::NUMERIC, 2) AS avg_charges,
    ROUND(AVG(bmi)::NUMERIC, 2) AS avg_bmi
FROM staging.insurance
GROUP BY bmi_category
ORDER BY avg_charges DESC;

--процент курильщиков по регионам
SELECT 
    region,
    COUNT(*) AS total,
    SUM(CASE WHEN smoker THEN 1 ELSE 0 END) AS smokers,
    ROUND(
        SUM(CASE WHEN smoker THEN 1 ELSE 0 END) * 100.0 / COUNT(*), 2
    ) AS smoker_pct
FROM staging.insurance
GROUP BY region
ORDER BY smoker_pct DESC;

-- выплаты по полу и статусу курения
SELECT 
    sex,
    smoker,
    COUNT(*) AS total,
    ROUND(AVG(charges)::NUMERIC, 2) AS avg_charges
FROM staging.insurance
GROUP BY sex, smoker
ORDER BY avg_charges DESC;

-- влияние количества детей на выплаты
SELECT 
    children,
    COUNT(*) AS total,
    ROUND(AVG(charges)::NUMERIC, 2) AS avg_charges
FROM staging.insurance
GROUP BY children
ORDER BY children;

--Фрод детекция(подозрительные выплаты)
SELECT 
    fraud_reason,
    ROUND(charges::NUMERIC, 2) AS charges
FROM mart.fraud_flags
ORDER BY charges DESC
LIMIT 20;

-- сводная статистика по всему
SELECT 
    COUNT(*) AS total_patients,
    ROUND(AVG(charges)::NUMERIC, 2) AS avg_charges,
    ROUND(MAX(charges)::NUMERIC, 2) AS max_charges,
    ROUND(MIN(charges)::NUMERIC, 2) AS min_charges,
    ROUND(AVG(bmi)::NUMERIC, 2) AS avg_bmi,
    SUM(CASE WHEN smoker THEN 1 ELSE 0 END) AS total_smokers,
    ROUND(
        SUM(CASE WHEN smoker THEN 1 ELSE 0 END) * 100.0 / COUNT(*), 2
    ) AS smoker_pct
FROM staging.insurance;

