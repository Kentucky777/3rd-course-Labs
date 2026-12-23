# Промпты для генерации кода

В этом файле зафиксированы промпты, результаты каждого этапа реализации и выполненные проверки для лабораторной работы №9 («Мастерская новогодних гирлянд»).

- Сервис: Antigravity (Google DeepMind)
- Модель: Gemini Neon (High)
- Дата: 23.12.2026

## Шаг 1. Модели БД

Промпт:
> Продолжаем работу над учебным проектом на Flask (лабораторная работа 9). Добавь в `db/models.py` модель `garlands`, связанную с существующей моделью `users` связью «один ко многим» через внешний ключ `login_id -> users.id`. Используй существующий объект `db` и Flask-SQLAlchemy, не меняй существующие модели `users`, `articles`, `Logs`.

Результат:
- В `db/models.py` добавлена модель `garlands` с полями `id`, `login_id`, `title`, `bulbs_count`, `color_scheme`, `description`, `is_public` и связью `user = db.relationship('users', backref='garlands')`.
- Таблица `garlands` создана в локальной базе PostgreSQL `nikita_baykov_orm` через `db.create_all()`.
- Проверка через `db.inspect(db.engine)` подтвердила наличие всех 7 колонок и внешнего ключа на `users.id`.
