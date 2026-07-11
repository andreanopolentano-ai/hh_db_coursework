# Курсовая работа по PostgreSQL и hh.ru API

Проект получает данные о работодателях и вакансиях с hh.ru, создает таблицы в PostgreSQL и загружает данные в БД.

## Используемые технологии

- Python
- PostgreSQL
- psycopg2
- requests
- python-dotenv
- hh.ru API

## Возможности

- Автоматическое создание базы данных.
- Автоматическое создание таблиц.
- Получение данных о 10 работодателях.
- Получение вакансий работодателей через API hh.ru.
- Загрузка данных в PostgreSQL.
- Работа с данными через класс DBManager.

## Методы DBManager

- `get_companies_and_vacancies_count()` — компании и количество вакансий.
- `get_all_vacancies()` — все вакансии с компанией, зарплатой и ссылкой.
- `get_avg_salary()` — средняя зарплата.
- `get_vacancies_with_higher_salary()` — вакансии с зарплатой выше средней.
- `get_vacancies_with_keyword()` — поиск вакансий по ключевому слову.

## Настройка

Создайте файл `.env` по примеру `.env.sample`:

```env
DB_NAME=hh_db_coursework
DB_USER=postgres
DB_PASSWORD=your_password
DB_HOST=localhost
DB_PORT=5432
