"""
Главный модуль для запуска приложения.
"""

import logging
from data_generator import generate_and_save_data
from analyzer import SoftwareInventoryAnalyzer

# Настройка логирования
logging.basicConfig(
    level=logging.DEBUG,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


def main():
    """Основная функция приложения."""
    try:
        # 1. Генерируем тестовые данные
        print("ГЕНЕРАЦИЯ ТЕСТОВЫХ ДАННЫХ")
        generate_and_save_data("data.json", 1000)

        # 2. Создаем анализатор
        print("\n")
        print("АНАЛИЗ ДАННЫХ")
        analyzer = SoftwareInventoryAnalyzer()

        # 3. Загружаем данные
        analyzer.load_data("data.json")

        # 4. Выполняем анализ
        print("\n1. ПО, установленное на всех серверах:")
        common = analyzer.get_common_packages()
        print(f"   {common}")

        print("\n2. Недостающие обязательные пакеты:")
        missing = analyzer.get_missing_mandatory_packages()
        if missing:
            for server, packages in list(missing.items())[:5]:  # Показываем первые 5
                print(f"   {server}: {packages}")
            if len(missing) > 5:
                print(f"   ... и еще {len(missing) - 5} серверов")
        else:
            print("   Все серверы имеют все обязательные пакеты")

        print("\n3. Уникальные пакеты для каждого сервера:")
        unique = analyzer.get_unique_packages()
        if unique:
            for server, packages in list(unique.items())[:5]:  # Показываем первые 5
                print(f"   {server}: {packages}")
            if len(unique) > 5:
                print(f"   ... и еще {len(unique) - 5} серверов")
        else:
            print("   Нет уникальных пакетов")

        print("\n4. Проверка наличия обязательных пакетов:")
        check = analyzer.check_mandatory_superset()
        ok_count = sum(1 for v in check.values() if v)
        print(f"   Серверов с полным набором: {ok_count}/{len(check)}")

        # 5. Генерируем отчет
        analyzer.generate_report("report.json")

        # 6. Демонстрация сохранения состояния
        print("\n")
        print("СОХРАНЕНИЕ СОСТОЯНИЯ")
        analyzer.save_state("state.json")
        print("Состояние сохранено в state.json")

    except Exception as e:
        logger.error(f"Ошибка при выполнении программы: {e}")
        raise


if __name__ == "__main__":
    main()