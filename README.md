# Django-Stripe API 

Проект представляет собой интеграцию Django с платежной системой Stripe для обработки онлайн-платежей за товары.

## 🚀 Функциональность

- ✅ Модель товаров (Item) с полями: название, описание, цена
- ✅ API эндпоинты для работы с Stripe
- ✅ Stripe Checkout для обработки платежей
- ✅ HTML страницы товаров с кнопкой оплаты
- ✅ Страницы успешной оплаты и отмены
- ✅ Админ-панель Django для управления товарами
- ✅ Кастомная команда для заполнения тестовыми данными

## 📋 API Эндпоинты

### `GET /item/{id}/`
Возвращает HTML страницу с информацией о товаре и кнопкой "Buy"

**Пример:**
```
GET http://127.0.0.1:8000/item/1/
```

### `GET /buy/{id}/`
Создает Stripe Checkout Session и возвращает `session_id`

Пример:

```
GET http://127.0.0.1:8000/buy/1/
```

Ответ:
```
json
{
    "id": "cs_test_a1b2c3d4..."
}
```
## 🛠 Установка и запуск
### 1. Клонирование репозитория
```
git clone <https://github.com/karim-mir/Django-StripeAPI>
```
### 2. Установка зависимостей
```
poetry install
```
### 3. Настройка окружения
Создайте файл `.env` в корне проекта:

```
DEBUG=True
SECRET_KEY=your-django-secret-key
STRIPE_PUBLIC_KEY=pk_test_your_public_key
STRIPE_SECRET_KEY=sk_test_your_secret_key
```

## Настройки базы данных 

```
DB_ENGINE=django.db.backends.postgresql
DB_NAME=django_stripe_api
```
### 4. Миграции базы данных
```
python manage.py makemigrations
python manage.py migrate
```
### 5. Создание суперпользователя
```
python manage.py createsuperuser
```
### 6. Заполнение тестовыми данными

```
python manage.py seed_items
```
### 7. Запуск сервера
```
python manage.py runserver
```
## 🧪 Тестирование и покрытие кода
### Структура тестов
```commandline
stripe_api/
├── tests_dir/
│   ├── __init__.py
│   ├── test_models.py      # Тесты моделей
│   └── test_views.py       # Тесты представлений
```
### Запуск тестов
```commandline
poetry run python manage.py test
```
### Покрытие кода
```commandline
# Установка зависимостей для покрытия
poetry add --group dev pytest-cov pytest-django
```
```commandline
# Генерация HTML-отчета о покрытии
poetry run pytest --cov=stripe_api --cov-report=html:htmlcov
```
## 🎯 Использование
### Тестирование платежей
Перейдите на страницу товара:

```
http://127.0.0.1:8000/item/1/
```
1) Нажмите кнопку `Buy`

2) Используйте тестовые данные карты в Stripe Checkout:

3) Номер карты: 4242 4242 4242 4242

4) Срок: любая будущая дата

5) CVC: любые 3 цифры

6) После оплаты - редирект на страницу успеха

7) При отмене - редирект на страницу отмены

### Админ-панель
Доступна по адресу: 
```
http://127.0.0.1:8000/admin/
```

- Управление товарами

- Просмотр заказов
