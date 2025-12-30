FROM bitnami/python:3.12

# Установка рабочей директории
WORKDIR /src

# Копирование зависимостей и их установка
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Копирование остальных файлов
COPY . .

# Команда для запуска приложения
CMD ["python", "./src/sql_parsing_api.py"]