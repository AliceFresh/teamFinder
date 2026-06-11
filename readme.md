# TeamFinder - поиск команды

## Описание
Платформа для поиска команды и участия в уже активных проектах.

Выполнен 2 варинт (навыки пользователей и фильтрация)

## Функциональность
- Регистрация и вход по email/паролю
- Создание, редактирование и завершение проектов
- Присоединение к проектам
- Управление навыками пользователя (добавление/удаление)
- Фильтрация пользователей по навыкам
- Личный кабинет с аватаром и контактами

## Запуск проекта

### 1. Создать виртуальное окружение
```bash
python -m venv venv
venv\Scripts\activate
```

### 2. Установить зависимости
```bash
pip install -r requirements.txt
```

### 3. Настроить переменные окружения
Скопировать `.env_example` в `.env` и указать:
```env
TASK_VERSION=2
POSTGRES_DB=team_finder
POSTGRES_USER=postgres
POSTGRES_PASSWORD=postgres
POSTGRES_HOST=localhost
POSTGRES_PORT=5432
```

### 4. Запустить PostgreSQL
```bash
docker-compose up -d
```

### 5. Выполнить миграции
```bash
python manage.py migrate
```

### 6. Создать суперпользователя
```bash
python manage.py createsuperuser
```

### 7. Загрузить тестовые данные
```bash
python test.py
```

### 8. Запустить сервер
```bash
python manage.py runserver
```

## Тестовые пользователи
- admin@test.ru / admin123
- ivan@test.ru / test123
- maria@test.ru / test123
- alex@test.ru / test123

## Админ-панель
http://127.0.0.1:8000/admin

## Автор
BoevaPI