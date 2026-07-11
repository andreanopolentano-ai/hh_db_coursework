"""Модуль для создания БД, таблиц и загрузки данных."""

from typing import Any

import psycopg2
from psycopg2 import sql
from psycopg2.extensions import ISOLATION_LEVEL_AUTOCOMMIT

from src.config import DBConfig, get_connection_params


class Database:
    """Класс для создания базы данных, таблиц и вставки данных."""

    def __init__(self, config: DBConfig) -> None:
        """Инициализирует объект базы данных."""
        self.config = config

    def create_database(self) -> None:
        """Создает базу данных, если она еще не существует."""
        params = get_connection_params(db_name="postgres")

        connection = psycopg2.connect(**params)
        connection.autocommit = True

        try:
            with connection.cursor() as cursor:
                cursor.execute(
                    "SELECT 1 FROM pg_database WHERE datname = %s",
                    (self.config.db_name,),
                )

                exists = cursor.fetchone()

                if not exists:
                    cursor.execute(
                        sql.SQL("CREATE DATABASE {}").format(
                            sql.Identifier(self.config.db_name)
                        )
                    )
        finally:
            connection.close()


    def create_tables(self) -> None:
        """Создает таблицы employers и vacancies."""
        params = get_connection_params()

        with psycopg2.connect(**params) as connection:
            with connection.cursor() as cursor:
                cursor.execute(
                    """
                    CREATE TABLE IF NOT EXISTS employers (
                        id SERIAL PRIMARY KEY,
                        employer_id VARCHAR(50) UNIQUE NOT NULL,
                        name VARCHAR(255) NOT NULL,
                        url TEXT,
                        open_vacancies INTEGER DEFAULT 0
                    );
                    """
                )

                cursor.execute(
                    """
                    CREATE TABLE IF NOT EXISTS vacancies (
                        id SERIAL PRIMARY KEY,
                        vacancy_id VARCHAR(50) UNIQUE NOT NULL,
                        employer_id INTEGER NOT NULL REFERENCES employers(id)
                            ON DELETE CASCADE,
                        name VARCHAR(255) NOT NULL,
                        salary_from INTEGER,
                        salary_to INTEGER,
                        salary_avg INTEGER,
                        currency VARCHAR(20),
                        url TEXT,
                        requirement TEXT,
                        responsibility TEXT
                    );
                    """
                )

    def clear_tables(self) -> None:
        """Очищает таблицы перед новой загрузкой данных."""
        params = get_connection_params()

        with psycopg2.connect(**params) as connection:
            with connection.cursor() as cursor:
                cursor.execute(
                    """
                    TRUNCATE TABLE vacancies, employers
                    RESTART IDENTITY CASCADE;
                    """
                )

    def insert_employer(self, employer: dict[str, Any]) -> int:
        """Добавляет работодателя в БД и возвращает внутренний ID."""
        params = get_connection_params()

        with psycopg2.connect(**params) as connection:
            with connection.cursor() as cursor:
                cursor.execute(
                    """
                    INSERT INTO employers (
                        employer_id,
                        name,
                        url,
                        open_vacancies
                    )
                    VALUES (%s, %s, %s, %s)
                    ON CONFLICT (employer_id)
                    DO UPDATE SET
                        name = EXCLUDED.name,
                        url = EXCLUDED.url,
                        open_vacancies = EXCLUDED.open_vacancies
                    RETURNING id;
                    """,
                    (
                        employer["employer_id"],
                        employer["name"],
                        employer["url"],
                        employer["open_vacancies"],
                    ),
                )

                employer_db_id = cursor.fetchone()[0]

        return employer_db_id

    def insert_vacancy(self, vacancy: dict[str, Any]) -> None:
        """Добавляет вакансию в БД."""
        params = get_connection_params()

        with psycopg2.connect(**params) as connection:
            with connection.cursor() as cursor:
                cursor.execute(
                    """
                    INSERT INTO vacancies (
                        vacancy_id,
                        employer_id,
                        name,
                        salary_from,
                        salary_to,
                        salary_avg,
                        currency,
                        url,
                        requirement,
                        responsibility
                    )
                    VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
                    ON CONFLICT (vacancy_id) DO NOTHING;
                    """,
                    (
                        vacancy["vacancy_id"],
                        vacancy["employer_id"],
                        vacancy["name"],
                        vacancy["salary_from"],
                        vacancy["salary_to"],
                        vacancy["salary_avg"],
                        vacancy["currency"],
                        vacancy["url"],
                        vacancy["requirement"],
                        vacancy["responsibility"],
                    ),
                )
