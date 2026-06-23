"""
Модуль для генерации тестовых данных по инвентаризации ПО.
Использует библиотеку Faker для создания реалистичных данных.
"""

import json
import random
from faker import Faker

fake = Faker('ru_RU')

# Базовый набор ПО для генерации
SOFTWARE_POOL = [
    "openssl", "python3", "bash", "nginx", "apache2",
    "vim", "git", "docker", "kubernetes", "jenkins",
    "ansible", "terraform", "postgresql", "mysql", "redis",
    "elasticsearch", "kibana", "logstash", "prometheus", "grafana",
    "nodejs", "npm", "yarn", "typescript", "react",
    "angular", "vue", "django", "flask", "fastapi"
]

# Эталонный набор обязательного ПО
MANDATORY = frozenset(["openssl", "python3", "bash"])


def generate_servers_data(num_servers=1000):
    """
    Генерирует данные о ПО на серверах.

    Args:
        num_servers (int): Количество серверов для генерации

    Returns:
        dict: Словарь вида {server_name: [list_of_packages]}
    """
    servers = {}

    for i in range(1, num_servers + 1):
        # Генерируем имя сервера
        server_name = f"server_{i}_{fake.word().lower()}"

        # Каждый сервер имеет от 3 до 12 пакетов
        num_packages = random.randint(3, 12)

        # Берем случайные пакеты из общего пула
        packages = random.sample(SOFTWARE_POOL, min(num_packages, len(SOFTWARE_POOL)))

        # Добавляем обязательные пакеты с вероятностью 80%
        for mandatory_pkg in MANDATORY:
            if random.random() < 0.8 and mandatory_pkg not in packages:
                packages.append(mandatory_pkg)

        # Перемешиваем для реалистичности
        random.shuffle(packages)

        servers[server_name] = packages

    return servers


def generate_and_save_data(filename="data.json", num_servers=1000):
    """
    Генерирует данные и сохраняет их в JSON файл.

    Args:
        filename (str): Имя файла для сохранения
        num_servers (int): Количество серверов
    """
    data = generate_servers_data(num_servers)

    with open(filename, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

    print(f"Сгенерировано {num_servers} записей и сохранено в {filename}")


if __name__ == "__main__":
    # Пример генерации данных
    generate_and_save_data("data.json", 1000)

    # Промпт для нейросети (документация)
    print("\nПромпт для генерации данных с помощью нейросети:")
    print("""
    ПРОМПТ:
    "Сгенерируй данные по инвентаризации ПО в корпоративной сети.
    Создай словарь, где ключи - имена серверов (server_1, server_2, ...),
    а значения - списки установленного ПО.
    Используй следующие пакеты: openssl, python3, bash, nginx, apache2, 
    vim, git, docker, kubernetes, jenkins, ansible, terraform, postgresql, 
    mysql, redis, elasticsearch, kibana, logstash, prometheus, grafana.
    Сделай 1000 записей с разными комбинациями ПО.
    Обязательные пакеты: openssl, python3, bash (должны быть на большинстве серверов)."

    Использованный ИИ: deepseek
    Параметры доступа: API ключ не требуется для генерации примера
    """)