"""
Модуль с классом SoftwareInventoryAnalyzer для анализа ПО на серверах.
"""

import json
import logging
from collections import defaultdict, Counter
from typing import Dict, Set, Generator, Optional

# Настройка логирования
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('app.log', encoding='utf-8'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)


class SoftwareInventoryAnalyzer:
    """
    Класс для анализа инвентаризации ПО на серверах.

    Attributes:
        _data (dict): Словарь с данными о ПО на серверах
        _mandatory (frozenset): Эталонный набор обязательного ПО
        _log_interval (int): Интервал логирования для подсчета записей
    """

    def __init__(self, data: Optional[Dict] = None, mandatory: Optional[frozenset] = None):
        """
        Инициализация анализатора.

        Args:
            data: Словарь с данными о ПО
            mandatory: Набор обязательного ПО
        """
        self._data = data or {}
        self._mandatory = mandatory or frozenset(["openssl", "python3", "bash"])
        self._log_interval = 100  # По умолчанию логируем каждые 100 записей
        logger.info(f"Инициализирован анализатор с {len(self._data)} серверами")

    @property
    def mandatory(self) -> frozenset:
        """Возвращает набор обязательного ПО."""
        return self._mandatory

    @mandatory.setter
    def mandatory(self, value: frozenset):
        """
        Устанавливает новый набор обязательного ПО.

        Args:
            value: Новый набор обязательного ПО
        """
        if not isinstance(value, frozenset):
            raise TypeError("mandatory должен быть frozenset")
        self._mandatory = value
        logger.debug(f"Обновлен набор обязательного ПО: {value}")

    @property
    def data(self) -> Dict:
        """Возвращает данные о ПО на серверах."""
        return self._data

    @property
    def log_interval(self) -> int:
        """
        Возвращает интервал логирования (количество записей).

        Returns:
            int: Интервал логирования
        """
        return self._log_interval

    @log_interval.setter
    def log_interval(self, value: int) -> None:
        """
        Устанавливает интервал логирования.

        Args:
            value: Интервал в количестве записей

        Raises:
            ValueError: Если значение не является положительным целым числом
        """
        # Проверяем, что значение - целое положительное число
        if not isinstance(value, int):
            raise ValueError("Интервал логирования должен быть целым числом")
        if value <= 0:
            raise ValueError("Интервал логирования должен быть положительным числом")

        self._log_interval = value
        logger.debug(f"Установлен интервал логирования: {value}")

    def read_data_from_file(self, filename: str) -> Generator:
        """
        Читает данные из JSON файла с использованием генератора.

        Args:
            filename: Путь к файлу с данными

        Yields:
            tuple: (server_name, packages) - имя сервера и список пакетов

        Raises:
            FileNotFoundError: Если файл не найден
            json.JSONDecodeError: Если файл содержит некорректный JSON
        """
        try:
            with open(filename, 'r', encoding='utf-8') as f:
                data = json.load(f)

            if not isinstance(data, dict):
                raise ValueError("Данные должны быть словарем")

            for server, packages in data.items():
                if not isinstance(packages, list):
                    logger.warning(f"Некорректные данные для сервера {server}")
                    continue
                yield server, packages

        except FileNotFoundError:
            logger.error(f"Файл {filename} не найден")
            raise
        except json.JSONDecodeError as e:
            logger.error(f"Ошибка парсинга JSON в файле {filename}: {e}")
            raise

    def count_records(self, filename: str) -> int:
        """
        Подсчитывает количество записей в файле без загрузки всего файла в память.

        Использует тот же генератор, что и основной анализ (read_data_from_file),
        что обеспечивает единообразный подход к чтению данных.

        Args:
            filename: Путь к файлу с данными

        Returns:
            int: Количество записей в файле, или 0 если файл не существует или поврежден

        Examples:
            >>> analyzer = SoftwareInventoryAnalyzer()
            >>> analyzer.log_interval = 50  # Логировать каждые 50 записей
            >>> count = analyzer.count_records("data.json")
            >>> print(f"Найдено {count} записей")
        """
        logger.info(f"Начат подсчёт записей в файле {filename}")
        count = 0

        try:
            # Используем тот же генератор, что и для загрузки данных
            for server, packages in self.read_data_from_file(filename):
                count += 1

                # Логируем каждые k записей (k = log_interval)
                if count % self._log_interval == 0:
                    logger.debug(f"Обработано {count} записей...")

            logger.info(f"Подсчёт завершён. Всего записей: {count}")
            return count

        except FileNotFoundError:
            logger.error(f"Файл {filename} не найден. Возвращаем 0")
            return 0
        except json.JSONDecodeError as e:
            logger.error(f"Ошибка парсинга JSON в файле {filename}: {e}. Возвращаем 0")
            return 0
        except Exception as e:
            logger.error(f"Неизвестная ошибка при подсчете записей: {e}. Возвращаем 0")
            return 0

    def load_data(self, filename: str) -> None:
        """
        Загружает данные из файла.

        Args:
            filename: Путь к файлу с данными
        """
        self._data = {}
        for server, packages in self.read_data_from_file(filename):
            self._data[server] = packages
        logger.info(f"Загружено {len(self._data)} серверов из {filename}")

    def get_common_packages(self) -> Set[str]:
        """
        Находит ПО, установленное на всех серверах.

        Returns:
            Set[str]: Множество общих пакетов
        """
        if not self._data:
            logger.warning("Нет данных для анализа")
            return set()

        common = None
        for packages in self._data.values():
            pkg_set = set(packages)
            if common is None:
                common = pkg_set
            else:
                common &= pkg_set

        result = common or set()
        logger.info(f"Найдено {len(result)} общих пакетов")
        return result

    def get_missing_mandatory_packages(self) -> Dict[str, Set[str]]:
        """
        Находит недостающие обязательные пакеты для каждого сервера.

        Returns:
            Dict[str, Set[str]]: Словарь {сервер: {недостающие_пакеты}}
        """
        result = {}

        for server, packages in self._data.items():
            pkg_set = set(packages)
            missing = self._mandatory - pkg_set
            if missing:
                result[server] = missing

        logger.info(f"Найдено {len(result)} серверов с недостающими пакетами")
        return result

    def get_unique_packages(self) -> Dict[str, Set[str]]:
        """
        Находит пакеты, уникальные для каждого сервера.

        Returns:
            Dict[str, Set[str]]: Словарь {сервер: {уникальные_пакеты}}
        """
        pkg_counter = Counter()
        for packages in self._data.values():
            pkg_counter.update(set(packages))

        unique_pkgs = {pkg for pkg, count in pkg_counter.items() if count == 1}

        result = defaultdict(set)
        for server, packages in self._data.items():
            pkg_set = set(packages)
            server_unique = pkg_set & unique_pkgs
            if server_unique:
                result[server] = server_unique

        logger.info(f"Найдено {len(unique_pkgs)} уникальных пакетов")
        return dict(result)

    def check_mandatory_superset(self) -> Dict[str, bool]:
        """
        Проверяет, является ли множество пакетов сервера надмножеством mandatory.

        Returns:
            Dict[str, bool]: Словарь {сервер: True/False}
        """
        result = {}

        for server, packages in self._data.items():
            pkg_set = set(packages)
            is_superset = self._mandatory.issubset(pkg_set)
            result[server] = is_superset

        missing_servers = [s for s, ok in result.items() if not ok]
        if missing_servers:
            logger.warning(f"На {len(missing_servers)} серверах не хватает обязательных пакетов")

        return result

    def generate_report(self, filename: str = "report.json") -> None:
        """
        Генерирует аналитический отчет и сохраняет в JSON файл.

        Args:
            filename: Имя файла для сохранения отчета
        """
        report = {
            "total_servers": len(self._data),
            "mandatory_packages": list(self._mandatory),
            "common_packages": list(self.get_common_packages()),
            "servers_with_missing_mandatory": {
                server: list(missing)
                for server, missing in self.get_missing_mandatory_packages().items()
            },
            "unique_packages": {
                server: list(packages)
                for server, packages in self.get_unique_packages().items()
            },
            "mandatory_check": self.check_mandatory_superset()
        }

        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(report, f, ensure_ascii=False, indent=2)

        logger.info(f"Отчет сохранен в {filename}")
        print(f"\nОтчет сохранен в {filename}")

    def to_dict(self) -> Dict:
        """
        Сериализует полное состояние объекта в словарь.

        Returns:
            Dict: Словарь с состоянием объекта
        """
        return {
            "data": self._data,
            "mandatory": list(self._mandatory),
            "log_interval": self._log_interval
        }

    def from_dict(self, state: Dict) -> None:
        """
        Восстанавливает состояние объекта из словаря.

        Args:
            state: Словарь с состоянием объекта
        """
        self._data = state.get("data", {})
        self._mandatory = frozenset(state.get("mandatory", []))
        self._log_interval = state.get("log_interval", 100)
        logger.info(f"Восстановлено состояние с {len(self._data)} серверами")

    def save_state(self, filename: str) -> None:
        """
        Сохраняет полное состояние объекта в JSON файл.

        Args:
            filename: Имя файла для сохранения
        """
        state = self.to_dict()
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(state, f, ensure_ascii=False, indent=2)
        logger.info(f"Состояние сохранено в {filename}")

    def load_state(self, filename: str) -> None:
        """
        Загружает состояние объекта из JSON файла.

        Args:
            filename: Имя файла для загрузки

        Raises:
            FileNotFoundError: Если файл не найден
            json.JSONDecodeError: Если файл содержит некорректный JSON
        """
        try:
            with open(filename, 'r', encoding='utf-8') as f:
                state = json.load(f)
            self.from_dict(state)
            logger.info(f"Состояние загружено из {filename}")
        except FileNotFoundError:
            logger.error(f"Файл {filename} не найден")
            raise
        except json.JSONDecodeError as e:
            logger.error(f"Ошибка парсинга JSON: {e}")
            raise