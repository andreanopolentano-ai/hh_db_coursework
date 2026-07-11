"""Модуль для работы с данными в БД."""

from typing import Any

import psycopg2

from src.config import DBConfig, get_connection_params


class DBManager:
    """Класс для выполнения SQL-запросов к базе данных."""

    def __init__(self, config: DBConfig) -> None:
        """Инициализирует менеджер базы данных."""
        self.config = config

    def _execute_query(
        self,
        query: str,
        params: tuple[Any, ...] | None = None,
    ) -> list[tuple]:
        """Выполняет SQL-запрос и возвращает результат."""
        connection_params = get_connection_params()

        with psycopg2.connect(**connection_params) as connection:
            with connection.cursor() as cursor:
                cursor.execute(query, params or ())
                return cursor.fetchall()

    def get_companies_and_vacancies_count(self) -> list[tuple[str, int]]:
        """Получает список компаний и количество вакансий у каждой."""
        query = """
            SELECT
                e.name,
                COUNT(v.id) AS vacancies_count
            FROM employers e
            LEFT JOIN vacancies v ON e.id = v.employer_id
            GROUP BY e.id, e.name
            ORDER BY vacancies_count DESC;
        """

        return self._execute_query(query)

    def get_all_vacancies(self) -> list[tuple]:
        """Получает все вакансии с компанией, зарплатой и ссылкой."""
        query = """
            SELECT
                e.name AS company_name,
                v.name AS vacancy_name,
                v.salary_from,
                v.salary_to,
                v.salary_avg,
                v.currency,
                v.url
            FROM vacancies v
            JOIN employers e ON v.employer_id = e.id
            ORDER BY e.name, v.salary_avg DESC NULLS LAST;
        """

        return self._execute_query(query)

    def get_avg_salary(self) -> float:
        """Получает среднюю зарплату по вакансиям."""
        query = """
            SELECT ROUND(AVG(salary_avg))
            FROM vacancies
            WHERE salary_avg IS NOT NULL;
        """

        result = self._execute_query(query)

        if not result or result[0][0] is None:
            return 0.0

        return float(result[0][0])

    def get_vacancies_with_higher_salary(self) -> list[tuple]:
        """Получает вакансии с зарплатой выше средней."""
        query = """
            SELECT
                e.name AS company_name,
                v.name AS vacancy_name,
                v.salary_avg,
                v.currency,
                v.url
            FROM vacancies v
            JOIN employers e ON v.employer_id = e.id
            WHERE v.salary_avg > (
                SELECT AVG(salary_avg)
                FROM vacancies
                WHERE salary_avg IS NOT NULL
            )
            ORDER BY v.salary_avg DESC;
        """

        return self._execute_query(query)

    def get_vacancies_with_keyword(self, keyword: str) -> list[tuple]:
        """Получает вакансии, в названии которых есть ключевое слово."""
        query = """
            SELECT
                e.name AS company_name,
                v.name AS vacancy_name,
                v.salary_avg,
                v.currency,
                v.url
            FROM vacancies v
            JOIN employers e ON v.employer_id = e.id
            WHERE LOWER(v.name) LIKE LOWER(%s)
            ORDER BY v.salary_avg DESC NULLS LAST;
        """

        return self._execute_query(query, (f"%{keyword}%",))
