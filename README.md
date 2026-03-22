# Medical Insurance Analytics Pipeline

ETL пайплайн для аналитики медицинского страхования на основе реальных данных.
Проект демонстрирует полный цикл работы с данными: от сырого CSV до интерактивного дашборда.

## Архитектура

CSV (Kaggle) → Python ETL → PostgreSQL → Streamlit Dashboard

### Три слоя базы данных (Medallion Architecture)
- **Raw** — сырые данные как есть из источника
- **Staging** — очищенные данные с правильными типами
- **Mart** — агрегированные витрины для аналитики

## Стек технологий

- **База данных:** PostgreSQL
- **ETL:** Python, pandas, SQLAlchemy
- **Дашборд:** Streamlit, matplotlib, seaborn
- **Контроль версий:** Git

## Структура проекта
```
medical-insurance-pipeline/
├── data/
│   └── raw/
│       └── insurance.csv
├── sql/
│   └── analytics.sql
├── etl/
│   └── etl.py
├── dashboard/
│   └── app.py
├── requirements.txt
└── README.md
```

## Датасет

US Health Insurance Dataset с Kaggle — 1337 пациентов.
Колонки: возраст, пол, BMI, количество детей, курение, регион, сумма страховой выплаты.

## Что делает ETL

1. **Extract** — читает CSV файл
2. **Transform** — удаляет дубли, приводит типы, добавляет возрастные группы, детектирует фрод
3. **Load** — записывает в PostgreSQL по трём слоям

## Ключевые находки

- Курильщики платят в **4 раза больше** некурильщиков
- Регион Southeast имеет **наибольшие** средние выплаты
- Обнаружено **81 подозрительный случай** (выплата превышает среднее в 3 раза)
- BMI сильно коррелирует с размером страховых выплат

## Как запустить

1. Клонировать репозиторий
2. Установить зависимости
```
pip install -r requirements.txt
```
3. Создать базу данных `insurance_pipeline` в PostgreSQL
4. Запустить ETL
```
cd etl
python3 etl.py
```
5. Запустить дашборд
```
cd dashboard
python3 -m streamlit run app.py
```


