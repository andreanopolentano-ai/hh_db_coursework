"""Модуль для работы с API hh.ru."""

import time
from typing import Any

import requests

from src.constants import HH_API_BASE_URL


class HHAPI:
    """Класс для получения данных о работодателях и вакансиях с hh.ru."""

    def __init__(self) -> None:
        """Инициализирует HTTP-сессию."""
        self.session = requests.Session()
        self.session.headers.update(
            {
                "User-Agent": "hh-db-coursework/1.0",
            }
        )

    def _get_json(self, endpoint: str, params: dict | None = None) -> dict[str, Any]:
        """Выполняет GET-запрос к API hh.ru и возвращает JSON."""
        url = f"{HH_API_BASE_URL}{endpoint}"
        response = self.session.get(url, params=params, timeout=20)
        response.raise_for_status()
        return response.json()

    def get_employer_by_name(self, employer_name: str) -> dict[str, Any] | None:
        """Находит работодателя по названию компании."""
        data = self._get_json(
            "/employers",
            params={
                "text": employer_name,
                "per_page": 1,
            },
        )

        items = data.get("items", [])

        if not items:
            return None

        employer = items[0]

        return {
            "employer_id": employer.get("id"),
            "name": employer.get("name"),
            "url": employer.get("alternate_url"),
            "open_vacancies": employer.get("open_vacancies", 0),
        }

    def get_vacancies_by_employer(
        self,
        employer_id: str,
        limit: int = 20,
    ) -> list[dict[str, Any]]:
        """Получает вакансии работодателя по его ID."""
        vacancies: list[dict[str, Any]] = []
        page = 0

        while len(vacancies) < limit:
            data = self._get_json(
                "/vacancies",
                params={
                    "employer_id": employer_id,
                    "per_page": min(limit, 100),
                    "page": page,
                    "only_with_salary": "true",
                },
            )

            items = data.get("items", [])
            vacancies.extend(items)

            pages_count = data.get("pages", 0)

            if page >= pages_count - 1:
                break

            page += 1
            time.sleep(0.2)

        return vacancies[:limit]
