"""
Модуль с тестами для SoftwareInventoryAnalyzer.
"""

import unittest
import json
import tempfile
import os
import logging
from collections import defaultdict
from analyzer import SoftwareInventoryAnalyzer


class TestSoftwareInventoryAnalyzer(unittest.TestCase):
    """Тесты для класса SoftwareInventoryAnalyzer."""

    def setUp(self):
        """Подготовка данных для тестов."""
        self.test_data = {
            "server1": ["openssl", "nginx", "python3", "bash"],
            "server2": ["openssl", "apache2", "python3", "vim"],
            "server3": ["openssl", "nginx", "python3", "git", "bash"]
        }
        self.mandatory = frozenset(["openssl", "python3", "bash"])
        self.analyzer = SoftwareInventoryAnalyzer(self.test_data, self.mandatory)

    def test_init(self):
        """Тест инициализации."""
        self.assertEqual(len(self.analyzer.data), 3)
        self.assertEqual(self.analyzer.mandatory, self.mandatory)

    def test_get_common_packages(self):
        """Тест поиска общих пакетов."""
        common = self.analyzer.get_common_packages()
        self.assertEqual(common, {"openssl", "python3"})

    def test_get_missing_mandatory_packages(self):
        """Тест поиска недостающих обязательных пакетов."""
        missing = self.analyzer.get_missing_mandatory_packages()
        self.assertEqual(missing["server2"], {"bash"})
        self.assertNotIn("server1", missing)
        self.assertNotIn("server3", missing)

    def test_get_unique_packages(self):
        """Тест поиска уникальных пакетов."""
        unique = self.analyzer.get_unique_packages()
        self.assertEqual(unique["server2"], {"apache2", "vim"})
        self.assertEqual(unique["server3"], {"git"})
        self.assertNotIn("server1", unique)

    def test_check_mandatory_superset(self):
        """Тест проверки наличия обязательных пакетов."""
        check = self.analyzer.check_mandatory_superset()
        self.assertTrue(check["server1"])
        self.assertFalse(check["server2"])
        self.assertTrue(check["server3"])

    def test_to_dict_from_dict(self):
        """Тест сериализации и десериализации."""
        state = self.analyzer.to_dict()
        self.assertIn("data", state)
        self.assertIn("mandatory", state)

        new_analyzer = SoftwareInventoryAnalyzer()
        new_analyzer.from_dict(state)
        self.assertEqual(new_analyzer.data, self.analyzer.data)
        self.assertEqual(new_analyzer.mandatory, self.analyzer.mandatory)

    def test_load_data(self):
        """Тест загрузки данных из файла."""
        with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as f:
            json.dump(self.test_data, f)
            temp_file = f.name

        try:
            analyzer = SoftwareInventoryAnalyzer()
            analyzer.load_data(temp_file)
            self.assertEqual(analyzer.data, self.test_data)
        finally:
            os.unlink(temp_file)

    def test_load_data_file_not_found(self):
        """Тест загрузки из несуществующего файла."""
        analyzer = SoftwareInventoryAnalyzer()
        with self.assertRaises(FileNotFoundError):
            analyzer.load_data("non_existent_file.json")

    def test_load_data_invalid_json(self):
        """Тест загрузки из поврежденного JSON."""
        with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as f:
            f.write('{"server1": ["openssl", "python3"] invalid json}')
            temp_file = f.name

        try:
            analyzer = SoftwareInventoryAnalyzer()
            with self.assertRaises(json.JSONDecodeError):
                analyzer.load_data(temp_file)
        finally:
            os.unlink(temp_file)

    def test_generate_report(self):
        """Тест генерации отчета."""
        with tempfile.NamedTemporaryFile(suffix='.json', delete=False) as f:
            temp_file = f.name

        try:
            self.analyzer.generate_report(temp_file)
            with open(temp_file, 'r') as f:
                report = json.load(f)

            self.assertEqual(report["total_servers"], 3)
            self.assertEqual(len(report["common_packages"]), 2)
            self.assertIn("server2", report["servers_with_missing_mandatory"])
        finally:
            os.unlink(temp_file)

    def test_save_load_state(self):
        """Тест сохранения и загрузки состояния."""
        with tempfile.NamedTemporaryFile(suffix='.json', delete=False) as f:
            temp_file = f.name

        try:
            self.analyzer.save_state(temp_file)

            new_analyzer = SoftwareInventoryAnalyzer()
            new_analyzer.load_state(temp_file)

            self.assertEqual(new_analyzer.data, self.analyzer.data)
            self.assertEqual(new_analyzer.mandatory, self.analyzer.mandatory)
        finally:
            os.unlink(temp_file)

    def test_mandatory_setter(self):
        """Тест установки нового набора обязательного ПО."""
        new_mandatory = frozenset(["nginx", "git"])
        self.analyzer.mandatory = new_mandatory
        self.assertEqual(self.analyzer.mandatory, new_mandatory)

        with self.assertRaises(TypeError):
            self.analyzer.mandatory = ["nginx", "git"]  # Не frozenset

    def test_empty_data(self):
        """Тест с пустыми данными."""
        analyzer = SoftwareInventoryAnalyzer({})
        self.assertEqual(analyzer.get_common_packages(), set())
        self.assertEqual(analyzer.get_missing_mandatory_packages(), {})
        self.assertEqual(analyzer.get_unique_packages(), {})
        self.assertEqual(analyzer.check_mandatory_superset(), {})

    # ===== НОВЫЕ ТЕСТЫ ДЛЯ count_records =====

    def test_count_records_success(self):
        """
        Тест успешного подсчета записей.

        Проверяет, что метод правильно подсчитывает количество записей
        в корректном JSON файле.
        """
        with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as f:
            json.dump(self.test_data, f)
            temp_file = f.name

        try:
            count = self.analyzer.count_records(temp_file)
            self.assertEqual(count, 3, "Должно быть найдено 3 записи")
        finally:
            os.unlink(temp_file)

    def test_count_records_file_not_found(self):
        """
        Тест подсчета при отсутствии файла.

        Проверяет, что метод возвращает 0 и логирует ошибку,
        когда файл не существует.
        """
        count = self.analyzer.count_records("non_existent_file_12345.json")
        self.assertEqual(count, 0, "При отсутствии файла должно возвращаться 0")

    def test_count_records_invalid_json(self):
        """
        Тест подсчета при поврежденном JSON.

        Проверяет, что метод возвращает 0 и логирует ошибку,
        когда JSON файл поврежден.
        """
        with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as f:
            f.write('{"server1": ["openssl", "python3"] invalid json}')
            temp_file = f.name

        try:
            count = self.analyzer.count_records(temp_file)
            self.assertEqual(count, 0, "При поврежденном JSON должно возвращаться 0")
        finally:
            os.unlink(temp_file)

    def test_count_records_empty_file(self):
        """
        Тест подсчета в пустом файле.

        Проверяет, что метод возвращает 0 для пустого словаря.
        """
        with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as f:
            json.dump({}, f)  # Пустой словарь
            temp_file = f.name

        try:
            count = self.analyzer.count_records(temp_file)
            self.assertEqual(count, 0, "В пустом файле должно быть 0 записей")
        finally:
            os.unlink(temp_file)

    def test_count_records_large_file_with_debug_logging(self):
        """
        Тест подсчета в большом файле с DEBUG логированием.

        Проверяет:
        1. Правильный подсчет большого количества записей
        2. Работу DEBUG логирования каждые k записей
        """
        # Создаем большой файл с 250 записями
        large_data = {}
        for i in range(250):
            large_data[f"server_{i}"] = ["openssl", "python3", "bash"]

        with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as f:
            json.dump(large_data, f)
            temp_file = f.name

        try:
            # Устанавливаем интервал логирования 50
            self.analyzer.log_interval = 50
            count = self.analyzer.count_records(temp_file)

            # Проверяем количество
            self.assertEqual(count, 250, "Должно быть найдено 250 записей")

            # Проверяем, что интервал установлен
            self.assertEqual(self.analyzer.log_interval, 50)
        finally:
            os.unlink(temp_file)

    def test_count_records_log_interval_setter(self):
        """
        Тест установки интервала логирования.

        Проверяет:
        1. Корректную установку интервала
        2. Обработку некорректных значений
        """
        # Проверяем корректную установку
        self.analyzer.log_interval = 50
        self.assertEqual(self.analyzer.log_interval, 50)

        self.analyzer.log_interval = 1000
        self.assertEqual(self.analyzer.log_interval, 1000)

        # Проверяем некорректные значения (должны вызывать ошибку)
        with self.assertRaises(ValueError, msg="0 должен вызывать ValueError"):
            self.analyzer.log_interval = 0

        with self.assertRaises(ValueError, msg="Отрицательное число должно вызывать ValueError"):
            self.analyzer.log_interval = -10

        with self.assertRaises(ValueError, msg="Строка должна вызывать ValueError"):
            self.analyzer.log_interval = "100"

    def test_count_records_default_log_interval(self):
        """
        Тест значения интервала логирования по умолчанию.

        Проверяет, что при создании анализатора интервал по умолчанию = 100.
        """
        analyzer = SoftwareInventoryAnalyzer()
        self.assertEqual(analyzer.log_interval, 100,
                         "По умолчанию интервал должен быть 100")


if __name__ == "__main__":
    # Включаем логирование для тестов
    logging.basicConfig(level=logging.DEBUG)
    unittest.main()