"""Модуль для обработки вакансий и загрузки данных в БД."""

from typing import Any

from src.database import Database
from src.file_manager import JsonFileManager
from src.hh_api import HHAPI


class VacancyService:
    """Сервис для загрузки работодателей и вакансий."""

    def __init__(
        self,
        api: HHAPI,
        database: Database,
        file_manager: JsonFileManager,
    ) -> None:
        """Инициализирует сервис."""
        self.api = api
        self.database = database
        self.file_manager = file_manager

    def load_data(
        self,
        employer_names: list[str],
        vacancies_limit: int,
    ) -> None:
        """Загружает компании и вакансии с hh.ru в PostgreSQL."""
        self.database.clear_tables()

        raw_data: list[dict[str, Any]] = []

        for employer_name in employer_names:
            print(f"Ищу компанию: {employer_name}")

            employer = self.api.get_employer_by_name(employer_name)

            if employer is None:
                print(f"Компания не найдена: {employer_name}")
                continue

            employer_db_id = self.database.insert_employer(employer)
            vacancies = self.api.get_vacancies_by_employer(
                employer_id=employer["employer_id"],
                limit=vacancies_limit,
            )

            print(
                f"Компания {employer['name']} добавлена. "
                f"Найдено вакансий: {len(vacancies)}"
            )

            raw_data.append(
                {
                    "employer": employer,
                    "vacancies": vacancies,
                }
            )

            for vacancy in vacancies:
                prepared_vacancy = self._prepare_vacancy(vacancy, employer_db_id)
                self.database.insert_vacancy(prepared_vacancy)

        self.file_manager.save_json(raw_data)

    def _prepare_vacancy(
        self,
        vacancy: dict[str, Any],
        employer_db_id: int,
    ) -> dict[str, Any]:
        """Подготавливает вакансию к записи в БД."""
        salary = vacancy.get("salary") or {}
        snippet = vacancy.get("snippet") or {}

        salary_from = salary.get("from")
        salary_to = salary.get("to")
        salary_avg = self._calculate_salary_avg(salary_from, salary_to)

        return {
            "vacancy_id": vacancy.get("id"),
            "employer_id": employer_db_id,
            "name": vacancy.get("name"),
            "salary_from": salary_from,
            "salary_to": salary_to,
            "salary_avg": salary_avg,
            "currency": salary.get("currency"),
            "url": vacancy.get("alternate_url"),
            "requirement": snippet.get("requirement"),
            "responsibility": snippet.get("responsibility"),
        }

    @staticmethod
    def _calculate_salary_avg(
        salary_from: int | None,
        salary_to: int | None,
    ) -> int | None:
        """Рассчитывает среднее значение зарплаты."""
        if salary_from and salary_to:
            return int((salary_from + salary_to) / 2)

        if salary_from:
            return salary_from

        if salary_to:
            return salary_to

        return None
