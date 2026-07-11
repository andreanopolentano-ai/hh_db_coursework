"""Настройки проекта и чтение переменных окружения."""

import os
from dataclasses import dataclass

from dotenv import load_dotenv

load_dotenv()


@dataclass(frozen=True)
class DBConfig:
    """Конфигурация подключения к PostgreSQL."""

    db_name: str
    user: str
    password: str
    host: str
    port: int


def get_db_config() -> DBConfig:
    """Возвращает настройки подключения к базе данных из .env."""
    return DBConfig(
        db_name=os.getenv("DB_NAME", "hh_db_coursework"),
        user=os.getenv("DB_USER", "postgres"),
        password=os.getenv("DB_PASSWORD", ""),
        host=os.getenv("DB_HOST", "localhost"),
        port=int(os.getenv("DB_PORT", "5432")),
    )


def get_connection_params(db_name: str | None = None) -> dict:
    """Возвращает параметры подключения к PostgreSQL."""
    config = get_db_config()

    return {
        "dbname": db_name or config.db_name,
        "user": config.user,
        "password": config.password,
        "host": config.host,
        "port": config.port,
    }
