"""Точка входа в проект."""

from src.config import get_db_config
from src.constants import EMPLOYER_NAMES, VACANCIES_PER_EMPLOYER
from src.database import Database
from src.db_manager import DBManager
from src.file_manager import JsonFileManager
from src.hh_api import HHAPI
from src.vacancy_service import VacancyService


def format_salary(
    salary_from: int | None,
    salary_to: int | None,
    salary_avg: int | None,
    currency: str | None,
) -> str:
    """Форматирует зарплату для вывода пользователю."""
    if salary_from and salary_to:
        return f"от {salary_from} до {salary_to} {currency}"

    if salary_from:
        return f"от {salary_from} {currency}"

    if salary_to:
        return f"до {salary_to} {currency}"

    if salary_avg:
        return f"{salary_avg} {currency}"

    return "зарплата не указана"


def print_companies_count(rows: list[tuple[str, int]]) -> None:
    """Выводит компании и количество вакансий."""
    if not rows:
        print("Данных пока нет. Сначала загрузите данные.")
        return

    for company_name, vacancies_count in rows:
        print(f"{company_name}: {vacancies_count} вакансий")


def print_all_vacancies(rows: list[tuple]) -> None:
    """Выводит список всех вакансий."""
    if not rows:
        print("Вакансии не найдены.")
        return

    for row in rows:
        company_name, vacancy_name, salary_from, salary_to, salary_avg, currency, url = row
        salary = format_salary(salary_from, salary_to, salary_avg, currency)

        print(f"Компания: {company_name}")
        print(f"Вакансия: {vacancy_name}")
        print(f"Зарплата: {salary}")
        print(f"Ссылка: {url}")
        print("-" * 80)


def print_avg_salary(avg_salary: float) -> None:
    """Выводит среднюю зарплату."""
    if avg_salary == 0:
        print("Среднюю зарплату рассчитать невозможно.")
        return

    print(f"Средняя зарплата по вакансиям: {avg_salary:.0f}")


def print_short_vacancies(rows: list[tuple]) -> None:
    """Выводит краткий список вакансий."""
    if not rows:
        print("Вакансии не найдены.")
        return

    for company_name, vacancy_name, salary_avg, currency, url in rows:
        salary = f"{salary_avg} {currency}" if salary_avg else "зарплата не указана"

        print(f"{company_name} — {vacancy_name}")
        print(f"Зарплата: {salary}")
        print(f"Ссылка: {url}")
        print("-" * 80)


def prepare_database() -> tuple[Database, DBManager]:
    """Создает БД, таблицы и возвращает объекты для работы."""
    config = get_db_config()

    database = Database(config)
    database.create_database()
    database.create_tables()

    db_manager = DBManager(config)

    return database, db_manager


def load_data(database: Database) -> None:
    """Загружает данные с hh.ru в БД."""
    api = HHAPI()
    file_manager = JsonFileManager("data/hh_raw_data.json")
    service = VacancyService(api, database, file_manager)

    service.load_data(
        employer_names=EMPLOYER_NAMES,
        vacancies_limit=VACANCIES_PER_EMPLOYER,
    )

    print("Данные успешно загружены в PostgreSQL.")


def user_interaction() -> None:
    """Запускает пользовательское меню."""
    database, db_manager = prepare_database()

    while True:
        print()
        print("Проект по БД: компании и вакансии hh.ru")
        print("1 — Загрузить данные с hh.ru в БД")
        print("2 — Показать компании и количество вакансий")
        print("3 — Показать все вакансии")
        print("4 — Показать среднюю зарплату")
        print("5 — Показать вакансии с зарплатой выше средней")
        print("6 — Найти вакансии по ключевому слову")
        print("0 — Выход")

        user_choice = input("Выберите действие: ").strip()

        if user_choice == "1":
            load_data(database)

        elif user_choice == "2":
            rows = db_manager.get_companies_and_vacancies_count()
            print_companies_count(rows)

        elif user_choice == "3":
            rows = db_manager.get_all_vacancies()
            print_all_vacancies(rows)

        elif user_choice == "4":
            avg_salary = db_manager.get_avg_salary()
            print_avg_salary(avg_salary)

        elif user_choice == "5":
            rows = db_manager.get_vacancies_with_higher_salary()
            print_short_vacancies(rows)

        elif user_choice == "6":
            keyword = input("Введите ключевое слово: ").strip()
            rows = db_manager.get_vacancies_with_keyword(keyword)
            print_short_vacancies(rows)

        elif user_choice == "0":
            print("Работа программы завершена.")
            break

        else:
            print("Некорректный пункт меню. Попробуйте снова.")


if __name__ == "__main__":
    user_interaction()

