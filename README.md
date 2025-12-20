# 📧 MailingService — система управления email-рассылками

Полнофункциональная платформа для управления массовыми email-рассылками, клиентской базой и статистикой отправок.  
Поддерживает разграничение прав, подтверждение почты и серверное + клиентское кэширование для высокой производительности.

---

## 🚀 Возможности

### 👤 Пользователи
- Регистрация и подтверждение email  
- Личный профиль с возможностью редактирования  
- Создание и управление клиентами  
- Настройка рассылок (периодичность, время, статус)  
- Просмотр статистики отправок  

### 👁️ Менеджеры
- Просмотр всех рассылок и клиентов  
- Управление статусами рассылок (включение / отключение)  
- Блокировка и разблокировка пользователей  
- Расширенная статистика по всем пользователям  

---

## ⚙️ Технические особенности
- 🔐 Email-аутентификация и подтверждение  
- ⚡ Кэширование (Redis + Django cache framework)  
- 🗄 PostgreSQL в продакшене  
- 📈 Детальная статистика попыток отправки  
- 🧩 Асинхронная обработка через Celery  
- 🎨 Bootstrap + Django templates  

---

## 🛠 Технологический стек
| Компонент | Используется |
|------------|--------------|
| Backend | Django 5.x |
| Database | PostgreSQL |
| Cache | Redis |
| Async tasks | Celery |
| Frontend | Bootstrap |
| Email | SMTP (TLS / SSL) |
| Auth | CustomUser (email-based) |

---

## 📦 Установка и запуск

### 1. Клонирование репозитория
```bash
git clone https://github.com/yourusername/mailingservice.git
cd mailingservice
```

### 2. Создание и активация виртуального окружения
```bash
python -m venv .venv
.venv\Scripts\activate     # Windows
# source .venv/bin/activate  # Linux / Mac
```

### 3. Установка зависимостей
```bash
pip install -r requirements.txt
```

### 4. Настройка окружения (.env)
```env
DEBUG=True
SECRET_KEY=your-secret-key

DATABASE_NAME=mailing_db
DATABASE_USER=mailing_user
DATABASE_PASSWORD=secure_password
DATABASE_HOST=localhost
DATABASE_PORT=5432

EMAIL_HOST=smtp.yandex.ru
EMAIL_PORT=465
EMAIL_USE_SSL=True
EMAIL_HOST_USER=your@email.ru
EMAIL_HOST_PASSWORD=app-password

REDIS_URL=redis://localhost:6379/0
CACHE_ENABLED=True
```

### 5. Инициализация БД
```bash
python manage.py migrate
python manage.py createsuperuser
```

### 6. Запуск сервера
```bash
python manage.py runserver
```

---

## 📚 Основные модели

### 👥 CustomUser
- Email как логин  
- Подтверждение email при регистрации  
- Роли: пользователь / менеджер  

### 💌 Mailing
- Статусы: created, started, finished  
- Поля: начало, окончание, периодичность  
- Привязка к шаблону сообщения и списку клиентов  

### ✉️ Message
- Тема и тело письма  
- Используется в рассылках  

### 📋 Recipient
- Контактная база пользователей  
- Привязка к владельцу  

### 📊 MailingAttempt
- Лог успешных / неуспешных попыток  
- Ответы сервера (SMTP-коды)

---

## 🔐 Права доступа

| Роль | Возможности |
|------|--------------|
| Пользователь | Управление своими рассылками и клиентами |
| Менеджер | Просмотр всех рассылок, клиентов, блокировка пользователей |

---

## 🧭 Основные маршруты

| URL | Описание |
|-----|-----------|
| `/` | Главная |
| `/mailing/` | Список рассылок |
| `/mailing/<id>/` | Детали рассылки |
| `/mailing/<id>/send/` | Ручной запуск рассылки |
| `/clients/` | Клиенты |
| `/messages/` | Шаблоны сообщений |
| `/statistics/` | Статистика отправок |
| `/users/login/` | Вход |
| `/users/register/` | Регистрация |
| `/users/profile/` | Профиль |
| `/users/verify-email/<token>/` | Подтверждение почты |

---

## ⚙️ Кэширование

### 🔸 Серверное
В `settings.py`:
```python
CACHES = {
    "default": {
        "BACKEND": "django.core.cache.backends.redis.RedisCache",
        "LOCATION": "redis://127.0.0.1:6379/1",
    }
}
```

### 🔸 Клиентское
В шаблонах можно использовать кэш-теги:
```django
{% load cache %}
{% cache 300 mailing_list %}
    {% include "mailing/list.html" %}
{% endcache %}
```

---

## 🐇 Celery

Для асинхронной отправки писем:
```bash
pip install celery
celery -A config worker --loglevel=info
```

---

## 📈 Логирование и мониторинг
- `logs/django.log` — общие события  
- `logs/mailing.log` — ошибки отправки  
- Метрики можно собирать через Sentry / Prometheus  

---

## 🚀 Production
```bash
DEBUG=False
ALLOWED_HOSTS=yourdomain.com,www.yourdomain.com
CSRF_TRUSTED_ORIGINS=https://yourdomain.com
python manage.py collectstatic
```

Рекомендуемые связки:
- **Gunicorn + Nginx** (Linux)  
- **Waitress + IIS** (Windows)

---

## 🧩 Структура проекта
```
config/         → Настройки Django
mailing/        → Основная логика рассылок
users/          → Модуль пользователей
templates/      → HTML-шаблоны (Bootstrap)
static/         → CSS, JS, изображения
```

---

## 📄 Лицензия
MIT License  
Автор: **RS Ganiukov**  
Версия: 1.0.0  
Последнее обновление: 2025  
