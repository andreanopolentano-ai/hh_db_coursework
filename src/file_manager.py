"""Модуль для работы с файлами."""

import json
from pathlib import Path
from typing import Any


class JsonFileManager:
    """Класс для сохранения и чтения JSON-файлов."""

    def __init__(self, file_path: str) -> None:
        """Инициализирует путь к файлу."""
        self.file_path = Path(file_path)

    def save_json(self, data: list[dict[str, Any]]) -> None:
        """Сохраняет данные в JSON-файл."""
        self.file_path.parent.mkdir(parents=True, exist_ok=True)

        with self.file_path.open("w", encoding="utf-8") as file:
            json.dump(data, file, ensure_ascii=False, indent=4)

    def read_json(self) -> list[dict[str, Any]]:
        """Читает данные из JSON-файла."""
        if not self.file_path.exists():
            return []

        with self.file_path.open("r", encoding="utf-8") as file:
            return json.load(file)
