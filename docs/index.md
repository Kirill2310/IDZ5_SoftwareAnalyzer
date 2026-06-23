# Software Inventory Analyzer

## О проекте
Анализатор инвентаризации ПО в корпоративной сети.

## Задачи проекта
1. **Генерация данных** - создание тестовых данных о ПО на серверах
2. **Анализ данных** - поиск общих, уникальных и недостающих пакетов
3. **Отчетность** - генерация отчетов в JSON формате
4. **Сериализация** - сохранение и загрузка состояния

## Быстрый старт

```python
from analyzer import SoftwareInventoryAnalyzer

# Создаем анализатор
analyzer = SoftwareInventoryAnalyzer()

# Загружаем данные
analyzer.load_data("data.json")

# Находим общие пакеты
common = analyzer.get_common_packages()
print(f"Общие пакеты: {common}")

# Генерируем отчет
analyzer.generate_report("report.json")